"""ossature.py : fabrique livrables/presentation/Ossature_diaporama_G3.pdf.

Ossature simple de la présentation de la séance 4 : 11 diapositives,
une page paysage par diapositive (maquette en blocs), plus une page de
répartition entre les cinq membres.
    python ossature.py
"""
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.normpath(os.path.join(ICI, "..", "Ossature_diaporama_G3.pdf"))

POLICES = "C:/Windows/Fonts/"
for nom, fichier in [("Corps", "calibri.ttf"), ("Corps-G", "calibrib.ttf"),
                     ("Corps-I", "calibrii.ttf"), ("Titre", "georgiab.ttf")]:
    pdfmetrics.registerFont(TTFont(nom, POLICES + fichier))
pdfmetrics.registerFontFamily("Corps", normal="Corps", bold="Corps-G",
                              italic="Corps-I", boldItalic="Corps-G")

ENCRE = colors.HexColor("#1d2433")
BLEU = colors.HexColor("#1f4e79")
GRIS = colors.HexColor("#6b7380")
FILET = colors.HexColor("#c9cfd8")
FOND = colors.HexColor("#f3f5f8")
# une couleur par intervenant, pour repérer qui parle
COULEURS = ["#1f4e79", "#2e7d32", "#c77700", "#7b1fa2", "#b3261e"]

# ordre de passage : introduction (1 – 3), puis 2 diapositives chacun ;
# NDALA MWENZE VICTOIRE conclut (10 – 11)
MEMBRES = ["TSHISHIJ MWAMBA MARIELLE", "MUTOMBO MUSAKA DIKONZO ENOCK",
           "MASANGU DYANGU HARMONY", "KATSHAK A KAPEND REBECCA",
           "NDALA MWENZE VICTOIRE"]

