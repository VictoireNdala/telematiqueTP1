"""moodboard_v3.py : planches du moodboard « La Ligne 0x13 » (présentation séance 4).

Assemble les images libres (moodboard/images) et les détourages
(moodboard/detoures) avec les traitements prévus pour le site : fond teinté,
duotone, flou gaussien, grain, poussière, dégradés, typographie géante.
    python moodboard_v3.py   ->  moodboard/Moodboard_v3_Ligne_0x13.pdf (+ PNG)
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ICI = os.path.dirname(os.path.abspath(__file__))
MB = os.path.normpath(os.path.join(ICI, "..", "moodboard"))
IMG, DET = os.path.join(MB, "images"), os.path.join(MB, "detoures")
W, H = 1920, 1080
RNG = np.random.default_rng(13)

F = "C:/Windows/Fonts/"
def police(nom, taille):
    return ImageFont.truetype(F + nom, taille)
GOTH, LOURDE, CONDENSE = "OLDENGL.TTF", "impact.ttf", "bahnschrift.ttf"
ITAL, MONO, SERIF = "georgiai.ttf", "consola.ttf", "georgia.ttf"

# fonds teintés (jamais de noir pur) et couleurs des tronçons
FONDS = {"Marielle": (23, 16, 13), "Enock": (14, 16, 25), "Harmony": (21, 18, 10),
         "Rebecca": (13, 20, 15), "Victoire": (22, 18, 15)}
LIGNES = {"Marielle": (255, 74, 28), "Enock": (61, 107, 255), "Harmony": (217, 164, 65),
          "Rebecca": (63, 143, 90), "Victoire": (233, 228, 216)}
OS_ = (233, 228, 216)
SIGNAL = (255, 90, 31)


# ------------------------------------------------------------- traitements
def charger(motif, dossier=IMG):
    return Image.open(glob.glob(os.path.join(dossier, motif + "*"))[0])


def couvrir(im, w, h):
    """Recadre im pour remplir exactement w x h (comme object-fit: cover)."""
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def duotone(im, sombre, clair, contraste=1.25):
    """Niveaux de gris -> dégradé entre deux couleurs (ombres teintées)."""
    g = np.asarray(im.convert("L"), dtype=float) / 255
    g = np.clip((g - 0.5) * contraste + 0.5, 0, 1)[..., None]
    out = np.array(sombre) * (1 - g) + np.array(clair) * g
    return Image.fromarray(out.astype("uint8"))


def grain(im, force=14):
    a = np.asarray(im.convert("RGB"), dtype=float)
    a += RNG.normal(0, force, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def poussiere(im, opacite=0.35):
    """Overlay « trash » : négatif rayé en mode écran (seules les rayures claires passent)."""
    t = couvrir(charger("Scatched_Negative"), *im.size).convert("L")
    t = t.point(lambda v: max(0, v - 120) * 2)          # garde les rayures et poussières
    t = Image.merge("RGB", [t] * 3)
    return Image.blend(im, ImageChops.screen(im, t), opacite)


def halo(im, centre, rayon, couleur, force=0.55):
    """Lumière radiale (dégradé moderne) ajoutée en mode écran."""
    yy, xx = np.mgrid[0:im.height, 0:im.width]
    d = np.sqrt((xx - centre[0]) ** 2 + (yy - centre[1]) ** 2) / rayon
    m = np.clip(1 - d, 0, 1) ** 2 * force
    a = np.asarray(im, dtype=float)
    a = 255 - (255 - a) * (1 - m[..., None] * np.array(couleur) / 255)
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def vignette(im, force=0.65):
    yy, xx = np.mgrid[0:im.height, 0:im.width]
    d = np.sqrt(((xx - im.width / 2) / (im.width / 2)) ** 2 + ((yy - im.height / 2) / (im.height / 2)) ** 2)
    m = 1 - np.clip(d - 0.55, 0, 1) * force
    return Image.fromarray((np.asarray(im, dtype=float) * m[..., None]).astype("uint8"))


def ombre_portee(calque, decal=(18, 24), flou=22, opacite=170):
    a = calque.split()[-1].point(lambda v: opacite if v > 20 else 0)
    o = Image.new("RGBA", calque.size, (0, 0, 0, 0))
    # marge assez large pour que l'ombre floutée ne soit pas coupée net (sinon : bord rectangulaire)
    marge = 3 * flou + max(decal)
    o = Image.new("RGBA", (calque.width + 2 * marge, calque.height + 2 * marge), (0, 0, 0, 0))
    masque = Image.new("L", o.size, 0)
    masque.paste(a, (marge + decal[0], marge + decal[1]))
    o.putalpha(masque.filter(ImageFilter.GaussianBlur(flou)))
    # on recadre pour garder la même position de l'objet qu'avant (marge visible de 40 px)
    o.alpha_composite(calque, (marge, marge))
    return o.crop((marge - 40, marge - 40, marge + calque.width + 40 + 3 * flou, marge + calque.height + 40 + 3 * flou))


def objet(nom, hauteur, teinte=None, sature=0.35):
    """Détourage redimensionné, désaturé et légèrement teinté pour l'univers."""
    o = Image.open(os.path.join(DET, nom + ".png")).convert("RGBA")
    o = o.resize((int(o.width * hauteur / o.height), hauteur), Image.LANCZOS)
    rgb, a = o.convert("RGB"), o.split()[-1]
    gris = Image.merge("RGB", [rgb.convert("L")] * 3)
    rgb = Image.blend(gris, rgb, sature)
    if teinte:
        rgb = ImageChops.multiply(rgb, Image.new("RGB", rgb.size, teinte))
    rgb = grain(rgb, 4)
    o = rgb.convert("RGBA")
    o.putalpha(a)
    return ombre_portee(o)


