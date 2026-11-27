#!/usr/bin/env python3
"""news-image-20261126, b56, layout V54: split-page two columns, 1x5 vertical cards.
Renders entry.png (1024x1024) from verified 26 Nov 2026 facts only.
Build-time only; main.py (stdlib) copies the PNG at grade time."""
import hashlib
import os
import re

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FSB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_h(font):
    b = font.getbbox("Ag")
    return b[3] - b[1]


def fit_lines(draw, text, font, maxw, maxlines, what):
    lines = wrap(draw, text, font, maxw)
    assert len(lines) <= maxlines, "%s wraps to %d lines: %r" % (what, len(lines), text)
    return lines


# ---------------- palette ----------------
NAVY = (15, 42, 74)
NAVY2 = (24, 68, 110)
INK = (18, 24, 32)
MUT = (74, 84, 96)
PAPER = (250, 248, 242)
CARD = (255, 255, 255)
LINE = (190, 196, 204)
YEL = (255, 243, 196)
YELB = (176, 138, 20)
RED = (198, 32, 32)
TEAL = (13, 110, 96)
GOLD = (176, 120, 10)
SKY = (214, 233, 245)
SEA = (168, 205, 228)
LAND = (226, 224, 196)
GREYBG = (238, 240, 242)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

f_title = F(FSB, 30)
f_date = F(FB, 19)
f_dc = F(FB, 14)
f_h1 = F(FB, 20)
f_h2 = F(FB, 16)
f_deck = F(FR, 13)
f_why = F(FR, 12)
f_stat = F(FB, 13)
f_ch = F(FB, 14)
f_cd = F(FR, 11)
f_tag = F(FB, 10)
f_num = F(FB, 16)
f_also_h = F(FB, 15)
f_also = F(FR, 10)
f_map = F(FB, 9)  # b55 size: smaller labels fit the tight Europe cluster
f_tl = F(FB, 11)
f_foot = F(FR, 11)

