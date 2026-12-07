"""rendu_explications.py : fabrique livrables/Modem_G3_explications_concepts_et_code.pdf.

Le PDF réunit deux textes rédigés en Markdown :
  - Partie I  : livrables/presentation/GUIDE-DES-CONCEPTS.md (le diaporama, station par station) ;
  - Partie II : explication_code.md (ce dossier), où chaque ligne
        @@ chemin/fichier.py 12-30
    est remplacée par les lignes 12 à 30 du VRAI fichier, avec leurs numéros.
Le code n'est donc jamais recopié à la main : il est relu dans les fichiers au
moment de la fabrication. Le script vérifie aussi que toutes les lignes de
chaque fichier cité apparaissent dans le PDF (« le code en entier »).

Lancer depuis n'importe où (reportlab, Pillow et numpy nécessaires) :
    python rendu_explications.py
"""
import io
import keyword
import os
import re
import tokenize
from xml.sax.saxutils import escape

import numpy as np
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", ".."))          # dossier TP1
SORTIE = os.path.join(RACINE, "livrables", "Modem_G3_explications_concepts_et_code.pdf")
GUIDE = os.path.join(RACINE, "livrables", "presentation", "GUIDE-DES-CONCEPTS.md")
CODE = os.path.join(ICI, "explication_code.md")
FOND = os.path.join(ICI, "_fond_page.jpg")          # fichiers intermédiaires (régénérés)
FOND_COUV = os.path.join(ICI, "_fond_couverture.jpg")

MEMBRES = ["TSHISHIJ MWAMBA MARIELLE", "MUTOMBO MUSAKA DIKONZO ENOCK",
           "MASANGU DYANGU HARMONY", "KATSHAK A KAPEND REBECCA", "NDALA MWENZE VICTOIRE"]

# ---------------------------------------------------------------- polices
POLICES = "C:/Windows/Fonts/"
for nom, fichier in [("Corps", "calibri.ttf"), ("Corps-G", "calibrib.ttf"),
                     ("Corps-I", "calibrii.ttf"), ("Corps-GI", "calibriz.ttf"),
                     ("Titre", "georgiab.ttf"), ("Titre-I", "georgiai.ttf"),
                     ("Code", "consola.ttf"), ("Code-G", "consolab.ttf"),
                     ("Code-I", "consolai.ttf"), ("Sym", "seguisym.ttf")]:
    pdfmetrics.registerFont(TTFont(nom, POLICES + fichier))
pdfmetrics.registerFontFamily("Corps", normal="Corps", bold="Corps-G",
                              italic="Corps-I", boldItalic="Corps-GI")
pdfmetrics.registerFontFamily("Code", normal="Code", bold="Code-G",
                              italic="Code-I", boldItalic="Code-G")
# caractères présents dans chaque police : les autres passent par la police « Sym »
GLYPHES = {n: set(pdfmetrics.getFont(n).face.charToGlyph) for n in ("Corps", "Code", "Titre")}

# ---------------------------------------------------------------- couleurs
FOND_PAGE = (241, 243, 246)           # blanc cassé bleuté (jamais de blanc pur)
FOND_SOMBRE = (24, 32, 44)            # noir cassé, encre bleutée (couverture)
ENCRE = colors.HexColor("#1d2433")
BLEU = colors.HexColor("#1f4e79")
GRIS = colors.HexColor("#5b6472")
FILET = colors.HexColor("#c4cbd6")
LIGNE_ALT = colors.HexColor("#e7ebf1")
PANNEAU = colors.HexColor("#e4e9f0")  # fond des blocs de code
NUMEROS = colors.HexColor("#8b95a5")
C_COMMENT, C_CHAINE = "#4d7254", "#8a4b2a"
C_MOTCLE, C_NOMBRE = "#1f4e79", "#7a3e8c"
ALERTE = colors.HexColor("#b3261e")


# ---------------------------------------------------------------- fonds texturés
def fabriquer_fond(chemin, teinte, force, largeur=1240, hauteur=1754):
    """Fond A4 (150 dpi) : teinte unie + grain discret + quelques poussières."""
    rng = np.random.default_rng(13)
    base = np.ones((hauteur, largeur, 3)) * np.array(teinte, float)
    grain = rng.normal(0, force, (hauteur, largeur, 1))
    image = base + grain
    for _ in range(140):                                   # poussières claires ou sombres
        y, x = rng.integers(0, hauteur), rng.integers(0, largeur)
        r = rng.integers(1, 3)
        image[max(0, y - r):y + r, max(0, x - r):x + r] += rng.choice([-1, 1]) * force * 2.2
    Image.fromarray(np.clip(image, 0, 255).astype(np.uint8)).save(chemin, quality=80)