def onde_fsk(d, x0, y0, x1, amp, couleur, largeur=4, bits="0110100111010", phase=0.0):
    """Onde FSK : la fréquence change avec chaque bit (2 900 / 3 100 Hz stylisés)."""
    n = 900
    xs = np.linspace(x0, x1, n)
    seg = (x1 - x0) / len(bits)
    f = np.array([0.050 if bits[min(int((x - x0) / seg), len(bits) - 1)] == "1" else 0.032 for x in xs])
    ph = np.cumsum(f * (xs[1] - xs[0])) * 2 * np.pi + phase
    env = np.clip((xs - x0) / 120, 0, 1)
    ys = y0 + amp * env * np.sin(ph)
    d.line(list(zip(xs, ys)), fill=couleur, width=largeur, joint="curve")
    return seg


def ligne_metro(d, points, couleur, largeur=16):
    d.line(points, fill=couleur, width=largeur, joint="curve")
    for (x, y) in points[1:-1]:
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=couleur)


def station(d, x, y, chiffre, couleur, nom):
    d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=OS_, outline=couleur, width=8)
    d.text((x + 44, y - 46), chiffre, font=police(GOTH, 64), fill=couleur)
    d.text((x + 46, y + 22), nom, font=police(MONO, 22), fill=OS_)


def micro(d, xy, lignes, couleur=OS_, taille=17):
    x, y = xy
    for l in lignes:
        d.text((x, y), l, font=police(MONO, taille), fill=couleur)
        y += taille + 7


def repere(d, x, y, c=OS_, t=16):
    d.line((x - t, y, x + t, y), fill=c, width=2)
    d.line((x, y - t, x, y + t), fill=c, width=2)
    d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=c, width=2)


def finition(im):
    # grain et poussière allégés (retour utilisateur : trop de grain)
    return grain(poussiere(vignette(im), 0.2), 5)


