#!/usr/bin/env python3
"""Koran 26 -- "THE WORLD IN ONE DAY".

Draws the 26 November 2026 world-news broadsheet as one 1024x1024 PNG.
33 dated stories: 13 illustrated cards (3 lead + 10 feature) + 20 briefs.

Deterministic: fixed layout, fixed seed-free geometry, no time, no network,
no randomness. Rendered at 4x supersampling, downscaled to 1024x1024.

Build-time only: requires Pillow. The submitted main.py only copies the
prebuilt entry.png (the grading sandbox has no Pillow / no network).

Run:  python3 draw.py        # writes entry.png next to this file
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SS = 4                      # supersampling factor
W, H = 1024, 1024

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 230)
INK = (22, 38, 78)          # navy
INK_SOFT = (58, 66, 92)
RED = (190, 46, 34)
GREY = (110, 108, 100)
CARD_BG = (255, 255, 255)
CARD_LINE = (216, 210, 192)
MAP_OCEAN = (214, 228, 238)
MAP_LAND = (216, 205, 180)
MAP_LINE = (190, 178, 150)
STRIP = (22, 38, 78)        # numbers strip navy
STRIP_LABEL = (199, 208, 224)

REGIONS = {
    "Asia":        (176, 58, 46),
    "Europe":      (36, 113, 163),
    "Americas":    (30, 132, 73),
    "Middle East": (202, 111, 30),
    "Africa":      (125, 60, 152),
}

TAGS = {  # trust tags: (text colour, outline)
    "CONFIRMED": ((30, 132, 73), (30, 132, 73)),
    "OFFICIAL":  ((36, 113, 163), (36, 113, 163)),
    "REPORTED":  ((138, 109, 0), (138, 109, 0)),
    "CLAIM":     ((190, 46, 34), (190, 46, 34)),
}

# ---------------------------------------------------------------- helpers
_fonts = {}


def F(path, size):
    """Font at a 1024-space size (rendered SSx)."""
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, int(round(size * SS)))
    return _fonts[key]


def S(v):
    return int(round(v * SS))


def tw(font, s):
    """Text width in 1024-space."""
    return font.getlength(s) / SS


def th(font, s):
    return (font.getbbox(s)[3] - font.getbbox(s)[1]) / SS if s else 0


def wrap(text, font, maxw):
    """Greedy word wrap to lines that fit maxw (1024-space)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(font, trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, path, size, maxw, max_lines, min_size, line_h):
    """Shrink font until text wraps to <= max_lines. Returns (font, lines)."""
    sz = size
    while sz >= min_size:
        font = F(path, sz)
        lines = wrap(text, font, maxw)
        if len(lines) <= max_lines:
            return font, lines
        sz -= 0.5
    font = F(path, min_size)
    return font, wrap(text, font, maxw)[:max_lines]


def fit_one_line(text, path, size, maxw, min_size):
    """Shrink font until a single line fits maxw. Returns (font, size)."""
    sz = size
    while sz > min_size and tw(F(path, sz), text) > maxw:
        sz -= 0.5
    return F(path, sz), sz


def rect(d, x, y, w, h, **kw):
    d.rectangle([S(x), S(y), S(x + w), S(y + h)], **kw)


def rrect(d, x, y, w, h, r, **kw):
    d.rounded_rectangle([S(x), S(y), S(x + w), S(y + h)], radius=S(r), **kw)


def ell(d, x, y, w, h, **kw):
    d.ellipse([S(x), S(y), S(x + w), S(y + h)], **kw)


def poly(d, pts, **kw):
    d.polygon([(S(x), S(y)) for x, y in pts], **kw)


def line(d, pts, width=1, **kw):
    d.line([(S(x), S(y)) for x, y in pts], width=S(width), **kw)


def txt(d, x, y, s, font, fill, anchor="la"):
    d.text((S(x), S(y)), s, font=font, fill=fill, anchor=anchor)


def tag_pill(d, x, y, label, h=13, size=8.5, pad=5):
    """Outlined trust-tag pill; x is the RIGHT edge. Returns left edge."""
    fg, ol = TAGS[label]
    font = F(SANS_B, size)
    w = tw(font, label) + pad * 2
    left = x - w
    rrect(d, left, y, w, h, h / 2, outline=ol, width=1)
    txt(d, left + w / 2, y + h / 2 - size * 0.52, label, font, fg, anchor="mm")
    return left


def num_circle(d, cx, cy, r, n, fill, size=10):
    ell(d, cx - r, cy - r, r * 2, r * 2, fill=fill, outline=(255, 255, 255),
        width=1)
    txt(d, cx, cy - size * 0.52, str(n), F(SANS_B, size), (255, 255, 255),
        anchor="mm")


