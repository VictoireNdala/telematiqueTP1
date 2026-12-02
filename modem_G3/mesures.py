import random

from trame import (N, DERNIERE, coder_8n1, coder_8e2,
                   construire_trame, analyser_corps, extraire_trames)

with open("tests/aleatoire.bin", "rb") as f:
    data = f.read()
utiles = 8 * len(data)
blocs = [data[i:i + N] for i in range(0, len(data), N)]

sans = sum(len(construire_trame(0, b, stuffing=False)) for b in blocs)
avec = sum(len(construire_trame(0, b)) for b in blocs)
corps = 8 * (N + 5)          # bits soumis au bit stuffing

print("Format               théorique  mesuré")
for nom, theo, emis in [
    ("8N1", 8 / 10, len(coder_8n1(data))),
    ("8E2", 8 / 12, len(coder_8e2(data))),
    ("HDLC sans stuffing", N / (N + 7), sans),
    ("HDLC avec stuffing", 8 * N / (8 * (N + 7) + corps / 62), avec),
]:
    print(f"{nom:20s} {theo:.4f}     {utiles / emis:.4f}")

print("\np        rejetées/1000  théorie  non détectées")
for p in (1e-4, 1e-3, 1e-2):
    rejets = non_detectees = 0
    total_theorie = 0.0
    for _ in range(1000):
        donnees = random.randbytes(N)
        trame = construire_trame(DERNIERE, donnees)
        total_theorie += 1 - (1 - p) ** len(trame)
        bruitee = [b ^ (random.random() < p) for b in trame]
        recues = extraire_trames(bruitee)
        if not recues:
            rejets += 1
        elif recues != [(DERNIERE, donnees)]:
            non_detectees += 1
    print(f"{p:<8g} {rejets:>8d}       {total_theorie / 1000:.4f}"
          f"   {non_detectees}")
