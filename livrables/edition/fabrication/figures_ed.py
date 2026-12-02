"""Génère les figures du PDF explicatif (PNG) à partir du vrai code de modem_G3."""
import contextlib, io, sys, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

PROJ = pathlib.Path(r"C:\Users\Admin\Documents\COURS\TELEMATIQUE\TP1\modem_G3")
OUT = pathlib.Path(__file__).parent / "fig"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(PROJ))
sys.dont_write_bytecode = True
import crc, trame, modem_fsk  # noqa: E402

# ── charte « Signal Lent » : papier crème, encre, trois accents ─────────
FONTS = pathlib.Path(__file__).parent / "fonts"
for f in ("WorkSans-Regular.ttf", "WorkSans-Bold.ttf", "WorkSans-Italic.ttf", "JetBrainsMono-Regular.ttf"):
    fm.fontManager.addfont(str(FONTS / f))
PAPER, INK = "#F3EEE4", "#1B1A17"
plt.rcParams.update({"font.family": "Work Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": "#5B5A55",
                     "ytick.color": "#5B5A55", "axes.edgecolor": "#8C8A82", "grid.color": "#D9D2C3",
                     "legend.frameon": False, "axes.titleweight": "bold"})

C = {"m1": "#B4532A", "m2": "#2E5E4E", "m3": "#A8761F", "tool": "#6B4A6E",
     "data": "#5B5A55", "ext": "#8C8A82", "red": "#B3261E"}
LIGHT = {"m1": "#F1DDCF", "m2": "#DCE5DB", "m3": "#F0E2C4", "tool": "#E6DCE3",
         "data": "#E9E3D6", "ext": "#EEE8DC", "red": "#F2D6D0"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=220, bbox_inches="tight", facecolor=PAPER)
    plt.close(fig)
    print("figure", name)


def box(ax, x, y, w, h, title, body="", kind="m1", fs=8.5, tfs=10.5, lw=1.6):
    fs, tfs = fs * 0.86, tfs * 0.9   # Work Sans est plus large que Segoe UI
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.8",
                                fc=LIGHT[kind], ec=C[kind], lw=lw, zorder=2))
    if body:
        ax.text(x + w / 2, y + h - 1.0, title, ha="center", va="top", fontsize=tfs,
                fontweight="bold", color=C[kind], zorder=3)
        ax.text(x + w / 2, y + h - 1.0 - tfs * 0.19, body, ha="center", va="top", fontsize=fs,
                color=INK, zorder=3, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=tfs,
                fontweight="bold", color=C[kind], zorder=3)


def arrow(ax, p, q, color=INK, ls="-", lw=1.3, rad=0.0, label=None, lfs=7.5):
    a = FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=11, color=color, lw=lw,
                        linestyle=ls, connectionstyle=f"arc3,rad={rad}", zorder=1)
    ax.add_patch(a)
    if label:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, label, fontsize=lfs, color=color,
                ha="center", va="center", zorder=4,
                bbox=dict(fc=PAPER, ec="none", pad=0.6, alpha=0.9))


def canvas(w, h, W=100, H=60):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    return fig, ax


