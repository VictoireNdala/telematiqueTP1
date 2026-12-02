import sys
import zlib
import numpy as np

def entropie(data):
    """H en bits/octet."""
    if not data:
        return 0.0
    octets = np.frombuffer(data, dtype=np.uint8)
    comptes = np.bincount(octets, minlength=256)
    p = comptes[comptes > 0] / len(data)   # évite log2(0)
    return float(-np.sum(p * np.log2(p)))

def compresser(data):
    """Retourne (1, compressé) si utile, sinon (0, original)."""
    c = zlib.compress(data, 9)             # niveau maximal
    if len(c) < len(data):
        return 1, c
    return 0, data

def decompresser(methode, data):
    return zlib.decompress(data) if methode == 1 else data

if __name__ == "__main__":
    for chemin in sys.argv[1:]:
        with open(chemin, "rb") as f:      # lecture binaire
            data = f.read()
        c = zlib.compress(data, 9)
        assert decompresser(*compresser(data)) == data
        qc = len(data) / len(c)
        zeta = 1 / qc
        gc = (1 - zeta) * 100
        print(f"{chemin}: taille={len(data)} H={entropie(data):.3f} "
              f"compressé={len(c)} Qc={qc:.3f} ζc={zeta:.3f} Gc={gc:.1f} %")