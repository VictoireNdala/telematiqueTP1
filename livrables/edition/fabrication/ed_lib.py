"""Système graphique « Signal Lent » : polices, couleurs, gabarits et flowables."""
import ast, json, pathlib, re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle, XPreformatted)

HERE = pathlib.Path(__file__).parent
PROJ = pathlib.Path(r"C:\Users\Admin\Documents\COURS\TELEMATIQUE\TP1\modem_G3")
FONTS, PHOTOS, FIG = HERE / "fonts", HERE / "photos", HERE / "fig"
W, H = A4
M_IN, M_OUT, M_TOP, M_BOT = 24 * mm, 20 * mm, 27 * mm, 25 * mm

PAPER = colors.HexColor("#F3EEE4"); INK = colors.HexColor("#1B1A17"); CREAM = colors.HexColor("#F6F1E7")
GREY = colors.HexColor("#6E6B63"); RULE = colors.HexColor("#CFC6B4"); HAIR = colors.HexColor("#DCD4C4")
CODEBG = colors.HexColor("#1D1C19")
ACCENTS = {"terre": "#B4532A", "foret": "#2E5E4E", "ocre": "#A8761F", "prune": "#6B4A6E",
           "nuit": "#2F4A63", "rouge": "#B3261E", "encre": "#1B1A17"}

# ── polices ─────────────────────────────────────────────────────────────
FACES = {
    "Plex": "IBMPlexSerif-Regular", "Plex-B": "IBMPlexSerif-Bold", "Plex-I": "IBMPlexSerif-Italic",
    "Plex-BI": "IBMPlexSerif-BoldItalic", "Work": "WorkSans-Regular", "Work-B": "WorkSans-Bold",
    "Work-I": "WorkSans-Italic", "Work-BI": "WorkSans-BoldItalic", "Mono": "JetBrainsMono-Regular",
    "Mono-B": "JetBrainsMono-Bold", "Gloock": "Gloock-Regular", "DMSerif": "DMSerifDisplay-Regular",
    "DMSerif-I": "DMSerifDisplay-Italic", "Shoulders": "BigShoulders-Bold", "Shoulders-R": "BigShoulders-Regular",
    "Boldonse": "Boldonse-Regular", "Italiana": "Italiana-Regular", "Pinyon": "PinyonScript-Regular",
    "Vibes": "GreatVibes-Regular", "Rye": "Rye-Regular", "Fraktur": "UnifrakturMaguntia-Book",
    "Pirata": "PirataOne-Regular", "Anton": "Anton-Regular", "Bebas": "BebasNeue-Regular",
    "Abril": "AbrilFatface-Regular", "Young": "YoungSerif-Regular", "Tektur": "Tektur-Medium",
    "InstrSerif-I": "InstrumentSerif-Italic", "Erica": "EricaOne-Regular", "Jura": "Jura-Light",
}
for name, file in FACES.items():
    pdfmetrics.registerFont(TTFont(name, str(FONTS / f"{file}.ttf")))
pdfmetrics.registerFont(TTFont("SegoeUI", r"C:\Windows\Fonts\segoeui.ttf"))
for fam in ("Plex", "Work"):
    addMapping(fam, 0, 0, fam); addMapping(fam, 1, 0, f"{fam}-B")
    addMapping(fam, 0, 1, f"{fam}-I"); addMapping(fam, 1, 1, f"{fam}-BI")
addMapping("Mono", 0, 0, "Mono"); addMapping("Mono", 1, 0, "Mono-B")
addMapping("Mono", 0, 1, "Mono"); addMapping("Mono", 1, 1, "Mono-B")


def greek(t):
    """Σ, ζ, Δ absents des polices de texte : rendus en Segoe UI."""
    return re.sub(r"([ΣζΔ])", r'<font name="SegoeUI">\1</font>', t)


def fit(text, font, max_w, max_size, min_size=8):
    size = max_size
    while size > min_size and pdfmetrics.stringWidth(text, font, size) > max_w:
        size -= 1
    return size


# ── état courant (accent du chapitre) ───────────────────────────────────
STATE = {"acc": ACCENTS["terre"], "fig": 0, "pages": {}, "photo_credits": {}}


def acc():
    return colors.HexColor(STATE["acc"]) if isinstance(STATE["acc"], str) else STATE["acc"]


