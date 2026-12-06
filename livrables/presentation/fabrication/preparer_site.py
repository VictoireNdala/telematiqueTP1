"""preparer_site.py : prépare les images du site « La Ligne 0x13 ».

Produit dans livrables/presentation/site/img/ :
  - fond-XX.webp   : fond de chaque station, traitement couleur « cuit » (duotone, flou),
                     un peu plus haut que l'écran pour laisser jouer la parallaxe ;
  - obj-*.webp     : objets détourés (transparence conservée), légèrement désaturés ;
  - grain.png      : tuile de grain (transparente) répétée sur toute la page ;
  - poussiere.webp : rayures et poussières blanches sur fond transparent ;
  - papier.webp    : texture papier du ticket final.
Les traitements reprennent ceux du moodboard v3 (fonctions importées de moodboard_v3.py).
    python preparer_site.py
"""
import os

import numpy as np
from PIL import Image, ImageChops, ImageEnhance, ImageFilter

from moodboard_v3 import FONDS, DET, charger, couvrir, duotone

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.normpath(os.path.join(ICI, "..", "site", "img"))
os.makedirs(SORTIE, exist_ok=True)

LARGEUR, HAUTEUR = 1920, 1320          # 20 % plus haut que 1080 : marge de parallaxe


def sauver(im, nom, qualite=78):
    chemin = os.path.join(SORTIE, nom)
    im.save(chemin, quality=qualite, method=6)
    print(f"{nom:28s} {im.size[0]}x{im.size[1]}  {os.path.getsize(chemin) // 1024} Ko")


def fond(motif, membre, clair, flou=3.0, couleur=0.0, contraste=1.35, opacite=0.62):
    """Fond d'une station : duotone vers la couleur du membre, flou, puis mélange au noir teinté.
    couleur > 0 garde une part de la couleur d'origine (lampes, vitraux)."""
    teinte = FONDS[membre]
    bg = couvrir(charger(motif), LARGEUR, HAUTEUR).convert("RGB")
    if flou:
        bg = bg.filter(ImageFilter.GaussianBlur(flou))
    im = duotone(bg, teinte, clair, contraste)
    if couleur:
        im = Image.blend(im, bg, couleur)
    return Image.blend(Image.new("RGB", im.size, teinte), im, opacite)


def gravure(motif, membre, encre):
    """Gravure ancienne (traits noirs sur papier) inversée : traits clairs sur le fond teinté."""
    teinte = FONDS[membre]
    g = couvrir(charger(motif), LARGEUR, HAUTEUR).convert("L")
    g = ImageEnhance.Contrast(g).enhance(1.6)
    traits = (np.asarray(ImageChops.invert(g), dtype=float)[..., None] / 255) ** 2.2   # demi-teintes assombries
    a = np.array(teinte) * (1 - traits * 0.55) + np.array(encre) * traits * 0.55
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def objet(nom, hauteur_max=1000, sature=0.6):
    o = Image.open(os.path.join(DET, nom + ".png")).convert("RGBA")
    if o.height > hauteur_max:
        o = o.resize((int(o.width * hauteur_max / o.height), hauteur_max), Image.LANCZOS)
    rgb, a = o.convert("RGB"), o.split()[-1]
    gris = Image.merge("RGB", [rgb.convert("L")] * 3)
    rgb = Image.blend(gris, rgb, sature).convert("RGBA")
    rgb.putalpha(a)
    sauver(rgb, f"obj-{nom}.webp", 82)


def main():
    # ---------------- fonds des onze stations
    sauver(fond("Exeter", "Marielle", (205, 170, 145), 4, opacite=0.6), "fond-01.webp")
    sauver(fond("Locomotive", "Marielle", (225, 200, 180), 1.5, contraste=1.2, opacite=0.7), "fond-02.webp")
    sauver(gravure("Gothic_architecture", "Marielle", (215, 165, 135)), "fond-03.webp")
    sauver(fond("Sandringham", "Enock", (190, 205, 240), 7, couleur=0.35, contraste=1.3, opacite=0.8), "fond-04.webp")
    sauver(fond("Texture_1", "Enock", (150, 175, 235), 0, contraste=1.6, opacite=0.22), "fond-05.webp")
    sauver(fond("Platform_2", "Harmony", (235, 205, 150), 3, contraste=1.3, opacite=0.7), "fond-06.webp")
    sauver(fond("More_foggy", "Harmony", (240, 210, 160), 4, couleur=0.2, opacite=0.72), "fond-07.webp")
    sauver(fond("It_s_Always", "Rebecca", (190, 225, 200), 3, opacite=0.62), "fond-08.webp")
    sauver(fond("Albi", "Rebecca", (200, 222, 205), 1.2, contraste=1.5, opacite=0.55), "fond-09.webp")
    sauver(fond("Edinburgh", "Victoire", (225, 205, 180), 5, opacite=0.5), "fond-10.webp")
    sauver(fond("Canterbury", "Victoire", (255, 220, 190), 3, couleur=0.55, contraste=1.2, opacite=0.82), "fond-11.webp")

    # ---------------- objets détourés
    for nom in ["gramophone_corolle", "cadenas", "oscilloscope", "horloge", "locomotive",
                "carnet", "telegraphe"]:
        objet(nom)

    # ---------------- overlays (allégés : retour « trop de grain »)
    rng = np.random.default_rng(13)
    n = rng.normal(128, 40, (256, 256)).clip(0, 255).astype("uint8")
    tuile = Image.merge("RGBA", [Image.fromarray(n)] * 3 + [Image.new("L", (256, 256), 22)])
    tuile.save(os.path.join(SORTIE, "grain.png"))
    print("grain.png                    256x256")

    t = charger("Scatched_Negative").convert("L")
    t.thumbnail((1600, 1600))
    t = t.point(lambda v: max(0, v - 125) * 2)             # ne garde que rayures et poussières
    blanc = Image.new("RGBA", t.size, (240, 232, 220, 0))
    blanc.putalpha(t)
    sauver(blanc, "poussiere.webp", 80)

    p = charger("paper-texture-14").convert("RGB")
    p.thumbnail((1400, 1400))
    sauver(p, "papier.webp", 75)


if __name__ == "__main__":
    main()
