"""arq.py : transfert fiable d'un fichier par ARQ stop-and-wait (module 3).

Semi-duplex : l'émetteur envoie UNE trame I, se tait et écoute ; le récepteur
répond par un ACK (ou un NAK), puis c'est de nouveau à l'émetteur.

Usage (deux PC, transmission par l'air) :
    PC récepteur :  python arq.py recevoir g3          (lancer en premier)
    PC émetteur  :  python arq.py envoyer tests/texte.txt g3
Test sans son (un seul PC, canal simulé avec pertes et bruit) :
    python arq.py simuler tests/texte.txt --perte 0.3 --sb -6

Modes :
    g3      2900 / 3100 Hz, 300 bauds   — transmission par l'air du groupe G3
    bell    1070 / 1270 Hz, 300 bauds   — Bell 103, échange avec un autre groupe
    bell202 2200 / 1200 Hz, 1200 bauds  — Bell 202 (« accélérer ») : 4 fois plus rapide ;
            attention, convention inverse : le « 1 » est la fréquence BASSE (1200 Hz)

Règles appliquées (diapositive 6 du module 3) :
  1. émettre : porteuse + séquence alternée (0x55 0x55) + trame I de numéro N(S)
  2. acquitter : CRC correct -> trame S (longueur 0), N(R) = prochaine trame attendue
  3. réémettre : NAK, ACK erroné ou rien après 3 s -> même trame
  4. abandonner : après 5 tentatives sur la même trame
  5. doublon : trame déjà reçue -> on l'acquitte, mais on ne l'écrit pas deux fois
"""
import contextlib
import hashlib
import io
import os
import queue
import random
import struct
import sys
import threading
import time

import numpy as np

from modem_fsk import moduler, demoduler, FE, BELL103, AIR_G3
from source import compresser, decompresser
from trame import (N, ADRESSE, DERNIERE, FANION, coder_8n1, construire_trame,
                   analyser_corps, octets_vers_bits, bits_vers_octets,
                   debourrer, nom_court)

DELAI = 3.0            # s sans réponse avant de réémettre
ESSAIS = 5             # tentatives maximum pour une même trame
BASCULEMENT = 0.3      # s : le récepteur laisse l'émetteur passer en écoute
SUPERVISION = 0x80     # contrôle, bit 7 = 1 : trame S (ACK / NAK)
NAK = 0x02             # contrôle, bit 1 = 1 : NAK (sinon ACK)
PREAMBULE = bytes([0x55, 0x55])   # 01010101 : séquence alternée
# mode -> ((f0, f1), rapidité en bauds)
MODES = {"g3": (AIR_G3, 300), "bell": (BELL103, 300), "bell202": ((2200, 1200), 1200)}


# ---------------------------------------------------------------- trames
def trame_vers_octets(controle, donnees=b""):
    """Trame TLM-HDLC du module 1 -> octets à envoyer en 8N1."""
    bits = construire_trame(controle, donnees)       # fanion, corps, CRC, fanion
    bits = bits + [1] * (-len(bits) % 8)             # complète avec des 1 (repos)
    return PREAMBULE + bits_vers_octets(bits)


def ressemble_trame(bits):
    """Vrai si un morceau rejeté a la forme d'une trame G3 abîmée : déstuffing
    possible, nombre entier d'octets, taille plausible et adresse 0x13.
    Sans ce filtre, le bruit de la pièce produit des « trames » au hasard et le
    récepteur répond NAK pendant que la vraie trame arrive (mesuré : 37 fois sur 40)."""
    try:
        bits = debourrer(bits)
    except ValueError:
        return False
    if len(bits) % 8 or not 40 <= len(bits) <= 8 * (N + 5):
        return False
    return bits_vers_octets(bits[:8])[0] == ADRESSE