# (intervenant, titre, message clé, contenu, éléments visuels pour le site)
DIAPOS = [
    (0, "Un fichier qui voyage par le son",
     "Deux ordinateurs, aucun réseau : seulement un haut-parleur et un micro.",
     ["Titre du projet : modem acoustique du groupe G3",
      "TP Télématique L3 IA — UNH, Ass. Nathan MBAYO",
      "Les cinq membres du groupe"],
     "Onde sonore qui traverse l'écran entre deux PC ; le titre se forme lettre "
     "par lettre au rythme des bits."),
    (0, "Le défi",
     "Transmettre un fichier intact par l'air, et le prouver (SHA-256).",
     ["Le problème : pas de câble, pas de Wi-Fi, un canal bruyant et plein d'écho",
      "La chaîne complète : fichier → codage → trame → FSK → air → démodulation → fichier",
      "Le critère de réussite : empreintes SHA-256 identiques"],
     "La chaîne de blocs se construit pendant le défilement ; chaque bloc glisse "
     "à une vitesse différente (parallaxe)."),
    (0, "Notre architecture et nos choix",
     "Trois modules qui s'emboîtent, avec les paramètres du groupe G3.",
     ["Module 1 : préparer les données · Module 2 : moduler · Module 3 : fiabiliser",
      "Paramètres G3 : 2 900 / 3 100 Hz, 300 bauds, adresse 0x13, N = 64 octets",
      "Pourquoi ces fréquences : hors de la voix, dans la bande du matériel"],
     "Carte des fichiers du projet (arq, modem_fsk, trame, crc…) qui s'assemble "
     "comme un puzzle ; deux raies de fréquence qui s'allument."),
    (1, "Préparer les données (module 1)",
     "Transformer un fichier en trames robustes et vérifiables.",
     ["Compression du fichier avant l'envoi",
      "Trame TLM-HDLC : fanions 0x7E, adresse, contrôle, longueur, données",
      "Bit stuffing (un 0 après cinq 1) et CRC-16/CCITT (contrôle 0x29B1)"],
     "Une trame qui se découpe en champs colorés ; le CRC « verrouille » la trame "
     "comme un cadenas."),
    (1, "Moduler en FSK (module 2)",
     "Chaque bit devient une fréquence : 2 900 Hz pour 0, 3 100 Hz pour 1.",
     ["FSK à phase continue, 160 échantillons par bit à 48 kHz",
      "Format 8N1 : start, 8 bits, stop",
      "Démodulation par comparaison d'énergie ; bande de Carson ≈ 800 Hz",
      "Compatibilité Bell 103 (1 070 / 1 270 Hz) pour l'échange entre groupes"],
     "Une sinusoïde qui change de fréquence en direct sous les bits 0 / 1 ; "
     "spectre animé avec deux pics."),
    (2, "Fiabiliser : l'ARQ stop-and-wait",
     "Si une trame se perd, on la renvoie — automatiquement.",
     ["Trame I → ACK ou NAK ; semi-duplex (chacun parle à son tour)",
      "Délai de 3 s, 5 tentatives au plus, doublons ignorés",
      "Jalon J6 : retransmission provoquée, fichier intact"],
     "Chronogramme émetteur / récepteur qui se dessine au défilement ; une trame "
     "tombe (croix), puis repart."),
    (2, "Accélérer (option)",
     "Aller plus vite coûte de la robustesse.",
     ["Bell 202 : 1 200 bauds, 1 200 / 2 200 Hz (convention inverse), sur câble",
      "FSK à 4 fréquences : 2 bits par symbole, D = n · R",
      "Compromis : plus de débit, plus de bande, plus de sensibilité au bruit"],
     "Compteur de vitesse qui monte de 300 à 1 200 ; la bande occupée s'élargit "
     "à l'écran."),
    (3, "Caractériser le canal",
     "Mesurer avant de conclure : bande, S/B, TEB, distance.",
     ["Bande passante par bruit blanc (à −3 dB et −10 dB)",
      "Rapport S/B : 5 s de silence, puis 5 s de signal",
      "TEB à 0,25 m, 0,5 m et 1 m ; capacité de Shannon C = B · log2(1 + S/B)"],
     "Les deux PC s'éloignent pendant le défilement ; la courbe du TEB monte "
     "avec la distance."),
    (3, "Théorie contre mesure",
     "Pourquoi sommes-nous si loin de Shannon ?",
     ["Le tableau de synthèse : WAV, câble, air 0,5 m, air 1 m",
      "Bande peu utilisée, 1 bit par symbole, surcoût du protocole",
      "Pourquoi le TEB explose par l'air malgré un bon S/B : l'écho"],
     "Deux barres face à face (débit utile contre Shannon) qui grandissent ; "
     "échos visibles qui rebondissent sur les murs."),
    (4, "Difficultés et usage de l'IA",
     "Ce qui a résisté, et comment nous l'avons corrigé.",
     ["Échec par l'air du 01/12 : faux NAK sur le bruit de la pièce, écho, micro Windows",
      "Corrections : porteuse de 0,1 s exigée, NAK seulement sur une vraie trame G3",
      "IA déclarée : une erreur de l'IA détectée par un test, puis corrigée"],
     "Ligne du temps des problèmes et des corrections ; le bug de l'IA apparaît "
     "en rouge puis se « répare »."),
    (4, "Démonstration et conclusion",
     "Un fichier mystère, deux empreintes identiques.",
     ["Démonstration en direct : fichier mystère (1 Ko) et comparaison SHA-256",
      "Ce que nous avons appris",
      "Pour aller plus loin : modulation à plusieurs états, FEC, OFDM, ARQ à fenêtre"],
     "Les deux SHA-256 défilent caractère par caractère et se superposent ; "
     "l'onde du début revient et se referme."),
]

DUREE = "≈ 55 s"   # 10 minutes d'exposé pour 11 diapositives


def para(c, texte, style, x, y, largeur):
    """Dessine un paragraphe dont le HAUT est en y ; renvoie le bas."""
    p = Paragraph(texte, style)
    _, h = p.wrap(largeur, 1000)
    p.drawOn(c, x, y - h)
    return y - h


def style(**k):
    base = dict(fontName="Corps", fontSize=11, leading=14.5, textColor=ENCRE)
    base.update(k)
    return ParagraphStyle("s", **base)


