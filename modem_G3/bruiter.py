"""bruiter.py : ajoute un bruit gaussien a un WAV pour un S/B choisi.

Usage :
    python bruiter.py mesures/sequence_test.wav
    -> cree mesures/bruit_+6dB.wav, bruit_+3dB.wav, ... bruit_-12dB.wav

S/B = puissance moyenne du signal (tout le fichier) / puissance du bruit.
"""
import sys
import wave
import numpy as np

SNR_LISTE = [6, 3, 0, -3, -6, -9, -12]
GRAINE = 42  # reproductible : memes bruits a chaque lancement


def lire_wav(nom):
    with wave.open(nom, "rb") as w:
        assert w.getnchannels() == 1, "WAV mono attendu"
        assert w.getsampwidth() == 2, "WAV 16 bits attendu"
        fe = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return fe, x.astype(np.float64) / 32768.0


def ecrire_wav(nom, fe, x):
    # Meme S/B, mais on evite l'ecretage : on normalise si le pic depasse 0,95
    pic = np.max(np.abs(x))
    if pic > 0.95:
        x = x * (0.95 / pic)
    with wave.open(nom, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fe)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def main():
    entree = sys.argv[1]
    fe, x = lire_wav(entree)
    p_signal = np.mean(x ** 2)
    rng = np.random.default_rng(GRAINE)
    dossier = entree.rsplit("/", 1)[0] if "/" in entree else "."
    for snr in SNR_LISTE:
        p_bruit = p_signal / (10 ** (snr / 10))
        bruit = rng.normal(0.0, np.sqrt(p_bruit), size=x.shape)
        y = x + bruit
        # verification du S/B reellement obtenu
        mesure = 10 * np.log10(p_signal / np.mean(bruit ** 2))
        nom = f"{dossier}/bruit_{snr:+d}dB.wav"
        ecrire_wav(nom, fe, y)
        print(f"{nom} : S/B demande {snr:+d} dB, mesure {mesure:+.2f} dB")


if __name__ == "__main__":
    main()