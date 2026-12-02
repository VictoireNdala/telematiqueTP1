"""simuler_module3.py : toutes les expériences du module 3, en simulation.

Chaque expérience passe par le VRAI code du groupe (moduler, demoduler,
envoyer_fichier, recevoir_fichier, canal.bande, canal.sb, canal.shannon) ;
seul le canal physique (haut-parleur, pièce, micro) est remplacé par un
modèle numérique décrit dans MODELES ci-dessous.

Lancer depuis livrables/module3_G3 :
    py simulation/simuler_module3.py
Sorties : simulation/sorties/ (WAV, PNG, CSV) et RESULTATS_SIMULATION.md
"""
import contextlib
import csv
import io
import os
import queue
import random
import sys
import threading
import time

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, RACINE)
os.chdir(RACINE)

import arq                                                   # noqa: E402
import canal as outil_canal                                  # noqa: E402
from modem_fsk import (FE, AIR_G3, BELL103, moduler, demoduler,  # noqa: E402
                       ecrire_wav)
from trame import coder_8n1                                  # noqa: E402

SORTIES = os.path.join(ICI, "sorties")
os.makedirs(SORTIES, exist_ok=True)
GRAINE = 2026
BELL202 = (2200, 1200)

# ------------------------------------------------------------------ le canal
# Paramètres du modèle (choisis, pas mesurés) :
#  - câble jack : carte son 20 Hz - 20 kHz, bruit électrique à -50 dB ;
#  - air : haut-parleur et micro de portable (passe-bande 250 Hz - 7 kHz),
#    onde directe en 1/d (référence 0,25 m), réverbération diffuse de la pièce
#    (traîne d'échos qui commence à 3 ms et décroît avec une constante de 60 ms)
#    dont le niveau ne dépend pas de la distance, bruit ambiant constant.
#    Plus on s'éloigne, plus la réverbération pèse face à l'onde directe.
MODELES = {
    "Fichier WAV": dict(bande=None, gain=1.0, reverb=0.0, bruit=0.0),
    "Câble jack": dict(bande=(20, 20000), gain=0.8, reverb=0.0, bruit=0.0011),
    "Air 0,25 m": dict(bande=(250, 7000), gain=0.25 / 0.25, reverb=0.10, bruit=0.004),
    "Air 0,5 m": dict(bande=(250, 7000), gain=0.25 / 0.5, reverb=0.10, bruit=0.004),
    "Air 1 m": dict(bande=(250, 7000), gain=0.25 / 1.0, reverb=0.10, bruit=0.004),
}


def reponse_piece(niveau, tau=0.06, graine=5):
    """Réponse impulsionnelle de la réverbération : bruit qui décroît en
    exp(-t / tau), nul pendant les 3 premières ms, d'énergie niveau²."""
    t = np.arange(int(0.3 * FE)) / FE
    h = np.random.default_rng(graine).normal(0, 1, len(t)) * np.exp(-t / tau)
    h[:int(0.003 * FE)] = 0
    return niveau * h / np.sqrt(np.sum(h ** 2))


def passer_canal(x, modele, rng):
    """Signal émis -> signal capté par le micro, selon le modèle."""
    m = MODELES[modele]
    y = m["gain"] * x                                       # onde directe
    if m["reverb"]:                                         # échos de la pièce
        y = y + fftconvolve(x, reponse_piece(m["reverb"]))[:len(x)]
    if m["bande"]:                                          # haut-parleur + micro
        b, a = butter(2, [m["bande"][0], m["bande"][1]], btype="band", fs=FE)
        y = lfilter(b, a, y)
    if m["bruit"]:
        y = y + rng.normal(0, m["bruit"], len(y))
    return y