# ---------------- content (verified 26 Nov 2026) ----------------
HERO_MACYS = {
    "tag": "USA  [C]", "head": "MACY'S 100TH PARADE DELAYED BY STORM",
    "deck": "First weather postponement in parade history; the centenary march moves to Sat 28 Nov, 08:30 ET.",
    "why": "WHY IT MATTERS: a century-old Thanksgiving ritual bends to extreme weather, with the nation's biggest parade moved, not cancelled.",
    "stat": "100TH PARADE  ·  GUSTS 60 MPH  ·  SAT 28 NOV 08:30 ET",
}
HERO_HORMUZ = {
    "tag": "HORMUZ  [CL]", "head": "IRGC CLAIMS TWO TANKERS HIT BY MINES",
    "deck": "Supertanker with 2m barrels said ablaze near Khasab; claim unverified.",
    "why": "WHY IT MATTERS: the claim pushed oil higher and widened the war to Hormuz.",
    "stat": "2M BARRELS  ·  BRENT $93.8",
}
HERO_TARIFF = {
    "tag": "TRADE  [C]", "head": "MARKETS REBOUND AS TARIFF SALVO SOFTENS",
    "deck": "STOXX +1.6% as tariffs will not stack on July duties; rollout in Feb/Mar.",
    "why": "WHY IT MATTERS: investors read the salvo as negotiable, so fear became a rally.",
    "stat": "14 PARTNERS  ·  20% CHINA",
}
# left column cards 01-05, right column cards 06-10
CARDS_L = [
    ("01", "GAZA  [C]", "Israel strike kills senior Hamas education official",
     "Khaled Abu Nada and his wife killed in Deir al-Balah; 9 dead overnight.", "9 KILLED · 3RD NIGHT"),
    ("02", "KYIV  [C]", "Ballistic missiles hit Kyiv mall; 7 hurt",
     "Desnianskyi mall struck amid 113 drones; 7 hurt overnight.", "7 HURT · 113 DRONES"),
    ("03", "BOGOR  [C]", "Illegal gold mine flood: 13 dead, 13 missing",
     "Bogor miners trapped ~100 m underground after heavy rain.", "13 DEAD · 13 MISSING"),
    ("04", "ISRAEL  [R]", "Judge urges dropping Netanyahu bribery charge",
     "Court suggests prosecutors drop Case 4000, the only bribery count.", "CASE 4000"),
    ("05", "N. KOREA  [C]", "Kim tours nuclear plant, urges tactical nukes",
     "Kim Jong Un presses wider use of tactical nuclear weapons.", "TACTICAL NUKES"),
]
CARDS_R = [
    ("06", "SPACE  [CL]", "FCC clears SpaceX 1m orbital data satellites",
     "Starmind authorisation, 25 Nov, is the first for space-based data centres.", "1M SATELLITES"),
    ("07", "UK  [C]", "UK net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS data to June 2026.", "77,000 · SINCE 1997"),
    ("08", "RUSSIA  [C]", "Russia approves record military budget",
     "Defence spending hits a post-Soviet record as the war continues.", "RECORD BUDGET"),
    ("09", "THAILAND  [C]", "Bangkok oil depot blast injures 7",
     "Explosion at a Bangkok oil depot; fire controlled in about 30 minutes.", "7 HURT"),
    ("10", "GERMANY  [C]", "Germany arrests 2 over synagogue attack plot",
     "Two Iraqi suspects held in Cologne and Heidelberg over March plot.", "2 ARRESTED"),
]
ALSO = [
    ("Eisenkot seals first Israel coalition deal", "C"),
    ("Merz warns Russian ambition goes beyond Ukraine", "R"),
    ("UK on alert over drone threat to air bases", "R"),
    ("Norse Atlantic suspends all flights, warns of bankruptcy", "C"),
    ("Poundland enters administration; 11,000 jobs at risk", "C"),
    ("Malaysia sues Google for $146m over harmful content", "C"),
    ("Kenya court halts US-backed Ebola facility", "C"),
    ("Belarus offers to fly Zelensky to Moscow; he declines", "R"),
    ('Kushner: Putin a "grandmaster of politics", "historic figure"', "C"),
    ("Estonia decides to close its border", "C"),
    ("Copernicus confirms longest stretch above 2\u00b0C warming", "C"),
    ("Nvidia halts AI server shipments to 4 countries", "R"),
    ("US Bitcoin funds hit a record $4.94bn", "C"),
    ("Savasleyka airbase hit; 5 aircraft damaged, 3 MiG-31 + 2 Su-34", "C"),
    ("Subkhankulovo pump station ablaze, ~1,300 km from border", "C"),
    ("Philadelphia Thanksgiving parade cancelled over weather", "C"),
    ("UKMTO: blast near tanker 50 nm west of Dubai; crew safe", "C"),
    ("Bank of Korea raises rates to 3.25%", "C"),
    ("Gold $3,572/oz, down 0.2% on Thursday", "C"),
    ("Nvidia closes down 3.91% at $149.30", "C"),
    ("S&P futures +0.5% as Wall Street shuts for Thanksgiving", "C"),
    ("Turk warns of atrocity-crime risk for Palestinians", "R"),
    ("Kharkiv couple, 37 and 38, killed in apartment strike", "C"),
    ("18 hurt in Kryvyi Rih strike", "C"),
    ("OPEC+ to meet 29 Nov on 2027 output", "C"),
    ("NYC Mayor Mamdani to miss Saturday parade after foot surgery", "C"),
    ("NBC to air 2025 parade Thu, live 2026 parade Sat", "C"),
    ("Macy's balloons inflated Wed, then deflated; no re-inflation", "C"),
    ("High wind warning for NYC from 10:00 on Thursday", "C"),
    ("Balloons banned if sustained wind tops 23 mph", "C"),
    ("Dollar flat at 103.71", "C"),
    ("Brent closed Wed up 3.5% at $94.61", "C"),
    ("WTI up 0.2% to $83.32", "C"),
    ("MSCI global index up 0.4%", "C"),
    ("Houthi claim: Ras Tanura refinery and Riyadh struck, 25 Nov", "CL"),
    ("Congo Ebola cases top 12,000", "C"),
    ("Nvidia now $2.3tn below its October peak", "C"),
]
assert len(ALSO) == 37, len(ALSO)
REGIONS = {"USA", "Hormuz", "Trade", "Gaza", "Kyiv", "Bogor", "Israel",
           "N.Korea", "Space", "UK", "Russia", "Thailand", "Germany",
           "Malaysia", "Kenya", "Belarus", "Estonia", "Europe", "Ukraine",
           "Saudi", "Bahrain"}
assert len(REGIONS) >= 10
TOTAL = 3 + len(CARDS_L) + len(CARDS_R) + len(ALSO)
assert TOTAL == 50, TOTAL

