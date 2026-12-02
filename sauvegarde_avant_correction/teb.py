"""teb.py : mesure du TEB en fonction du S/B (canal 2 : bruit simule).

Etapes (dans l'ordre) :
    python teb.py creer                      # cree mesures/sequence_test.wav (+ .bin)
    python teb.py creer ma_sequence.bin      # idem avec la sequence fournie (1250 octets)
    python bruiter.py mesures/sequence_test.wav     # cree les 7 WAV bruites
    python teb.py mesurer                    # decode, compte les erreurs, trace la courbe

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


def bits_8n1(octets):
    """Octets -> liste de bits 8N1 : start (0), 8 bits LSB d'abord, stop (1)."""
    bits = []
    for o in octets:
        bits.append(0)
        bits.extend((o >> i) & 1 for i in range(8))
        bits.append(1)
    return bits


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


def erreurs(ref, recu):
    """Bits errones. Les octets manquants ou en trop comptent comme erreurs."""
    ref, recu = bytes(ref), bytes(recu)
    n = min(len(ref), len(recu))
    a = np.frombuffer(ref[:n], dtype=np.uint8)
    b = np.frombuffer(recu[:n], dtype=np.uint8)
    faux = int(np.unpackbits(a ^ b).sum())
    faux += 8 * (len(ref) - n)  # octets perdus
    return faux


def mesurer(args):
    ref = open(BIN, "rb").read()
    total = 8 * len(ref)
    freq = frequences(args)
    lignes = []
    print(f"{'S/B (dB)':>9} | {'erreurs / bits':>16} | TEB")
    for snr in SNR_LISTE:
        nom = f"mesures/bruit_{snr:+d}dB.wav"
        fe, x = lire_wav(nom)
        try:
            recu = demoduler(x, fe, *freq)
        except Exception:
            recu = b""
        e = erreurs(ref, recu)
        lignes.append((snr, e))
        print(f"{snr:>+9} | {e:>6} / {total:<7} | {e / total:.4f}")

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
    plt.semilogy(snr, teb, "o-")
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


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("creer", "mesurer"):
        sys.exit(__doc__)
    {"creer": creer, "mesurer": mesurer}[sys.argv[1]](sys.argv[2:])