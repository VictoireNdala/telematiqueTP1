import os

import numpy as np
from scipy.io import wavfile

from trame import coder_8n1

FE = 48000                    # échantillons par seconde
R = 300                       # bauds
SPB = FE // R                 # échantillons par bit (160)
AMPLITUDE = 0.5

BELL103 = (1070, 1270)        # (f0, f1) : test Bell 103, câble, WAV
AIR_G3 = (2900, 3100)         # (f0, f1) : transmission par l'air


def moduler(bits, f0, f1, porteuse=0.3, queue=0.1, R=R):
    """Bits -> signal : porteuse f1, bits, puis un peu de f1.
    R = rapidité en bauds (300 par défaut ; 1 200 pour le mode Bell 202 du module 3)."""
    spb = FE // R                              # échantillons par bit (160 à 300 bauds, 40 à 1 200)
    # une fréquence par échantillon
    freq_bits = np.repeat(np.where(np.array(bits) == 1, f1, f0), spb)
    freq = np.concatenate([
        np.full(int(porteuse * FE), f1),
        freq_bits,
        np.full(int(queue * FE), f1),
    ])
    # phase continue : on accumule la phase, sans jamais repartir de zéro
    phase = 2 * np.pi * np.cumsum(freq) / FE
    return AMPLITUDE * np.sin(phase)


def energie(x, f, fe, taille):
    """Énergie à la fréquence f sur la fenêtre [n, n + taille[, pour tout n."""
    t = np.arange(len(x)) / fe
    # corrélation avec cosinus (partie réelle) et sinus (partie imaginaire)
    produit = x * np.exp(-2j * np.pi * f * t)
    cumul = np.concatenate([[0], np.cumsum(produit)])
    return np.abs(cumul[taille:] - cumul[:-taille]) ** 2


def demoduler(x, fe, f0, f1, R=R, porteuse_courte=True):
    """Signal -> octets (format 8N1).
    R : rapidité en bauds. porteuse_courte=False interdit le repli sur une
    porteuse de 2 bits (prévu pour minimodem) : sans ce garde-fou, du simple
    bruit de pièce passe pour une porteuse (mesuré : 40 fois sur 40)."""
    spb = fe / R                              # échantillons par bit
    taille = int(round(spb))
    e0 = energie(x, f0, fe, taille)
    e1 = energie(x, f1, fe, taille)
    d = e1 - e0                               # > 0 : « 1 », < 0 : « 0 »
    puissance = e0 + e1
    seuil = 0.25 * np.percentile(puissance, 95)

    # 1. porteuse : f1 l'emporte pendant au moins 90 % de 0,1 s, et la
    #    puissance MOYENNE sur ces 0,1 s dépasse le seuil (un test échantillon
    #    par échantillon échouait à -12 dB : le bruit fait varier e1)
    #    Si rien n'est trouvé, on retente avec 2 bits seulement : minimodem
    #    (référence Bell 103) n'émet qu'un très court « leader » de mark.
    cumul = np.concatenate([[0], np.cumsum(d > 0)])
    cumul_p = np.concatenate([[0], np.cumsum(puissance)])
    durees = (int(0.1 * fe), int(2 * spb)) if porteuse_courte else (int(0.1 * fe),)
    for duree in durees:
        gagne = cumul[duree:] - cumul[:-duree] >= 0.9 * duree
        fort = (cumul_p[duree:] - cumul_p[:-duree]) / duree > seuil
        trouve = np.flatnonzero(gagne & fort)
        if len(trouve):
            break
    if len(trouve) == 0:
        raise ValueError("porteuse non détectée")

    # 2. bit de start : comme un UART, après chaque bit de stop on cherche
    #    le PREMIER échantillon où f0 l'emporte (d < 0). On ne s'appuie plus
    #    sur une liste de passages calculée d'avance : avec du bruit, le
    #    passage tombait parfois juste avant « position » et un octet entier
    #    était perdu (tout le reste décalé -> TEB ≈ 0,5).
    negatifs = np.flatnonzero(d < 0)          # indices où « 0 » l'emporte
    position = trouve[0]
    octets = bytearray()
    erreurs_stop = 0
    suivant = None                            # front attendu (flot continu)
    while True:
        if suivant is not None:
            front, suivant = suivant, None
        else:
            k = np.searchsorted(negatifs, position)
            if k == len(negatifs):
                break
            front = negatifs[k]
        # la fenêtre est à cheval sur le front : le bit commence taille/2 après
        debut = front + taille // 2
        centres = np.round(debut + np.arange(10) * spb).astype(int)
        if centres[-1] >= len(d):
            break
        if d[centres[0]] >= 0 or puissance[centres[0]] < seuil:
            position = front + 1              # faux départ : on continue
            continue
        # 3. décision : la plus grande énergie l'emporte
        bits = (d[centres] > 0).astype(int)
        if bits[9] != 1:
            erreurs_stop += 1
        # 4. décodage : 8 bits de données, poids faible en premier
        octets.append(sum(int(b) << i for i, b in enumerate(bits[1:9])))
        position = centres[9]                 # fenêtre posée sur le stop
        # En 8N1 continu, le start suivant commence 10 bits après : s'il est
        # bien là, on cherche son front seulement à ± 1/4 de bit de l'endroit
        # prévu. Un pic de bruit pendant le stop ne peut plus décaler la suite.
        attendu = debut + 10 * spb
        if int(attendu) < len(d) and d[int(attendu)] < 0:
            a = int(attendu - taille / 2 - spb / 4)
            b = int(attendu - taille / 2 + spb / 4)
            ici = np.flatnonzero(d[a:b] < 0)
            suivant = a + ici[0] if len(ici) else int(attendu - taille / 2)
    if erreurs_stop:
        print(f"attention : {erreurs_stop} bit(s) de stop erroné(s)")
    return bytes(octets)


def lire_wav(chemin):
    """Retourne (fe, signal mono en flottants)."""
    fe, x = wavfile.read(chemin)
    if x.dtype == np.uint8:                   # WAV 8 bits : centré sur 128
        x = x.astype(float) - 128
    x = x.astype(float)
    if x.ndim > 1:
        x = x[:, 0]                           # stéréo : première voie
    return fe, x


def ecrire_wav(chemin, signal):
    wavfile.write(chemin, FE, np.round(signal * 32767).astype(np.int16))
    print(f"{chemin} : {len(signal) / FE:.2f} s")


if __name__ == "__main__":
    os.makedirs("mesures", exist_ok=True)
    bits = coder_8n1(b"Bonjour du groupe G3 !")
    ecrire_wav("mesures/message_bell103.wav", moduler(bits, *BELL103))
    ecrire_wav("mesures/message_G3.wav", moduler(bits, *AIR_G3))
    # signal d'observation : 1 s de « 0 » puis 1 s de « 1 »
    essai = [0] * R + [1] * R
    ecrire_wav("mesures/spectre_G3.wav",
               moduler(essai, *AIR_G3, porteuse=0, queue=0))
    print(f"Tb = {1000 / R:.2f} ms, {SPB} échantillons par bit")
    print(f"Bande B = |f1 - f0| + 2R = {abs(3100 - 2900) + 2 * R} Hz")