# ------------------------------------------------------------- planches
def planche_direction():
    im = Image.new("RGB", (W, H), FONDS["Victoire"])
    im = grain(im, 5)
    d = ImageDraw.Draw(im)
    d.text((80, 60), "La Ligne 0x13", font=police(GOTH, 110), fill=OS_)
    d.text((86, 190), "Moodboard v3 — direction artistique du site de présentation · Groupe G3",
           font=police(ITAL, 30), fill=(200, 190, 175))
    # 1. fonds teintés + couleur de ligne
    y = 270
    d.text((80, y), "Fonds : jamais de noir pur, chaque tronçon tend vers sa couleur", font=police(CONDENSE, 26), fill=OS_)
    for i, (nom, c) in enumerate(FONDS.items()):
        x = 80 + i * 215
        tuile = grain(Image.new("RGB", (195, 150), c), 6)
        tuile = poussiere(tuile, 0.3)
        im.paste(tuile, (x, y + 45))
        d.rectangle((x, y + 195, x + 195, y + 207), fill=LIGNES[nom])
        d.text((x, y + 215), nom, font=police(CONDENSE, 24), fill=OS_)
        d.text((x, y + 245), "#%02x%02x%02x" % c, font=police(MONO, 18), fill=(170, 160, 150))
    # 2. typographies
    x0 = 1200
    d.text((x0, 270), "Typographies", font=police(CONDENSE, 26), fill=OS_)
    d.text((x0, 310), "SIGNAL", font=police(LOURDE, 120), fill=OS_)
    d.text((x0, 450), "Il ne reste que le son.", font=police(ITAL, 44), fill=SIGNAL)
    d.text((x0, 510), "I  II  III  IX  XI", font=police(GOTH, 58), fill=OS_)
    d.text((x0, 590), "f0 2900 Hz · f1 3100 Hz · ADR 0x13", font=police(MONO, 26), fill=(200, 190, 175))
    micro(d, (x0, 640), ["grotesque lourde · serif italique · Fraktur (numéros) · mono (données)"], (150, 140, 130), 18)
    # 3. textures
    y = 600
    d.text((80, y), "Overlays : grain · poussière · papier · gravure", font=police(CONDENSE, 26), fill=OS_)
    for i, motif in enumerate(["Scatched_Negative", "Texture_1", "paper-texture-14"]):
        t = couvrir(charger(motif), 200, 260)
        im.paste(duotone(t, FONDS["Victoire"], OS_, 1.1) if i != 0 else t.convert("RGB"), (80 + i * 215, y + 45))
    grav = couvrir(charger("Gothic_architecture"), 200, 260)
    im.paste(duotone(grav, (22, 18, 15), OS_), (80 + 3 * 215, y + 45))
    # 4. objets détourés
    d.text((x0, 700), "Objets détourés", font=police(CONDENSE, 26), fill=OS_)
    x = x0 - 40
    for nom, h in [("gramophone_corolle", 250), ("horloge", 180), ("oscilloscope", 210), ("telegraphe", 250)]:
        o = objet(nom, h, (255, 236, 215))
        im.paste(o, (x, 1040 - o.height + 66), o)   # +66 : marge d'ombre ajoutée
        x += o.width - 95 - 66
    return finition(im)


def planche_depart():
    c, fond = LIGNES["Marielle"], FONDS["Marielle"]
    bg = couvrir(charger("Exeter_Cathedral"), W, H).filter(ImageFilter.GaussianBlur(5))
    im = duotone(bg, fond, (205, 170, 145), 1.4)
    im = Image.blend(Image.new("RGB", (W, H), fond), im, 0.62)
    im = halo(im, (1380, 560), 900, SIGNAL, 0.45)
    d = ImageDraw.Draw(im)
    # typographie géante DERRIÈRE l'objet
    d.text((70, 250), "LIGNE", font=police(LOURDE, 330), fill=OS_)
    d.text((70, 560), "0x13", font=police(LOURDE, 330), fill=OS_)
    # onde orange qui sort du pavillon
    onde_fsk(d, 600, 640, 1420, 46, SIGNAL, 5)
    o = objet("gramophone_corolle", 900, (255, 230, 210))
    im.paste(o, (1170, H - o.height + 126), o)
    d = ImageDraw.Draw(im)
    ligne_metro(d, [(0, 980), (300, 980), (380, 900), (700, 900)], c)
    station(d, 300, 980, "I", c, "STATION 01 · LE DÉPART")
    d.text((80, 140), "Les réseaux se sont tus. Il ne reste que le son.", font=police(ITAL, 38), fill=OS_)
    micro(d, (1530, 70), ["f0 = 2 900 Hz", "f1 = 3 100 Hz", "R = 300 bauds", "ADR 0x13 · N = 64"], OS_)
    repere(d, 1500, 82)
    micro(d, (80, 1040), ["Opératrice : TSHISHIJ MWAMBA MARIELLE"], (220, 200, 185), 18)
    return finition(im)


