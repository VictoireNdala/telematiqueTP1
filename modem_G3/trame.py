import hashlib
import os
import struct
import sys

from crc import crc16
from source import compresser, decompresser

ADRESSE = 0x13        # groupe G3
N = 64                # octets de données par trame (G3)
FANION = [0, 1, 1, 1, 1, 1, 1, 0]      # 0x7E
DERNIERE = 0x40       # bit 6 du champ contrôle
# bit 7 = 0 : trame d'information (convention à confirmer)


# ---------- octets <-> bits (LSB en premier) ----------
def octets_vers_bits(data):
    return [(o >> i) & 1 for o in data for i in range(8)]


def bits_vers_octets(bits):
    return bytes(sum(b << i for i, b in enumerate(bits[k:k + 8]))
                 for k in range(0, len(bits), 8))


# ---------- trames asynchrones ----------
def coder_8n1(data):
    bits = []
    for o in data:
        bits += [0] + octets_vers_bits([o]) + [1]       # start, data, stop
    return bits


def decoder_8n1(bits):
    sortie = bytearray()
    for k in range(0, len(bits), 10):
        t = bits[k:k + 10]
        if len(t) != 10 or t[0] != 0 or t[9] != 1:
            raise ValueError("erreur de trame 8N1")
        sortie += bits_vers_octets(t[1:9])
    return bytes(sortie)


def coder_8e2(data):
    bits = []
    for o in data:
        d = octets_vers_bits([o])
        bits += [0] + d + [sum(d) % 2] + [1, 1]         # parité paire, 2 stops
    return bits


def decoder_8e2(bits):
    sortie = bytearray()
    for k in range(0, len(bits), 12):
        t = bits[k:k + 12]
        if len(t) != 12 or t[0] != 0 or t[10:] != [1, 1]:
            raise ValueError("erreur de trame 8E2")
        if sum(t[1:10]) % 2 != 0:
            raise ValueError("erreur de parité")
        sortie += bits_vers_octets(t[1:9])
    return bytes(sortie)


# ---------- bit stuffing ----------
def bourrer(bits):
    """Insère un 0 après cinq 1 consécutifs."""
    sortie, uns = [], 0
    for b in bits:
        sortie.append(b)
        uns = uns + 1 if b else 0
        if uns == 5:
            sortie.append(0)
            uns = 0
    return sortie


def debourrer(bits):
    """Retire le 0 inséré. Six 1 de suite = trame invalide."""
    sortie, uns, i = [], 0, 0
    while i < len(bits):
        b = bits[i]
        sortie.append(b)
        uns = uns + 1 if b else 0
        if uns == 5:
            if i + 1 < len(bits):
                if bits[i + 1] != 0:
                    raise ValueError("six 1 consécutifs")
                i += 1                                   # saute le 0
            uns = 0
        i += 1
    return sortie


# ---------- TLM-HDLC ----------
def construire_trame(controle, donnees, stuffing=True):
    corps = bytes([ADRESSE, controle, len(donnees)]) + donnees
    corps += crc16(corps).to_bytes(2, "big")            # octet fort d'abord
    bits = octets_vers_bits(corps)
    if stuffing:
        bits = bourrer(bits)
    return FANION + bits + FANION


def analyser_corps(bits):
    """Bits entre deux fanions -> (contrôle, données), ou None si rejet."""
    try:
        bits = debourrer(bits)
    except ValueError:
        return None
    if len(bits) % 8 != 0 or len(bits) < 40:
        return None
    t = bits_vers_octets(bits)
    corps, recu = t[:-2], int.from_bytes(t[-2:], "big")
    if crc16(corps) != recu:
        return None
    adresse, controle, longueur = corps[0], corps[1], corps[2]
    if adresse != ADRESSE or longueur != len(corps) - 3:
        return None
    return controle, corps[3:]


def extraire_trames(flot):
    """Cherche les fanions dans le flot et décode ce qu'il y a entre eux."""
    texte = "".join(map(str, flot))
    motif = "01111110"
    trames = []
    debut = texte.find(motif)
    while debut != -1:
        fin = texte.find(motif, debut + 8)
        if fin == -1:
            break
        if fin > debut + 8:
            t = analyser_corps(flot[debut + 8:fin])
            if t is not None:
                trames.append(t)
        debut = fin
    return trames


# ---------- fichier <-> bits ----------
def nom_court(chemin):
    """Nom de 18 octets au plus, en gardant l'extension."""
    base, ext = os.path.splitext(os.path.basename(chemin))
    ext = ext.encode()[:17]
    base = base.encode()[:18 - len(ext)]
    return (base + ext).decode(errors="ignore")


def fichier_vers_bits(chemin):
    with open(chemin, "rb") as f:
        original = f.read()
    methode, charge = compresser(original)
    # En-tête : "TLM1", compression, taille avant, taille après, nom
    entete = struct.pack(">4sBII", b"TLM1", methode,
                         len(original), len(charge))
    entete += nom_court(chemin).encode()
    blocs = [entete] + [charge[i:i + N] for i in range(0, len(charge), N)]
    bits = []
    for i, bloc in enumerate(blocs):
        controle = i % 2                                 # bit 0 : séquence
        if i == len(blocs) - 1:
            controle |= DERNIERE
        bits += construire_trame(controle, bloc)
    return bits


def bits_vers_fichier(bits, dossier="recu"):
    trames = extraire_trames(bits)
    if not trames or not trames[-1][0] & DERNIERE:
        raise ValueError("transmission incomplète")
    for i, (controle, _) in enumerate(trames):
        if controle & 1 != i % 2:
            raise ValueError("trame manquante")
    entete = trames[0][1]
    magique, methode, avant, apres = struct.unpack(">4sBII", entete[:13])
    charge = b"".join(d for _, d in trames[1:])
    if magique != b"TLM1" or len(charge) != apres:
        raise ValueError("en-tête ou taille incorrecte")
    data = decompresser(methode, charge)
    if len(data) != avant:
        raise ValueError("taille finale incorrecte")
    os.makedirs(dossier, exist_ok=True)
    sortie = os.path.join(dossier, os.path.basename(entete[13:].decode()))
    with open(sortie, "wb") as f:
        f.write(data)
    return sortie


def sha256(chemin):
    with open(chemin, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


if __name__ == "__main__":
    for chemin in sys.argv[1:]:
        recu = bits_vers_fichier(fichier_vers_bits(chemin))
        a, b = sha256(chemin), sha256(recu)
        print(f"{chemin}\n  envoyé : {a}\n  reçu   : {b}")
        print("  OK" if a == b else "  ÉCHEC")