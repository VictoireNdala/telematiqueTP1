"""teb.py : mesure du TEB en fonction du S/B (canal 2 : bruit simule).

Etapes (dans l'ordre) :
    python teb.py creer                      # cree mesures/sequence_test.wav (+ .bin)
    python teb.py creer ma_sequence.bin      # idem avec la sequence fournie (1250 octets)
    python bruiter.py mesures/sequence_test.wav     # cree les 7 WAV bruites
    python teb.py mesurer                    # decode, compte les erreurs, trace la courbe
    python teb.py canal mesures/cable_01.wav g3   # TEB sur un enregistrement (cable / air)

Option : ajouter 'g3' en dernier argument pour utiliser votre paire de
frequences au lieu de Bell 103 (par defaut : bell).
"""
import os
import sys
import wave
import numpy as np

from modem_fsk import moduler, demoduler, lire_wav, BELL103, AIR_G3

FE = 48000
N_OCTETS = 1250            # 1250 x 8 = 10 000 bits de donnees
SNR_LISTE = [6, 3, 0, -3, -6, -9, -12]
BIN = "mesures/sequence_test.bin"
WAV = "mesures/sequence_test.wav"


def frequences(args):
    return AIR_G3 if "g3" in args else BELL103


# Tramage 8N1 du module 1, reutilise tel quel (start, 8 bits LSB d'abord, stop)
from trame import coder_8n1 as bits_8n1


def creer(args):
    os.makedirs("mesures", exist_ok=True)
    fichiers = [a for a in args if a.endswith(".bin")]
    if fichiers:
        octets = open(fichiers[0], "rb").read()
        print(f"Sequence fournie : {fichiers[0]} ({len(octets)} octets)")
    else:
        rng = np.random.default_rng(2026)
        octets = rng.integers(0, 256, N_OCTETS, dtype=np.uint8).tobytes()
        print(f"Sequence pseudo-aleatoire : {len(octets)} octets = {8 * len(octets)} bits")
    open(BIN, "wb").write(octets)

    signal = np.asarray(moduler(bits_8n1(octets), *frequences(args)), dtype=np.float64)
    with wave.open(WAV, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FE)
        w.writeframes((np.clip(signal, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{WAV} : {len(signal) / FE:.2f} s")

    # controle : le canal parfait doit donner 0 erreur
    fe, x = lire_wav(WAV)
    recu = demoduler(x, fe, *frequences(args))
    print(f"Controle sans bruit : {erreurs(octets, recu)} / {8 * len(octets)} bits errones")


def bits_differents(a, b):
    a = np.frombuffer(a, dtype=np.uint8)
    b = np.frombuffer(b, dtype=np.uint8)
    return int(np.unpackbits(a ^ b).sum())


def erreurs(ref, recu, details=False):
    """Bits errones apres realignement des deux sequences.

    Sans realignement, UN octet perdu decale tout le reste et donne un TEB
    d'environ 0,5 qui ne mesure plus la qualite des decisions bit par bit.
    On aligne donc ref et recu (difflib), on compte les bits faux dans les
    octets mis en face, et chaque octet perdu compte pour 8 bits errones.
    """
    from difflib import SequenceMatcher
    ref, recu = bytes(ref), bytes(recu)
    faux = perdus = 0
    sm = SequenceMatcher(None, ref, recu, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "replace":
            n = min(i2 - i1, j2 - j1)
            faux += bits_differents(ref[i1:i1 + n], recu[j1:j1 + n])
            perdus += max(0, (i2 - i1) - n)
        elif op == "delete":
            perdus += i2 - i1
    faux += 8 * perdus
    return (faux, perdus) if details else faux


def mesurer(args):
    ref = open(BIN, "rb").read()
    total = 8 * len(ref)
    freq = frequences(args)
    lignes = []
    print(f"{'S/B (dB)':>9} | {'erreurs / bits':>16} | {'TEB':>8} | octets perdus")
    for snr in SNR_LISTE:
        nom = f"mesures/bruit_{snr:+d}dB.wav"
        fe, x = lire_wav(nom)
        try:
            recu = demoduler(x, fe, *freq)
        except Exception:
            recu = b""
        e, perdus = erreurs(ref, recu, details=True)
        lignes.append((snr, e))
        print(f"{snr:>+9} | {e:>6} / {total:<7} | {e / total:8.4f} | {perdus}")

    with open("mesures/teb.csv", "w") as f:
        f.write("snr_db,erreurs,bits\n")
        for snr, e in lignes:
            f.write(f"{snr},{e},{total}\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    snr = [s for s, _ in lignes]
    # axe log : 0 erreur ne se place pas, on le trace a 1/(2N) et on le signale
    teb = [max(e, 0.5) / total for _, e in lignes]
    plt.figure(figsize=(7, 4.5))
    plt.semilogy(snr, teb, "o-", label="mesure")
    # Theorie (FSK non coherente, tons orthogonaux) : TEB = 0,5 exp(-Eb/2N0).
    # Le bruit occupe 0..fe/2, le demodulateur n'ecoute qu'environ R Hz :
    # Eb/N0 = S/B x (fe/2) / R  (+19 dB ici). C'est pourquoi un S/B negatif
    # marche encore. Nos tons (200 Hz d'ecart a 300 bauds) ne sont pas
    # orthogonaux : la mesure doit etre un peu moins bonne que cette courbe.
    s_fin = np.linspace(min(snr), max(snr), 100)
    ebn0 = 10 ** (s_fin / 10) * (FE / 2) / 300
    plt.semilogy(s_fin, np.maximum(0.5 * np.exp(-ebn0 / 2), 1e-6), "--",
                 label="theorie FSK non coherente")
    plt.ylim(1e-5, 1)
    plt.legend()
    for s, e in lignes:
        if e == 0:
            plt.annotate("0 erreur", (s, 0.5 / total), textcoords="offset points",
                         xytext=(0, 8), ha="center", fontsize=8)
    plt.xlabel("S/B (dB)")
    plt.ylabel("TEB (echelle log)")
    plt.title(f"TEB en fonction du S/B ({total} bits)")
    plt.grid(True, which="both", alpha=0.3)
    plt.gca().invert_xaxis()
    plt.tight_layout()
    plt.savefig("mesures/teb.png", dpi=150)
    print("Courbe : mesures/teb.png  |  Donnees : mesures/teb.csv")


def canal(args):
    """TEB sur un enregistrement reel (cable jack ou air)."""
    wavs = [a for a in args if a.endswith(".wav")]
    if not wavs:
        sys.exit("Usage : python teb.py canal mesures/cable_01.wav g3")
    ref = open(BIN, "rb").read()
    total = 8 * len(ref)
    fe, x = lire_wav(wavs[0])
    if x.dtype != np.float64 or np.max(np.abs(x)) > 1.5:
        x = x / 32768.0                       # int16 -> [-1, 1]
    pic = float(np.max(np.abs(x)))
    try:
        recu = demoduler(x, fe, *frequences(args))
    except Exception as e:
        recu = b""
        print(f"Echec : {e}")
    e, perdus = erreurs(ref, recu, details=True)
    print(f"{wavs[0]} : {e} / {total} bits errones, TEB = {e / total:.4f}, "
          f"{perdus} octet(s) perdu(s), niveau max {pic:.2f}")
    if pic >= 0.99:
        print("ATTENTION : enregistrement ecrete, mesure a refaire.")


if __name__ == "__main__":
    actions = {"creer": creer, "mesurer": mesurer, "canal": canal}
    if len(sys.argv) < 2 or sys.argv[1] not in actions:
        sys.exit(__doc__)
    actions[sys.argv[1]](sys.argv[2:])