def callout_banner(d, x, y, w, h, text, size):
    """Big red data callout across the bottom of a scene."""
    rrect(d, x, y, w, h, 3, fill=RED)
    font, _ = fit_one_line(text, SANS_B, size, w - 10, 9)
    txt(d, x + w / 2, y + h / 2 - size * 0.52, text, font,
        (255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- data
# All 33 stories are dated Thursday 26 November 2026.
CARDS = [
    dict(n=1, region="Asia", kicker="HONG KONG · ANNIVERSARY",
         callout="168 LIVES",
         headline="Hong Kong mourns 168 a year after tower fire",
         deck="Residents return today to mourn at Wang Fuk Court, a year "
              "after the fire. The towers stand empty; an inquiry blamed "
              "four departments.",
         source="Reuters · AP", tag="CONFIRMED", scene="hk"),
    dict(n=2, region="Americas", kicker="WASHINGTON · TRADE",
         callout="20% ON CHINA",
         headline="US proposes tariffs on 14 partners",
         deck="Washington proposes tariffs on 14 partners — China 20%, "
              "the EU, Japan and South Korea 15%, India up to 25%. "
              "Hearings in January.",
         source="Reuters", tag="OFFICIAL", scene="tariffs"),
    dict(n=3, region="Americas", kicker="CARTAGENA · HOSTAGES",
         callout="20 FREED",
         headline="20 hostages freed in Cartagena after 17 hours",
         deck="Twenty hostages walk free after a 17-hour standoff; one "
              "gunman is dead. Thirty were seized after a failed "
              "armoured-car robbery.",
         source="AP · Reuters", tag="CONFIRMED", scene="cartagena"),
    dict(n=4, region="Americas", kicker="USA · THANKSGIVING",
         callout="30M TURKEYS",
         headline="Thanksgiving: two turkeys pardoned, one flees",
         deck="America sits down for Thanksgiving. Trump pardons two "
              "turkeys, Freedom and Feathers — Feathers bolts for the bushes.",
         source="AP", tag="OFFICIAL", scene="turkey"),
    dict(n=5, region="Europe", kicker="WARSAW · DEFENCE",
         callout="NO-FLY ZONE",
         headline="Poland plans a no-fly zone",
         deck="Poland moves to declare a no-fly zone over its airspace.",
         source="Reuters", tag="REPORTED", scene="nofly"),
    dict(n=6, region="Europe", kicker="MOSCOW · WAR DEAD",
         callout="~500K LOST",
         headline="Russia's war dead near 500,000",
         deck="Moscow's own figures put Russian war dead at about 500,000.",
         source="BBC", tag="REPORTED", scene="russia"),
    dict(n=7, region="Europe", kicker="KYIV · STRIKES",
         callout="5 JETS HIT",
         headline="Ukraine says it hit five Russian jets",
         deck="Kyiv says its forces hit five Russian jets.",
         source="Reuters", tag="CLAIM", scene="jets"),
    dict(n=8, region="Americas", kicker="HORN ISLAND · CRASH",
         callout="6 OF ONE FAMILY",
         headline="Gulf crash victims named: a family of six",
         deck="Victims named: a Florida family of six, lost off Horn Island.",
         source="AP", tag="CONFIRMED", scene="gulf"),
    dict(n=9, region="Asia", kicker="DHAKA · PAY",
         callout="+36% PAY",
         headline="Bangladesh raises pay 36%",
         deck="Garment wages rise 36% in a landmark pay deal for workers.",
         source="Reuters", tag="OFFICIAL", scene="pay"),
    dict(n=10, region="Asia", kicker="HONIARA · TREATY",
         callout="NEW TREATY",
         headline="Solomons signs new treaty with Australia",
         deck="Solomon Islands and Australia sign a new security treaty.",
         source="AP", tag="OFFICIAL", scene="flags_sol"),
    dict(n=11, region="Asia", kicker="NEW DELHI · AID",
         callout="₹15,000 CR",
         headline="India pledges Rs 15,000 cr to Nepal",
         deck="New Delhi pledges Rs 15,000 crore in aid to Kathmandu.",
         source="Reuters", tag="OFFICIAL", scene="flags_ind"),
    dict(n=12, region="Asia", kicker="DHAKA · POLITICS",
         callout="16 DEC",
         headline="Hasina to return on 16 December",
         deck="Sheikh Hasina returns on 16 December, her party says.",
         source="AP", tag="REPORTED", scene="calendar"),
    dict(n=13, region="Africa", kicker="PRETORIA · COURTS",
         callout="COURT WIN",
         headline="Ramaphosa wins in court",
         deck="South Africa's president wins his court case.",
         source="Reuters", tag="CONFIRMED", scene="gavel"),
]

# (number, bold lead, rest, source, region) — briefs 14-33.
ALSO = [
    (14, "N. Korea", " expels Swiss diplomats", "Reuters", "Asia"),
    (15, "Constitution Day", " observed", "AP", "Asia"),
    (16, "AI human control", " debated", "Reuters", "Asia"),
    (17, "IITs", " add 6,000 seats", "Reuters", "Asia"),
    (18, "India's space economy", ": $9bn → $45bn", "Reuters", "Asia"),
    (19, "Flipkart CEO", " steps down in Dec", "Reuters", "Asia"),
    (20, "IPL auction", " lists 1,220 players", "AP", "Asia"),
    (21, "Sooryavanshi", " smashes 204 off 53", "AP", "Asia"),
    (22, "Gukesh", " faces Sindarov", "Reuters", "Asia"),
    (23, "Bellingham", " stars for Real Madrid", "AP", "Europe"),
    (24, "Xi graft probe", " widens", "Reuters", "Asia"),
    (25, "Nvidia", " faces fresh questions", "NYT", "Americas"),
    (26, "Niger kidnap", " reported", "AFP", "Africa"),
    (27, "Nexperia", " chip curbs bite", "Reuters", "Europe"),
    (28, "Poundland", ": 600 stores, 12,000 jobs", "BBC", "Europe"),
    (29, "Mexico", " probes cartel links of prosecutor", "AP", "Americas"),
    (30, "Iran", " chemical weapons in focus", "Reuters", "Middle East"),
    (31, "Fort Hood", " appeal filed", "AP", "Americas"),
    (32, "Aden", " unrest reported", "Reuters", "Middle East"),
    (33, "Gulf IMF", " outlook: growth −4.8%", "IMF", "Middle East"),
]

CHIPS = [("ASIA", 15), ("EUROPE", 6), ("AMERICAS", 7),
         ("MIDDLE EAST", 3), ("AFRICA", 2)]

NUMBERS = [("168", "LIVES LOST · HK FIRE"), ("20", "HOSTAGES FREED"),
           ("14", "TARIFF PARTNERS"), ("20%", "CHINA TARIFF"),
           ("~500K", "TROOPS LOST"), ("+36%", "PAY RISE")]

# Map pins: card number -> (lon, lat). #12 is offset with a leader line
# because Dhaka holds two stories (#9 and #12).
PINS = {
    1: (114, 22), 2: (-77, 39), 3: (-75, 10), 4: (-102, 41),
    5: (17, 53), 6: (72, 62), 7: (34, 49), 8: (-89, 30),
    9: (89, 25), 10: (160, -9), 11: (77, 31), 12: (91, 23),
    13: (28, -26),
}
PIN_OFFSET = {12: (16, 16)}   # px offset in 1024-space, leader line drawn

DATE_CHECK = ("Left out as other days' news: Shenzhou-24 · BepiColombo · "
              "COP31 collapse — none of these happened, or were first "
              "reported, on Thu 26 Nov 2026.")

# ---------------------------------------------------------------- scenes
# Each scene draws inside box (x, y, w, h) in 1024-space; the red callout
# banner is drawn across the bottom by the caller. Scenes are simple
# vector pictograms, drawn in code -- no photos.


def _burst(d, cx, cy, r, fill):
    """Starburst (flak / explosion) of 8 spikes."""
    pts = []
    for i in range(16):
        ang = 3.14159265 * i / 8.0
        rr = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    poly(d, pts, fill=fill)


def _arrow(d, x1, y1, x2, y2, width, fill):
    """Line with an arrowhead oriented along the line."""
    import math
    line(d, [(x1, y1), (x2, y2)], width=width, fill=fill)
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux
    hs = 14.0
    cx, cy = x2 - hs * ux, y2 - hs * uy
    poly(d, [(x2, y2), (cx + 6 * px, cy + 6 * py),
             (cx - 6 * px, cy - 6 * py)], fill=fill)


def scene_hk(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(28, 42, 84))          # dusk sky
    ell(d, x + w - 34, y + 4, 16, 16, fill=(240, 220, 160))  # moon
    tx, tw_ = x + w * 0.32, w * 0.36
    rect(d, tx, y + 8, tw_, h - 26, fill=(16, 24, 52))      # tower
    rect(d, tx - 4, y + 4, tw_ + 8, 5, fill=(16, 24, 52))
    for r in range(4):
        for c in range(5):
            wx = tx + 5 + c * (tw_ - 10) / 5
            wy = y + 13 + r * 9
            col = (250, 200, 90) if (r * 5 + c) % 3 else (120, 130, 160)
            rect(d, wx, wy, (tw_ - 10) / 5 - 4, 5, fill=col)
    for i in range(5):                                # candles at the base
        cx = x + 10 + i * (w - 20) / 5
        rect(d, cx, y + h - 24, 3, 10, fill=(240, 240, 230))
        ell(d, cx - 1.5, y + h - 28, 6, 7, fill=(255, 180, 60))


def scene_tariffs(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(238, 236, 228))
    bars = [("CHN", 20, RED), ("EU", 15, (36, 113, 163)),
            ("JPN", 15, (36, 113, 163)), ("KOR", 15, (36, 113, 163)),
            ("IND", 25, (202, 111, 30))]
    bw = (w - 24) / len(bars)
    base = y + h - 16
    for i, (lab, v, col) in enumerate(bars):
        bh = (h - 30) * v / 25.0
        bx = x + 12 + i * bw + 4
        rect(d, bx, base - bh, bw - 8, bh, fill=col)
        f = F(SANS_B, 8)
        txt(d, bx + (bw - 8) / 2, base - bh - 9, str(v) + "%", f,
            INK, anchor="ma")
        txt(d, bx + (bw - 8) / 2, base + 2, lab, F(SANS_B, 7.5),
            INK_SOFT, anchor="ma")


def scene_cartagena(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(232, 222, 196))       # street
    rect(d, x + 12, y + 8, w - 24, h - 30, fill=(245, 240, 225))
    for i in range(6):                               # awning stripes
        col = RED if i % 2 == 0 else (245, 240, 225)
        rect(d, x + 12 + i * (w - 24) / 6, y + 8, (w - 24) / 6, 10,
             fill=col)
    rect(d, x + w * 0.42, y + 26, w * 0.16, h - 48, fill=(90, 60, 40))
    rect(d, x + 20, y + 28, w * 0.22, 14, fill=(120, 160, 200))
    rect(d, x + w - 20 - w * 0.22, y + 28, w * 0.22, 14,
         fill=(120, 160, 200))
    # shield
    sx, sy = x + w - 34, y + h - 40
    poly(d, [(sx, sy), (sx + 18, sy), (sx + 18, sy + 10),
             (sx + 9, sy + 20), (sx, sy + 10)], fill=(36, 113, 163))
    line(d, [(sx + 4, sy + 9), (sx + 8, sy + 13), (sx + 14, sy + 5)],
         width=2, fill=(255, 255, 255))


def scene_turkey(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(242, 228, 200))
    k = h / 56.0                                   # vertical scale (small h=30)
    cx, cy = x + w * 0.5, y + h * 0.62
    for a in (-50, -25, 0, 25, 50):                  # tail fan
        import math
        rad = math.radians(a - 90)
        rr = 26 * k
        ex, ey = cx + 26 * math.cos(rad), cy - 4 + rr * math.sin(rad)
        line(d, [(cx, cy - 4), (ex, ey)], width=4,
             fill=(150, 90, 40))
        ell(d, ex - 4, ey - 4, 8, 8, fill=(190, 110, 50))
    ell(d, cx - 22, cy - 12 * k, 44, 26 * k, fill=(120, 70, 30))  # body
    ell(d, cx + 12, cy - 26 * k, 15, 15 * k, fill=(120, 70, 30))  # head
    poly(d, [(cx + 26, cy - 20 * k), (cx + 32, cy - 17 * k),
             (cx + 26, cy - 15 * k)], fill=(230, 150, 40))
    ell(d, cx + 16, cy - 23 * k, 3, 3, fill=(255, 255, 255))
    ell(d, x + 12, y + h - 16 * k, 12, 10 * k, fill=(220, 120, 40))
    ell(d, x + w - 24, y + h - 16 * k, 12, 10 * k, fill=(220, 120, 40))


def scene_nofly(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(205, 225, 240))       # sky
    ell(d, x + 10, y + 6, 14, 8, fill=(255, 255, 255))
    ell(d, x + 26, y + 10, 18, 9, fill=(255, 255, 255))
    k = h / 56.0
    cx, cy = x + w * 0.45, y + h * 0.55
    poly(d, [(cx - 34, cy), (cx - 8, cy - 4 * k), (cx + 10, cy - 3 * k),
             (cx + 34, cy + 1), (cx + 10, cy + 4 * k),
             (cx - 8, cy + 5 * k)],
         fill=(40, 50, 70))                          # plane
    poly(d, [(cx - 6, cy - 4 * k), (cx + 2, cy - 16 * k),
             (cx + 8, cy - 4 * k)],
         fill=(40, 50, 70))
    poly(d, [(cx - 2, cy + 4 * k), (cx + 6, cy + 14 * k),
             (cx + 10, cy + 4 * k)],
         fill=(40, 50, 70))
    rx, ry, rr = x + w - 26, y + h * 0.42, min(15, h * 0.42)
    ell(d, rx - rr, ry - rr, rr * 2, rr * 2, outline=RED, width=3)
    line(d, [(rx - rr * 0.7, ry + rr * 0.7), (rx + rr * 0.7, ry - rr * 0.7)],
         width=3, fill=RED)


def scene_russia(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(232, 234, 238))
    vals = [8, 14, 20, 27, 34]
    bw = (w - 24) / len(vals)
    base = y + h - 10
    maxh = h - 16
    for i, v in enumerate(vals):
        bx = x + 12 + i * bw + 3
        bh = maxh * v / 34.0
        col = RED if i == len(vals) - 1 else (110, 120, 140)
        rect(d, bx, base - bh, bw - 6, bh, fill=col)
    _arrow(d, x + 10, base - maxh * 0.15, x + w - 10, y + 4, 2.5, RED)


def scene_jets(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(200, 220, 238))
    for (bx, by, s) in [(0.3, 0.45, 1.0), (0.62, 0.3, 0.8)]:
        cx, cy = x + w * bx, y + h * by
        poly(d, [(cx - 26 * s, cy), (cx - 4 * s, cy - 4 * s),
                 (cx + 12 * s, cy - 3 * s), (cx + 28 * s, cy),
                 (cx + 12 * s, cy + 3 * s), (cx - 4 * s, cy + 4 * s)],
             fill=(50, 55, 70))
        poly(d, [(cx - 2 * s, cy - 3 * s), (cx + 4 * s, cy - 13 * s),
                 (cx + 9 * s, cy - 3 * s)], fill=(50, 55, 70))
    _burst(d, x + w * 0.82, y + h * 0.62, 9, (255, 170, 40))
    _burst(d, x + w * 0.12, y + h * 0.72, 6, (255, 120, 40))


def scene_gulf(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(170, 205, 230))       # sea + sky
    rect(d, x, y, w, h * 0.45, fill=(215, 232, 244))
    ell(d, x + w - 30, y + 5, 14, 14, fill=(250, 220, 130))
    cx, cy = x + w * 0.5, y + h * 0.58
    poly(d, [(cx - 36, cy), (cx + 36, cy), (cx + 26, cy + 12),
             (cx - 26, cy + 12)], fill=(120, 70, 40))     # hull
    rect(d, cx - 12, cy - 12, 24, 12, fill=(240, 240, 230))
    line(d, [(cx, cy - 12 - (h * 0.25)), (cx, cy - 12)], width=2,
         fill=(80, 60, 40))
    for i, wy in enumerate((0.78, 0.88)):
        for k in range(4):
            wx = x + 8 + k * (w - 16) / 4
            d.arc([S(wx), S(y + h * wy), S(wx + (w - 16) / 4),
                   S(y + h * wy + 8)], 180, 360, fill=(255, 255, 255),
                  width=S(2))


def scene_pay(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(226, 240, 226))
    base = y + h - 12
    maxh = h - 20
    _arrow(d, x + 24, base - 2, x + w - 12, y + 8, 5, (30, 132, 73))
    for i, v in enumerate((10, 18, 26)):
        bx = x + 16 + i * 22
        bh = maxh * v / 26.0
        rect(d, bx, base - bh, 14, bh, fill=(90, 160, 110))
    ell(d, x + 10, y + 6, 10, 10, fill=(250, 200, 90))
    txt(d, x + 15, y + 11, "$", F(SANS_B, 9), (150, 110, 20), anchor="mm")


def _flagpole(d, x, y, h):
    line(d, [(x, y), (x, y + h)], width=2, fill=(90, 80, 70))
    ell(d, x - 2, y - 3, 4, 4, fill=(200, 170, 60))


def scene_flags_sol(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(222, 232, 240))
    _flagpole(d, x + w * 0.28, y + 6, h - 16)
    poly(d, [(x + w * 0.28, y + 6), (x + w * 0.62, y + 6),
             (x + w * 0.62, y + 26), (x + w * 0.28, y + 26)],
         fill=(36, 90, 160))                          # Solomons blue
    poly(d, [(x + w * 0.28, y + 26), (x + w * 0.62, y + 26),
             (x + w * 0.62, y + 26), (x + w * 0.28, y + 26)],
         fill=(36, 90, 160))
    poly(d, [(x + w * 0.28, y + 26), (x + w * 0.62, y + 6),
             (x + w * 0.62, y + 26)], fill=(30, 132, 73))  # green half
    for (sx, sy) in ((0.34, 0.16), (0.40, 0.12), (0.46, 0.18)):
        ell(d, x + w * sx - 1.5, y + h * 0 + 8 + sy * 10 - 1.5, 3, 3,
            fill=(255, 255, 255))
    _flagpole(d, x + w * 0.68, y + 6, h - 16)
    rect(d, x + w * 0.68, y + 6, w * 0.26, 20, fill=(30, 60, 140))
    for (sx, sy) in ((0.72, 0.12), (0.80, 0.10), (0.88, 0.14), (0.76, 0.20)):
        ell(d, x + w * sx - 1.5, y + 8 + sy * 20 - 1.5, 3, 3,
            fill=(255, 255, 255))


def scene_flags_ind(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(238, 234, 224))
    _flagpole(d, x + w * 0.26, y + 6, h - 16)
    fx, fy, fw = x + w * 0.26, y + 6, w * 0.30
    rect(d, fx, fy, fw, 7, fill=(255, 153, 51))       # India saffron
    rect(d, fx, fy + 7, fw, 7, fill=(255, 255, 255))
    rect(d, fx, fy + 14, fw, 7, fill=(19, 136, 8))    # green
    ell(d, fx + fw / 2 - 3.5, fy + 7, 7, 7, outline=(0, 56, 120), width=1)
    _flagpole(d, x + w * 0.66, y + 6, h - 16)
    nx, ny = x + w * 0.66, y + 6
    poly(d, [(nx, ny), (nx + 26, ny + 9), (nx, ny + 9)], fill=(220, 20, 60))
    poly(d, [(nx, ny + 10), (nx + 22, ny + 18), (nx, ny + 18)],
         fill=(220, 20, 60))                          # Nepal pennant


def scene_calendar(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(240, 236, 226))
    px, pw = x + w * 0.22, w * 0.56
    rect(d, px, y + 3, pw, h - 7, fill=(255, 255, 255),
         outline=(180, 175, 160), width=1)
    rect(d, px, y + 3, pw, 10, fill=RED)
    f = F(SANS_B, 8)
    txt(d, x + w * 0.5, y + 3.5, "DECEMBER", f, (255, 255, 255),
        anchor="ma")
    # one row of day numbers (14-18); the 16th is circled
    row = y + 19
    for c in range(5):
        cx = px + 6 + c * (pw - 12) / 5 + 3
        txt(d, cx, row - 4, str(c + 14), F(SANS_R, 7.5), INK_SOFT,
            anchor="ma")
    cx16 = px + 6 + 2 * (pw - 12) / 5 + 3
    ell(d, cx16 - 6, row - 5, 12, 11, outline=RED, width=2)


def scene_gavel(d, x, y, w, h):
    rect(d, x, y, w, h, fill=(236, 224, 200))       # wood tones
    rect(d, x + w * 0.30, y + h - 14, w * 0.40, 8, fill=(120, 80, 40))
    line(d, [(x + w * 0.32, y + h * 0.55), (x + w * 0.72, y + h * 0.25)],
         width=5, fill=(90, 60, 30))
    gx, gy = x + w * 0.68, y + h * 0.22
    rect(d, gx - 4, gy - 6, 26, 12, fill=(70, 45, 20))
    _burst(d, x + w * 0.82, y + h * 0.30, 7, (255, 190, 60))
    rect(d, x + 10, y + h - 18, 16, 12, fill=(150, 110, 60))


SCENES = {
    "hk": scene_hk, "tariffs": scene_tariffs, "cartagena": scene_cartagena,
    "turkey": scene_turkey, "nofly": scene_nofly, "russia": scene_russia,
    "jets": scene_jets, "gulf": scene_gulf, "pay": scene_pay,
    "flags_sol": scene_flags_sol, "flags_ind": scene_flags_ind,
    "calendar": scene_calendar, "gavel": scene_gavel,
}

# ---------------------------------------------------------------- cards

def draw_big_card(d, c, x, y, w, h):
    rc = REGIONS[c["region"]]
    rect(d, x, y, w, h, fill=CARD_BG, outline=CARD_LINE, width=1)
    rect(d, x, y, w, 4, fill=rc)                    # region top border
    pad = 9
    num_circle(d, x + pad + 10, y + 20, 10, c["n"], rc, size=11)
    kf = F(SANS_B, 11)
    txt(d, x + pad + 26, y + 10, c["kicker"], kf, rc)
    tag_pill(d, x + w - pad, y + 11, c["tag"], h=16, size=9)
    sx, sy, sw, sh = x + pad, y + 34, w - 2 * pad, 80
    SCENES[c["scene"]](d, sx, sy, sw, sh - 24)
    callout_banner(d, sx, sy + sh - 24, sw, 24, c["callout"], 19)
    hw = w - 2 * pad
    font, lines = fit_lines(c["headline"], SERIF_B, 18, hw, 2, 14, 21)
    yy = y + 118
    for ln in lines:
        txt(d, x + pad, yy, ln, font, INK)
        yy += 21
    font, lines = fit_lines(c["deck"], SERIF_R, 11.5, hw, 3, 9.5, 14)
    yy = y + 164
    for ln in lines:
        txt(d, x + pad, yy, ln, font, INK_SOFT)
        yy += 14
    txt(d, x + pad, y + h - 15, c["source"], F(SANS_R, 9), GREY)
    txt(d, x + w - pad, y + h - 15, "THU 26 NOV", F(SANS_B, 8.5),
        GREY, anchor="ra")


def draw_small_card(d, c, x, y, w, h):
    rc = REGIONS[c["region"]]
    rect(d, x, y, w, h, fill=CARD_BG, outline=CARD_LINE, width=1)
    rect(d, x, y, w, 3, fill=rc)
    pad = 7
    num_circle(d, x + pad + 7.5, y + 15.5, 7.5, c["n"], rc, size=8.5)
    kf, _ = fit_one_line(c["kicker"], SANS_B, 8.5, w - 2 * pad - 20, 7.5)
    txt(d, x + pad + 19, y + 8, c["kicker"], kf, rc)
    sx, sy, sw, sh = x + pad, y + 27, w - 2 * pad, 48
    SCENES[c["scene"]](d, sx, sy, sw, sh - 18)
    callout_banner(d, sx, sy + sh - 18, sw, 18, c["callout"], 12.5)
    hw = w - 2 * pad
    font, lines = fit_lines(c["headline"], SERIF_B, 13.5, hw, 2, 11, 16)
    yy = y + 79
    for ln in lines:
        txt(d, x + pad, yy, ln, font, INK)
        yy += 16
    font, lines = fit_lines(c["deck"], SANS_R, 10.5, hw, 2, 9, 13)
    yy = y + 113
    for ln in lines:
        txt(d, x + pad, yy, ln, font, INK_SOFT)
        yy += 13
    txt(d, x + pad, y + h - 13, c["source"], F(SANS_R, 8), GREY)
    tag_pill(d, x + w - pad, y + h - 15, c["tag"], h=12, size=7.5, pad=4)


# ---------------------------------------------------------------- map
EURASIA = [(-10, 36), (-9, 43), (-2, 44), (-2, 48), (-5, 49), (0, 51),
           (4, 53), (8, 55), (10, 58), (18, 56), (24, 58), (28, 60),
           (30, 66), (35, 68), (40, 68), (45, 66), (50, 64), (55, 60),
           (60, 58), (65, 60), (70, 62), (75, 64), (80, 66), (85, 68),
           (90, 70), (95, 71), (100, 72), (105, 73), (110, 74),
           (115, 73), (120, 73), (125, 72), (130, 70), (135, 68),
           (140, 66), (142, 62), (142, 58), (140, 52), (138, 48),
           (135, 44), (132, 43), (130, 40), (127, 38), (124, 36),
           (122, 32), (120, 28), (116, 23), (112, 21), (108, 18),
           (105, 10), (103, 7), (100, 8), (97, 14), (94, 17), (91, 22),
           (88, 22), (85, 19), (82, 14), (80, 8), (77, 8), (75, 14),
           (72, 20), (68, 23), (64, 25), (60, 25), (56, 26), (52, 27),
           (48, 29), (44, 29), (40, 30), (36, 33), (33, 36), (30, 36),
           (27, 40), (23, 40), (19, 42), (14, 44), (12, 42), (8, 44),
           (3, 42), (0, 40), (-2, 37), (-6, 36), (-10, 36)]
N_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
             (-85, 66), (-80, 73), (-75, 62), (-70, 58), (-65, 60),
             (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-80, 32),
             (-85, 30), (-90, 29), (-95, 29), (-97, 26), (-100, 23),
             (-105, 20), (-110, 23), (-115, 28), (-120, 34), (-125, 40),
             (-125, 48), (-135, 58), (-150, 60), (-165, 60), (-168, 66)]
GREENLAND = [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-22, 70),
             (-30, 76), (-45, 76), (-58, 74), (-58, 64)]