# ---------------------------------------------------------------- styles
def style(nom, **k):
    base = dict(fontName="Corps", fontSize=10.5, leading=14.2, textColor=ENCRE,
                alignment=TA_LEFT)
    base.update(k)
    return ParagraphStyle(nom, **base)


S_P = style("p", spaceBefore=3, spaceAfter=5)
S_H1 = style("h1", fontName="Titre", fontSize=24, leading=29, textColor=BLEU, spaceAfter=10)
S_H2 = style("h2", fontName="Titre", fontSize=15, leading=19, textColor=BLEU,
             spaceBefore=12, spaceAfter=6)
S_H3 = style("h3", fontName="Corps-G", fontSize=12, leading=15.5, spaceBefore=8, spaceAfter=3)
S_PUCE = style("puce", leftIndent=14, bulletIndent=3, spaceAfter=2.5)
S_PUCE2 = style("puce2", leftIndent=28, bulletIndent=17, spaceAfter=2)
S_CEL = style("cel", fontSize=9.3, leading=11.8)
S_ENTETE = style("ent", fontName="Corps-G", fontSize=9.3, leading=11.8, textColor=colors.white)
S_CODE = style("code", fontName="Code", fontSize=7.3, leading=9.1)
S_NUM = style("num", fontName="Code", fontSize=6.8, leading=9.1, textColor=NUMEROS,
              alignment=2)
S_SCHEMA = style("schema", fontName="Code", fontSize=8, leading=10.2)
S_SOURCE = style("source", fontName="Corps-I", fontSize=8.6, leading=10.5, textColor=GRIS,
                 spaceBefore=4, spaceAfter=1.5)
S_TDM1 = style("tdm1", fontName="Corps-G", fontSize=11.5, leading=14, spaceBefore=4)
S_TDM2 = style("tdm2", fontSize=9.8, leading=11.9, leftIndent=12)

LARGEUR = 170 * mm                     # largeur utile (A4, marges de 20 mm)


# ---------------------------------------------------------------- texte en ligne
def avec_symboles(texte, police="Corps"):
    """Entoure de la police Sym les caractères absents de la police courante."""
    connus = GLYPHES[police]
    sortie, dedans = [], False
    for c in texte:
        manque = ord(c) not in connus and ord(c) >= 32           # \x00 : repère interne
        if manque and not dedans:
            sortie.append('<font name="Sym">')
        elif not manque and dedans:
            sortie.append("</font>")
        dedans = manque
        sortie.append(c)
    if dedans:
        sortie.append("</font>")
    return "".join(sortie)


def en_ligne(texte, police="Corps"):
    """Markdown en ligne (**gras**, *italique*, `code`) -> balises reportlab."""
    texte = texte.replace("\ufe0f", "")
    # 1. le code en ligne est mis de c\u00f4t\u00e9 (rep\u00e8re \x00n\x00), pour que le gras
    #    ou l'italique puissent l'entourer : **`d = e1 - e0`**
    codes = []

    def mettre_de_cote(m):
        codes.append(avec_symboles(escape(m.group(1)), "Code"))
        return f"\x00{len(codes) - 1}\x00"

    m = re.sub(r"`([^`]+)`", mettre_de_cote, texte)
    # 2. gras, italique et liens sur le reste du texte
    m = escape(m)
    m = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", m)
    m = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", m)
    m = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m)              # liens : texte seul
    # typographie fran\u00e7aise : pas de retour \u00e0 la ligne avant \u00ab : ; ? ! \u00bb ni dans \u00ab \u2026 \u00bb
    m = re.sub(r" ([:;?!\u00bb])", "\u00a0\\1", m).replace("\u00ab ", "\u00ab\u00a0")
    m = avec_symboles(m, police)
    # 3. on remet le code \u00e0 sa place
    html = re.sub(r"\x00(\d+)\x00", lambda r: '<font name="Code" size="0.92em" '
                  f'color="#2b3a55">{codes[int(r.group(1))]}</font>', m)
    # reportlab ne connaît pas « 0.92em » : taille fixe à la place
    return html.replace('size="0.92em"', 'size="9.3"')


