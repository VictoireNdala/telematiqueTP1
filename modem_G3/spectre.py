"""spectre.py : trace le spectre d'un WAV et repere les pics (comme
« Analyse -> Tracer le spectre » d'Audacity 3, absent d'Audacity 4).

Usage :
    python spectre.py mesures/spectre_G3.wav
    python spectre.py mesures/sequence_test.wav
-> cree mesures/<nom>_spectre.png et affiche les frequences des pics.
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from modem_fsk import lire_wav, AIR_G3, R

chemin = sys.argv[1]
fe, x = lire_wav(chemin)
x = x / (np.max(np.abs(x)) or 1)

# Spectre moyen (methode de Welch faite a la main) : fenetres de Hann de
# 16384 echantillons, resolution fe / 16384 = 2,9 Hz.
n = 16384
fenetre = np.hanning(n)
blocs = [x[i:i + n] * fenetre for i in range(0, len(x) - n + 1, n // 2)]
p = np.mean([np.abs(np.fft.rfft(b)) ** 2 for b in blocs], axis=0)
f = np.fft.rfftfreq(n, 1 / fe)
db = 10 * np.log10(p / p.max() + 1e-12)

# les deux pics les plus forts, eloignes d'au moins 50 Hz
pics = []
for i in np.argsort(db)[::-1]:
    if all(abs(f[i] - f[j]) > 50 for j in pics):
        pics.append(i)
    if len(pics) == 2:
        break
pics.sort()

# bande occupee a -20 dB
dans = f[db > -20]
f0, f1 = AIR_G3

plt.figure(figsize=(9, 4.5))
plt.plot(f, db, lw=0.8)
for i in pics:
    plt.annotate(f"{f[i]:.0f} Hz", (f[i], db[i]), xytext=(0, 8),
                 textcoords="offset points", ha="center", color="C3")
plt.axvspan(dans.min(), dans.max(), alpha=0.12, color="C2",
            label=f"bande a -20 dB : {dans.min():.0f}-{dans.max():.0f} Hz")
plt.xlim(f0 - 1000, f1 + 1000)
plt.ylim(-80, 5)
plt.xlabel("Frequence (Hz)")
plt.ylabel("Niveau (dB)")
plt.title(f"Spectre de {os.path.basename(chemin)}  "
          f"(theorie : B = |f1 - f0| + 2R = {abs(f1 - f0) + 2 * R} Hz)")
plt.grid(alpha=0.3)
plt.legend(loc="lower center")
plt.tight_layout()
sortie = os.path.splitext(chemin)[0] + "_spectre.png"
plt.savefig(sortie, dpi=150)

print("Pics :", ", ".join(f"{f[i]:.0f} Hz" for i in pics))
print(f"Bande a -20 dB : {dans.min():.0f} - {dans.max():.0f} Hz "
      f"= {dans.max() - dans.min():.0f} Hz")
print(f"Image : {sortie}")