S_AMERICA = [(-80, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
             (-72, -18), (-70, -23), (-70, -30), (-73, -37), (-73, -44),
             (-70, -50), (-68, -54), (-65, -55), (-62, -49), (-58, -42),
             (-52, -35), (-48, -28), (-41, -23), (-38, -15), (-35, -9),
             (-40, -5), (-45, -3), (-50, 0), (-55, 5), (-60, 8),
             (-65, 10), (-70, 11), (-75, 10), (-80, 9)]
AFRICA = [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31),
          (32, 31), (35, 28), (37, 22), (39, 18), (43, 12), (48, 11),
          (51, 10), (46, 5), (41, 0), (40, -5), (40, -10), (36, -18),
          (33, -25), (28, -32), (20, -35), (16, -32), (14, -25),
          (12, -18), (13, -12), (9, -1), (9, 4), (-8, 4), (-13, 8),
          (-17, 12), (-17, 15), (-16, 20), (-15, 25), (-13, 28),
          (-10, 31), (-6, 35)]
AUSTRALIA = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (142, -39), (145, -38), (147, -39), (150, -37), (153, -32),
             (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
             (140, -14), (136, -15), (132, -12), (130, -13), (126, -14),
             (122, -17), (118, -20), (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
      (-2, 51), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36),
         (141, 38), (141, 41), (140, 43), (142, 44), (143, 42),
         (141, 39), (139, 37), (136, 35), (133, 34), (130, 31)]