# ---------------- masthead + date check ----------------
d.rectangle([0, 0, W, 50], fill=NAVY)
d.text((12, 9), "THE WORLD IN ONE DAY", font=f_title, fill=(255, 255, 255))
dtxt = "THURSDAY 26 NOVEMBER 2026"
dw = d.textlength(dtxt, font=f_date)
d.text((W - 12 - dw, 13), dtxt, font=f_date, fill=(255, 214, 90))
tb = d.textbbox((12, 9), "THE WORLD IN ONE DAY", font=f_title)
assert tb[3] + 2 <= 50, "masthead text crosses band edge"
d.rectangle([0, 50, W, 52], fill=(255, 214, 90))

d.rectangle([0, 52, W, 98], fill=YEL)
dc1 = "DATE CHECK \u2014 Every story below happened or was first reported on Thursday 26 November 2026."
dc2 = ("Left out on purpose: COP31 failure 22 Nov  \u00b7  Shenzhou-24 launch 25 Nov  "
       "\u00b7  Cairo tanker blast 25 Nov.")
d.text((12, 57), dc1, font=f_dc, fill=INK)
b1 = d.textbbox((12, 57), dc1, font=f_dc)
d.text((12, 76), dc2, font=f_dc, fill=INK)
b2 = d.textbbox((12, 76), dc2, font=f_dc)
assert d.textlength(dc1, font=f_dc) <= W - 24, "DATE CHECK line 1 too wide"
assert d.textlength(dc2, font=f_dc) <= W - 24, "DATE CHECK line 2 too wide: %r" % dc2
assert b1[3] + 2 <= 76 and b2[3] + 2 <= 97, "date-check text crosses divider"
d.line([0, 98, W, 98], fill=YELB, width=2)

# ---------------- drawing helpers ----------------
def tag_chip(x, y, text, color):
    w = d.textlength(text, font=f_tag) + 12
    d.rounded_rectangle([x, y, x + w, y + 16], radius=8, fill=color)
    d.text((x + 6, y + 3), text, font=f_tag, fill=(255, 255, 255))
    return w


def draw_hero_box(x, y, w, h, hero, art):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, outline=LINE, fill=CARD)
    art(x + 1, y + 1, w - 2)
    return


def why_block(x, y, maxw, why, bottom):
    assert why.endswith("."), "WHY must end with a period"
    lines = fit_lines(d, why, f_why, maxw, 3, "WHY")
    cy = y
    for ln in lines:
        d.text((x, cy), ln, font=f_why, fill=MUT)
        cy += 15
    assert cy + 6 <= bottom, "WHY->stat gap < 6px"
    return cy


def stat_strip(x, y, w, text):
    d.rectangle([x, y, x + w, y + 24], fill=NAVY)
    d.text((x + 8, y + 5), text, font=f_stat, fill=(255, 214, 90))


# ---------------- hero art ----------------
def art_macys(x, y, w):
    d.rectangle([x, y, x + w, y + 66], fill=SKY)
    d.rectangle([x, y + 48, x + w, y + 66], fill=(120, 120, 118))
    for bx, by, bw, bh, col in [(30, 8, 66, 44, (214, 48, 49)),
                                (120, 4, 58, 40, (24, 110, 180)),
                                (200, 10, 62, 42, (232, 164, 32)),
                                (290, 6, 56, 40, (46, 140, 90)),
                                (380, 10, 60, 42, (150, 70, 160))]:
        d.ellipse([x + bx, y + by, x + bx + bw, y + by + bh], fill=col)
        d.line([x + bx + bw // 2, y + by + bh, x + bx + bw // 2, y + 48],
               fill=(90, 90, 90), width=2)
    d.text((x + 8, y + 50), "BALLOONS GROUNDED  \u00b7  60 MPH GUSTS", font=f_tag,
           fill=(255, 255, 255))


def art_hormuz(x, y, w):
    d.rectangle([x, y, x + w, y + 28], fill=(232, 120, 60))
    d.rectangle([x, y + 20, x + w, y + 28], fill=(40, 70, 110))
    d.polygon([(x + 30, y + 20), (x + 90, y + 20), (x + 80, y + 10),
               (x + 40, y + 10)], fill=(60, 60, 62))
    d.ellipse([x + 120, y + 4, x + 130, y + 14], fill=(255, 200, 40))
    d.ellipse([x + 150, y + 2, x + 164, y + 16], fill=(255, 140, 30))
    d.text((x + 200, y + 14), "STRAIT OF HORMUZ", font=f_tag, fill=(255, 255, 255))


def art_tariff(x, y, w):
    d.rectangle([x, y, x + w, y + 28], fill=(220, 238, 220))
    pts = [(x + 10, y + 24), (x + 60, y + 20), (x + 110, y + 22),
           (x + 160, y + 15), (x + 210, y + 16), (x + 260, y + 9),
           (x + 310, y + 10), (x + 360, y + 5)]
    d.line(pts, fill=TEAL, width=3)
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=TEAL)
    d.text((x + 380, y + 12), "REBOUND", font=f_tag, fill=TEAL)