# ════════════════════════════════════════════════════════════════════
# 1. CARTE DU PROJET (fichiers, rôles, dépendances, données)
# ════════════════════════════════════════════════════════════════════
def carte():
    fig, ax = canvas(12.3, 7.7, 100, 63)
    zones = [(1, 14.5, 31, 38.5, "m1", "MODULE 1 — Préparer les données"),
             (34, 14.5, 33, 38.5, "m2", "MODULE 2 — Modulation et son"),
             (69, 14.5, 30, 38.5, "m3", "MODULE 3 — Canal et fiabilisation")]
    for x, y, w, h, k, t in zones:
        ax.add_patch(Rectangle((x, y), w, h, fc=LIGHT[k], ec=C[k], lw=1, ls="--", alpha=0.45, zorder=0))
        ax.text(x + 0.8, y + h - 0.7, t, fontsize=11.5, fontweight="bold", color=C[k], va="top")
    ax.text(1, 62.6, "Bibliothèques externes utilisées", fontsize=10, fontweight="bold", color=C["ext"], va="top")
    ax.text(99, 62.6, "flèche = « importe et utilise »", fontsize=9, color=INK, va="top", ha="right")
    libs = [("numpy", "calcul, FFT"), ("scipy", "lecture WAV"), ("matplotlib", "courbes PNG"),
            ("sounddevice", "haut-parleur, micro"), ("zlib · hashlib · struct", "bibliothèque standard")]
    for i, (n, d) in enumerate(libs):
        box(ax, 1 + i * 19.8, 54.5, 18.6, 5.6, n, d, "ext", fs=8, tfs=9.5, lw=1.1)
    # Module 1
    box(ax, 2.5, 39, 13.5, 10.5, "crc.py",
        "crc16(data)\nCRC-16/CCITT bit à bit\n0x1021 · init 0xFFFF\n→ 0x29B1 (jalon J1)", "m1", fs=8.2)
    box(ax, 17.5, 39, 13.5, 10.5, "source.py",
        "entropie(data)\ncompresser(data)\ndecompresser(m, data)\nzlib niveau 9", "m1", fs=8.2)
    box(ax, 2.5, 25, 28.5, 12, "trame.py — cœur du module 1",
        "coder_8n1 · coder_8e2 · decoder_8n1 · decoder_8e2\nbourrer · debourrer (bit stuffing)\n"
        "construire_trame · analyser_corps · extraire_trames\n"
        "fichier_vers_bits · bits_vers_fichier · sha256", "m1", fs=8.1)
    box(ax, 2.5, 16, 13.5, 7.5, "mesures.py", "rendements, erreurs\ninjectées (tableaux)", "m1", fs=8)
    box(ax, 17.5, 16, 13.5, 7.5, "tests/", "texte.txt · image.png\naleatoire.bin", "data", fs=8)
    # Module 2
    box(ax, 36, 41, 14, 8.5, "emettre.py", "message ou fichier\n→ haut-parleur ou WAV\nimporte aussi trame", "m2", fs=7.9)
    box(ax, 51, 41, 14, 8.5, "recevoir.py", "WAV ou micro\n→ message décodé", "m2", fs=7.9)
    box(ax, 36, 26, 29, 12.5, "modem_fsk.py — cœur du module 2",
        "moduler(bits, f0, f1) → signal à phase continue\nenergie(x, f, fe, taille) → corrélation glissante\n"
        "demoduler(x, fe, f0, f1) → octets (8N1)\nFE 48 kHz · R 300 bauds · AIR_G3 · BELL103", "m2", fs=8.1)
    box(ax, 36, 16, 9, 8, "teb.py", "TEB et courbe\nimporte trame", "m2", fs=7.6, tfs=9.5)
    box(ax, 46, 16, 9, 8, "bruiter.py", "bruit gaussien\nS/B choisi", "m2", fs=7.6, tfs=9.5)
    box(ax, 56, 16, 9, 8, "spectre.py", "spectre,\nbande occupée", "m2", fs=7.6, tfs=9.5)
    # Module 3
    box(ax, 70.5, 27, 27, 21.5, "arq.py — transfert fiable",
        "stop-and-wait : trame I → ACK ou NAK\nN(S) alterné 0/1 · 3 s · 5 essais\n"
        "envoyer_fichier · recevoir_fichier\nCanalSon (vrai son) · CanalSimule\n"
        "commandes : envoyer · recevoir · simuler\n\nimporte aussi : trame (construire_trame,\n"
        "analyser_corps) et source (compresser)", "m3", fs=8.1)
    box(ax, 70.5, 16, 27, 9, "canal.py", "bruit blanc · bande à −3 / −10 dB\nS/B mesuré · capacité de Shannon", "m3", fs=8)
    # dépendances proches (de l'utilisateur vers le module utilisé)
    for p, q, k, lab in [((9.25, 37), (9.25, 39), "m1", None), ((24.25, 37), (24.25, 39), "m1", None),
                         ((9.25, 23.5), (9.25, 25), "m1", None),
                         ((36, 32), (31, 31), "m2", "coder_8n1"),
                         ((43, 41), (45, 38.5), "m2", None), ((58, 41), (56, 38.5), "m2", None),
                         ((40.5, 24), (43, 26), "m2", None), ((60.5, 24), (58, 26), "m2", None),
                         ((70.5, 36), (65, 34), "m3", "moduler\ndemoduler"), ((72, 25), (65, 28), "m3", None)]:
        arrow(ax, p, q, C[k], label=lab)
    # outils et données
    ax.text(1, 13.9, "Outils, données et documents (dossiers)", fontsize=11, fontweight="bold",
            color=C["data"], va="top")
    items = [("mace_windu/", "installe et diagnostique\nune machine (importe\ncrc, trame, modem_fsk)", "tool"),
             ("mesures/", "WAV, spectres, teb.csv\nécrits par teb, bruiter,\nspectre, recevoir --micro", "data"),
             ("recu/", "fichiers reçus par la\nboucle locale\n(python trame.py)", "data"),
             ("recu_arq/", "fichiers reçus\npar arq.py", "data"),
             ("journal/", "journal de\nlaboratoire (annexe B)", "data"),
             ("sauvegarde_…/", "sauvegarde_avant_correction\nanciennes versions\n(preuves pour l'annexe D)", "data")]
    for i, (n, d, k) in enumerate(items):
        box(ax, 1 + i * 16.5, 0.5, 15.3, 10.5, n, d, k, fs=7.8, tfs=9.5)
    save(fig, "carte_projet")