MADAGASCAR = [(44, -16), (47, -15), (50, -17), (49, -22), (46, -25),
              (44, -22), (43, -18), (44, -16)]
NEW_ZEALAND = [(166, -38), (168, -40), (170, -42), (174, -41),
               (176, -40), (174, -38), (170, -37), (166, -38)]

LAND = [EURASIA, N_AMERICA, GREENLAND, S_AMERICA, AFRICA, AUSTRALIA,
        UK, JAPAN, MADAGASCAR, NEW_ZEALAND]


def draw_map(d, x, y, w, h):
    rect(d, x, y, w, h, fill=MAP_OCEAN, outline=MAP_LINE, width=1)

    def proj(lon, lat):
        px = x + (lon + 168) / 358.0 * w
        py = y + (76 - lat) / 132.0 * h
        return px, py

    for cont in LAND:
        poly(d, [proj(lon, lat) for lon, lat in cont], fill=MAP_LAND)
    # island dots: Indonesia, Solomons
    for lon, lat in [(105, -2), (114, -3), (120, -4), (131, -2),
                     (155, -8), (160, -9), (162, -10)]:
        px, py = proj(lon, lat)
        ell(d, px - 1.5, py - 1.5, 3, 3, fill=MAP_LAND)
    # pins 1-13
    for c in CARDS:
        n = c["n"]
        lon, lat = PINS[n]
        px, py = proj(lon, lat)
        ox, oy = PIN_OFFSET.get(n, (0, 0))
        if (ox, oy) != (0, 0):
            ell(d, px - 2, py - 2, 4, 4, fill=REGIONS[c["region"]])
            line(d, [(px, py), (px + ox, py + oy)], width=1,
                 fill=GREY)
            px, py = px + ox, py + oy
        num_circle(d, px, py, 5.5, n, REGIONS[c["region"]], size=7.5)