# ---------------------------------------------------------------- code coloré
def couleurs_code(source):
    """Pour chaque ligne du fichier : liste de (début, fin, couleur) des jetons."""
    zones = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.COMMENT:
                c = C_COMMENT
            elif tok.type == tokenize.STRING:
                c = C_CHAINE
            elif tok.type == tokenize.NUMBER:
                c = C_NOMBRE
            elif tok.type == tokenize.NAME and keyword.iskeyword(tok.string):
                c = C_MOTCLE
            else:
                continue
            (l1, c1), (l2, c2) = tok.start, tok.end
            for ligne in range(l1, l2 + 1):            # chaînes sur plusieurs lignes
                debut = c1 if ligne == l1 else 0
                fin = c2 if ligne == l2 else 10_000
                zones.setdefault(ligne, []).append((debut, fin, c))
    except (tokenize.TokenError, IndentationError):
        pass
    return zones


def couper(caracteres, largeur=104):
    """Coupe une ligne trop longue en morceaux (de préférence après un espace)."""
    if len(caracteres) <= largeur:
        return [caracteres]
    retrait = len(caracteres) - len("".join(c for c, _ in caracteres).lstrip()) + 4
    morceaux, reste = [], caracteres
    while len(reste) > largeur:
        texte = "".join(c for c, _ in reste[:largeur])
        coupe = texte.rfind(" ", largeur - 30)
        coupe = coupe + 1 if coupe > 0 else largeur
        morceaux.append(reste[:coupe])
        reste = [(" ", None)] * retrait + reste[coupe:]
    morceaux.append(reste)
    return morceaux


def balises(caracteres):
    """[(caractère, couleur)] -> texte reportlab (espaces insécables, couleurs)."""
    sortie, i = [], 0
    while i < len(caracteres):
        couleur = caracteres[i][1]
        j = i
        while j < len(caracteres) and caracteres[j][1] == couleur:
            j += 1
        texte = "".join(c for c, _ in caracteres[i:j])
        texte = avec_symboles(escape(texte).replace(" ", "&nbsp;"), "Code")
        if couleur == C_COMMENT:
            texte = f'<font color="{couleur}"><i>{texte}</i></font>'
        elif couleur:
            texte = f'<font color="{couleur}">{texte}</font>'
        sortie.append(texte)
        i = j
    return "".join(sortie) or "&nbsp;"


SOURCES = {}             # chemin -> (lignes, couleurs)
COUVERT = {}             # chemin -> numéros de lignes montrés dans le PDF


def bloc_code(chemin, debut, fin):
    """Lignes [debut, fin] d'un vrai fichier, numérotées et colorées."""
    if chemin not in SOURCES:
        with open(os.path.join(RACINE, chemin), encoding="utf-8") as f:
            source = f.read()
        SOURCES[chemin] = (source.splitlines(), couleurs_code(source))
    lignes, zones = SOURCES[chemin]
    fin = min(fin, len(lignes))
    COUVERT.setdefault(chemin, set()).update(range(debut, fin + 1))
    while debut < fin and not lignes[debut - 1].strip():        # pas de lignes vides
        debut += 1                                               # aux bords du bloc
    while fin > debut and not lignes[fin - 1].strip():
        fin -= 1
    rangs = []
    for n in range(debut, fin + 1):
        texte = lignes[n - 1].expandtabs(4)
        couleur = [None] * len(texte)
        for a, b, c in zones.get(n, []):
            for k in range(a, min(b, len(texte))):
                couleur[k] = c
        for k, morceau in enumerate(couper(list(zip(texte, couleur)))):
            numero = str(n) if k == 0 else "↪"
            rangs.append([Paragraph(avec_symboles(numero, "Code"), S_NUM),
                          Paragraph(balises(morceau), S_CODE)])
    t = Table(rangs, colWidths=[9 * mm, LARGEUR - 9 * mm], splitByRow=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANNEAU),
        ("LINEBEFORE", (0, 0), (0, -1), 2.2, BLEU),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING", (0, 0), (0, -1), 2), ("RIGHTPADDING", (0, 0), (0, -1), 5),
        ("LEFTPADDING", (1, 0), (1, -1), 3), ("RIGHTPADDING", (1, 0), (1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, 0), 4), ("BOTTOMPADDING", (0, -1), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    titre = Paragraph(avec_symboles(f"{chemin.replace('livrables/', '')} — lignes {debut} à {fin}",
                                    "Corps"), S_SOURCE)
    return [titre, t, Spacer(1, 6)]


# ---------------------------------------------------------------- Markdown -> flowables
def tableau(lignes):
    """Tableau Markdown -> Table reportlab (largeurs selon le contenu)."""
    # « \| » est une barre verticale dans le texte (|f1 - f0|), pas un séparateur
    cellules = [[c.strip().replace("\\|", "|")
                 for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))] for l in lignes]
    entete, corps = cellules[0], [r for r in cellules[2:]]
    n = len(entete)
    poids = [max(min(len(r[j]) if j < len(r) else 0, 60) for r in [entete] + corps) + 6
             for j in range(n)]
    largeurs = [LARGEUR * p / sum(poids) for p in poids]
    donnees = [[Paragraph(en_ligne(c), S_ENTETE) for c in entete]]
    for r in corps:
        r = (r + [""] * n)[:n]
        donnees.append([Paragraph(en_ligne(c), S_CEL) for c in r])
    t = Table(donnees, colWidths=largeurs, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLEU),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f6f7f9"), LIGNE_ALT]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, FILET),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return [t, Spacer(1, 7)]