def set_accent(name):
    STATE["acc"] = ACCENTS[name]


def hexacc():
    return STATE["acc"] if isinstance(STATE["acc"], str) else STATE["acc"].hexval().replace("0x", "#")


# ── styles (dépendent de l'accent courant) ──────────────────────────────
def st(name):
    a = acc()
    base = dict(textColor=INK, spaceAfter=0)
    S = {
        "body": dict(fontName="Plex", fontSize=9.7, leading=14.6, alignment=TA_JUSTIFY, spaceAfter=6.5),
        "lead": dict(fontName="Plex-I", fontSize=12.4, leading=18, spaceAfter=10, textColor=INK),
        "small": dict(fontName="Work", fontSize=8.4, leading=11.6),
        "cell": dict(fontName="Work", fontSize=8.3, leading=11.3),
        "cellb": dict(fontName="Work-B", fontSize=8.3, leading=11.3),
        "cellcode": dict(fontName="Mono", fontSize=7.6, leading=10.6, textColor=a),
        "th": dict(fontName="Mono", fontSize=6.6, leading=9, textColor=GREY),
        "bullet": dict(fontName="Plex", fontSize=9.7, leading=14.2, leftIndent=13, bulletIndent=1,
                       spaceAfter=3.5, alignment=TA_LEFT, bulletFontName="Work-B", bulletColor=a),
        "kicker": dict(fontName="Mono", fontSize=7.2, leading=10, textColor=a),
        "h1": dict(fontName="DMSerif", fontSize=34, leading=37, spaceAfter=10),
        "h2": dict(fontName="Work-B", fontSize=14.5, leading=19, spaceBefore=14, spaceAfter=6),
        "h3": dict(fontName="Work-B", fontSize=8.2, leading=11, textColor=a, spaceBefore=10, spaceAfter=4),
        "caption": dict(fontName="Work-I", fontSize=7.8, leading=10.5, textColor=GREY, spaceAfter=12),
        "quote": dict(fontName="DMSerif-I", fontSize=19, leading=24, textColor=a, spaceAfter=4),
        "quotesrc": dict(fontName="Mono", fontSize=7, leading=9, textColor=GREY),
        "note": dict(fontName="Work", fontSize=8.5, leading=12.4),
    }
    return ParagraphStyle(name, **{**base, **S[name]})


def C(t):
    """Code en ligne."""
    return f'<font name="Mono" size="8.2" color="{hexacc()}">{escape(t)}</font>'


# ── briques de contenu ──────────────────────────────────────────────────
story = []


def P(t, style="body"):
    story.append(Paragraph(greek(t), st(style)))


def lead(t):
    P(t, "lead")


def bullets(items):
    for it in items:
        story.append(Paragraph(greek(it), st("bullet"), bulletText="—"))
    story.append(Spacer(1, 4))


class Rule(Flowable):
    def __init__(self, width=None, thick=0.5, color=None, space=6):
        super().__init__(); self.w, self.t, self.c, self.s = width, thick, color, space

    def wrap(self, aw, ah):
        self.aw = self.w or aw; return self.aw, self.s * 2

    def draw(self):
        self.canv.setStrokeColor(self.c or RULE); self.canv.setLineWidth(self.t)
        self.canv.line(0, self.s, self.aw, self.s)


def H2(num, text, key=None):
    story.append(CondPageBreak(9 * mm * 9))
    p = Paragraph(f'<font name="Mono" size="9" color="{hexacc()}">{num}</font>&nbsp;&nbsp;{greek(text)}', st("h2"))
    if key:
        p._toc = (2, f"{num} {text}", key)
    story.append(p)


def H3(t):
    story.append(CondPageBreak(30 * mm))
    story.append(Paragraph(t.upper(), ParagraphStyle("h3x", parent=st("h3"), )))


def chapter_head(num, title, chapo):
    k = Paragraph(f"CHAPITRE {num:02d}", st("kicker"))
    story.extend([k, Spacer(1, 4), Paragraph(title, st("h1")), Rule(42 * mm, 2, acc(), 3), Spacer(1, 6)])
    lead(chapo)


def quote(text, source=None):
    rows = [[Paragraph(f"« {text} »", st("quote"))]]
    if source:
        rows.append([Paragraph(source.upper(), st("quotesrc"))])
    t = Table(rows, colWidths=[W - M_IN - M_OUT - 14 * mm])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 14), ("LINEBEFORE", (0, 0), (0, -1), 2, acc()),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    story.append(KeepTogether([Spacer(1, 8), t, Spacer(1, 12)]))