# ---------------------------------------------------------------- compose

def compose():
    img = Image.new("RGB", (S(W), S(H)), PAPER)
    d = ImageDraw.Draw(img)
    M = 21                      # side margin
    CW = W - 2 * M              # 982 content width

    # ---- kicker line
    txt(d, M, 8, "THE WORLD IN ONE DAY", F(SANS_B, 13), RED)
    txt(d, W - M, 9, "33 DATED STORIES · 5 REGIONS · ALL FROM THU 26 NOV 2026",
        F(SANS_B, 11), INK, anchor="ra")

    # ---- masthead: the date IS the masthead
    font, _ = fit_one_line("Thursday 26 November 2026", SERIF_B, 62,
                           CW, 40)
    txt(d, W / 2, 22, "Thursday 26 November 2026", font, INK, anchor="ma")

    # ---- red sub-headline: the three biggest stories
    sub = ("Hong Kong anniversary · US tariffs on 14 partners · "
           "20 hostages freed in Cartagena")
    font, _ = fit_one_line(sub, SANS_B, 16.5, CW, 12)
    txt(d, W / 2, 92, sub, font, RED, anchor="ma")
    rect(d, M, 118, CW, 1.5, fill=INK)

    # ---- region chips
    chip_h, gap = 24, 8
    widths = []
    for name, count in CHIPS:
        label = "%s %d" % (name, count)
        widths.append(tw(F(SANS_B, 11), label) + 22)
    extra = CW - sum(widths) - gap * (len(widths) - 1)
    widths = [w + extra / len(widths) for w in widths]
    cx = M
    for (name, count), w in zip(CHIPS, widths):
        col = REGIONS[{"ASIA": "Asia", "EUROPE": "Europe",
                       "AMERICAS": "Americas", "MIDDLE EAST": "Middle East",
                       "AFRICA": "Africa"}[name]]
        rrect(d, cx, 124, w, chip_h, 4, fill=col)
        txt(d, cx + w / 2, 124 + chip_h / 2 - 5.5, "%s %d" % (name, count),
            F(SANS_B, 11), (255, 255, 255), anchor="mm")
        cx += w + gap

    # ---- numbers strip
    rect(d, M, 154, CW, 40, fill=STRIP)
    cell = CW / len(NUMBERS)
    for i, (num, lab) in enumerate(NUMBERS):
        ccx = M + cell * i + cell / 2
        txt(d, ccx, 158, num, F(SANS_B, 23), (255, 255, 255), anchor="ma")
        txt(d, ccx, 182, lab, F(SANS_B, 8.5), STRIP_LABEL, anchor="ma")
        if i:
            line(d, [(M + cell * i, 159), (M + cell * i, 189)], width=1,
                 fill=(90, 100, 130))

    # ---- 3 lead cards
    bw = (CW - 2 * 8) / 3
    for i, c in enumerate(CARDS[:3]):
        draw_big_card(d, c, M + i * (bw + 8), 200, bw, 224)

    # ---- 10 feature cards, 2 rows of 5
    sw = (CW - 4 * 8) / 5
    for i, c in enumerate(CARDS[3:]):
        row, col = divmod(i, 5)
        draw_small_card(d, c, M + col * (sw + 8), 432 + row * 174,
                        sw, 166)

    # ---- map (left) + ALSO briefs (right)
    rect(d, M, 780, 330, 154, fill=CARD_BG, outline=CARD_LINE, width=1)
    txt(d, M + 8, 786, "WHERE IT HAPPENED · SCENES 1–13",
        F(SANS_B, 10), INK)
    draw_map(d, M + 8, 802, 314, 102)
    lx = M + 8
    ly = 908
    for name in ("Asia", "Europe", "Americas", "Middle East", "Africa"):
        ell(d, lx, ly + 1, 8, 8, fill=REGIONS[name])
        lx += 11
        lab = name.upper()
        txt(d, lx, ly, lab, F(SANS_B, 8.5), INK_SOFT)
        lx += tw(F(SANS_B, 8.5), lab) + 10
    txt(d, M + 8, 922, "Pins 1–13 locate the illustrated stories.",
        F(SANS_R, 8.5), GREY)

    ax, aw = M + 338, CW - 338
    rect(d, ax, 780, aw, 154, fill=CARD_BG, outline=CARD_LINE, width=1)
    txt(d, ax + 8, 786, "ALSO ON THURSDAY — 20 MORE DATED BRIEFS",
        F(SANS_B, 11), INK)
    txt(d, ax + aw - 8, 787, "(5 REGIONS MATCHED BY COLOR)",
        F(SANS_B, 8.5), GREY, anchor="ra")
    col_w = (aw - 16 - 12) / 2
    for i, (n, lead, rest, src, region) in enumerate(ALSO):
        col, row = divmod(i, 10)
        bx = ax + 8 + col * (col_w + 12)
        by = 804 + row * 12.8
        rrect(d, bx, by, 12, 12, 2, fill=REGIONS[region])
        txt(d, bx + 6, by + 6 - 4.5, str(n), F(SANS_B, 8),
            (255, 255, 255), anchor="mm")
        fbold = F(SANS_B, 9.5)
        freg = F(SANS_R, 9.5)
        tx = bx + 16
        txt(d, tx, by + 1, lead, fbold, INK)
        txt(d, tx + tw(fbold, lead), by + 1, rest, freg, INK_SOFT)
        txt(d, bx + col_w, by + 1, src, F(SANS_B, 8), GREY, anchor="ra")

    # ---- DATE CHECK bar
    rect(d, M, 940, 110, 28, fill=RED)
    txt(d, M + 55, 940 + 14 - 5, "DATE CHECK", F(SANS_B, 10),
        (255, 255, 255), anchor="mm")
    txt(d, M + 118, 940 + 14 - 5, DATE_CHECK, F(SANS_R, 10), INK,
        anchor="lm")

    # ---- HOW SURE legend
    lx = M
    ly = 974
    txt(d, lx, ly, "HOW SURE:", F(SANS_B, 10), INK)
    lx += tw(F(SANS_B, 10), "HOW SURE:") + 8
    for label, defi in (("CONFIRMED", "2+ outlets"),
                        ("OFFICIAL", "on record"),
                        ("REPORTED", "single wire/local"),
                        ("CLAIM", "one side's account")):
        fg, ol = TAGS[label]
        font = F(SANS_B, 8.5)
        w = tw(font, label) + 10
        rrect(d, lx, ly, w, 13, 6.5, outline=ol, width=1)
        txt(d, lx + w / 2, ly + 6.5 - 4.5, label, font, fg, anchor="mm")
        lx += w + 4
        txt(d, lx, ly + 1, "= " + defi, F(SANS_R, 9.5), INK_SOFT)
        lx += tw(F(SANS_R, 9.5), "= " + defi) + 12

    # ---- footer
    txt(d, M, 996, "Sources: Reuters, AP, AFP, BBC, NYT, IMF · All 33 "
                   "stories dated Thu 26 Nov 2026 · Scenes drawn in code, "
                   "not photos", F(SANS_R, 9), GREY)
    txt(d, W - M, 996, "KORAN 26 · THE WORLD IN ONE DAY", F(SANS_B, 9),
        INK, anchor="ra")

    return img


def main():
    img = compose()
    out = img.resize((W, H), Image.LANCZOS)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "entry.png")
    out.save(path, format="PNG", optimize=True)
    data = open(path, "rb").read()
    print("entry.png  %d bytes  %s" % (len(data),
                                       hashlib.sha256(data).hexdigest()))
    print("size: %dx%d" % out.size)


if __name__ == "__main__":
    main()