def planche_verrou():
    c, fond = LIGNES["Enock"], FONDS["Enock"]
    # quai dans le brouillard : on garde un peu de la couleur des lampes
    bg = couvrir(charger("Sandringham"), W, H).filter(ImageFilter.GaussianBlur(7)).convert("RGB")
    bleu = duotone(bg, fond, (190, 205, 240), 1.3)
    im = Image.blend(bleu, bg, 0.35)
    im = Image.blend(Image.new("RGB", (W, H), fond), im, 0.8)
    # fondu sombre à gauche pour le titre
    xx = np.clip(1 - np.linspace(0, 1, W) / 0.6, 0, 1)[None, :, None] ** 1.2
    a = np.asarray(im, dtype=float)
    im = Image.fromarray((a * (1 - 0.8 * xx) + np.array(fond) * 0.8 * xx).astype("uint8"))
    im = halo(im, (1480, 520), 620, c, 0.4)
    # le cadenas, gros plan à droite
    o = objet("cadenas", 760, (215, 220, 255), 0.55)
    im.paste(o, (1250, 150), o)
    d = ImageDraw.Draw(im)
    d.text((80, 80), "IV", font=police(GOTH, 150), fill=c)
    d.text((80, 270), "Le Verrou", font=police(LOURDE, 170), fill=OS_)
    d.text((86, 470), "Chaque trame part scellée : un seul bit change,", font=police(ITAL, 34), fill=OS_)
    d.text((86, 516), "et le cadenas refuse de s'ouvrir.", font=police(ITAL, 34), fill=OS_)
    # la trame TLM-HDLC, champ par champ ; le CRC est la serrure
    x, y = 86, 620
    for nom, larg, coul in [("7E", 70, OS_), ("13", 70, OS_), ("CTRL", 100, OS_), ("LG", 70, OS_),
                            ("DONNÉES · 64 octets", 330, OS_), ("CRC-16", 130, c), ("7E", 70, OS_)]:
        if coul == c:
            d.rectangle((x, y, x + larg, y + 64), fill=c)
            d.text((x + 14, y + 18), nom, font=police(MONO, 22), fill=OS_)
        else:
            d.rectangle((x, y, x + larg, y + 64), outline=coul, width=2)
            d.text((x + 14, y + 18), nom, font=police(MONO, 22), fill=coul)
        x += larg + 8
    micro(d, (86, 700), ["CRC-16/CCITT · contrôle 0x29B1 · bit stuffing après cinq 1"], OS_, 18)
    ligne_metro(d, [(0, 900), (360, 900), (440, 980), (1000, 980)], c)
    station(d, 360, 900, "", c, "STATION 04 · OPÉRATEUR MUTOMBO MUSAKA DIKONZO ENOCK")
    repere(d, 1820, 90)
    return finition(im)


def planche_cathedrale():
    c, fond = LIGNES["Rebecca"], FONDS["Rebecca"]
    bg = couvrir(charger("Albi-cathedral"), W, H)
    im = duotone(bg, fond, (200, 222, 205), 1.5).filter(ImageFilter.GaussianBlur(1.2))
    im = Image.blend(Image.new("RGB", (W, H), fond), im, 0.55)
    d = ImageDraw.Draw(im)
    # échos : anneaux concentriques qui s'atténuent (la réverbération)
    cx, cy = 1300, 470
    for k in range(1, 8):
        r = 56 * k
        a = int(230 * (1 - k / 8))
        d.ellipse((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), outline=(200, 230, 205, a), width=3)
    im = halo(im, (cx, cy), 520, (120, 200, 140), 0.35)
    # les échos s'éteignent sous le titre : fondu horizontal vers le fond à gauche
    xx = np.clip(1 - np.linspace(0, 1, W) / 0.62, 0, 1)[None, :, None] ** 1.3
    a = np.asarray(im, dtype=float)
    im = Image.fromarray((a * (1 - 0.85 * xx) + np.array(fond) * 0.85 * xx).astype("uint8"))
    d = ImageDraw.Draw(im)
    d.text((80, 90), "IX", font=police(GOTH, 150), fill=c)
    d.text((80, 270), "La cathédrale", font=police(LOURDE, 150), fill=OS_)
    d.text((80, 430), "des échos", font=police(LOURDE, 150), fill=OS_)
    d.text((86, 610), "Le bruit n'est pas l'ennemi :", font=police(ITAL, 34), fill=OS_)
    d.text((86, 656), "c'est notre propre voix qui revient.", font=police(ITAL, 34), fill=OS_)
    # deux colonnes de pierre : capacité de Shannon contre débit utile
    base = 1000
    d.rectangle((1460, 180, 1600, base), fill=(200, 222, 205))
    d.rectangle((1680, base - 40, 1820, base), fill=SIGNAL)
    micro(d, (1460, base + 14), ["Shannon C", "B · log2(1 + S/B)"], OS_, 18)
    micro(d, (1680, base + 14), ["débit utile", "(mesuré)"], OS_, 18)
    ligne_metro(d, [(0, 900), (420, 900), (500, 980), (900, 980)], c)
    station(d, 420, 900, "", c, "STATION 09 · OPÉRATRICE KATSHAK A KAPEND REBECCA")
    return finition(im)