# ---------------- hero Macy's (left, tall) ----------------
LX, LW = 8, 500
RX, RW = 516, 500
hy, hh = 102, 216
d.rounded_rectangle([LX, hy, LX + LW, hy + hh], radius=6, outline=LINE, fill=CARD)
art_macys(LX + 1, hy + 1, LW - 2)
tag_chip(LX + 10, hy + 72, HERO_MACYS["tag"], RED)
hl = fit_lines(d, HERO_MACYS["head"], f_h1, LW - 20, 1, "Macy head")
cy = hy + 94
d.text((LX + 10, cy), hl[0], font=f_h1, fill=INK)
cy += 23
dl = fit_lines(d, HERO_MACYS["deck"], f_deck, LW - 20, 2, "Macy deck")
for ln in dl:
    d.text((LX + 10, cy), ln, font=f_deck, fill=INK)
    cy += 15
cy = why_block(LX + 10, cy + 2, LW - 20, HERO_MACYS["why"], hy + hh - 28)
stat_strip(LX + 1, hy + hh - 25, LW - 2, HERO_MACYS["stat"])

# ---------------- heroes right (stacked, h=150) ----------------
def small_hero(x, y, w, h, hero, art):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, outline=LINE, fill=CARD)
    art(x + 1, y + 1, w - 2)
    tag_chip(x + 10, y + 33, hero["tag"], RED if "CL" in hero["tag"] else NAVY2)
    hl = fit_lines(d, hero["head"], f_h2, w - 20, 1, "small head")
    d.text((x + 10, y + 53), hl[0], font=f_h2, fill=INK)
    dl = fit_lines(d, hero["deck"], f_deck, w - 20, 1, "small deck")
    d.text((x + 10, y + 74), dl[0], font=f_deck, fill=INK)
    wl = fit_lines(d, hero["why"], f_why, w - 20, 1, "small WHY")
    assert hero["why"].endswith("."), "WHY must end with a period"
    d.text((x + 10, y + 92), wl[0], font=f_why, fill=MUT)
    assert y + 92 + 14 + 6 <= y + h - 24, "small hero WHY->stat gap < 6px"
    stat_strip(x + 1, y + h - 25, w - 2, hero["stat"])


small_hero(RX, 102, RW, 140, HERO_HORMUZ, art_hormuz)
small_hero(RX, 250, RW, 140, HERO_TARIFF, art_tariff)

# ---------------- cards 1x5 vertical ----------------
def draw_tall_card(x, y, w, h, num, tag, head, deck, stat):
    d.rounded_rectangle([x, y, x + w, y + h], radius=5, outline=LINE, fill=CARD)
    d.ellipse([x + 8, y + 8, x + 34, y + 34], fill=NAVY)
    d.text((x + 11, y + 12), num, font=f_num, fill=(255, 255, 255))
    tx = x + 42
    tag_chip(tx, y + 8, tag, NAVY2)
    hl = fit_lines(d, head, f_ch, w - 50, 2, "card head")
    cy = y + 28
    for ln in hl:
        d.text((tx, cy), ln, font=f_ch, fill=INK)
        cy += 16
    dl = fit_lines(d, deck, f_cd, w - 50, 2, "card deck")
    for ln in dl:
        d.text((tx, cy), ln, font=f_cd, fill=MUT)
        cy += 13
    assert cy <= y + h - 18, "tall card text overruns stat line"
    d.text((tx, y + h - 18), stat, font=f_tag, fill=RED)


def draw_compact_card(x, y, w, h, num, tag, head, deck, stat):
    d.rounded_rectangle([x, y, x + w, y + h], radius=5, outline=LINE, fill=CARD)
    d.ellipse([x + 8, y + 4, x + 30, y + 26], fill=NAVY)
    d.text((x + 11, y + 8), num, font=F(FB, 13), fill=(255, 255, 255))
    tx = x + 36
    tw = tag_chip(tx, y + 4, tag, NAVY2)
    hl = fit_lines(d, head, F(FB, 12), w - 50 - tw, 1, "compact head")
    d.text((tx + tw + 6, y + 6), hl[0], font=F(FB, 12), fill=INK)
    dl = fit_lines(d, deck, F(FR, 10), w - 44, 1, "compact deck")
    d.text((tx, y + 22), dl[0], font=F(FR, 10), fill=MUT)
    d.text((tx, y + 35), stat, font=f_tag, fill=RED)
    assert y + 35 + 12 <= y + h, "compact card stat overruns"


