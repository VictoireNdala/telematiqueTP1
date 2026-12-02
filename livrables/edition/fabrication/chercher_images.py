"""Recherche des photos CC0 / domaine public (Openverse) par thème et fabrique des planches-contact."""
import io, json, pathlib, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).parent
OUT = HERE / "candidats"; OUT.mkdir(exist_ok=True)
UA = "claude-code-assets/1.0"
THEMES = json.loads((HERE / "themes.json").read_text(encoding="utf-8"))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 18)


def get(url, binary=False):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(15 * (attempt + 1)); continue
            raise
    raise RuntimeError("limite de requêtes")


index = {}
for key, query in THEMES.items():
    params = {"q": query, "license": "cc0,pdm", "size": "large", "page_size": 6, "mature": "false"}
    try:
        res = get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(params))["results"]
    except Exception as e:
        print(key, "ERREUR", e); continue
    tiles = []
    for i, r in enumerate(res):
        try:
            im = Image.open(io.BytesIO(get(r["thumbnail"], binary=True))).convert("RGB")
        except Exception:
            continue
        tiles.append((i, im, r))
        index[f"{key}#{i}"] = {"id": r["id"], "title": r["title"], "creator": r.get("creator"),
                               "license": r["license"], "w": r.get("width"), "h": r.get("height"),
                               "url": r["url"], "landing": r.get("foreign_landing_url"), "source": r.get("source")}
        time.sleep(0.4)
    sheet = Image.new("RGB", (6 * 300, 330), "white")
    for i, im, r in tiles:
        im.thumbnail((290, 290))
        sheet.paste(im, (i * 300 + 5, 35))
        ImageDraw.Draw(sheet).text((i * 300 + 6, 6), f"{i}  {r.get('width')}x{r.get('height')}", fill="#c53030", font=FONT)
    sheet.save(OUT / f"{key}.jpg", quality=85)
    print(key, len(tiles), "candidats")
(OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
