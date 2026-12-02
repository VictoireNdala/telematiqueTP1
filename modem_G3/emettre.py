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

# FE vient de modem_fsk : le signal doit etre joue a la frequence
# d'echantillonnage avec laquelle il a ete fabrique (sinon tout est decale)
from modem_fsk import moduler, BELL103, AIR_G3, FE
# Tramage 8N1 du module 1, reutilise tel quel (start, 8 bits LSB d'abord, stop)
from trame import coder_8n1 as bits_8n1

SILENCE = 0.5  # secondes de silence avant et apres le signal
MODES = {"bell": BELL103, "g3": AIR_G3}


def ecrire_wav(nom, signal, fe=FE):
    dossier = os.path.dirname(nom)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    with wave.open(nom, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fe)
        w.writeframes((np.clip(signal, -1, 1) * 32767).astype(np.int16).tobytes())


def valeur_option(args, option):
    """Renvoie l'argument qui suit `option` (ex. le nom apres --wav), ou None.
    Arrete le programme avec un message clair si cet argument manque."""
    if option not in args:
        return None
    position = args.index(option) + 1
    if position >= len(args) or args[position].startswith("--"):
        sys.exit(f"Erreur : il manque un nom de fichier apres {option}")
    return args[position]


def lire_arguments(args):
    """Ligne de commande -> (message en octets, mode, nom du WAV ou None)."""
    chemin = valeur_option(args, "--fichier")
    nom_wav = valeur_option(args, "--wav")
    # arguments libres : tout ce qui n'est ni une option ni sa valeur
    values = {chemin, nom_wav}
    free = [a for a in args if not a.startswith("--") and a not in values]
    if chemin is not None:
        if not os.path.isfile(chemin):
            sys.exit(f"Erreur : fichier introuvable : {chemin}")
        with open(chemin, "rb") as f:
            message = f.read()
    else:
        if not free:
            sys.exit(__doc__)
        message = free.pop(0).encode("utf-8")
    mode = free[0].lower() if free else "bell"
    if mode not in MODES:
        sys.exit(f"Erreur : mode inconnu « {mode} » (choisir : bell ou g3)")
    if not message:
        sys.exit("Erreur : message vide, rien a emettre")
    return message, mode, nom_wav


def jouer(signal):
    """Joue le signal par le haut-parleur, avec un message clair en cas d'echec."""
    try:
        import sounddevice as sd
    except (ImportError, OSError):
        sys.exit("Erreur : sounddevice absent (python -m pip install sounddevice), "
                 "ou utilisez --wav pour ecrire un fichier a la place")
    print("Emission par le haut-parleur...")
    try:
        sd.play(signal.astype(np.float32), FE)
        sd.wait()
    except Exception as e:
        # pas de sortie audio, peripherique occupe ou debranche...
        sys.exit(f"Erreur : lecture impossible sur la carte son ({e})")
    print("Emission terminee.")


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    message, mode, nom_wav = lire_arguments(args)

    signal = np.asarray(moduler(bits_8n1(message), *MODES[mode]), dtype=np.float64)
    marge = np.zeros(int(SILENCE * FE))
    signal = np.concatenate([marge, signal, marge])
    duree = len(signal) / FE
    print(f"{len(message)} octets, mode {mode}, duree {duree:.2f} s, "
          f"amplitude max {np.max(np.abs(signal)):.2f}")

    if nom_wav is not None:
        ecrire_wav(nom_wav, signal)
        print(f"WAV ecrit : {nom_wav}")
    else:
        jouer(signal)


if __name__ == "__main__":
    main()