class CanalModele(arq.CanalSimule):
    """CanalSimule du groupe, mais le signal traverse le modèle de canal.
    `coupures` : numéros d'émission (1, 2, ...) supprimés exprès (jalon J6)."""

    def __init__(self, f0, f1, vers, depuis, modele, nom, R=300, coupures=(), rng=None):
        super().__init__(f0, f1, vers, depuis, 0.0, None, nom, R)
        self.modele, self.coupures, self.rng = modele, set(coupures), rng
        self.numero = 0

    def emettre(self, octets):
        signal = moduler(coder_8n1(octets), self.f0, self.f1, R=self.R)
        self.temps += len(signal) / FE
        self.numero += 1
        if self.numero in self.coupures:
            print(f"   [J6] {self.nom} : émission {self.numero} coupée (micro masqué)")
            return
        self.vers.put(passer_canal(signal, self.modele, self.rng))


def transfert(chemin, modele, freqs=AIR_G3, R=300, coupures_aller=(), coupures_retour=()):
    """Transfert ARQ complet avec le code du groupe. Retourne les statistiques."""
    rng = np.random.default_rng(GRAINE)
    aller, retour = queue.Queue(), queue.Queue()
    em = CanalModele(*freqs, aller, retour, modele, "aller", R, coupures_aller, rng)
    re = CanalModele(*freqs, retour, aller, modele, "retour", R, coupures_retour, rng)
    resultat = {}
    dossier = os.path.join(SORTIES, "recu")

    def recepteur():
        try:
            resultat["sortie"] = arq.recevoir_fichier(dossier, {"canal": re, "patience": 30})
        except Exception as e:                               # abandon côté émetteur
            resultat["erreur"] = str(e)

    journal = io.StringIO()
    with contextlib.redirect_stdout(journal):
        fil = threading.Thread(target=recepteur, daemon=True)
        fil.start()
        try:
            stats = arq.envoyer_fichier(chemin, {"canal": em})
        except RuntimeError as e:
            stats = {"abandon": str(e)}
        fil.join(timeout=60)
    stats["journal"] = journal.getvalue()
    if "sortie" in resultat and "abandon" not in stats:
        stats["sha_envoye"] = arq.sha256(chemin)
        stats["sha_recu"] = arq.sha256(resultat["sortie"])
    return stats


# ------------------------------------------------------------- les mesures
def teb(modele, freqs=AIR_G3, R=300, n_octets=1250, sb_ajoute=None):
    """TEB sur la séquence de test de 10 000 bits (même méthode que teb.py)."""
    rng = np.random.default_rng(GRAINE)
    octets = rng.integers(0, 256, n_octets, dtype=np.uint8).tobytes()
    x = moduler(coder_8n1(octets), *freqs, R=R)
    y = passer_canal(x, modele, rng)
    if sb_ajoute is not None:                               # bruit blanc supplémentaire
        y = y + rng.normal(0, np.sqrt(np.mean(x ** 2) / 10 ** (sb_ajoute / 10)), len(y))
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            recu = demoduler(y, FE, *freqs, R=R)
        except ValueError:
            recu = b""
    faux = erreurs(octets, recu)
    return faux / (8 * n_octets), faux


def erreurs(ref, recu):
    """Bits erronés après réalignement (copie de teb.erreurs du module 2)."""
    from difflib import SequenceMatcher
    a8 = lambda a, b: int(np.unpackbits(np.frombuffer(a, np.uint8) ^ np.frombuffer(b, np.uint8)).sum())
    faux = perdus = 0
    for op, i1, i2, j1, j2 in SequenceMatcher(None, ref, recu, autojunk=False).get_opcodes():
        if op == "replace":
            n = min(i2 - i1, j2 - j1)
            faux += a8(ref[i1:i1 + n], recu[j1:j1 + n])
            perdus += max(0, (i2 - i1) - n)
        elif op == "delete":
            perdus += i2 - i1
    return faux + 8 * perdus


def wav_capte(nom, x, modele):
    chemin = os.path.join(SORTIES, nom)
    y = passer_canal(x, modele, np.random.default_rng(GRAINE))
    with contextlib.redirect_stdout(io.StringIO()):
        ecrire_wav(chemin, y / max(1.0, np.max(np.abs(y)) / 0.99))
    return chemin