def encadre(paragraphes, alerte=False):
    """Citation Markdown (> …) -> bloc encadré, rouge si c'est un avertissement."""
    bord = ALERTE if alerte else BLEU
    fond = colors.HexColor("#f6e9e7") if alerte else colors.HexColor("#e3eaf3")
    t = Table([[paragraphes]], colWidths=[LARGEUR])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fond),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, bord),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [t, Spacer(1, 7)]


def schema(lignes):
    """Bloc ``` (schéma en texte) -> panneau à chasse fixe."""
    texte = "<br/>".join(avec_symboles(escape(l).replace(" ", "&nbsp;"), "Code") for l in lignes)
    t = Table([[Paragraph(texte, S_SCHEMA)]], colWidths=[LARGEUR])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PANNEAU),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [t, Spacer(1, 7)]


class Titre(Paragraph):
    """Titre qui s'inscrit dans la table des matières (niveau 0 ou 1)."""

    def __init__(self, texte, s, niveau):
        super().__init__(texte, s)
        self.niveau, self.brut = niveau, texte


def markdown(texte):
    """Convertit le Markdown du projet (titres, listes, tableaux, citations,
    blocs ```, directives @@) en éléments reportlab."""
    lignes = texte.splitlines()
    elements, i, paragraphe = [], 0, []

    def vider():
        if paragraphe:
            elements.append(Paragraph(en_ligne(" ".join(paragraphe)), S_P))
            paragraphe.clear()

    while i < len(lignes):
        l = lignes[i]
        s = l.strip()
        if s.startswith("@@"):                                   # code réel
            vider()
            _, chemin, plage = s.split()
            a, b = (int(x) for x in plage.split("-"))
            elements += bloc_code(chemin, a, b)
        elif s.startswith("```"):                                # schéma
            vider()
            bloc, i = [], i + 1
            while i < len(lignes) and not lignes[i].strip().startswith("```"):
                bloc.append(lignes[i])
                i += 1
            elements += schema(bloc)
        elif s.startswith("# "):
            vider()
            elements += [PageBreak(), Titre(en_ligne(s[2:], "Titre"), S_H1, 0)]
        elif s.startswith("## "):
            vider()
            elements += [CondPageBreak(55 * mm), Titre(en_ligne(s[3:], "Titre"), S_H2, 1)]
        elif s.startswith("### "):
            vider()
            elements += [CondPageBreak(35 * mm), Paragraph(en_ligne(s[4:]), S_H3)]
        elif s == "---":
            vider()
        elif s.startswith("|"):
            vider()
            bloc = []
            while i < len(lignes) and lignes[i].strip().startswith("|"):
                bloc.append(lignes[i])
                i += 1
            elements += tableau(bloc)
            continue
        elif s.startswith(">"):
            vider()
            bloc = []
            while i < len(lignes) and lignes[i].strip().startswith(">"):
                bloc.append(lignes[i].strip()[1:].strip())
                i += 1
            paras, courant = [], []
            for b in bloc + [""]:
                if b.startswith("- "):
                    if courant:
                        paras.append(Paragraph(en_ligne(" ".join(courant)), S_P))
                        courant = []
                    paras.append(Paragraph(en_ligne(b[2:]), S_PUCE, bulletText="•"))
                elif b:
                    courant.append(b)
                elif courant:
                    paras.append(Paragraph(en_ligne(" ".join(courant)), S_P))
                    courant = []
            elements += encadre(paras, alerte="⚠" in " ".join(bloc))
            continue
        elif re.match(r"^\s*[-*] ", l):
            vider()
            retrait = len(l) - len(l.lstrip())
            elements.append(Paragraph(en_ligne(s[2:]), S_PUCE2 if retrait else S_PUCE,
                                      bulletText="◦" if retrait else "•"))
        elif re.match(r"^\s*\d+\. ", l):
            vider()
            num, reste = s.split(". ", 1)
            retrait = len(l) - len(l.lstrip())
            elements.append(Paragraph(en_ligne(reste), S_PUCE2 if retrait else S_PUCE,
                                      bulletText=f"{num}."))
        elif not s:
            vider()
        else:
            paragraphe.append(s)
        i += 1
    vider()
    return elements