# ════════════════════════════════════════════════════════════════════
# 2. Chaîne complète émission → canal → réception
# ════════════════════════════════════════════════════════════════════
def chaine():
    fig, ax = canvas(10, 4.5, 100, 45)
    top = [("Fichier", "texte.txt\n410 octets", "data"),
           ("Compression", "compresser\n(zlib)", "m1"),
           ("Découpage", "en-tête TLM1\nblocs de 64 o", "m1"),
           ("Tramage", "CRC, stuffing,\nfanions", "m1"),
           ("8N1", "start, 8 bits,\nstop", "m1"),
           ("FSK", "moduler\n0 → 2 900 Hz\n1 → 3 100 Hz", "m2")]
    bot = [("Fichier reçu", "SHA-256\ncomparé", "data"),
           ("Décompression", "decompresser", "m1"),
           ("Réassemblage", "N(S), tailles,\nTLM1", "m1"),
           ("Détramage", "fanions, CRC,\nadresse", "m1"),
           ("Octets", "start / stop\nretirés", "m1"),
           ("Démodulation", "demoduler\nénergie f0 / f1", "m2")]
    w, h = 14.2, 11
    for i, (t, b, k) in enumerate(top):
        box(ax, 1 + i * 15.6, 29.5, w, h, t, b, k, fs=7.4, tfs=8.6)
        if i:
            arrow(ax, (1 + (i - 1) * 15.6 + w, 35), (1 + i * 15.6, 35))
    for i, (t, b, k) in enumerate(bot):
        box(ax, 1 + i * 15.6, 3.5, w, h, t, b, k, fs=7.4, tfs=8.6)
        if i:
            arrow(ax, (1 + i * 15.6, 9), (1 + (i - 1) * 15.6 + w, 9))
    box(ax, 80.5, 16.5, 18.5, 9.5, "Canal", "air, câble jack\nou fichier WAV", "m3", fs=7.4, tfs=8.6)
    arrow(ax, (90.5, 30), (90.5, 25.5), C["m3"])
    arrow(ax, (90.5, 17), (90.5, 14), C["m3"])
    ax.text(1, 43.5, "ÉMISSION", fontsize=11, fontweight="bold", color=INK)
    ax.text(1, 17.5, "RÉCEPTION", fontsize=11, fontweight="bold", color=INK)
    ax.add_patch(Rectangle((0.5, 2.5), 63, 39.5, fc="none", ec=C["m1"], ls="--", lw=1))
    ax.text(32, 25.5, "MODULE 1 — tout ce qui est numérique (bits et octets)", ha="center",
            fontsize=9.5, color=C["m1"], fontweight="bold")
    ax.text(32, 22.5, "Contrat entre modules : une liste de bits 0/1", ha="center", fontsize=9, color=INK)
    save(fig, "chaine")


# ════════════════════════════════════════════════════════════════════
# 3. Structure de la trame TLM-HDLC, de l'en-tête, de l'octet de contrôle
# ════════════════════════════════════════════════════════════════════
def structure_trame():
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 5.8), gridspec_kw={"height_ratios": [1.2, 1, 1]})
    def bar(ax, fields, title, total_label=None):
        ax.set_xlim(0, sum(w for _, _, w, _ in fields)); ax.set_ylim(0, 3); ax.axis("off")
        x = 0
        for name, size, w, k in fields:
            ax.add_patch(Rectangle((x, 0.6), w, 1.6, fc=LIGHT[k], ec=C[k], lw=1.5))
            ax.text(x + w / 2, 1.6, name, ha="center", va="center", fontsize=10, fontweight="bold", color=C[k])
            ax.text(x + w / 2, 1.0, size, ha="center", va="center", fontsize=8.5, color=INK)
            x += w
        ax.text(0, 2.75, title, fontsize=11, fontweight="bold", color=INK, va="center")
        if total_label:
            ax.text(x, 0.25, total_label, ha="right", fontsize=8.8, color=INK)
        return ax
    f = [("Fanion", "0x7E · 8 bits", 7, "data"), ("Adresse", "0x13 · 1 o", 7, "m1"),
         ("Contrôle", "1 o", 7, "m1"), ("Longueur", "1 o", 7, "m1"),
         ("Données", "0 à 64 octets", 26, "m2"), ("CRC-16", "2 o · poids fort d'abord", 12, "m3"),
         ("Fanion", "0x7E · 8 bits", 7, "data")]
    a = bar(axes[0], f, "Trame TLM-HDLC — 7 octets de service · trame pleine = 71 octets = 568 bits avant stuffing")
    a.set_ylim(-0.9, 3)
    # Adresse 7-14 · Contrôle 14-21 · Longueur 21-28 · Données 28-54 · CRC 54-66
    a.annotate("", xy=(7, 0.42), xytext=(54, 0.42), arrowprops=dict(arrowstyle="<->", color=C["m3"]))
    a.text(30.5, 0.1, "couvert par le CRC (adresse → données)", ha="center", fontsize=8.5, color=C["m3"])
    a.annotate("", xy=(7, -0.3), xytext=(66, -0.3), arrowprops=dict(arrowstyle="<->", color=C["m1"]))
    a.text(36.5, -0.62, "bit stuffing (adresse → CRC, jamais les fanions) · chaque octet émis LSB d'abord",
           ha="center", fontsize=8.5, color=C["m1"])
    e = [("« TLM1 »", "4 o · magie", 8, "m1"), ("Compression", "1 o · 0 brut / 1 zlib", 9, "m1"),
         ("Taille avant", "4 o · uint32 BE", 9, "m2"), ("Taille après", "4 o · uint32 BE", 9, "m2"),
         ("Nom du fichier", "0 à 18 o · ASCII (nom_court)", 18, "m3")]
    bar(axes[1], e, "Trame d'en-tête — toujours la première (fichier_vers_bits) — struct.pack('>4sBII') + nom",
        "13 à 31 octets : tient dans une seule trame")
    c = [("bit 7", "type\n0 = I · 1 = S", 8, "m3"), ("bit 6", "dernière\ntrame", 8, "m1"),
         ("bits 5–2", "réservés\n(0)", 16, "data"), ("bit 1", "NAK\n(trames S)", 8, "m3"),
         ("bit 0", "N(S) / N(R)\nséquence", 8, "m1")]
    bar(axes[2], c, "Octet de contrôle — DERNIERE = 0x40 · SUPERVISION = 0x80 · NAK = 0x02",
        "trame I : 0x00 / 0x01 (+0x40 pour la dernière) · ACK : 0x80 | N(R) · NAK : 0x82 | N(R)")
    fig.tight_layout()
    save(fig, "structure_trame")