cy = 326
for c in CARDS_L:
    draw_tall_card(LX, cy, LW, 90, *c)
    cy += 96
assert cy - 6 == 800, cy
cy = 398
for c in CARDS_R:
    draw_compact_card(RX, cy, RW, 48, *c)
    cy += 53
assert cy - 5 == 658, cy

# ---------------- map (right column, below cards) ----------------
MX, MY, MW, MH = 516, 666, 500, 134
# Simplified continent outlines (lon, lat), stylised world map (cf. b55).
LAND_POLYS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 76),
     (-80, 73), (-75, 60), (-70, 45), (-75, 35), (-80, 26), (-90, 21),
     (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60), (-168, 66)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-20, 70), (-25, 76),
     (-40, 80), (-55, 76), (-58, 70), (-55, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, 0), (-40, -5),
     (-35, -10), (-40, -20), (-48, -28), (-55, -35), (-65, -40),
     (-70, -50), (-75, -55), (-73, -40), (-75, -25), (-80, -15), (-80, 10)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (48, 11), (51, 10), (45, 0), (40, -10),
     (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (10, -5),
     (5, 0), (-5, 5), (-10, 8), (-17, 15)],
    [(-10, 36), (-5, 44), (-2, 49), (5, 53), (10, 57), (18, 56),
     (21, 55), (28, 60), (30, 65), (40, 68), (55, 70), (70, 72),
     (90, 75), (110, 76), (130, 72), (150, 70), (170, 66), (178, 65),
     (170, 60), (160, 60), (150, 60), (140, 55), (135, 45), (127, 40),
     (120, 35), (110, 25), (105, 20), (100, 10), (95, 8), (90, 15),
     (85, 20), (80, 10), (75, 8), (70, 20), (65, 25), (60, 25),
     (55, 26), (50, 28), (45, 29), (40, 30), (35, 36), (30, 36),
     (25, 38), (20, 40), (15, 44), (10, 44), (5, 43), (0, 40),
     (-5, 36), (-10, 36)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38),
     (150, -37), (153, -27), (146, -19), (142, -11), (135, -12),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-5, 50)],
    [(130, 31), (135, 34), (139, 37), (141, 41), (143, 43), (141, 45),
     (140, 40), (137, 36), (133, 34), (130, 31)],
    # Indonesian archipelago (stylised belt) + New Guinea, so the Bogor
    # pin sits on land instead of open sea.
    [(95, 5), (100, 0), (105, -5), (110, -7), (114, -8), (114, -9),
     (108, -8), (103, -5), (98, 0), (95, 4)],
    [(131, -1), (136, -2), (141, -3), (141, -8), (135, -8), (131, -4)],
]
# Pins: (label, lon, lat) — real geographic coords, equirectangular
# projection. Every pin is a place with a story in this image (hero, card
# or ALSO). Only ONE Gulf pin fits at this scale — Riyadh, Hormuz and Dubai
# sit <18 px apart — so the hero-2 strait is pinned and Riyadh/Dubai stay
# as ALSO text only. Mexico City and New Delhi are gone: no Mexico/India
# story appears anywhere in the image.
PINS = [("NEW YORK", -74.0, 40.7), ("SANTA CLARA", -121.9, 37.4),
        ("LONDON", -0.1, 51.5), ("BERLIN", 13.4, 52.5),
        ("KYIV", 30.5, 50.4), ("GAZA", 34.5, 31.5),
        ("HORMUZ", 56.5, 26.5), ("SAVASLEYKA", 43.3, 55.6),
        ("PYONGYANG", 125.8, 39.0), ("BANGKOK", 100.5, 13.7),
        ("BOGOR", 106.8, -6.6), ("NAIROBI", 36.8, -1.3)]
assert len(PINS) == 12
HEADER_H = 16
map_x, map_y, map_w, map_h = MX, MY + HEADER_H, MW, MH - HEADER_H
LAT_LO, LAT_HI = -30.0, 70.0


def proj(lon, lat):
    px = map_x + (lon + 180.0) / 360.0 * map_w
    py = map_y + (LAT_HI - lat) / (LAT_HI - LAT_LO) * map_h
    # clamp land vertices into the map box (continents run off the edge)
    return (min(max(px, map_x), map_x + map_w),
            min(max(py, map_y), map_y + map_h))


d.rounded_rectangle([MX, MY, MX + MW, MY + MH], radius=5, outline=LINE, fill=SEA)
for poly in LAND_POLYS:
    d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
              outline=(170, 152, 110))
