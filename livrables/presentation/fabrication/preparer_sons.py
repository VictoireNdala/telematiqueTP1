"""preparer_sons.py — découpe et intègre les bruitages du site « La Ligne 0x13 ».

Entrée : un dossier contenant les sons bruts téléchargés (CC0, Freesound via Openverse),
nommés <nom>.mp3 (voir EXTRAITS ci-dessous).
Sortie : site/js/sons.js, qui contient chaque extrait encodé en base64.
Pourquoi du base64 ? Le site s'ouvre en double-cliquant sur index.html (adresse file://) ;
dans ce cas le navigateur interdit de charger un fichier audio avec fetch().
Un script JS, lui, se charge toujours.

Usage : python preparer_sons.py <dossier_des_sons_bruts>
Nécessite ffmpeg (paquet pip « imageio-ffmpeg »).
"""
import base64
import pathlib
import re
import subprocess
import sys

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"

# nom : (début en s, durée en s, fondu de sortie en s) — choisis d'après la courbe d'énergie
EXTRAITS = {
    "train": (21.0, 8.0, 2.5),        # le passage de la locomotive (pic vers 25 s)
    "sifflet": (0.4, 2.6, 0.5),
    "palettes": (10.0, 3.5, 0.8),     # cliquetis du tableau à palettes
    "craquement": (0.0, 3.0, 0.8),    # disque du gramophone
    "plume": (0.1, 3.5, 0.4),
    "imprimante": (0.0, 4.8, 0.3),
    "tampon": (1.0, 0.6, 0.15),       # un seul coup de tampon
    "cadenas": (0.6, 0.7, 0.2),       # le « clac » du cadenas
    "tic": (0.0, 0.22, 0.05),         # un seul tic d'horloge
    "souffle": (0.15, 2.4, 0.8),      # transition entre pages
    "metre": (1.2, 0.6, 0.15),        # le mètre ruban
}


def niveau_crete(fichier, debut, duree):
    """Crête (dB) de l'extrait, pour le normaliser ensuite à -1 dB."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-ss", str(debut), "-t", str(duree), "-i", str(fichier),
                        "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.search(r"max_volume: (-?[\d.]+) dB", r.stderr).group(1))


def main(brut):
    lignes = ["/* Bruitages du site (CC0, Freesound) — généré par fabrication/preparer_sons.py, ne pas modifier à la main. */",
              "window.SONS = {"]
    for nom, (debut, duree, fondu) in EXTRAITS.items():
        src = pathlib.Path(brut) / f"{nom}.mp3"
        gain = -1.0 - niveau_crete(src, debut, duree)
        filtre = (f"afade=t=in:d=0.01,afade=t=out:st={max(0, duree - fondu):.2f}:d={fondu},"
                  f"volume={gain:.1f}dB")
        mp3 = subprocess.run([FFMPEG, "-hide_banner", "-v", "error", "-ss", str(debut), "-t", str(duree), "-i", str(src),
                              "-af", filtre, "-ac", "1", "-ar", "44100", "-b:a", "96k", "-f", "mp3", "-"],
                             capture_output=True, check=True).stdout
        lignes.append(f'  {nom}: "{base64.b64encode(mp3).decode()}",')
        print(f"{nom:<11} {len(mp3) / 1024:6.1f} Ko  gain {gain:+.1f} dB")
    lignes.append("};")
    (SITE / "js" / "sons.js").write_text("\n".join(lignes) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
