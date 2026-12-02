"""canal.py : caractériser le canal acoustique (module 3, diapositive 8).

    python canal.py bruit                      # crée mesures/bruit_blanc.wav (5 s)
    python canal.py jouer mesures/bruit_blanc.wav    # le joue par le haut-parleur
    python canal.py bande mesures/air_bruit_50cm.wav # bande à -3 dB et à -10 dB
    python canal.py sb mesures/air_silence.wav mesures/air_signal.wav
    python canal.py shannon 3000 20            # C pour B = 3000 Hz, S/B = 20 dB

Enregistrer au micro (autre PC) avec recevoir.py, par exemple :
    python recevoir.py --micro 8 g3 --sortie mesures/air_bruit_50cm.wav
(le message « Echec de la demodulation » est normal : ce n'est pas du FSK)
"""
import os
import sys

import numpy as np

from modem_fsk import lire_wav, FE, AIR_G3


def charger(chemin):
    fe, x = lire_wav(chemin)
    if np.max(np.abs(x)) > 1.5:                 # WAV 16 bits -> [-1, 1]
        x = x / 32768.0
    return fe, x


def spectre(x, fe, n=4096):
    """Densité spectrale moyenne (Welch, fenêtre de Hann) en dB."""
    fenetre = np.hanning(n)
    blocs = [x[i:i + n] * fenetre for i in range(0, len(x) - n + 1, n // 2)]
    p = np.mean([np.abs(np.fft.rfft(b)) ** 2 for b in blocs], axis=0)
    return np.fft.rfftfreq(n, 1 / fe), 10 * np.log10(p + 1e-20)


def bande(chemin):
    fe, x = charger(chemin)
    f, db = spectre(x, fe)
    # lissage sur ~100 Hz pour ne pas s'arrêter sur un creux isolé
    k = max(1, int(100 / (f[1] - f[0])))
    db = np.convolve(db, np.ones(k) / k, mode="same")
    utile = (f > 100) & (f < fe / 2 - 500)       # on ignore le continu et le bord
    ref = np.max(db[utile])
    print(f"{chemin} : maximum du spectre à {f[utile][np.argmax(db[utile])]:.0f} Hz")
    resultats = {}
    for seuil in (3, 10):
        dedans = f[utile & (db >= ref - seuil)]
        b = dedans.max() - dedans.min()
        resultats[seuil] = b
        print(f"  bande à -{seuil:<2d} dB : {dedans.min():6.0f} - {dedans.max():6.0f} Hz"
              f"  ->  B = {b:.0f} Hz")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.figure(figsize=(9, 4.5))
    plt.plot(f, db - ref, lw=0.8)
    for seuil, style in ((3, "--"), (10, ":")):
        plt.axhline(-seuil, color="C3", ls=style, lw=0.8, label=f"-{seuil} dB")
    for nom, fr in zip(("f0", "f1"), AIR_G3):
        plt.axvline(fr, color="gray", lw=0.6)
        plt.text(fr, 2, nom, ha="center", fontsize=8)
    plt.xlim(0, 12000)
    plt.ylim(-50, 5)
    plt.xlabel("Fréquence (Hz)")
    plt.ylabel("Niveau relatif (dB)")
    plt.title(f"Réponse du canal : {os.path.basename(chemin)}")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    sortie = os.path.splitext(chemin)[0] + "_bande.png"
    plt.savefig(sortie, dpi=150)
    print(f"  courbe : {sortie}")
    return resultats


def puissance(x, fe, f_min=None, f_max=None):
    """Puissance moyenne, éventuellement limitée à une bande [f_min, f_max]."""
    if f_min is None:
        return float(np.mean(x ** 2))
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / fe)
    X[(f < f_min) | (f > f_max)] = 0
    return float(np.mean(np.fft.irfft(X, len(x)) ** 2))


def sb(chemin_silence, chemin_signal):
    """S/B = P_signal / P_bruit. L'enregistrement « signal » contient aussi le
    bruit, donc P_signal = P(signal enregistré) - P(silence)."""
    fe, bruit = charger(chemin_silence)
    _, signal = charger(chemin_signal)
    for nom, (a, b) in (("toute la bande", (None, None)),
                        ("bande du modem 2600-3400 Hz", (2600, 3400))):
        pb = puissance(bruit, fe, a, b)
        ps = puissance(signal, fe, a, b) - pb
        if ps <= 0:
            print(f"  {nom} : signal pas plus fort que le bruit")
            continue
        print(f"  S/B ({nom}) = {10 * np.log10(ps / pb):+.1f} dB")


def shannon(b, sb_db):
    c = b * np.log2(1 + 10 ** (sb_db / 10))
    print(f"C = B log2(1 + S/B) = {b:.0f} x log2(1 + {10 ** (sb_db / 10):.1f}) "
          f"= {c:.0f} bit/s")
    return c


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "bruit":
        from scipy.io import wavfile
        os.makedirs("mesures", exist_ok=True)
        x = np.random.default_rng(2026).normal(0, 0.15, 5 * FE)
        wavfile.write("mesures/bruit_blanc.wav", FE,
                      np.round(np.clip(x, -1, 1) * 32767).astype(np.int16))
        print("mesures/bruit_blanc.wav : 5 s de bruit blanc")
    elif a[0] == "jouer":
        import sounddevice as sd
        fe, x = charger(a[1])
        sd.play(x.astype(np.float32), fe)
        sd.wait()
    elif a[0] == "bande":
        bande(a[1])
    elif a[0] == "sb":
        sb(a[1], a[2])
    elif a[0] == "shannon":
        shannon(float(a[1]), float(a[2]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