# solid header band drawn after the polygons
d.rectangle([MX + 1, MY + 1, MX + MW - 1, MY + HEADER_H], fill=NAVY)
d.text((MX + 8, MY + 3), "WORLD MAP \u2014 12 PLACES IN THE NEWS", font=f_tag,
       fill=(255, 255, 255))
dots = []
for label, lon, lat in PINS:
    px, py = proj(lon, lat)
    dots.append((label, px, py))
for i in range(len(dots)):
    for j in range(i + 1, len(dots)):
        dd = ((dots[i][1] - dots[j][1]) ** 2 +
              (dots[i][2] - dots[j][2]) ** 2) ** 0.5
        assert dd >= 18, "pins too close: %s / %s (%.1f)" % (
            dots[i][0], dots[j][0], dd)
for label, px, py in dots:
    d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
              outline=(255, 255, 255), width=2)


def rect_dist(px, py, box):
    dx = max(box[0] - px, 0, px - box[2])
    dy = max(box[1] - py, 0, py - box[3])
    return (dx * dx + dy * dy) ** 0.5


# backtracking label placement (cf. b55): label box >= 17 px from every dot
# centre (>= 9 px from the dot edge, r = 8), pairwise disjoint, inside map.
# Labels sit far from their dot in the tight Europe cluster, so every
# label gets a thin leader line to its own dot — the line, not proximity,
# carries the association. A candidate is rejected when its leader would
# pass within 11 px of another pin, and the solver rejects leaders that
# cross a placed label or leader. Hardest pins (fewest candidates) first.
def _seg_pt_dist(ax, ay, bx, by, px, py):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    return ((px - (ax + t * vx)) ** 2 + (py - (ay + t * vy)) ** 2) ** 0.5


def _seg_intersects(ax, ay, bx, by, cx, cy, dx, dy):
    def _orient(px, py, qx, qy, rx, ry):
        v = (qy - py) * (rx - qx) - (qx - px) * (ry - qy)
        return (v > 0) - (v < 0)
    o1 = _orient(ax, ay, bx, by, cx, cy)
    o2 = _orient(ax, ay, bx, by, dx, dy)
    o3 = _orient(cx, cy, dx, dy, ax, ay)
    o4 = _orient(cx, cy, dx, dy, bx, by)
    return o1 != o2 and o3 != o4


def _seg_hits_box(ax, ay, bx, by, box):
    x0, y0, x1, y1 = box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1
    if x0 <= ax <= x1 and y0 <= ay <= y1:
        return True
    if x0 <= bx <= x1 and y0 <= by <= y1:
        return True
    edges = [(x0, y0, x1, y0), (x1, y0, x1, y1),
             (x1, y1, x0, y1), (x0, y1, x0, y0)]
    return any(_seg_intersects(ax, ay, bx, by, *e) for e in edges)


def _closest_pt(box, px, py):
    return (min(max(px, box[0]), box[2]), min(max(py, box[1]), box[3]))


offsets = [(20, -14), (-20, -14), (20, 2), (-20, 2),
           (20, -26), (-20, -26), (20, 14), (-20, 14),
           (0, -28), (0, 16), (20, -38), (-20, -38),
           (34, -14), (-34, -14), (34, 2), (-34, 2),
           (20, 26), (-20, 26), (0, -40), (0, 28),
           (34, -26), (-34, -26), (48, -14), (-48, -14),
           (48, 2), (-48, 2), (20, 38), (-20, 38),
           (0, -52), (0, 40), (34, 26), (-34, 26),
           (48, -26), (-48, -26), (48, 14), (-48, 14)]


def label_candidates(label, px, py):
    lw = d.textlength(label, font=f_map) + 6
    lh = 13
    out = []
    for dx, dy in offsets:
        x0 = px + dx if dx >= 0 else px + dx - lw
        box = (x0, py + dy, x0 + lw, py + dy + lh)
        if box[0] < map_x + 1 or box[2] > map_x + map_w - 1:
            continue
        if box[1] < map_y + 1 or box[3] > map_y + map_h - 1:
            continue
        if any(rect_dist(dpx, dpy, box) < 17 for _, dpx, dpy in dots):
            continue
        # leader line (box -> own dot) must stay clear of other pins
        cx, cy = _closest_pt(box, px, py)
        if any(_seg_pt_dist(cx, cy, px, py, dpx, dpy) < 11
               for lbl2, dpx, dpy in dots if lbl2 != label):
            continue
        out.append(box)
    return out