def planche_arrivee():
    c, fond = LIGNES["Victoire"], FONDS["Victoire"]
    bg = couvrir(charger("Canterbury"), W, H).filter(ImageFilter.GaussianBlur(3)).convert("RGB")
    bg = Image.blend(bg, ImageChops.multiply(bg, Image.new("RGB", (W, H), (255, 200, 160))), 0.5)
    im = Image.blend(Image.new("RGB", (W, H), fond), bg, 0.82)
    # assombrit la moitié gauche pour le titre (dégradé horizontal)
    xx = np.linspace(1, 0, W)[None, :, None] ** 1.6
    a = np.asarray(im, dtype=float)
    im = Image.fromarray((a * (1 - 0.75 * xx) + np.array(fond) * 0.75 * xx).astype("uint8"))
    # dégradé crépuscule : orange en bas, nuit en haut
    yy = np.linspace(0, 1, H)[:, None, None]
    grad = (np.array(fond) * (1 - yy) + np.array(SIGNAL) * yy ** 2.2)
    im = Image.blend(im, Image.fromarray(np.broadcast_to(grad, (H, W, 3)).astype("uint8")), 0.3)
    im = halo(im, (1500, 300), 800, (255, 170, 90), 0.35)
    d = ImageDraw.Draw(im)
    d.text((80, 80), "XI", font=police(GOTH, 150), fill=OS_)
    d.text((80, 250), "L'Arrivée", font=police(LOURDE, 220), fill=OS_)
    d.text((86, 490), "Deux empreintes, un seul fichier.", font=police(ITAL, 40), fill=OS_)
    # ticket composté sur papier réel
    tk = couvrir(charger("paper-texture-14"), 760, 340).convert("RGB")
    tk = ImageChops.multiply(tk, Image.new("RGB", tk.size, (245, 228, 200)))
    t = ImageDraw.Draw(tk)
    t.rectangle((14, 14, 745, 325), outline=(60, 40, 30), width=3)
    t.text((40, 30), "LIGNE 0x13", font=police(LOURDE, 62), fill=(40, 28, 22))
    t.text((420, 44), "ÉMETTEUR → RÉCEPTEUR", font=police(MONO, 22), fill=(40, 28, 22))
    t.text((40, 120), "SHA-256 envoyé  baed26072b080077…", font=police(MONO, 24), fill=(40, 28, 22))
    t.text((40, 160), "SHA-256 reçu    baed26072b080077…", font=police(MONO, 24), fill=(40, 28, 22))
    t.text((40, 230), "IDENTIQUES", font=police(LOURDE, 56), fill=(180, 40, 20))
    t.ellipse((560, 200, 700, 310), outline=(180, 40, 20), width=5)          # tampon
    t.text((588, 232), "0x13", font=police(LOURDE, 40), fill=(180, 40, 20))
    tk = tk.convert("RGBA").rotate(-6, expand=True, resample=Image.BICUBIC)
    tk = ombre_portee(tk)
    im.paste(tk, (1080, 330), tk)
    d = ImageDraw.Draw(im)
    # la ligne entière se rallume : 5 couleurs
    x = 0
    for nom in LIGNES:
        d.line((x, 1000, x + 384, 1000), fill=LIGNES[nom], width=16)
        x += 384
    station(d, 1700, 1000, "", OS_, "")
    micro(d, (80, 1030), ["Opératrice : NDALA MWENZE VICTOIRE · terminus"], OS_, 18)
    return finition(im)


def main():
    planches = [planche_direction(), planche_depart(), planche_verrou(), planche_cathedrale(),
                planche_arrivee()]
    for i, p in enumerate(planches, 1):
        p.save(os.path.join(MB, f"moodboard_v3_{i}.jpg"), quality=90)
    sortie = os.path.join(MB, "Moodboard_v3_Ligne_0x13.pdf")
    planches[0].save(sortie, save_all=True, append_images=planches[1:], resolution=150)
    print("écrit :", sortie)


if __name__ == "__main__":
    main()
