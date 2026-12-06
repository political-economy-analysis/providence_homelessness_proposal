"""Slide image (16:9 PNG): every building on Providence's vacant-property list, on the
site's clean base map, with a QR code to the interactive map.

Reads the website's own data files (website/data/*.js), so it matches the dashboard.
Usage: python make_vacant_slide.py <output.png>
Needs: pip install pillow "qrcode[pil]"
"""
import json
import math
import os
import sys

import qrcode
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "website", "data")
OUT = sys.argv[1] if len(sys.argv) > 1 else "vacant-buildings-slide.png"
MAP_URL = "https://political-economy-analysis.github.io/providence_homelessness_proposal/property-map.html"

W, H, S = 1920, 1080, 2  # final size; drawn at S× then downsampled for smooth edges
NAVY, INK, MUTED, GOLD = "#1E2A39", "#2F3A4A", "#5B6474", "#CB9A18"
WATER, LAND, PVD = "#9EC5E6", "#E3E1DB", "#FFFFFF"
RES_USES = {"Single Family", "2-5 Family", "Residential Condo", "Apartments", "Combination"}


def load_js(name):
    s = open(os.path.join(DATA, name)).read()
    return json.loads(s[s.index("=") + 1:].strip().rstrip(";"))


prop = load_js("property_layers.js")
hoods = load_js("neighborhoods.js")
base = load_js("basemap.js")
vacant = prop["vacant"]
homes = [v for v in vacant if v.get("use") in RES_USES]
other = [v for v in vacant if v.get("use") not in RES_USES]
units = int(sum(v.get("units") or 0 for v in homes))


def font(size, bold=False):
    path = "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
    return ImageFont.truetype(path, size * S)