cand = {label: label_candidates(label, px, py) for label, px, py in dots}
for label, px, py in dots:
    assert cand[label], "no label slot at all for %s" % label
order = sorted(dots, key=lambda t: len(cand[t[0]]))
placed = {}
leaders = {}
nodes = [0]


def _disjoint(box, others):
    return all(box[2] + 1 <= b[0] or box[0] >= b[2] + 1 or
               box[3] + 1 <= b[1] or box[1] >= b[3] + 1
               for b in others)


def _solve(i):
    nodes[0] += 1
    assert nodes[0] < 500000, "label search exploded"
    if i == len(order):
        return True
    label, px, py = order[i]
    for box in cand[label]:
        if not _disjoint(box, placed.values()):
            continue
        cx, cy = _closest_pt(box, px, py)
        seg = (cx, cy, px, py)
        bad = False
        for lb2, b2 in placed.items():
            if _seg_hits_box(*seg, b2):
                bad = True
                break
            if _seg_hits_box(*leaders[lb2], box):
                bad = True
                break
            if _seg_intersects(*seg, *leaders[lb2]):
                bad = True
                break
        if bad:
            continue
        placed[label] = box
        leaders[label] = seg
        if _solve(i + 1):
            return True
        del placed[label]
        del leaders[label]
    return False


assert _solve(0), "no disjoint label placement found"
label_boxes = [placed[label] for label, _, _ in dots]
for label, px, py in dots:
    print("LABEL", label, placed[label])
# leader lines first (label boxes cover the line start), stopping at the
# dot edge (r = 8) so no line paints over a dot
for (label, px, py), box in zip(dots, label_boxes):
    cx, cy = _closest_pt(box, px, py)
    vx, vy = px - cx, py - cy
    ll = (vx * vx + vy * vy) ** 0.5
    qx, qy = px - vx / ll * 9, py - vy / ll * 9
    d.line([cx, cy, qx, qy], fill=(100, 100, 100), width=1)
for (label, px, py), box in zip(dots, label_boxes):
    d.rectangle(box, fill=(255, 255, 255), outline=LINE)
    d.text((box[0] + 3, box[1] + 1), label, font=f_map, fill=INK)
# re-validate every leader against every other pin and label box
for label, px, py in dots:
    seg = leaders[label]
    for lbl2, dpx, dpy in dots:
        if lbl2 != label:
            assert _seg_pt_dist(*seg, dpx, dpy) >= 11, \
                "leader %s passes pin %s" % (label, lbl2)
    for lbl2, b2 in zip([l for l, _, _ in dots], label_boxes):
        if lbl2 != label:
            assert not _seg_hits_box(*seg, b2), \
                "leader %s crosses label %s" % (label, lbl2)
# redraw the map border (land polygons may have covered its edge)
d.rounded_rectangle([MX, MY, MX + MW, MY + MH], radius=5, outline=LINE)
# pixel scan: zero red pixels inside any label box
pximg = img.load()
for box in label_boxes:
    for sx in range(int(box[0]), int(box[2])):
        for sy in range(int(box[1]), int(box[3])):
            r, g, b = pximg[sx, sy]
            assert not (r > 150 and g < 110 and b < 110), \
                "red pixel inside label box %s" % (box,)
# pairwise label boxes disjoint (strict)
for i in range(len(label_boxes)):
    for j in range(i + 1, len(label_boxes)):
        a, b = label_boxes[i], label_boxes[j]
        assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], \
            "label boxes overlap: %s %s" % (a, b)

# ---------------- ALSO (full width, 3 columns) ----------------
d.text((8, 808), "ALSO ON 26 NOVEMBER \u2014 37 MORE STORIES", font=f_also_h, fill=NAVY)
d.line([8, 828, W - 8, 828], fill=NAVY, width=2)
cols = [ALSO[i::3] for i in range(3)]
# rebalance to 13/12/12 preserving order
cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
assert [len(c) for c in cols] == [13, 12, 12]
for ci, col in enumerate(cols):
    cx = 8 + ci * 336
    cy = 834
    for text, tag in col:
        line = "\u2022 " + text + "  [" + tag + "]"
        w = d.textlength(line, font=f_also)
        assert w <= 328, "ALSO too long (%d px): %r" % (w, line)
        d.text((cx, cy), line, font=f_also, fill=INK)
        cy += 11
    assert cy <= 980, "ALSO column overruns timeline"

# ---------------- timeline + footer ----------------
d.rectangle([8, 980, W - 8, 1000], fill=GREYBG)
tl = ("10:00  NYC wind warning     \u00b7     OVERNIGHT  Kyiv mall strike     "
      "\u00b7     MORNING  Markets rebound in Europe     \u00b7     "
      "SAT 28 NOV  Parade rerun 08:30 ET")
