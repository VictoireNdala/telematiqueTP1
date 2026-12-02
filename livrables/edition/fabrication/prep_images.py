"""Télécharge et étalonne les photographies des ouvertures (même « tirage » pour toutes)."""
import io, json, pathlib, time, urllib.request
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = pathlib.Path(__file__).parent
RAW = HERE / "photos_brutes"; RAW.mkdir(exist_ok=True)
OUT = HERE / "photos"; OUT.mkdir(exist_ok=True)
UA = "claude-code-assets/1.0"
INDEX = {**json.loads((HERE / "candidats/index1.json").read_text(encoding="utf-8")),
         **json.loads((HERE / "candidats/index.json").read_text(encoding="utf-8"))}

# clé : (candidat, foyer horizontal 0..1, étalonnage, mode)
SPEC = {
    "couverture": ("projet#1", 0.50, "bw", "crop"),
    "ch1": ("couverture#4", 0.50, "warm", "crop"),
    "ch2": ("carte#0", 0.52, "mute", "crop"),
    "ch3": ("architecture#0", 0.40, "bw", "crop"),
    "ch4": ("module1#5", 0.50, "warm", "crop"),
    "crc": ("crc#0", 0.50, "warm", "crop"),
    "source": ("source#1", 0.62, "mute", "crop"),
    "trame": ("trame#5", 0.50, "paper", "band"),
    "ch5": ("module2#1", 0.58, "bw", "crop"),
    "fsk": ("fsk#3", 0.50, "cool", "crop"),
    "emettre": ("emettre#2", 0.47, "green", "crop"),
    "recevoir": ("recevoir#3", 0.50, "mute", "crop"),
    "teb": ("teb#0", 0.58, "cool", "crop"),
    "ch6": ("module3#0", 0.50, "mute", "crop"),
    "arq": ("arq#5", 0.56, "cool", "crop"),
    "canal": ("canal#0", 0.50, "mute", "crop"),
    "ch7": ("essais#5", 0.50, "green", "crop"),
    "ch8": ("mace#5", 0.46, "bw", "crop"),
    "ch9": ("limites#3", 0.60, "mute", "crop"),
    "ch10": ("commandes#2", 0.50, "cool", "crop"),
    "ch11": ("oral#0", 0.40, "bw", "crop"),
    "ch12": ("glossaire#4", 0.50, "warm", "crop"),
}
W, H = 1750, 2475  # A4, ~212 dpi


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def grade(im, mode):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    if mode == "bw":
        a = np.stack([lum] * 3, -1)
        a = a * np.array([1.0, 0.975, 0.93])           # noir et blanc légèrement chaud
    else:
        sat = {"mute": 0.72, "warm": 0.85, "cool": 0.7, "green": 0.9, "paper": 0.4}[mode]
        a = lum[..., None] + (a - lum[..., None]) * sat
        tint = {"mute": [1.02, 1.0, 0.96], "warm": [1.05, 1.0, 0.92], "cool": [0.97, 1.0, 1.03],
                "green": [0.98, 1.02, 0.95], "paper": [1.04, 1.0, 0.9]}[mode]
        a = a * np.array(tint)
    a = 0.035 + a * 0.93                                # noirs relevés, blancs adoucis (tirage)
    a = np.clip(a, 0, 1) ** 1.04
    return a


def vignette(a, strength=0.55, top=0.30, bottom=0.42):
    h, w = a.shape[:2]
    y = np.linspace(0, 1, h)[:, None]
    shade = 1 - strength * (np.clip((top - y) / top, 0, 1) ** 1.6 + np.clip((y - (1 - bottom)) / bottom, 0, 1) ** 1.4)
    xx = np.linspace(-1, 1, w)[None, :]
    yy = np.linspace(-1, 1, h)[:, None]
    shade = shade * (1 - 0.18 * np.clip(xx ** 2 + yy ** 2 - 0.5, 0, 1))
    return a * shade[..., None]


def grain(a, amount=0.035, seed=7):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, a.shape[:2]).astype(np.float32)
    n = np.asarray(Image.fromarray(((n + 0.5) * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))) / 255 - 0.5
    return np.clip(a + n[..., None], 0, 1)


def crop_portrait(im, fx):
    w, h = im.size
    target = W / H
    if w / h > target:
        nw = int(h * target)
        x0 = int(min(max(fx * w - nw / 2, 0), w - nw))
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / target)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((W, H), Image.LANCZOS)


credits = {}
for key, (cand, fx, mode, layout) in SPEC.items():
    meta = INDEX[cand]
    raw = RAW / f"{key}.jpg"
    if not raw.exists():
        raw.write_bytes(fetch(meta["url"])); time.sleep(0.5)
    im = Image.open(raw); im.draft("RGB", (W * 2, H * 2)); im = im.convert("RGB")
    if layout == "crop":
        im = crop_portrait(im, fx)
        a = grain(vignette(grade(im, mode)))
    else:
        ratio = W / im.width
        im = im.resize((W, int(im.height * ratio)), Image.LANCZOS)
        a = grain(grade(im, mode), 0.02)
    Image.fromarray((a * 255).astype(np.uint8)).save(OUT / f"{key}.jpg", quality=86, optimize=True, progressive=True)
    credits[key] = {k: meta[k] for k in ("title", "creator", "license", "landing", "source")}
    print(f"{key:11s} {meta['w']}x{meta['h']} -> {im.size} {mode} | {meta['license']} | {meta['creator']}")
(OUT / "credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=1), encoding="utf-8")