def page_repartition(c, L, H):
    c.setFillColor(BLEU)
    c.rect(0, H - 14 * mm, L, 14 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Corps-G", 11)
    c.drawString(18 * mm, H - 9 * mm, "Ossature de la présentation — Groupe G3 — Séance 4")
    y = para(c, "Ossature du diaporama", style(fontName="Titre", fontSize=26,
                                               leading=31, textColor=BLEU),
             18 * mm, H - 26 * mm, 240 * mm)
    y = para(c, "11 diapositives · exposé de 10 minutes · tous les membres prennent la "
                "parole. Le diaporama sera un <b>site web de présentation</b> à "
                "défilement (parallaxe, transitions) ; ce document n'en fixe que le "
                "contenu et l'ordre.", style(textColor=GRIS),
             18 * mm, y - 3 * mm, 250 * mm)
    y -= 9 * mm
    lignes = [(0, "1 – 3", "Introduction : le défi, la chaîne, l'architecture"),
              (1, "4 – 5", "Modules 1 et 2 : préparer les données, moduler"),
              (2, "6 – 7", "Module 3 : fiabiliser (ARQ) et accélérer"),
              (3, "8 – 9", "Module 3 : caractériser le canal, théorie contre mesure"),
              (4, "10 – 11", "Difficultés et IA, démonstration et conclusion")]
    for i, diapos, sujet in lignes:
        c.setFillColor(colors.HexColor(COULEURS[i]))
        c.roundRect(18 * mm, y - 13 * mm, 6 * mm, 13 * mm, 1.5 * mm, fill=1, stroke=0)
        c.setFillColor(ENCRE)
        c.setFont("Corps-G", 12.5)
        c.drawString(29 * mm, y - 5.5 * mm, MEMBRES[i])
        c.setFont("Corps", 11)
        c.setFillColor(GRIS)
        c.drawString(29 * mm, y - 11 * mm, sujet)
        c.setFont("Titre", 15)
        c.setFillColor(colors.HexColor(COULEURS[i]))
        c.drawRightString(L - 18 * mm, y - 9 * mm, f"diapositives {diapos}")
        c.setStrokeColor(FILET)
        c.line(18 * mm, y - 16 * mm, L - 18 * mm, y - 16 * mm)
        y -= 21 * mm
    para(c, "Ordre de passage arrêté par le groupe : TSHISHIJ MWAMBA MARIELLE ouvre "
            "la présentation, NDALA MWENZE VICTOIRE la conclut.", style(fontName="Corps-I",
                                                             fontSize=10, textColor=GRIS),
         18 * mm, y - 2 * mm, 250 * mm)
    c.showPage()


def page_diapo(c, L, H, n, diapo):
    qui, titre, message, contenu, visuel = diapo
    couleur = colors.HexColor(COULEURS[qui])
    # bandeau : numéro, intervenant, durée
    c.setFillColor(couleur)
    c.rect(0, H - 14 * mm, L, 14 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Corps-G", 11)
    c.drawString(18 * mm, H - 9 * mm, f"Diapositive {n} / 11")
    c.drawCentredString(L / 2, H - 9 * mm, f"Présenté par : {MEMBRES[qui]}")
    c.drawRightString(L - 18 * mm, H - 9 * mm, DUREE)
    # titre et message clé
    y = para(c, titre, style(fontName="Titre", fontSize=28, leading=33, textColor=couleur),
             18 * mm, H - 27 * mm, 250 * mm)
    y = para(c, message, style(fontName="Corps-I", fontSize=14, leading=18, textColor=GRIS),
             18 * mm, y - 3 * mm, 250 * mm)
    # deux blocs : contenu à dire / éléments visuels du site
    haut, bas = y - 9 * mm, 20 * mm
    for x, w, entete, corps in ((18 * mm, 150 * mm, "Contenu",
                                 "".join(f"• {t}<br/>" for t in contenu)),
                                (174 * mm, L - 192 * mm, "Éléments visuels du site", visuel)):
        c.setFillColor(FOND)
        c.setStrokeColor(FILET)
        c.roundRect(x, bas, w, haut - bas, 3 * mm, fill=1, stroke=1)
        c.setFillColor(couleur)
        c.setFont("Corps-G", 10)
        c.drawString(x + 6 * mm, haut - 8 * mm, entete.upper())
        para(c, corps, style(fontSize=12.5, leading=19), x + 6 * mm, haut - 12 * mm,
             w - 12 * mm)
    c.setFont("Corps", 8.5)
    c.setFillColor(GRIS)
    c.drawString(18 * mm, 10 * mm, "Modem acoustique G3 — ossature de la présentation")
    c.drawRightString(L - 18 * mm, 10 * mm, f"{n + 1}")
    c.showPage()


def fabriquer():
    from reportlab.pdfgen import canvas
    L, H = landscape(A4)
    c = canvas.Canvas(SORTIE, pagesize=(L, H))
    c.setTitle("Ossature du diaporama — Groupe G3")
    c.setAuthor("Groupe G3 — UNH")
    page_repartition(c, L, H)
    for n, diapo in enumerate(DIAPOS, 1):
        page_diapo(c, L, H, n, diapo)
    c.save()
    print(f"PDF écrit : {SORTIE}")


if __name__ == "__main__":
    fabriquer()