def note(title, text):
    inner = Paragraph(f'<font name="Mono" size="7" color="{hexacc()}">{escape(title.upper())}</font><br/>{greek(text)}',
                      st("note"))
    t = Table([[inner]], colWidths=[W - M_IN - M_OUT])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EAE3D5")),
                           ("LINEABOVE", (0, 0), (-1, 0), 1.4, acc()),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    story.append(KeepTogether([Spacer(1, 4), t, Spacer(1, 10)]))


def table(rows, widths_mm, header=True, code_cols=()):
    data = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            if not isinstance(c, str):
                line.append(c); continue
            if header and i == 0:
                line.append(Paragraph(c.upper(), st("th")))
            elif j in code_cols:
                line.append(Paragraph(escape(c), st("cellcode")))
            else:
                line.append(Paragraph(greek(c), st("cell")))
        data.append(line)
    t = Table(data, colWidths=[w * mm for w in widths_mm], repeatRows=1 if header else 0)
    s = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
         ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 4.2),
         ("BOTTOMPADDING", (0, 0), (-1, -1), 4.6), ("LINEBELOW", (0, 1), (-1, -1), 0.35, HAIR)]
    if header:
        s += [("LINEBELOW", (0, 0), (-1, 0), 0.9, acc()), ("BOTTOMPADDING", (0, 0), (-1, 0), 5)]
    t.setStyle(TableStyle(s))
    story.append(t); story.append(Spacer(1, 11))


def fiche(name, rows):
    """Fiche signalétique d'un fichier, façon étiquette de spécimen."""
    data = [[Paragraph("SPÉCIMEN", st("th")), Paragraph(f'<font name="Mono-B" size="11" color="{hexacc()}">{name}</font>', st("cell"))]]
    for k, v in rows:
        data.append([Paragraph(k.upper(), st("th")), Paragraph(greek(v), st("cell"))])
    t = Table(data, colWidths=[30 * mm, W - M_IN - M_OUT - 30 * mm])
    t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.6, INK), ("LINEBELOW", (0, -1), (-1, -1), 1.6, INK),
                           ("LINEBELOW", (0, 0), (-1, -2), 0.35, HAIR), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5)]))
    story.append(KeepTogether([t, Spacer(1, 14)]))


def fig(name, width_mm, caption):
    STATE["fig"] += 1
    path = FIG / f"{name}.png"
    iw, ih = ImageReader(str(path)).getSize()
    w = min(width_mm * mm, W - M_IN - M_OUT); h = w * ih / iw
    cap = Paragraph(f'<font name="Mono" size="6.8" color="{hexacc()}">FIG. {STATE["fig"]:02d}</font>&nbsp;&nbsp;{greek(caption)}',
                    st("caption"))
    story.append(KeepTogether([Spacer(1, 4), Image(str(path), width=w, height=h), Spacer(1, 5), cap]))


def code(file, func=None, first=None, last=None, title=None):
    path = PROJ / file
    lines = path.read_text(encoding="utf-8").splitlines()
    if func:
        node = next(n for n in ast.walk(ast.parse("\n".join(lines)))
                    if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == func)
        a, b = node.lineno, node.end_lineno
    else:
        a, b = first, last
    body = "\n".join(f'<font color="#6E6B63">{n:>3}</font>  ' + escape(l.replace("—", "-"))
                     for n, l in zip(range(a, b + 1), lines[a - 1:b]))
    head = Paragraph(f'<font name="Mono-B" size="7.4" color="{hexacc()}">{escape(title or func or file)}</font>'
                     f'<font name="Mono" size="6.8" color="#9C978C">   {file} · lignes {a}–{b}</font>', st("small"))
    pre = XPreformatted(body, ParagraphStyle("code", fontName="Mono", fontSize=7.15, leading=9.9,
                                             textColor=colors.HexColor("#E9E2D2")))
    t = Table([[head], [pre]], colWidths=[W - M_IN - M_OUT], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CODEBG), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, 0), 8),
                           ("BOTTOMPADDING", (0, 0), (-1, 0), 6), ("LINEBELOW", (0, 0), (-1, 0), 0.4, colors.HexColor("#3A3833")),
                           ("TOPPADDING", (0, 1), (-1, 1), 7), ("BOTTOMPADDING", (0, 1), (-1, 1), 9)]))
    story.append(KeepTogether([Spacer(1, 3), t, Spacer(1, 11)]))


