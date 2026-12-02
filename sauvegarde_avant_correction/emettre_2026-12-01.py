"""emettre.py : emet un message en FSK (haut-parleur) ou l'ecrit dans un WAV.

Usage :
    python emettre.py "Bonjour du groupe G3 !" g3
    python emettre.py "Bonjour du groupe G3 !" bell --wav mesures/test.wav
    python emettre.py --fichier recu/texte.txt g3

Modes : bell (1070/1270 Hz) ou g3 (votre paire de frequences pour l'air).
Sans --wav, le signal est joue par le haut-parleur (carte son, 48 kHz).
"""
import os
import sys
import wave
import numpy as np

# ATTENTION : adapter ces noms a votre modem_fsk.py si besoin
from modem_fsk import moduler, BELL103, AIR_G3

FE = 48000
SILENCE = 0.5  # secondes de silence avant et apres le signal


# Tramage 8N1 du module 1, reutilise tel quel (start, 8 bits LSB d'abord, stop)
from trame import coder_8n1 as bits_8n1


def ecrire_wav(nom, signal, fe=FE):
    dossier = os.path.dirname(nom)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    with wave.open(nom, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fe)
        w.writeframes((np.clip(signal, -1, 1) * 32767).astype(np.int16).tobytes())


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)

    if args[0] == "--fichier":
        with open(args[1], "rb") as f:
            message = f.read()
        reste = args[2:]
    else:
        message = args[0].encode("utf-8")
        reste = args[1:]

    mode = "bell"
    if reste and not reste[0].startswith("--"):
        mode = reste[0].lower()
    frequences = {"bell": BELL103, "g3": AIR_G3}[mode]

    signal = np.asarray(moduler(bits_8n1(message), *frequences), dtype=np.float64)
    marge = np.zeros(int(SILENCE * FE))
    signal = np.concatenate([marge, signal, marge])
    duree = len(signal) / FE
    print(f"{len(message)} octets, mode {mode}, duree {duree:.2f} s, "
          f"amplitude max {np.max(np.abs(signal)):.2f}")                                                                                                                                                                                                                                        q                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              
    if "--wav" in args:
        nom = args[args.index("--wav") + 1]
        ecrire_wav(nom, signal)
        print(f"WAV ecrit : {nom}")
    else:
        import sounddevice as sd
        print("Emission par le haut-parleur...")
        sd.play(signal.astype(np.float32), FE)
        sd.wait()
        print("Emission terminee.")


if __name__ == "__main__":
    main()