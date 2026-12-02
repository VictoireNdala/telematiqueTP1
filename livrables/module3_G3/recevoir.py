"""recevoir.py : demodule un fichier WAV ou une prise de son au micro.

Usage :
    python recevoir.py mesures/message_G3.wav g3
    python recevoir.py mesures/message_bell103.wav bell
    python recevoir.py --micro 8 g3                      (ecoute 8 secondes)
    python recevoir.py --micro 8 bell202                 (Bell 202, 1 200 bauds)
    python recevoir.py --micro 8 g3 --sortie mesures/air_01.wav

En mode micro, l'enregistrement est sauvegarde dans mesures/ (a conserver
pour la seance 4) et le niveau maximal est affiche (doit rester < 0,99).
"""
import os
import sys
import time
import wave
import numpy as np

# ATTENTION : ces noms existent deja dans votre modem_fsk.py (version fichier)
from modem_fsk import lire_wav, demoduler, BELL103, AIR_G3

FE = 48000


def enregistrer(duree, nom_wav):
    import sounddevice as sd
    print(f"Enregistrement pendant {duree} s... emettez maintenant.")
    x = sd.rec(int(duree * FE), samplerate=FE, channels=1, dtype="float32")
    sd.wait()
    x = x[:, 0].astype(np.float64)

    dossier = os.path.dirname(nom_wav)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    with wave.open(nom_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

    pic = float(np.max(np.abs(x)))
    print(f"Enregistrement sauvegarde : {nom_wav} (niveau max {pic:.2f})")
    if pic >= 0.99:
        print("ATTENTION : signal ecrete, baissez le volume ou le gain micro.")
    return x


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)

    if args[0] == "--micro":
        duree = float(args[1])
        reste = args[2:]
        mode = reste[0].lower() if reste and not reste[0].startswith("--") else "bell"
        if "--sortie" in args:
            sortie = args[args.index("--sortie") + 1]
        else:
            sortie = f"mesures/air_{time.strftime('%H%M%S')}.wav"
        signal = enregistrer(duree, sortie)
        fe = FE
    else:
        fe, signal = lire_wav(args[0])
        mode = args[1].lower() if len(args) > 1 else "bell"

    # mode -> ((f0, f1), rapidité en bauds) ; bell202 = 1 200 bauds, convention inverse
    modes = {"bell": (BELL103, 300), "g3": (AIR_G3, 300), "bell202": ((2200, 1200), 1200)}
    frequences, rapidite = modes[mode]
    try:
        message = demoduler(signal, fe, *frequences, R=rapidite)
    except Exception as e:
        print(f"Echec de la demodulation : {e}")
        return

    if len(message) == 0:
        print("Aucun message detecte (verifier volume, distance, frequences).")
        return
    print(f"{len(message)} octets recus :")
    print(message.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()