# ── pages pleines : ouvertures, monuments, couvertures ──────────────────
def crosshair(c, x, y, s=4, col=None, lw=0.5):
    c.setStrokeColor(col or RULE); c.setLineWidth(lw)
    c.line(x - s, y, x + s, y); c.line(x, y - s, x, y + s)


def spaced(c, x, y, text, font, size, color, space=1.2, align="left"):
    c.setFillColor(color); c.setFont(font, size)
    w = pdfmetrics.stringWidth(text, font, size) + space * (len(text) - 1)
    if align == "right":
        x -= w
    elif align == "center":
        x -= w / 2
    t = c.beginText(x, y); t.setFont(font, size); t.setCharSpace(space); t.textOut(text); c.drawText(t)
    return w


def wrap_lines(text, font, size, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= max_w:
            cur = trial
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines


# ── dégradés lisses (images RGBA, sans bandes) ──────────────────────────
def gradient_png(name, strength, power, from_top):
    import numpy as np
    from PIL import Image as PImage
    path = HERE / f"_grad_{name}.png"
    if not path.exists():
        h = 1200
        t = np.linspace(0, 1, h)[:, None]
        alpha = strength * (1 - t) ** power
        if not from_top:
            alpha = alpha[::-1]
        a = (np.repeat(alpha, 8, 1) * 255).astype("uint8")
        rgb = np.zeros((h, 8, 3), "uint8"); rgb[...] = (27, 26, 23)
        PImage.fromarray(np.dstack([rgb, a]), "RGBA").save(path)
    return str(path)


def shade(c, kind):
    """Voile dégradé : top (titre en haut), bottom (titre en bas), cover."""
    if kind == "top":
        c.drawImage(gradient_png("top", 0.82, 1.35, True), 0, H * 0.45, W, H * 0.55, mask="auto")
    elif kind == "soft":
        c.drawImage(gradient_png("soft", 0.62, 1.6, False), 0, 0, W, H * 0.5, mask="auto")
    elif kind == "bottom":
        c.drawImage(gradient_png("bottom", 0.80, 1.5, False), 0, 0, W, H * 0.56, mask="auto")
    else:
        c.drawImage(gradient_png("cover", 0.86, 1.45, False), 0, 0, W, H * 0.52, mask="auto")


class FullPage(Flowable):
    """Une page entière dessinée à la main (le gabarit « full » a un cadre sans marge)."""
    toc = None

    def wrap(self, aw, ah):
        return W, H - 0.5

    def draw(self):
        c = self.canv
        c.saveState(); self.paint(c); c.restoreState()
        if self.toc:
            self._toc = self.toc


class Opener(FullPage):
    def __init__(self, photo, kicker, title, font, size, subtitle, desc, spec, accent, pos="bottom",
                 title2=None, font2=None, size2=None, ink=False, scrim=False, runhead=None, toc=None, band=False, split=False):
        super().__init__()
        kw = {k: v for k, v in locals().items() if k not in ("self", "__class__")}
        self.__dict__.update(kw)

    def paint(self, c):
        c._rh = (self.runhead or self.kicker, ACCENTS[self.accent])
        mx = 18 * mm
        fg = INK if self.ink else CREAM
        if self.band:
            c.setFillColor(INK); c.rect(0, 0, W, H, stroke=0, fill=1)
            iw, ih = ImageReader(str(PHOTOS / f"{self.photo}.jpg")).getSize()
            bh = W * ih / iw
            c.drawImage(str(PHOTOS / f"{self.photo}.jpg"), 0, H - 30 * mm - bh, W, bh)
            fg = CREAM
        else:
            c.drawImage(str(PHOTOS / f"{self.photo}.jpg"), 0, 0, W, H)
        if self.pos == "top" and not self.ink and not self.band:
            shade(c, "top")
        split = getattr(self, "split", False)
        if self.scrim or split or self.ink:
            shade(c, "bottom")
        elif self.pos == "bottom" and not self.band:
            shade(c, "soft")
        ffg = CREAM if self.ink else fg          # pied de page : toujours lisible
        a = ACCENTS[self.accent]
        # repères
        for x, y in ((mx, H - 12 * mm), (W - mx, H - 12 * mm)):
            crosshair(c, x, y, 3.5, fg, 0.45)
        for x, y in ((mx, 12 * mm), (W - mx, 12 * mm)):
            crosshair(c, x, y, 3.5, ffg, 0.45)
        spaced(c, mx + 7 * mm, H - 13.3 * mm, self.kicker.upper(), "Mono", 7, fg, 1.6)
        spaced(c, W - mx - 7 * mm, H - 13.3 * mm, "MODEM_G3 · 0x13", "Mono", 7, fg, 1.6, "right")
        # bloc titre
        maxw = W - 2 * mx
        s1 = fit(self.title, self.font, maxw, self.size)
        s2 = fit(self.title2, self.font2, maxw, self.size2) if self.title2 else 0
        desc_lines = wrap_lines(self.desc, "Work", 9, 108 * mm) if self.desc else []
        block = s1 * 0.95 + (s2 * 0.95 if self.title2 else 0) + 22 + len(desc_lines) * 12.5 + 30
        if self.band:
            top = H - 30 * mm - W * ImageReader(str(PHOTOS / f"{self.photo}.jpg")).getSize()[1] / ImageReader(str(PHOTOS / f"{self.photo}.jpg")).getSize()[0] - 22 * mm
        elif self.pos == "top":
            top = H - 26 * mm
        else:
            top = 30 * mm + block
        y = top - s1 * 0.78
        c.setFillColor(fg); c.setFont(self.font, s1); c.drawString(mx, y, self.title)
        if self.title2:
            y -= s2 * 0.98
            c.setFillColor(INK if self.ink else colors.HexColor("#E3B67E"))
            c.setFont(self.font2, s2); c.drawString(mx + 2, y, self.title2)
        y -= 26
        tfg = fg
        if split:   # sous-titre et texte renvoyés en bas de page, sur le voile
            y = 30 * mm + len(desc_lines) * 12.5 + 22; tfg = CREAM
        if self.subtitle:
            c.setFillColor(tfg); c.setFont("Plex-I", 13); c.drawString(mx, y, self.subtitle); y -= 22
        c.setFont("Work", 9)
        for ln in desc_lines:
            c.setFillColor(tfg); c.drawString(mx, y, ln); y -= 12.5
        # pied : fiche technique
        c.setStrokeColor(ffg); c.setLineWidth(0.4); c.line(mx, 22 * mm, W - mx, 22 * mm)
        spaced(c, mx, 17.5 * mm, self.spec, "Mono", 6.6, ffg, 0.9)
        cr = STATE["photo_credits"].get(self.photo)
        if cr:
            spaced(c, W - mx, 17.5 * mm, cr, "Mono", 5.6, ffg, 0.4, "right")


class Monument(FullPage):
    """Un chiffre géant contemplé sur une page entière."""

    def __init__(self, value, unit, kicker, caption, notes, accent, font="Shoulders"):
        super().__init__()
        self.__dict__.update({k: v for k, v in locals().items() if k not in ("self", "__class__")})

    def paint(self, c):
        c.setFillColor(PAPER); c.rect(0, 0, W, H, stroke=0, fill=1)
        a = colors.HexColor(ACCENTS[self.accent])
        mx = 18 * mm
        # grille fine (12 colonnes)
        c.setStrokeColor(HAIR); c.setLineWidth(0.3)
        for i in range(13):
            x = mx + i * (W - 2 * mx) / 12; c.line(x, 14 * mm, x, H - 14 * mm)
        for x, y in ((mx, H - 14 * mm), (W - mx, H - 14 * mm), (mx, 14 * mm), (W - mx, 14 * mm)):
            crosshair(c, x, y, 5, INK, 0.6)
        spaced(c, mx, H - 24 * mm, self.kicker.upper(), "Mono", 7.4, a, 1.8)
        spaced(c, W - mx, H - 24 * mm, "MONUMENT", "Mono", 7.4, GREY, 1.8, "right")
        size = fit(self.value, self.font, W - 2 * mx, 420, 40)
        c.setFillColor(INK); c.setFont(self.font, size)
        vw = pdfmetrics.stringWidth(self.value, self.font, size)
        base = H * 0.43
        c.drawString(mx - size * 0.02, base, self.value)
        if self.unit:
            spaced(c, mx + vw - 2, base + size * 0.66, self.unit, "Mono-B", 13, a, 1.5, "right")
        c.setStrokeColor(a); c.setLineWidth(2.2); c.line(mx, base - 16, mx + 50 * mm, base - 16)
        y = base - 40
        for ln in wrap_lines(self.caption, "Plex-I", 15, 120 * mm):
            c.setFillColor(INK); c.setFont("Plex-I", 15); c.drawString(mx, y, ln); y -= 21
        y = 46 * mm
        col_w = (W - 2 * mx) / len(self.notes)
        for i, (k, v) in enumerate(self.notes):
            x = mx + i * col_w
            spaced(c, x, y, k.upper(), "Mono", 6.4, a, 1.1)
            yy = y - 13
            for ln in wrap_lines(v, "Work", 8.4, col_w - 6 * mm):
                c.setFillColor(INK); c.setFont("Work", 8.4); c.drawString(x, yy, ln); yy -= 11.2


class Cover(FullPage):
    def __init__(self, toc=None):
        super().__init__(); self.toc = toc

    def paint(self, c):
        c.drawImage(str(PHOTOS / "couverture.jpg"), 0, 0, W, H)
        shade(c, "cover")
        mx = 18 * mm
        for x, y in ((mx, H - 12 * mm), (W - mx, H - 12 * mm), (mx, 12 * mm), (W - mx, 12 * mm)):
            crosshair(c, x, y, 3.5, CREAM, 0.45)
        spaced(c, mx + 7 * mm, H - 13.3 * mm, "TÉLÉMATIQUE · LICENCE 3 IA · UNH · 2026–2027", "Mono", 7, CREAM, 1.6)
        spaced(c, W - mx - 7 * mm, H - 13.3 * mm, "ÉDITION 01", "Mono", 7, CREAM, 1.6, "right")
        spaced(c, mx, H - 30 * mm, "DOSSIER DU PROJET", "Work-B", 8.5, CREAM, 3.2)
        spaced(c, mx, H - 36 * mm, "modem_G3", "Mono", 8.5, colors.HexColor("#E0B07A"), 1.2)
        c.setFillColor(CREAM); c.setFont("DMSerif", 150); c.drawString(mx - 4, 96 * mm, "Modem")
        c.setFillColor(colors.HexColor("#E0B07A")); c.setFont("Pinyon", 66); c.drawString(mx + 58 * mm, 74 * mm, "acoustique")
        c.setFillColor(CREAM); c.setFont("Plex-I", 12.5)
        y = 58 * mm
        for ln in wrap_lines("Comment un fichier traverse une pièce sans aucun réseau, porté par deux notes : "
                             "2 900 et 3 100 hertz.", "Plex-I", 12.5, 120 * mm):
            c.drawString(mx, y, ln); y -= 17
        c.setStrokeColor(CREAM); c.setLineWidth(0.4); c.line(mx, 30 * mm, W - mx, 30 * mm)
        spaced(c, mx, 24.5 * mm, "G3 · ADRESSE 0x13 · f0 2 900 Hz · f1 3 100 Hz · 300 BAUDS · fe 48 kHz · N = 64 o",
               "Mono", 6.8, CREAM, 0.9)
        spaced(c, mx, 19 * mm, "NDALA MWENZE VICTOIRE", "Mono-B", 7, CREAM, 1.4)
        spaced(c, W - mx, 19 * mm, "SIGNAL LENT", "Mono", 7, CREAM, 2, "right")


class BackCover(FullPage):
    def paint(self, c):
        c.setFillColor(INK); c.rect(0, 0, W, H, stroke=0, fill=1)
        mx = 18 * mm
        for x, y in ((mx, H - 12 * mm), (W - mx, H - 12 * mm), (mx, 12 * mm), (W - mx, 12 * mm)):
            crosshair(c, x, y, 3.5, GREY, 0.45)
        big = fit("0x29B1", "Shoulders", W - 2 * mx, 300)
        c.setFillColor(colors.HexColor("#2A2925")); c.setFont("Shoulders", big)
        c.drawCentredString(W / 2, H / 2 - big * 0.36, "0x29B1")
        c.setFillColor(CREAM); c.setFont("Pinyon", 40); c.drawCentredString(W / 2, H / 2 + 10, "Signal Lent")
        spaced(c, W / 2, H / 2 - 18, "CE QUI CIRCULE SANS ÊTRE VU MÉRITE D'ÊTRE REGARDÉ", "Mono", 7, GREY, 2, "center")
        spaced(c, W / 2, 20 * mm, "MODEM_G3 · GROUPE G3 · UNIVERSITÉ NOUVEAUX HORIZONS · LUBUMBASHI", "Mono", 6.6,
               GREY, 1.4, "center")


class MapPage(Flowable):
    """Carte générale sur page paysage."""

    def wrap(self, aw, ah):
        self.aw, self.ah = aw, ah; return aw, ah - 1

    def draw(self):
        c = self.canv
        iw, ih = ImageReader(str(FIG / "carte_projet.png")).getSize()
        h = self.ah - 22 * mm; w = h * iw / ih
        if w > self.aw:
            w = self.aw; h = w * ih / iw
        c.setFont("DMSerif", 24); c.setFillColor(INK); c.drawString(0, self.ah - 12 * mm, "La carte générale")
        spaced(c, self.aw, self.ah - 11 * mm, "TOUS LES FICHIERS · TOUTES LES DÉPENDANCES · TOUTES LES DONNÉES",
               "Mono", 6.8, acc(), 1.4, "right")
        c.drawImage(str(FIG / "carte_projet.png"), (self.aw - w) / 2, 0, w, h)


# ── pages courantes ─────────────────────────────────────────────────────
def page_deco(c, doc):
    c.saveState()
    pw, ph = c._pagesize
    c.setFillColor(PAPER); c.rect(0, 0, pw, ph, stroke=0, fill=1)
    rh, a = getattr(c, "_rh", ("", ACCENTS["terre"]))
    a = colors.HexColor(a)
    odd = doc.page % 2 == 1
    left, right = (M_IN, pw - M_OUT) if pw < ph else (18 * mm, pw - 18 * mm)
    spaced(c, left, ph - 14 * mm, f"MODEM_G3 — {rh.upper()}", "Mono", 6.4, GREY, 1.3)
    spaced(c, right, ph - 14 * mm, "SIGNAL LENT", "Mono", 6.4, a, 1.6, "right")
    c.setStrokeColor(RULE); c.setLineWidth(0.4); c.line(left, ph - 16.5 * mm, right, ph - 16.5 * mm)
    for x, y in ((left, ph - 21 * mm), (right, ph - 21 * mm), (left, 19 * mm), (right, 19 * mm)):
        crosshair(c, x, y, 3, RULE, 0.45)
    c.setFillColor(a); c.setFont("Shoulders", 21)
    if odd:
        c.drawRightString(right, 9.5 * mm, f"{doc.page:02d}")
        spaced(c, left, 10.5 * mm, "G3 · 0x13 · 2 900 / 3 100 Hz · 300 BAUDS", "Mono", 5.8, GREY, 1)
    else:
        c.drawString(left, 9.5 * mm, f"{doc.page:02d}")
        spaced(c, right, 10.5 * mm, "DOSSIER DU PROJET · ÉDITION 01", "Mono", 5.8, GREY, 1, "right")
    c.restoreState()


class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if hasattr(f, "_toc"):
            level, text, key = f._toc
            STATE["pages"][key] = self.page
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=min(level, 2), closed=level > 0)


def make_doc(path):
    doc = Doc(str(path), pagesize=A4, title="Modem acoustique — Dossier du projet modem_G3",
              author="Groupe G3 — UNH", subject="TP Télématique — Signal Lent, édition 01")
    full = PageTemplate("full", [Frame(0, 0, W, H, 0, 0, 0, 0, id="f")])
    odd_frame = Frame(M_IN, M_BOT, W - M_IN - M_OUT, H - M_TOP - M_BOT, 0, 0, 0, 0, id="c")
    content = PageTemplate("content", [odd_frame], onPage=page_deco)
    lw, lh = landscape(A4)
    pays = PageTemplate("paysage", [Frame(18 * mm, 16 * mm, lw - 36 * mm, lh - 36 * mm, 0, 0, 0, 0)],
                        onPage=page_deco, pagesize=landscape(A4))
    doc.addPageTemplates([full, content, pays])
    return doc


def full(flowable):
    story.extend([NextPageTemplate("full"), PageBreak(), flowable, NextPageTemplate("content")])


def new_page():
    story.append(PageBreak())