# ════════════════════════════════════════════════════════════════════
# 4. 8N1 / 8E2 de la lettre « A »
# ════════════════════════════════════════════════════════════════════
def asynchrone():
    fig, axes = plt.subplots(2, 1, figsize=(8, 3.7), sharex=True)
    for ax, bits, name, labels in (
            (axes[0], trame.coder_8n1(b"A"), "8N1 — 10 bits par octet — rendement 8/10 = 80 %",
             ["start"] + [f"b{i}" for i in range(8)] + ["stop"]),
            (axes[1], trame.coder_8e2(b"A"), "8E2 — 12 bits par octet — rendement 8/12 = 66,7 %",
             ["start"] + [f"b{i}" for i in range(8)] + ["parité", "stop", "stop"])):
        seq = [1, 1] + bits + [1, 1]
        x = np.arange(len(seq) + 1)
        ax.step(x, seq + [seq[-1]], where="post", color=C["m1"], lw=2.2)
        ax.set_ylim(-0.6, 1.9); ax.set_yticks([0, 1]); ax.set_xlim(0, 16)
        ax.set_title(name, loc="left", fontsize=11, fontweight="bold")
        for i, (b, lab) in enumerate(zip(bits, labels)):
            xi = i + 2
            col = C["m3"] if lab in ("start", "stop", "parité") else C["m1"]
            ax.text(xi + 0.5, 1.45, lab, ha="center", fontsize=8, color=col)
            ax.text(xi + 0.5, -0.4, str(b), ha="center", fontsize=10, fontweight="bold", color=col)
            ax.axvline(xi, color="#e2e8f0", lw=0.8, zorder=0)
        ax.text(0.9, 1.45, "repos (1)", ha="center", fontsize=8, color="#718096")
        ax.spines["left"].set_visible(False); ax.set_yticks([])
    axes[1].set_xlabel("temps (en durées de bit : 3,33 ms à 300 bauds)")
    fig.text(0.5, -0.02, "« A » = 0x41 = 0100 0001 : envoyé bit de poids faible d'abord → 1 0 0 0 0 0 1 0. "
             "Deux bits à 1 → parité paire = 0.", ha="center", fontsize=9.5)
    fig.tight_layout()
    save(fig, "asynchrone")


# ════════════════════════════════════════════════════════════════════
# 5. Bit stuffing
# ════════════════════════════════════════════════════════════════════
def stuffing():
    before = [0, 1, 1, 1, 1, 1, 1, 0, 1]
    after = trame.bourrer(before)
    fig, ax = canvas(8, 2.5, 100, 30)
    def row(y, bits, title, inserted=None):
        ax.text(1, y + 2.5, title, fontsize=10.5, fontweight="bold", va="center")
        for i, b in enumerate(bits):
            ins = inserted is not None and i == inserted
            k = "red" if ins else ("m1" if b else "data")
            ax.add_patch(Rectangle((24 + i * 7, y), 6.2, 5, fc=LIGHT[k], ec=C[k], lw=2 if ins else 1.2))
            ax.text(24 + i * 7 + 3.1, y + 2.5, str(b), ha="center", va="center", fontsize=13,
                    fontweight="bold", color=C[k])
    row(19, before, "Avant  (énoncé)")
    row(5, after, "Après bourrer()", inserted=6)
    ax.text(24 + 6 * 7 + 3.1, 1.5, "0 inséré après cinq 1", ha="center", fontsize=9, color=C["red"])
    ax.text(24 + 2.5 * 7, 27.5, "cinq 1 consécutifs", ha="center", fontsize=9, color=C["m1"])
    ax.annotate("", xy=(24 + 1 * 7, 26), xytext=(24 + 6 * 7 - 0.8, 26),
                arrowprops=dict(arrowstyle="<->", color=C["m1"]))
    save(fig, "stuffing")