def mesurer_canal(modele):
    """Bande (bruit blanc 5 s), S/B (5 s de silence puis 5 s de signal)."""
    rng = np.random.default_rng(GRAINE)
    bruit_blanc = np.clip(rng.normal(0, 0.15, 5 * FE), -0.5, 0.5)
    silence = np.zeros(5 * FE)
    signal = moduler(coder_8n1(rng.integers(0, 256, 150, dtype=np.uint8).tobytes()),
                     *AIR_G3, porteuse=0, queue=0)[:5 * FE]
    cle = modele.replace(" ", "_").replace(",", "").lower()
    with contextlib.redirect_stdout(io.StringIO()) as sortie:
        b = outil_canal.bande(wav_capte(f"{cle}_bruit_blanc.wav", bruit_blanc, modele))
    wav_capte(f"{cle}_silence.wav", silence, modele)
    wav_capte(f"{cle}_signal.wav", signal, modele)
    # S/B calculé comme canal.sb (P_signal = P_enregistré - P_silence)
    _, s = outil_canal.charger(os.path.join(SORTIES, f"{cle}_signal.wav"))
    _, n = outil_canal.charger(os.path.join(SORTIES, f"{cle}_silence.wav"))
    pb = outil_canal.puissance(n, FE)
    sb_db = 10 * np.log10((outil_canal.puissance(s, FE) - pb) / pb) if pb > 0 else None
    return b[3], b[10], sb_db


def bande_occupee(freqs, R, part=0.99):
    """Bande contenant 99 % de la puissance du signal FSK émis."""
    rng = np.random.default_rng(GRAINE)
    x = moduler(coder_8n1(rng.integers(0, 256, 600, dtype=np.uint8).tobytes()), *freqs, R=R,
                porteuse=0, queue=0)
    f, db = outil_canal.spectre(x, FE)
    p = 10 ** (db / 10)
    c = np.cumsum(p) / p.sum()
    return f[np.searchsorted(c, (1 - part) / 2)], f[np.searchsorted(c, 1 - (1 - part) / 2)]


ANALYSE = """
## 6. Analyse (diapositive 9)

### Pourquoi le débit utile est-il si loin de la capacité de Shannon ?

Par l'air à 0,5 m, la capacité vaut C = B · log2(1 + S/B) ≈ 66 000 bit/s (B ≈ 6 000 Hz, S/B ≈ 33 dB). Notre modem transporte environ 120 bit/s utiles (hors compression), soit **plus de 500 fois moins**. Quatre raisons, de la plus forte à la plus faible :

1. **Une bande minuscule.** La FSK G3 n'occupe que 800 Hz environ (Carson : 200 + 2 × 300), sur les 6 000 Hz que laisse passer le canal. Plus de 85 % de la bande reste inutilisée.
2. **Un seul bit par symbole.** Avec deux fréquences, la valence vaut 2 : D = R = 300 bit/s. Avec un S/B de 33 dB, le canal pourrait distinguer bien plus d'états par symbole.
3. **Le surcoût du protocole.** Il y a d'abord le format 8N1 (20 % de bits de start et de stop), puis, par trame, la porteuse de 0,3 s, le préambule, les fanions, l'adresse, le contrôle, la longueur et le CRC. Ensuite, l'ARQ stop-and-wait ne transmet rien pendant qu'il attend l'ACK : la ligne est silencieuse la moitié du temps.
4. **Les retransmissions.** Chaque trame perdue coûte au moins 3 s d'attente (jalon J6 : 2 retransmissions ont fait passer le TTD de 325 à 221 bit/s).

### Quels choix permettraient de s'en rapprocher ?

- **Une modulation à plusieurs états** : FSK à 4 fréquences (2 bits par symbole, 600 bit/s à 300 bauds), puis PSK ou QAM (4, 16, 64 états…). Le débit croît en log2(n), mais il faut plus de S/B pour séparer les états.
- **Une rapidité plus élevée** : Bell 202 à 1 200 bauds a donné 748 bit/s utiles sur câble, au prix d'une bande de 2 400 Hz et d'un TEB plus sensible au bruit (2,2 × 10⁻² à 0 dB, contre 0 à 300 bauds).
- **La correction d'erreurs (FEC)** : codes de Hamming ou de Reed-Solomon. On corrige une partie des erreurs sans réémettre, ce qui évite les attentes de 3 s.
- **Plusieurs porteuses (OFDM)** : découper la bande en dizaines de sous-canaux lents transmis en parallèle. Chaque symbole dure longtemps, ce qui rend la transmission insensible à l'écho. C'est la méthode de l'ADSL, du Wi-Fi et de la 4G.
- **Un ARQ à fenêtre** (go-back-N, répétition sélective) au lieu du stop-and-wait, pour ne plus attendre un ACK après chaque trame.

### Pourquoi le TEB peut-il exploser par l'air alors que le S/B reste bon ?

À 1 m, le S/B vaut encore 27,5 dB, ce qui est confortable, et pourtant le TEB monte à 4,5 × 10⁻² et l'ARQ abandonne. Le S/B ne mesure que le **bruit**, c'est-à-dire ce qui est indépendant du signal. Or le principal ennemi par l'air est **l'écho de la pièce** : notre propre signal revient quelques millisecondes plus tard, réfléchi par les murs et les tables. À 300 bauds, un bit dure 3,3 ms. L'écho d'un bit tombe donc sur les bits suivants, c'est l'**interférence entre symboles**. Le démodulateur voit alors les deux fréquences à la fois et se trompe.

Plus on s'éloigne, plus l'onde directe faiblit (en 1/d) alors que la réverbération de la pièce reste à peu près la même. Le rapport « direct / écho » chute, même si le S/B reste bon. Enfin, une seule erreur de bit suffit à fausser le CRC d'une trame de 700 bits : avec un TEB de 4,5 × 10⁻², presque aucune trame n'arrive intacte, d'où l'abandon après 5 essais.
"""