def decoder_octets(octets):
    """Octets reçus -> (trames valides [(contrôle, données)], nb de rejets).

    Un rejet = un morceau entre deux fanions qui ressemble à une trame G3 mais
    dont le CRC est faux : on a bien entendu une trame abîmée -> NAK.
    """
    texte = "".join(map(str, octets_vers_bits(octets)))
    motif = "".join(map(str, FANION))
    trames, rejets = [], 0
    debut = texte.find(motif)
    while debut != -1:
        fin = texte.find(motif, debut + 8)
        if fin == -1:
            break
        if fin - debut - 8 >= 40:                    # au moins adr+ctrl+lg+CRC
            morceau = [int(c) for c in texte[debut + 8:fin]]
            t = analyser_corps(morceau)
            if t is not None:
                trames.append(t)
            elif ressemble_trame(morceau):           # trame G3 abîmée -> NAK
                rejets += 1                          # (sinon : du bruit, ignoré)
        debut = fin
    return trames, rejets


def decoder_signal(signal, f0, f1, R=300):
    """Signal audio -> (trames, rejets). Les avertissements du démodulateur
    (bits de stop faux) sont masqués : ici, c'est le CRC qui décide."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            # porteuse_courte=False : nos trames ont 0,3 s de porteuse ; refuser
            # les « porteuses » de 2 bits évite de décoder le bruit de la pièce
            octets = demoduler(signal, FE, f0, f1, R=R, porteuse_courte=False)
    except ValueError:                               # porteuse non détectée
        return [], 0
    return decoder_octets(octets)


# ------------------------------------------------------- canaux de transport
class CanalSon:
    """Haut-parleur / micro de ce PC (vrai canal : câble ou air)."""

    FENETRE = 8.0      # s de son gardées en mémoire pour le décodage

    def __init__(self, f0, f1, R=300):
        self.f0, self.f1, self.R = f0, f1, R
        self.t0 = time.time()

    def horloge(self):
        return time.time() - self.t0

    def emettre(self, octets):
        import sounddevice as sd
        signal = moduler(coder_8n1(octets), self.f0, self.f1, R=self.R)
        sd.play(signal.astype(np.float32), FE)
        sd.wait()

    def ecouter(self, duree):
        """Écoute au plus `duree` s ; rend la main dès qu'une trame (bonne ou
        abîmée) est décodée. Retourne (trames, rejets)."""
        import sounddevice as sd
        blocs = queue.Queue()
        tampon = np.zeros(0)
        fin = time.time() + duree
        dernier_essai = 0.0

        def rappel(indata, frames, temps, statut):
            blocs.put(indata[:, 0].copy())

        with sd.InputStream(samplerate=FE, channels=1, dtype="float32",
                            callback=rappel):
            while time.time() < fin:
                try:
                    morceaux = [blocs.get(timeout=0.1)]
                    while not blocs.empty():
                        morceaux.append(blocs.get_nowait())
                    tampon = np.concatenate([tampon] + morceaux)
                    tampon = tampon[-int(self.FENETRE * FE):]
                except queue.Empty:
                    pass
                if time.time() - dernier_essai >= 0.3 and len(tampon) > FE // 2:
                    dernier_essai = time.time()
                    trames, rejets = decoder_signal(tampon, self.f0, self.f1, self.R)
                    if trames or rejets:
                        return trames, rejets
        return [], 0


class CanalSimule:
    """Canal sans son, pour tester le protocole : le signal FSK est réellement
    modulé puis démodulé, avec du bruit (S/B) et des pertes de trames au hasard.
    Le temps est accéléré (ECHELLE) ; l'horloge compte le temps « sur l'air »."""

    ECHELLE = 0.2

    def __init__(self, f0, f1, vers, depuis, perte=0.0, sb=None, nom="", R=300):
        self.f0, self.f1, self.R = f0, f1, R
        self.vers, self.depuis = vers, depuis
        self.perte, self.sb, self.nom = perte, sb, nom
        self.temps = 0.0

    def horloge(self):
        return self.temps

    def emettre(self, octets):
        signal = moduler(coder_8n1(octets), self.f0, self.f1, R=self.R)
        self.temps += len(signal) / FE
        if random.random() < self.perte:
            print(f"   [canal] {self.nom} : trame perdue en route")
            return
        if self.sb is not None:
            p_bruit = np.mean(signal ** 2) / 10 ** (self.sb / 10)
            signal = signal + np.random.normal(0, np.sqrt(p_bruit), len(signal))
        self.vers.put(signal)

    def ecouter(self, duree):
        try:
            signal = self.depuis.get(timeout=duree * self.ECHELLE)
        except queue.Empty:
            self.temps += duree
            return [], 0
        self.temps += len(signal) / FE
        return decoder_signal(signal, self.f0, self.f1, self.R)


# ------------------------------------------------------- découpage du fichier
def preparer_blocs(chemin):
    """Même découpage qu'au module 1 : en-tête, puis données par blocs de N."""
    with open(chemin, "rb") as f:
        original = f.read()
    methode, charge = compresser(original)
    entete = struct.pack(">4sBII", b"TLM1", methode, len(original), len(charge))
    entete += nom_court(chemin).encode()
    blocs = [entete] + [charge[i:i + N] for i in range(0, len(charge), N)]
    return blocs, len(original)