# ---------------------------------------------------------------- document
class Document(BaseDocTemplate):
    def __init__(self, chemin):
        super().__init__(chemin, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=22 * mm, bottomMargin=20 * mm,
                         title="Modem acoustique G3 — explications : concepts et code",
                         author="Groupe G3 — UNH Lubumbashi")
        cadre = Frame(20 * mm, 20 * mm, LARGEUR, A4[1] - 42 * mm, id="corps",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("couverture", [cadre], onPage=decor_couverture),
                               PageTemplate("page", [cadre], onPage=decor_page)])

    def afterFlowable(self, f):
        if isinstance(f, Titre):
            texte = re.sub(r"<[^>]+>", "", f.brut)
            self.notify("TOCEntry", (f.niveau, texte, self.page))


def decor_couverture(canvas, doc):
    canvas.saveState()
    largeur, hauteur = A4
    canvas.drawImage(ImageReader(FOND_COUV), 0, 0, largeur, hauteur)
    clair = colors.HexColor("#e8ecf2")
    canvas.setFillColor(colors.HexColor("#7f9bbd"))
    canvas.setFont("Corps-G", 10)
    canvas.drawString(22 * mm, hauteur - 40 * mm, "TP Télématique · Modem acoustique · Groupe G3")
    canvas.setFillColor(clair)
    canvas.setFont("Titre", 38)
    canvas.drawString(22 * mm, hauteur - 85 * mm, "La Ligne 0x13")
    canvas.setFont("Titre-I", 19)
    canvas.drawString(22 * mm, hauteur - 100 * mm, "Explications détaillées :")
    canvas.drawString(22 * mm, hauteur - 110 * mm, "les concepts et le code en entier")
    canvas.setStrokeColor(colors.HexColor("#7f9bbd"))
    canvas.setLineWidth(0.8)
    canvas.line(22 * mm, hauteur - 122 * mm, 120 * mm, hauteur - 122 * mm)
    canvas.setFont("Corps", 11.5)
    y = hauteur - 136 * mm
    for ligne in ["Partie I — les concepts, station par station du diaporama",
                  "Partie II — le code, fichier par fichier et ligne à ligne",
                  "Aide-mémoire des formules et glossaire"]:
        canvas.drawString(22 * mm, y, ligne)
        y -= 7 * mm
    canvas.setFillColor(colors.HexColor("#7f9bbd"))
    canvas.setFont("Corps-G", 9.5)
    canvas.drawString(22 * mm, 62 * mm, "Groupe G3")
    canvas.setFillColor(clair)
    canvas.setFont("Corps", 10.5)
    y = 55 * mm
    for m in MEMBRES:
        canvas.drawString(22 * mm, y, m)
        y -= 5.5 * mm
    canvas.setFillColor(colors.HexColor("#7f9bbd"))
    canvas.setFont("Corps", 9)
    canvas.drawString(22 * mm, 18 * mm,
                      "Université Nouveaux Horizons — Licence 3 Intelligence Artificielle — Lubumbashi")
    canvas.restoreState()