# ════════════════════════════════════════════════════════════════════
# 6. Algorithme du CRC (organigramme)
# ════════════════════════════════════════════════════════════════════
def crc_flow():
    fig, ax = canvas(6.6, 5.6, 60, 52)
    box(ax, 15, 45, 30, 5, "crc ← 0xFFFF", kind="m1", tfs=10)
    box(ax, 10, 36.5, 40, 6, "pour chaque octet du message :", "crc ← crc XOR (octet << 8)", "m1", fs=9, tfs=9.5)
    box(ax, 10, 27, 40, 6.5, "répéter 8 fois :", "le bit 15 de crc vaut-il 1 ?", "m3", fs=9, tfs=9.5)
    box(ax, 1, 16.5, 25, 6.5, "OUI", "crc ← (crc << 1) XOR 0x1021\n(on « soustrait » le polynôme)", "m2", fs=8.3, tfs=9.5)
    box(ax, 34, 16.5, 25, 6.5, "NON", "crc ← crc << 1\n(simple décalage)", "data", fs=8.3, tfs=9.5)
    box(ax, 15, 8, 30, 5, "crc ← crc AND 0xFFFF  (16 bits)", kind="m1", tfs=9.5)
    box(ax, 15, 0.5, 30, 5, "renvoyer crc  →  0x29B1 pour « 123456789 »", kind="m1", tfs=9)
    for p, q in [((30, 45), (30, 42.5)), ((30, 36.5), (30, 33.5)), ((22, 27), (14, 23)),
                 ((38, 27), (46, 23)), ((14, 16.5), (25, 13)), ((46, 16.5), (35, 13)), ((30, 8), (30, 5.5))]:
        arrow(ax, p, q)
    ax.text(7.5, 10.2, "8 tours, puis\noctet suivant", fontsize=8, color=C["data"], ha="center", style="italic")
    save(fig, "crc_flow")