def assembler(blocs, dossier):
    """Blocs reçus (en-tête + données) -> fichier écrit dans `dossier`."""
    entete = blocs[0]
    magique, methode, avant, apres = struct.unpack(">4sBII", entete[:13])
    charge = b"".join(blocs[1:])
    if magique != b"TLM1" or len(charge) != apres:
        raise ValueError("en-tête ou taille incorrecte")
    data = decompresser(methode, charge)
    if len(data) != avant:
        raise ValueError("taille finale incorrecte")
    os.makedirs(dossier, exist_ok=True)
    sortie = os.path.join(dossier, os.path.basename(entete[13:].decode()))
    with open(sortie, "wb") as f:
        f.write(data)
    return sortie


def sha256(chemin):
    with open(chemin, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ------------------------------------------------------------- le protocole
def envoyer_fichier(chemin, params):
    """Émetteur stop-and-wait. Retourne un dict de statistiques."""
    canal = params["canal"]
    delai = params.get("delai", DELAI)
    essais = params.get("essais", ESSAIS)
    attente = delai + 1.0          # 3 s + le temps d'entendre l'ACK en entier
    blocs, taille = preparer_blocs(chemin)
    stats = {"trames": len(blocs), "emissions": 0, "retransmissions": 0,
             "R": getattr(canal, "R", 300)}
    print(f"Envoi de {chemin} : {taille} octets, {len(blocs)} trames")
    debut = canal.horloge()

    for i, bloc in enumerate(blocs):
        ns = i % 2                                   # N(S) : 0, 1, 0, 1...
        controle = ns | (DERNIERE if i == len(blocs) - 1 else 0)
        octets = trame_vers_octets(controle, bloc)
        for essai in range(1, essais + 1):
            canal.emettre(octets)
            stats["emissions"] += 1
            if essai > 1:
                stats["retransmissions"] += 1
            trames, _ = canal.ecouter(attente)
            reponses = [c for c, _ in trames if c & SUPERVISION]
            if not reponses:
                motif = f"rien après {delai:.0f} s"
            elif reponses[0] & NAK:
                motif = "NAK reçu"
            elif (reponses[0] & 1) != 1 - ns:
                motif = f"ACK erroné (N(R) = {reponses[0] & 1})"
            else:
                print(f"  I({ns}) trame {i + 1}/{len(blocs)} : ACK({1 - ns}) "
                      f"reçu (essai {essai})")
                break
            print(f"  I({ns}) trame {i + 1}/{len(blocs)} : {motif}, "
                  f"réémission ({essai}/{essais})")
        else:
            raise RuntimeError(f"ABANDON : trame {i + 1} sans accusé de "
                               f"réception après {essais} tentatives")

    duree = canal.horloge() - debut
    stats.update(taille=taille, duree=duree, bits_utiles=8 * taille,
                 ttd=8 * taille / duree)
    return stats


def recevoir_fichier(dossier, params):
    """Récepteur stop-and-wait. Retourne le chemin du fichier écrit."""
    canal = params["canal"]
    patience = params.get("patience", 120.0)   # s d'attente de la 1re trame
    vr = 0                                      # V(R) : N(S) de la trame attendue
    blocs, fini = [], False
    print("En écoute...")
    while True:
        # après la dernière trame, on reste à l'écoute un moment : si notre
        # dernier ACK s'est perdu, l'émetteur renverra la trame (doublon)
        trames, rejets = canal.ecouter(3 * DELAI + 5 if fini else patience)
        infos = [(c, d) for c, d in trames if not c & SUPERVISION]
        if not infos and not rejets:
            if fini:
                break
            raise TimeoutError("aucune trame reçue : vérifier volume et mode")
        for controle, donnees in infos:
            ns = controle & 1
            if ns == vr:
                blocs.append(donnees)
                vr = 1 - vr
                fini = fini or bool(controle & DERNIERE)
                print(f"  I({ns}) acceptée ({len(donnees)} octets)")
            else:
                print(f"  I({ns}) doublon : acquittée, non écrite")
        time.sleep(BASCULEMENT * getattr(canal, "ECHELLE", 1))
        if infos:
            canal.emettre(trame_vers_octets(SUPERVISION | vr))
            print(f"  -> ACK({vr})")
        else:
            canal.emettre(trame_vers_octets(SUPERVISION | NAK | vr))
            print(f"  -> NAK({vr}) : trame entendue mais CRC faux")
    sortie = assembler(blocs, dossier)
    print(f"Fichier reçu : {sortie}\nSHA-256 : {sha256(sortie)}")
    return sortie


# ------------------------------------------------------------- commandes
def afficher_stats(s):
    debit_brut = s.get("R", 300)
    print(f"\nTrames : {s['trames']}  émissions : {s['emissions']}  "
          f"retransmissions : {s['retransmissions']}")
    print(f"Durée totale : {s['duree']:.1f} s   bits utiles : {s['bits_utiles']}")
    print(f"TTD = bits utiles / durée = {s['ttd']:.1f} bit/s "
          f"(efficacité {100 * s['ttd'] / debit_brut:.0f} % de {debit_brut} bit/s)")


def option(args, nom, defaut):
    return type(defaut)(args[args.index(nom) + 1]) if nom in args else defaut


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("envoyer", "recevoir", "simuler"):
        sys.exit(__doc__)
    mode = "bell202" if "bell202" in args else ("bell" if "bell" in args else "g3")
    (f0, f1), R = MODES[mode]
    print(f"Mode {mode} : f0 = {f0} Hz, f1 = {f1} Hz, {R} bauds")

    if "--graine" in args:                            # tirages reproductibles
        random.seed(option(args, "--graine", 0))
        np.random.seed(option(args, "--graine", 0))
    try:
        executer(args, f0, f1, R)
    except (RuntimeError, TimeoutError, ValueError) as e:
        sys.exit(f"\nERREUR : {e}")


def executer(args, f0, f1, R=300):
    if args[0] == "envoyer":
        stats = envoyer_fichier(args[1], {"canal": CanalSon(f0, f1, R)})
        afficher_stats(stats)
        print(f"SHA-256 envoyé : {sha256(args[1])}")
    elif args[0] == "recevoir":
        recevoir_fichier(option(args, "--dossier", "recu_arq"),
                         {"canal": CanalSon(f0, f1, R)})
    else:                                             # simulation sur un PC
        perte = option(args, "--perte", 0.0)
        sb = option(args, "--sb", 99.0)
        aller, retour = queue.Queue(), queue.Queue()
        emetteur = CanalSimule(f0, f1, aller, retour, perte, sb, "aller", R)
        recepteur = CanalSimule(f0, f1, retour, aller, perte, sb, "retour", R)
        resultat = {}
        def recepteur_simule():
            try:
                resultat["sortie"] = recevoir_fichier(
                    "recu_arq", {"canal": recepteur, "patience": 30})
            except TimeoutError:
                pass                       # l'émetteur a abandonné
        fil = threading.Thread(target=recepteur_simule, daemon=True)
        fil.start()
        stats = envoyer_fichier(args[1], {"canal": emetteur})
        fil.join()
        afficher_stats(stats)
        if "sortie" not in resultat:
            raise RuntimeError("le récepteur n'a pas reconstitué le fichier")
        a, b = sha256(args[1]), sha256(resultat["sortie"])
        print(f"SHA-256 envoyé : {a}\nSHA-256 reçu   : {b}\n"
              f"{'IDENTIQUES' if a == b else 'DIFFÉRENTS'}")


if __name__ == "__main__":
    main()