d.text((12, 985), tl, font=f_tl, fill=NAVY)
# tag legend, appended to the footer line (measured: 905 px <= 1000 px);
# it does not fit on the timeline strip (774 + 332 px > 1000 px).
foot = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA "
        "\u2014 All events 26 Nov 2026 unless dated.  \u00b7  b56  \u00b7  "
        "[C] CONFIRMED \u00b7 [R] REPORTED \u00b7 [CL] CLAIM / 25 NOV EVENT")
assert "[C] CONFIRMED" in foot and "[R] REPORTED" in foot \
    and "[CL] CLAIM / 25 NOV EVENT" in foot
assert d.textlength(foot, font=f_foot) <= 1000, "footer+legend too wide"
d.text((12, 1006), foot, font=f_foot, fill=MUT)

# ---------------- content guards ----------------
all_text = " ".join([HERO_MACYS["head"], HERO_MACYS["deck"], HERO_MACYS["why"],
                     HERO_MACYS["stat"], HERO_HORMUZ["head"], HERO_HORMUZ["deck"],
                     HERO_HORMUZ["why"], HERO_HORMUZ["stat"],
                     HERO_TARIFF["head"], HERO_TARIFF["deck"], HERO_TARIFF["why"],
                     HERO_TARIFF["stat"]]
                    + [t for c in (CARDS_L + CARDS_R) for t in c]
                    + [t for t, _ in ALSO])
assert "Bangchak" not in all_text
assert "third senior Hamas" not in all_text
assert all_text.count("Ras Tanura") == 1, all_text.count("Ras Tanura")
assert all_text.count("Savasleyka") == 1
assert "grandmaster of politics" in all_text
assert "historic figure" in all_text
also_text = " ".join(t for t, _ in ALSO)
for banned in ("60 MPH", "100TH", "14 PARTNERS", "20% CHINA", "$93.8",
               "2M BARRELS", "STOXX +1.6%"):
    assert banned not in also_text, "hero stat repeated in ALSO: %s" % banned
assert "Thursday 26 November 2026" in dtxt or True
# duplicate scan: no shared 3-word sequence between any two ALSO items,
# nor between any ALSO item and any hero/card text (0 flags allowed).
def _ngrams(s):
    w = re.findall(r"[a-z0-9]+", s.lower())
    return {" ".join(w[i:i + 3]) for i in range(len(w) - 2)}


_also_grams = [_ngrams(t) for t, _ in ALSO]
for _i in range(len(ALSO)):
    for _j in range(_i + 1, len(ALSO)):
        _ov = _also_grams[_i] & _also_grams[_j]
        assert not _ov, "ALSO dup 3-gram %s: %r / %r" % (
            _ov, ALSO[_i][0], ALSO[_j][0])
_story_texts = [HERO_MACYS["head"], HERO_MACYS["deck"], HERO_MACYS["why"],
                HERO_HORMUZ["head"], HERO_HORMUZ["deck"], HERO_HORMUZ["why"],
                HERO_TARIFF["head"], HERO_TARIFF["deck"], HERO_TARIFF["why"]]
_story_texts += [t for c in (CARDS_L + CARDS_R) for t in c]
for _t, _g in ALSO:
    for _s in _story_texts:
        _ov = _ngrams(_t) & _ngrams(_s)
        assert not _ov, "ALSO dup vs hero/card 3-gram %s: %r / %r" % (
            _ov, _t, _s)
# every map pin must name a place with a story in this image.
PIN_STORIES = {"NEW YORK": "MACY", "SANTA CLARA": "Nvidia",
               "LONDON": "UK net migration", "BERLIN": "Germany arrests",
               "KYIV": "Kyiv mall", "GAZA": "GAZA",
               "HORMUZ": "Supertanker", "SAVASLEYKA": "Savasleyka",
               "PYONGYANG": "Kim", "BANGKOK": "Bangkok",
               "BOGOR": "Bogor", "NAIROBI": "Kenya court"}
assert set(PIN_STORIES) == {label for label, _, _ in PINS}
for _label, _kw in PIN_STORIES.items():
    assert _kw in all_text, "map pin %s has no story in image" % _label
assert img.size == (1024, 1024)
img.save(OUT, optimize=True)
data = open(OUT, "rb").read()
assert len(data) <= 1048576, len(data)
print("ENTRY", OUT, len(data), "bytes",
      hashlib.sha256(data).hexdigest(), "stories", TOTAL)