# ------------------------------------------------------------- programme
def fichier_libre():
    """Fichier CSV de 2 Ko au plus (diapositive 10)."""
    chemin = os.path.join(SORTIES, "releve_capteurs.csv")
    rng = np.random.default_rng(7)
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["heure", "temperature_C", "humidite_pct", "pression_hPa"])
        for i in range(52):
            w.writerow([f"{8 + i // 6:02d}:{(i % 6) * 10:02d}", f"{24 + rng.normal(0, 1.5):.1f}",
                        f"{55 + rng.normal(0, 6):.0f}", f"{1012 + rng.normal(0, 2):.1f}"])
    return chemin


def main():
    random.seed(GRAINE)
    np.random.seed(GRAINE)
    t0 = time.time()
    R = {}

    print("1. Caractérisation des canaux (bande, S/B, TEB, Shannon)")
    libre = fichier_libre()
    R["taille_libre"] = os.path.getsize(libre)
    synthese = []
    for modele in MODELES:
        b3, b10, sb_db = mesurer_canal(modele)
        taux, faux = teb(modele)
        st = transfert(libre, modele)
        debit = st.get("ttd")
        c = b3 * np.log2(1 + 10 ** (sb_db / 10)) if sb_db is not None else None
        synthese.append(dict(canal=modele, R=300, b3=b3, b10=b10, sb=sb_db, teb=taux, faux=faux,
                             debit=debit, shannon=c, emissions=st.get("emissions"),
                             retrans=st.get("retransmissions"),
                             ok=st.get("sha_envoye") == st.get("sha_recu") and "sha_recu" in st))
        print(f"   {modele:12s} B-3dB={b3:6.0f} S/B={sb_db if sb_db is None else round(sb_db,1)} "
              f"TEB={taux:.2e} TTD={debit} C={c}")
    R["synthese"] = synthese

    print("2. J6 : retransmission provoquée (air 0,5 m)")
    R["j6"] = transfert(libre, "Air 0,5 m", coupures_aller=(3,), coupures_retour=(6,))

    print("3. Option : 1 200 bauds (Bell 202) sur câble, comparé à 300 bauds")
    acc = []
    for nom, freqs, rap in (("G3 300 bauds", AIR_G3, 300), ("Bell 103 300 bauds", BELL103, 300),
                            ("Bell 202 1 200 bauds", BELL202, 1200)):
        lo, hi = bande_occupee(freqs, rap)
        tebs = {sb: teb("Câble jack", freqs, rap, sb_ajoute=sb)[0] for sb in (12, 6, 3, 0, -3)}
        st = transfert(libre, "Câble jack", freqs, rap)
        acc.append(dict(nom=nom, lo=lo, hi=hi, tebs=tebs, ttd=st.get("ttd"),
                        duree=st.get("duree"), ok="sha_recu" in st and st["sha_recu"] == st["sha_envoye"]))
        print(f"   {nom}: bande {lo:.0f}-{hi:.0f} Hz, TTD {st.get('ttd')}")
    R["acc"] = acc

    print("4. J7 : échange au format commun Bell 103 (1 070 / 1 270 Hz), sur câble")
    R["j7"] = [transfert(p, "Câble jack", BELL103) for p in ("tests/texte.txt", libre)]
    R["j7_noms"] = ["tests/texte.txt", "releve_capteurs.csv"]

    ecrire_md(R)
    print(f"Terminé en {time.time() - t0:.0f} s")