def decor_page(canvas, doc):
    canvas.saveState()
    largeur, hauteur = A4
    canvas.drawImage(ImageReader(FOND), 0, 0, largeur, hauteur)
    canvas.setStrokeColor(FILET)
    canvas.setLineWidth(0.5)
    canvas.line(20 * mm, hauteur - 14 * mm, largeur - 20 * mm, hauteur - 14 * mm)
    canvas.setFillColor(GRIS)
    canvas.setFont("Corps", 8.5)
    canvas.drawString(20 * mm, hauteur - 12 * mm, "La Ligne 0x13 — modem acoustique du groupe G3")
    canvas.drawRightString(largeur - 20 * mm, hauteur - 12 * mm, "Explications : concepts et code")
    canvas.drawString(20 * mm, 11 * mm, "TP Télématique — UNH, Licence 3 IA")
    canvas.drawRightString(largeur - 20 * mm, 11 * mm, f"{doc.page}")
    canvas.restoreState()


def contenu():
    with open(GUIDE, encoding="utf-8") as f:
        guide = f.read()
    # la Partie I reprend le guide sans son titre ni sa ligne d'auteur
    guide = guide.split("\n", 1)[1]
    guide = re.sub(r"^\s*Groupe G3 ·[^\n]*\n", "", guide, count=1)
    guide = "# Partie I — Les concepts, station par station\n" + guide
    with open(CODE, encoding="utf-8") as f:
        code = f.read()

    tdm = TableOfContents()
    tdm.levelStyles = [S_TDM1, S_TDM2]
    tdm.dotsMinLevel = 0
    debut = [NextPageTemplate("page"), PageBreak(),
             Paragraph("Sommaire", S_H1), Spacer(1, 4), tdm, PageBreak(),
             Paragraph("Comment lire ce document", S_H1),
             Paragraph(en_ligne(
                 "Ce document prépare l'oral : l'enseignant peut interroger **n'importe qui** "
                 "sur **n'importe quelle partie**, et l'explication compte autant que le "
                 "résultat. Il se lit en deux temps :"), S_P),
             Paragraph(en_ligne("**Partie I** suit le diaporama station par station : ce que "
                                "montre chaque page, le concept expliqué simplement, les chiffres "
                                "à savoir calculer et les questions probables."), S_PUCE,
                       bulletText="•"),
             Paragraph(en_ligne("**Partie II** explique **tout le code**, fichier par fichier. "
                                "Les blocs de code sont lus directement dans les fichiers au moment "
                                "de la fabrication du PDF : ils sont exacts, avec leurs vrais "
                                "numéros de ligne (« ↪ » marque la suite d'une ligne trop longue)."),
                       S_PUCE, bulletText="•"),
             Spacer(1, 6)]
    debut += encadre([Paragraph(en_ligne(
        "**Les chiffres.** Ce document ne contient que des **calculs** et des résultats de "
        "**simulation**, signalés comme tels. Nos mesures par l'air (bande, S/B, TEB, débit "
        "utile) sont à compléter : là où elles manquent, le texte écrit « *nos valeurs* »."), S_P)])
    return debut + markdown(guide) + markdown(code)


def verifier_couverture():
    """Toutes les lignes non vides des fichiers cités doivent être dans le PDF."""
    manques = []
    for chemin, (lignes, _) in SOURCES.items():
        absentes = [n for n, l in enumerate(lignes, 1)
                    if l.strip() and n not in COUVERT[chemin]]
        if absentes:
            manques.append(f"{chemin} : lignes {absentes}")
    return manques


def main():
    fabriquer_fond(FOND, FOND_PAGE, 5.5)
    fabriquer_fond(FOND_COUV, FOND_SOMBRE, 7.0)
    doc = Document(SORTIE)
    doc.multiBuild(contenu())
    manques = verifier_couverture()
    total = sum(len(l) for l, _ in SOURCES.values())
    print(f"PDF : {SORTIE}")
    print(f"{len(SOURCES)} fichiers de code, {total} lignes reproduites")
    print("Couverture du code : complète" if not manques else
          "LIGNES ABSENTES :\n  " + "\n  ".join(manques))
    for f in (FOND, FOND_COUV):
        os.remove(f)


if __name__ == "__main__":
    main()