# ════════════════════════════════════════════════════════════════════
# 7. Signal FSK à phase continue (vrai signal produit par moduler)
# ════════════════════════════════════════════════════════════════════
def fsk_signal():
    bits = [1, 0, 0, 1, 1, 0]
    x = modem_fsk.moduler(bits, *modem_fsk.AIR_G3, porteuse=0, queue=0)
    spb = modem_fsk.SPB
    t = np.arange(len(x)) / modem_fsk.FE * 1000
    fig, axes = plt.subplots(2, 1, figsize=(8, 3.9), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    axes[0].plot(t, x, color=C["m2"], lw=1)
    for i, b in enumerate(bits):
        axes[0].axvspan(i * spb / 48, (i + 1) * spb / 48, color=LIGHT["m1"] if b else "#fff7e6", zorder=0)
        axes[0].text((i + 0.5) * spb / 48, 0.62, f"bit {b}\n{3100 if b else 2900} Hz", ha="center",
                     fontsize=9, fontweight="bold", color=C["m1"] if b else C["m3"])
    axes[0].set_ylim(-0.7, 0.85); axes[0].set_ylabel("amplitude")
    axes[0].set_title("modem_fsk.moduler([1, 0, 0, 1, 1, 0], 2900, 3100) — 160 échantillons par bit",
                      loc="left", fontsize=11, fontweight="bold")
    freq = np.repeat([3100 if b else 2900 for b in bits], spb)
    axes[1].plot(t, freq, color=C["m3"], lw=2)
    axes[1].set_ylim(2800, 3200); axes[1].set_ylabel("fréquence (Hz)"); axes[1].set_xlabel("temps (ms)")
    fig.text(0.5, -0.03, "Phase continue : la phase est accumulée (np.cumsum) au lieu de repartir de zéro à chaque bit. "
             "Le signal ne fait jamais de saut, donc pas de clic et un spectre étroit.", ha="center", fontsize=9.5)
    fig.tight_layout()
    save(fig, "fsk_signal")


# ════════════════════════════════════════════════════════════════════
# 8. Démodulation : énergies e0, e1 et décisions (vrai code)
# ════════════════════════════════════════════════════════════════════
def demod():
    f0, f1 = modem_fsk.AIR_G3
    bits = trame.coder_8n1(b"G3")
    x = modem_fsk.moduler(bits, f0, f1, porteuse=0.05, queue=0.02)
    rng = np.random.default_rng(3)
    x = x + rng.normal(0, 0.25, len(x))
    taille = modem_fsk.SPB
    e0 = modem_fsk.energie(x, f0, 48000, taille)
    e1 = modem_fsk.energie(x, f1, 48000, taille)
    d = e1 - e0
    with contextlib.redirect_stdout(io.StringIO()):
        recu = modem_fsk.demoduler(x, 48000, f0, f1)
    t = np.arange(len(d)) / 48
    fig, axes = plt.subplots(2, 1, figsize=(8, 4.3), sharex=True)
    axes[0].plot(np.arange(len(x)) / 48, x, color=C["ext"], lw=0.5)
    axes[0].set_title(f"Signal reçu (« G3 » en 8N1, avec du bruit) → demoduler renvoie {recu!r}",
                      loc="left", fontsize=11, fontweight="bold")
    axes[0].set_ylabel("amplitude")
    axes[1].plot(t, e1, color=C["m1"], lw=1.2, label="e1 : énergie à 3 100 Hz (« 1 »)")
    axes[1].plot(t, e0, color=C["m3"], lw=1.2, label="e0 : énergie à 2 900 Hz (« 0 »)")
    start = 0.05 * 48000 - taille // 2
    spb = taille
    for k in range(20):
        c = int(start + taille // 2 + (k % 10) * spb + (k // 10) * 10 * spb)
        if c < len(d):
            axes[1].axvline(c / 48, color=INK, lw=0.6, ls=":")
            axes[1].text(c / 48, axes[1].get_ylim()[1] if False else max(e1.max(), e0.max()) * 1.02,
                         str(int(d[c] > 0)), ha="center", fontsize=8.5, fontweight="bold")
    axes[1].set_ylabel("énergie"); axes[1].set_xlabel("temps (ms)")
    axes[1].legend(loc="center left", bbox_to_anchor=(0.0, 0.55), fontsize=8.5)
    fig.text(0.5, -0.03, "Pointillés : instants de décision (un par bit). On compare les deux énergies : "
             "e1 > e0 → 1, sinon 0.", ha="center", fontsize=9.5)
    fig.tight_layout()
    save(fig, "demod")


# ════════════════════════════════════════════════════════════════════
# 9. Spectre d'un vrai message G3
# ════════════════════════════════════════════════════════════════════
def spectre():
    x = modem_fsk.moduler(trame.coder_8n1(bytes(range(256)) * 2), *modem_fsk.AIR_G3, porteuse=0, queue=0)
    n = 8192
    w = np.hanning(n)
    blocks = [x[i:i + n] * w for i in range(0, len(x) - n + 1, n // 2)]
    p = np.mean([np.abs(np.fft.rfft(b)) ** 2 for b in blocks], axis=0)
    f = np.fft.rfftfreq(n, 1 / 48000)
    db = 10 * np.log10(p / p.max() + 1e-12)
    fig, ax = plt.subplots(figsize=(8, 3.1))
    ax.plot(f, db, color=C["m2"], lw=1)
    for fr, lab in ((2900, "f0 = 2 900 Hz"), (3100, "f1 = 3 100 Hz")):
        ax.axvline(fr, color=C["m3"], ls="--", lw=1)
        ax.text(fr, 3, lab, ha="center", fontsize=9, color=C["m3"])
    ax.axvspan(2600, 3400, color=LIGHT["m1"], zorder=0, label="B ≈ |f1 − f0| + 2R = 800 Hz (2 600 – 3 400 Hz)")
    ax.set_xlim(1500, 4500); ax.set_ylim(-70, 8)
    ax.set_xlabel("fréquence (Hz)"); ax.set_ylabel("niveau (dB)")
    ax.set_title("Spectre d'un message G3 modulé (512 octets aléatoires en 8N1, méthode de Welch)",
                 loc="left", fontsize=11, fontweight="bold")
    ax.legend(loc="lower center", fontsize=9)
    fig.tight_layout()
    save(fig, "spectre")


# ════════════════════════════════════════════════════════════════════
# 10. TEB mesuré (run du 01/12, code actuel) + théorie
# ════════════════════════════════════════════════════════════════════
def teb():
    snr = [6, 3, 0, -3, -6, -9, -12]
    err = [0, 0, 0, 0, 69, 462, 3092]
    total = 10000
    fig, ax = plt.subplots(figsize=(7.5, 3.7))
    m = [max(e, 0.5) / total for e in err]
    ax.semilogy(snr, m, "o-", color=C["m2"], lw=2, label="mesure (1er déc., code actuel, 10 000 bits)")
    s = np.linspace(-12, 6, 200)
    ebn0 = 10 ** (s / 10) * 24000 / 300
    ax.semilogy(s, np.maximum(0.5 * np.exp(-ebn0 / 2), 1e-6), "--", color=C["m3"],
                label="théorie FSK non cohérente : 0,5·exp(−Eb/2N0)")
    for x_, e in zip(snr, err):
        ax.annotate("0 erreur" if e == 0 else f"{e / total:.4f}", (x_, max(e, 0.5) / total),
                    textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8.5)
    ax.set_ylim(1e-5, 1); ax.invert_xaxis()
    ax.set_xlabel("S/B (dB)"); ax.set_ylabel("TEB (échelle log)")
    ax.set_title("Taux d'erreur binaire en fonction du rapport signal / bruit (teb.py, mode bell)",
                 loc="left", fontsize=11, fontweight="bold")
    ax.grid(True, which="both", alpha=0.3); ax.legend(fontsize=9)
    fig.tight_layout()
    save(fig, "teb")


# ════════════════════════════════════════════════════════════════════
# 11. Rendements (mesurés avec le vrai code)
# ════════════════════════════════════════════════════════════════════
def rendements():
    data = (PROJ / "tests" / "aleatoire.bin").read_bytes()
    N = trame.N
    blocs = [data[i:i + N] for i in range(0, len(data), N)]
    useful = 8 * len(data)
    sans = sum(len(trame.construire_trame(0, b, stuffing=False)) for b in blocs)
    avec = sum(len(trame.construire_trame(0, b)) for b in blocs)
    names = ["8N1", "8E2", "TLM-HDLC\nsans stuffing", "TLM-HDLC\navec stuffing"]
    theo = [0.8, 8 / 12, N / (N + 7), N / (N + 7)]
    meas = [useful / len(trame.coder_8n1(data)), useful / len(trame.coder_8e2(data)), useful / sans, useful / avec]
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    xs = np.arange(4)
    ax.bar(xs - 0.18, [v * 100 for v in theo], 0.36, color=LIGHT["m1"], ec=C["m1"], label="théorique")
    ax.bar(xs + 0.18, [v * 100 for v in meas], 0.36, color=C["m1"], label="mesuré (comptage des bits)")
    for i, (a, b) in enumerate(zip(theo, meas)):
        ax.text(i - 0.18, a * 100 + 1, f"{a * 100:.2f} %", ha="center", fontsize=8.5)
        ax.text(i + 0.18, b * 100 + 1, f"{b * 100:.2f} %", ha="center", fontsize=8.5, fontweight="bold")
    ax.text(3 - 0.18, 50, "borne\nsup.", ha="center", fontsize=8, color=C["m1"])
    ax.set_xticks(xs, names); ax.set_ylim(0, 105); ax.set_ylabel("rendement (%)")
    ax.set_title("Rendement = bits utiles / bits émis (aleatoire.bin, N = 64)", loc="left",
                 fontsize=11, fontweight="bold")
    ax.legend(fontsize=9, loc="lower left")
    fig.tight_layout()
    save(fig, "rendements")
    return meas


# ════════════════════════════════════════════════════════════════════
# 12. ARQ stop-and-wait : diagramme de séquence
# ════════════════════════════════════════════════════════════════════
def arq_sequence():
    fig, ax = canvas(7.6, 6.6, 100, 80)
    for x, name in ((18, "ÉMETTEUR\narq.py envoyer"), (82, "RÉCEPTEUR\narq.py recevoir")):
        ax.text(x, 78, name, ha="center", va="top", fontsize=11, fontweight="bold")
        ax.plot([x, x], [2, 72], color="#a0aec0", lw=2)
    events = [
        (68, "I(0)  en-tête", "→", "ok", "V(R) 0 → 1 : acceptée"),
        (62, "ACK(1)", "←", "ok", ""),
        (55, "I(1)  bloc 1", "→", "lost", "trame perdue en route"),
        (48, "… 3 s sans réponse : réémission", None, "note", ""),
        (44, "I(1)  bloc 1 (2e essai)", "→", "bad", "CRC faux"),
        (38, "NAK(1)", "←", "ok", ""),
        (32, "I(1)  bloc 1 (3e essai)", "→", "ok", "V(R) 1 → 0 : acceptée"),
        (26, "ACK(0)", "←", "lost", "ACK perdu"),
        (19, "… 3 s sans réponse : réémission", None, "note", ""),
        (15, "I(1)  bloc 1 (4e essai)", "→", "ok", "doublon : acquitté, PAS réécrit"),
        (9, "ACK(0)", "←", "ok", ""),
    ]
    for y, lab, d, st, note in events:
        if d is None:
            ax.text(18, y, lab, fontsize=9, style="italic", color="#4a5568", ha="left")
            continue
        col = {"ok": C["m2"], "lost": C["red"], "bad": C["m3"]}[st]
        p, q = ((18, y), (82, y - 3)) if d == "→" else ((82, y), (18, y - 3))
        if st == "lost":
            mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            ax.add_patch(FancyArrowPatch(p, mid, arrowstyle="-", color=col, lw=1.6, ls="--"))
            ax.text(mid[0], mid[1], "×", fontsize=14, color=col, ha="center", va="center", fontweight="bold")
        else:
            arrow(ax, p, q, col, lw=1.6)
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.6, lab, ha="center", fontsize=9.5,
                fontweight="bold", color=col)
        if note:
            ax.text(84, y - 3, note, fontsize=8.5, color=INK, va="center")
    ax.text(50, 0.5, "Règles : 1 trame à la fois · ACK(N(R)) = n° de la trame attendue · 3 s sans réponse ou NAK → "
            "même trame · 5 essais puis abandon · doublon acquitté mais non écrit",
            ha="center", fontsize=8.5, color=INK)
    save(fig, "arq")


# ════════════════════════════════════════════════════════════════════
# 13. Démodulateur : étapes
# ════════════════════════════════════════════════════════════════════
def demod_steps():
    fig, ax = canvas(9.6, 3.1, 100, 24)
    steps = [("1. Énergies", "energie() à f0 et à f1\nfenêtre = 1 bit (160 éch.)\nd = e1 − e0", "m2"),
             ("2. Porteuse", "f1 domine ≥ 90 % de 0,1 s\net puissance > seuil\n(sinon : essai sur 2 bits)", "m2"),
             ("3. Bit de start", "1er échantillon où d < 0\n= front 1 → 0\n(comme un UART)", "m2"),
             ("4. Décision", "10 instants espacés de 1 bit\nd > 0 → 1, sinon 0\nstop ≠ 1 → compté", "m2"),
             ("5. Octet", "8 bits LSB d'abord\n→ octet\nstart suivant attendu ±¼ bit", "m1")]
    for i, (t, b, k) in enumerate(steps):
        box(ax, 1 + i * 20, 2, 18, 19, t, b, k, fs=7.4, tfs=9)
        if i:
            arrow(ax, (1 + (i - 1) * 20 + 18, 11.5), (1 + i * 20, 11.5))
    save(fig, "demod_steps")


# ════════════════════════════════════════════════════════════════════
# 14. Effet de l'écho (simulation avec le vrai démodulateur)
# ════════════════════════════════════════════════════════════════════
def echo():
    msg = b"Bonjour du groupe G3 !"
    sig = modem_fsk.moduler(trame.coder_8n1(msg), *modem_fsk.AIR_G3)
    rng = np.random.default_rng(1)
    rts = [0, 2, 5, 10, 15, 20, 30, 50, 100]
    ok = []
    for rt in rts:
        if rt == 0:
            y = sig
        else:
            n = int(rt / 1000 * 48000 * 3)
            h = rng.normal(0, 1, n) * np.exp(-np.arange(n) / (rt / 1000 * 48000)); h[0] = 8
            h /= np.abs(h).max()
            y = np.convolve(sig, h)[:len(sig)]; y /= np.abs(y).max(); y *= 0.5
        x = np.concatenate([rng.normal(0, 0.005, 48000), y, rng.normal(0, 0.005, 96000)])
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                r = modem_fsk.demoduler(x, 48000, *modem_fsk.AIR_G3)
            except Exception:
                r = b""
        good = sum(a == b for a, b in zip(r, msg)) if len(r) == len(msg) else 0
        ok.append(100 * good / len(msg))
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    cols = [C["m2"] if v == 100 else C["red"] for v in ok]
    ax.bar([str(r) for r in rts], ok, color=cols)
    for i, v in enumerate(ok):
        ax.text(i, v + 2, f"{v:.0f} %", ha="center", fontsize=9)
    ax.set_ylim(0, 112); ax.set_xlabel("durée de l'écho de la pièce (ms) — un bit dure 3,3 ms")
    ax.set_ylabel("octets corrects (%)")
    ax.set_title("Pourquoi la distance casse la transmission par l'air (simulation, vrai démodulateur)",
                 loc="left", fontsize=11, fontweight="bold")
    fig.tight_layout()
    save(fig, "echo")
    return dict(zip(rts, ok))


# ════════════════════════════════════════════════════════════════════
# 15. mace_windu : organigramme
# ════════════════════════════════════════════════════════════════════
def mace():
    fig, ax = canvas(9.6, 2.7, 100, 22)
    steps = [("1 · Python", "version ≥ 3.9"), ("2 · Dossier", "fichiers présents\nsyntaxe des .py"),
             ("3 · Bibliothèques", "constat puis\npip install"), ("4 · Code sans son", "CRC, boucle,\nFSK en mémoire"),
             ("5 · Carte son", "haut-parleur, micro,\nessai par l'air"), ("6 · Bilan", "MACHINE PRÊTE ?\nrapport .txt")]
    for i, (t, b) in enumerate(steps):
        box(ax, 1 + i * 16.6, 3, 15, 15, t, b, "tool", fs=7.6, tfs=9)
        if i:
            arrow(ax, (1 + (i - 1) * 16.6 + 15, 10.5), (1 + i * 16.6, 10.5), C["tool"])
    save(fig, "mace")


if __name__ == "__main__":
    carte(); chaine(); structure_trame(); asynchrone(); stuffing(); crc_flow()
    fsk_signal(); demod(); spectre(); teb(); print("rendements", rendements())
    arq_sequence(); demod_steps(); print("echo", echo()); mace()