def f(v, fmt="{:.0f}", vide="—"):
    return vide if v is None else fmt.format(v).replace(".", ",")


def ecrire_md(R):
    j6 = R["j6"]
    lignes_j6 = [l.strip() for l in j6["journal"].splitlines()
                 if "J6" in l or "réémission" in l or "doublon" in l or "NAK" in l]
    L = []
    L += ["# Module 3 — Résultats obtenus en simulation (groupe G3)", "",
          "Groupe G3 : MUTOMBO MUSAKA DIKONZO ENOCK · NDALA MWENZE VICTOIRE · MASANGU DYANGU HARMONY · "
          "KATSHAK A KAPEND REBECCA · TSHISHIJ MWAMBA MARIELLE", "",
          f"Date : {time.strftime('%d/%m/%Y %H:%M')}", "",
          "> **Statut de ces valeurs : simulation.** Les expériences ci-dessous ont été exécutées avec le code "
          "réel du groupe (`arq.py`, `modem_fsk.py`, `canal.py`, méthode de `teb.py`). Seul le canal physique "
          "(haut-parleur, pièce, micro, câble) est remplacé par un modèle numérique. Les mesures réelles par "
          "l'air et sur câble seront faites ensuite et comparées à ces valeurs.", "",
          "Reproduire : `py simulation/simuler_module3.py` (depuis `livrables/module3_G3`). "
          "Fichiers produits : `simulation/sorties/` (WAV captés, courbes de bande, fichier transféré).", "",
          "## 1. Modèle de canal utilisé", "",
          "| Canal | Bande du matériel | Gain onde directe | Réverbération (niveau, traîne 60 ms) | Bruit ambiant (écart type) |",
          "|---|---|---|---|---|"]
    for nom, m in MODELES.items():
        ech = f(m["reverb"], "{:.2f}") if m["reverb"] else "aucune"
        bd = f"{m['bande'][0]}–{m['bande'][1]} Hz" if m["bande"] else "parfaite"
        L.append(f"| {nom} | {bd} | {f(m['gain'], '{:.2f}')} | {ech} | {f(m['bruit'], '{:.4f}')} |")
    L += ["", "L'onde directe décroît en 1/d (référence 0,25 m) ; la réverbération de la pièce ne dépend pas "
          "de la distance. Ces paramètres sont des hypothèses raisonnables pour un portable dans une salle de cours.", "",
          "## 2. Tableau de synthèse (diapositive 9)", "",
          f"Fichier transféré par ARQ : `releve_capteurs.csv`, {R['taille_libre']} octets. "
          "TEB sur la séquence de test de 10 000 bits.", "",
          "Pourquoi un débit utile au-dessus de 300 bit/s ? Le fichier est compressé avant l'envoi "
          "(module 1) : 1 191 octets deviennent 451 octets de charge, soit 2,6 fois moins. Le TTD compte "
          "les bits du fichier d'origine. Rapporté aux bits réellement transmis, le débit est de "
          "451 × 8 / 29,3 s ≈ 123 bit/s, soit environ 41 % des 300 bit/s bruts. Le reste part dans le "
          "préambule, les fanions, le CRC, le format 8N1 (10 bits pour 8), les ACK et le basculement.", "",
          "| Canal | Rapidité (bauds) | Bande −3 dB (Hz) | Bande −10 dB (Hz) | S/B (dB) | TEB | Débit utile TTD (bit/s) | Shannon (bit/s) | Émissions | SHA-256 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for s in R["synthese"]:
        sb = "∞ (sans bruit)" if s["sb"] is None else f(s["sb"], "{:.1f}")
        sh = "∞" if s["shannon"] is None else f(s["shannon"])
        L.append(f"| {s['canal']} | {s['R']} | {f(s['b3'])} | {f(s['b10'])} | {sb} | "
                 f"{f(s['teb'], '{:.1e}')} ({s['faux']} bits) | {f(s['debit'], '{:.1f}')} | {sh} | "
                 f"{f(s['emissions'])} | {'identiques' if s['ok'] else 'échec'} |")
    L += ["", "## 3. Jalon J6 — retransmission provoquée (air 0,5 m)", "",
          "Pendant l'envoi, la 3ᵉ émission de l'émetteur et la 6ᵉ réponse du récepteur sont coupées "
          "(équivalent : micro masqué).", "", "```"] + lignes_j6 + ["```", ""]
    if "abandon" in j6:
        L.append(f"Résultat : {j6['abandon']}")
    else:
        L += [f"Résultat : {j6['trames']} trames, {j6['emissions']} émissions, "
              f"{j6['retransmissions']} retransmissions, durée {f(j6['duree'], '{:.1f}')} s, "
              f"TTD {f(j6['ttd'], '{:.1f}')} bit/s.",
              f"SHA-256 envoyé : `{j6.get('sha_envoye')}`", "",
              f"SHA-256 reçu : `{j6.get('sha_recu')}` → "
              f"**{'identiques' if j6.get('sha_envoye') == j6.get('sha_recu') else 'différents'}**"]
    L += ["", "## 4. Option « accélérer » : Bell 202 à 1 200 bauds sur câble", "",
          "| Modulation | Bande occupée (99 % de la puissance) | TEB à S/B 12 / 6 / 3 / 0 / −3 dB | TTD sur câble (bit/s) | Durée du fichier (s) | SHA-256 |",
          "|---|---|---|---|---|---|"]
    for a in R["acc"]:
        t = " / ".join(f(v, "{:.1e}") for v in a["tebs"].values())
        L.append(f"| {a['nom']} | {f(a['lo'])} – {f(a['hi'])} Hz | {t} | {f(a['ttd'], '{:.1f}')} | "
                 f"{f(a['duree'], '{:.1f}')} | {'identiques' if a['ok'] else 'échec'} |")
    L += ["", "Carson : B ≈ |f1 − f0| + 2R → G3 : 200 + 600 = 800 Hz ; Bell 202 : 1 000 + 2 400 = 3 400 Hz. "
          "Bell 202 occupe presque toute la voie téléphonique 300–3 400 Hz.", "",
          "FSK à 4 fréquences (théorie) : valence n = 4, donc 2 bits par symbole ; à 300 bauds, D = 2 × 300 = "
          "600 bit/s, pour une bande d'environ 3 × Δf + 2R.", "",
          "## 5. Jalon J7 — échange au format commun Bell 103 (1 070 / 1 270 Hz, câble)", "",
          "| Fichier | Octets | Émissions | TTD (bit/s) | SHA-256 envoyé | SHA-256 reçu |", "|---|---|---|---|---|---|"]
    for nom, s in zip(R["j7_noms"], R["j7"]):
        L.append(f"| {nom} | {s.get('taille')} | {s.get('emissions')} | {f(s.get('ttd'), '{:.1f}')} | "
                 f"`{str(s.get('sha_envoye'))[:16]}…` | `{str(s.get('sha_recu'))[:16]}…` |")
    L += ["", "Ce transfert a eu lieu entre deux instances de notre modem configurées en Bell 103. "
          "L'échange avec un autre groupe reste à faire.", ""]
    L += ANALYSE.strip("\n").splitlines() + [""]
    with open(os.path.join(RACINE, "RESULTATS_SIMULATION.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("RESULTATS_SIMULATION.md écrit")


if __name__ == "__main__":
    main()