# ---- Map frame: left side of the slide, fitted to Providence ----
def rings(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return polys


pts = [p for f in hoods["features"] for poly in rings(f["geometry"]) for p in poly[0]]
lon0, lon1 = min(p[0] for p in pts), max(p[0] for p in pts)
lat0, lat1 = min(p[1] for p in pts), max(p[1] for p in pts)
kx = math.cos(math.radians((lat0 + lat1) / 2))  # simple local projection
MX, MY, MW, MH = 0, 0, 1060, H  # map area in final pixels
pad = 40
scale = min((MW - 2 * pad) / ((lon1 - lon0) * kx), (MH - 2 * pad) / (lat1 - lat0))
cx, cy = (lon0 + lon1) / 2, (lat0 + lat1) / 2


def xy(lon, lat):
    return ((MX + MW / 2 + (lon - cx) * kx * scale) * S, (MY + MH / 2 - (lat - cy) * scale) * S)


img = Image.new("RGB", (W * S, H * S), WATER)
d = ImageDraw.Draw(img)


def fill_geom(geom, color, outline=None, width=0):
    for poly in rings(geom):
        d.polygon([xy(*p) for p in poly[0]], fill=color)
        for hole in poly[1:]:
            d.polygon([xy(*p) for p in hole], fill=WATER)
        if outline:
            d.line([xy(*p) for p in poly[0]] + [xy(*poly[0][0])], fill=outline, width=width * S, joint="curve")


# Other towns muted; Providence drawn from the city's own neighborhood boundaries (more
# detailed than the Census outline): navy outline first, then white fill over it, so only
# the outer edge of the city keeps its navy line.
for f in base["towns"]["features"]:
    fill_geom(f["geometry"], LAND, "#C4C0B8", 1)
for f in hoods["features"]:
    for poly in rings(f["geometry"]):
        d.line([xy(*p) for p in poly[0]] + [xy(*poly[0][0])], fill=NAVY, width=6 * S, joint="curve")
for f in hoods["features"]:
    for poly in rings(f["geometry"]):
        d.polygon([xy(*p) for p in poly[0]], fill=PVD)
for f in base["water"]["features"]:
    for poly in rings(f["geometry"]):
        d.polygon([xy(*p) for p in poly[0]], fill=WATER)
for f in hoods["features"]:
    for poly in rings(f["geometry"]):
        d.line([xy(*p) for p in poly[0]] + [xy(*poly[0][0])], fill="#C3C8D1", width=1 * S)


def label_hoods():
    """Neighborhood names, drawn last with a white halo so dots don't hide them."""
    lab = font(13, True)
    for f in hoods["features"]:
        poly = rings(f["geometry"])[0][0]
        a = sx = sy = 0
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            k = x0 * y1 - x1 * y0
            a += k; sx += (x0 + x1) * k; sy += (y0 + y1) * k
        if a:
            px, py = xy(sx / (3 * a), sy / (3 * a))
            name = f["properties"]["neighborhood"]
            tw = d.textlength(name, font=lab)
            d.text((px - tw / 2, py - 8 * S), name, fill="#6B7383", font=lab, stroke_width=3 * S, stroke_fill="#FFFFFF")


def dot(v, r, color, ring):
    x, y = xy(v["lon"], v["lat"])
    d.ellipse([x - (r + 1.2) * S, y - (r + 1.2) * S, x + (r + 1.2) * S, y + (r + 1.2) * S], fill=ring)
    d.ellipse([x - r * S, y - r * S, x + r * S, y + r * S], fill=color)


for v in other:
    dot(v, 3.2, "#8C8C8C", "#FFFFFF")
for v in homes:
    dot(v, 3.6, "#000000", "#FFFFFF")
label_hoods()

# ---- Right column: title, numbers, legend, QR ----
RX = 1110
d.rectangle([MW * S, 0, W * S, H * S], fill="#FFFFFF")
d.rectangle([MW * S, 0, MW * S + 6 * S, H * S], fill=GOLD)
y = 70
d.text((RX * S, y * S), "HOMELESSNESS IN PROVIDENCE", fill=GOLD, font=font(20, True)); y += 44
for line in ["Providence's vacant", "buildings"]:
    d.text((RX * S, y * S), line, fill=NAVY, font=font(54, True)); y += 64
y += 18
d.text((RX * S, y * S), "Empty buildings that a vacancy tax could charge,", fill=INK, font=font(24)); y += 34
d.text((RX * S, y * S), "and owners could rent to the city for people", fill=INK, font=font(24)); y += 34
d.text((RX * S, y * S), "leaving shelters.", fill=INK, font=font(24)); y += 62

stats = [(f"{len(vacant):,}", "properties on the city's\nvacant-property list"),
         (f"{len(homes):,}", f"are homes, with about\n{units:,} housing units")]
sx = RX
for big, small in stats:
    d.text((sx * S, y * S), big, fill=NAVY, font=font(56, True))
    d.multiline_text((sx * S, (y + 68) * S), small, fill=INK, font=font(20), spacing=6 * S)
    sx += 330
y += 150

for r, color, text in [(7, "#000000", "Vacant home (residential)"), (6, "#8C8C8C", "Other vacant building")]:
    cx_, cy_ = (RX + 10) * S, (y + 13) * S
    d.ellipse([cx_ - (r + 2) * S, cy_ - (r + 2) * S, cx_ + (r + 2) * S, cy_ + (r + 2) * S], fill="#FFFFFF", outline="#BBBBBB")
    d.ellipse([cx_ - r * S, cy_ - r * S, cx_ + r * S, cy_ + r * S], fill=color)
    d.text(((RX + 32) * S, y * S), text, fill=INK, font=font(21)); y += 38

# QR code at the bottom of the column
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=1)
q.add_data(MAP_URL); q.make(fit=True)
qr = q.make_image(fill_color=NAVY, back_color="white").convert("RGB")
QS = 210
qr = qr.resize((QS * S, QS * S), Image.NEAREST)
qy = H - QS - 90
img.paste(qr, (RX * S, qy * S))
d.text(((RX + QS + 28) * S, (qy + 40) * S), "Explore the full map", fill=NAVY, font=font(30, True))
d.multiline_text(((RX + QS + 28) * S, (qy + 84) * S),
                 "Scan for the interactive map:\nshelters, vacant homes, city housing\nand the vacancy tax calculator.",
                 fill=INK, font=font(20), spacing=8 * S)
d.text((RX * S, (H - 52) * S),
       "Source: City of Providence vacant-property list (2023) and 2026 tax roll; base map U.S. Census Bureau.",
       fill=MUTED, font=font(15))

img = img.resize((W, H), Image.LANCZOS)
img.save(OUT)
print(f"{OUT}: {len(vacant)} vacant ({len(homes)} homes, {units} units; {len(other)} other)")
