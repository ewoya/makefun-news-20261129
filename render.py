"""Sunday 29 November 2026 — the day's world news on one page.

Original drawing; every item comes from reporting first published on
28-29 November 2026 (Reuters, AP, AFP, BBC, Xinhua, Anadolu, Asahi, SBS,
Philstar, Guardian Nigeria, NASA, USGS, FDIC, OCC, Taiwan's CEC, China's NBS).
Pure vector geometry with Pillow: no network, fixed fonts, byte-identical runs.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = Path(__file__).parent / 'repo' / 'entry.png'

SANS = '/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf'
SANS_B = '/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
SERIF = '/usr/share/fonts/opentype/urw-base35/NimbusRoman-Regular.otf'
SERIF_B = '/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf'

PAPER = '#f8f4ea'
INK = '#152029'
BODY = '#31424c'
MUTED = '#6d7b7e'
RED = '#a5332c'
BLUE = '#24536e'
GOLD = '#b07c2a'
SEA = '#e2e8e2'
LAND = '#d7d1c1'

im = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(im)

# Every string drawn is recorded so the geometry audit can prove that no text
# leaves the margins and that no two strings collide.
BOXES = []
REC = True


def _text(xy, text, *a, **k):
    font = k.get('font')
    if REC and font is not None:
        x, y = xy[0], xy[1]
        BOXES.append((x, y, x + d.textlength(text, font=font), y + font.size, text))
    return _orig_text(xy, text, *a, **k)


_orig_text = d.text
d.text = _text

_fonts = {}


def f(size, face=SANS):
    key = (size, face)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(face, int(round(size)))
    return _fonts[key]


def tw(text, face):
    return d.textlength(text, font=face)


def wrap(text, face, width):
    rows, row = [], ''
    for word in text.split():
        test = word if not row else row + ' ' + word
        if tw(test, face) <= width:
            row = test
        else:
            if row:
                rows.append(row)
            row = word
    if row:
        rows.append(row)
    return rows


def body(text, x, y, width, size=10, leading=None, color=BODY, face=SANS, maxrows=99):
    font = f(size, face)
    rows = wrap(text, font, width)
    assert len(rows) <= maxrows, (len(rows), maxrows, text)
    step = leading or size * 1.24
    for i, row in enumerate(rows):
        d.text((x, y + i * step), row, font=font, fill=color)
    return y + (len(rows) - 1) * step + size


def caps(text, x, y, size=9.5, color=MUTED, face=SANS_B, track=1.3):
    global REC
    font = f(size, face)
    cx = x
    REC = False
    for ch in text:
        d.text((cx, y), ch, font=font, fill=color)
        cx += tw(ch, font) + track
    REC = True
    BOXES.append((x, y, cx - track, y + font.size, text))
    return cx


def rule(x0, y, x1, color=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def vline(x, y0, y1, color=INK, width=1):
    d.line([(x, y0), (x, y1)], fill=color, width=width)


STATUS_COLOR = {'OFFICIAL': INK, 'REPORTED': BLUE, 'CLAIM': RED, 'DIARY': GOLD}


def tag(text, x, y, fill=RED, fg=PAPER, size=9.6):
    font = f(size, SANS_B)
    w = tw(text, font) + 11
    d.rectangle([x, y, x + w, y + size + 7], fill=fill)
    d.text((x + 5.5, y + 3), text, font=font, fill=fg)
    return x + w


def pill(status, x, y, size=8.6):
    return tag(status, x, y, fill=STATUS_COLOR[status], size=size)


# ---------------------------------------------------------------- masthead
rule(34, 22, 990)
caps('THE DAY IN ONE PAGE', 34, 28, 9.6, color=INK)
caps('30 STORIES  \u00b7  7 REGIONS  \u00b7  12 FIELDS  \u00b7  DRAWN, NOT PHOTOGRAPHED', 596, 28, 8.8)

d.text((30, 42), '29 NOVEMBER 2026', font=f(62, SERIF_B), fill=INK)
caps('SUNDAY', 36, 112, 17, color=RED, track=3.2)
caps('REPORTED 28\u201329 NOV  \u00b7  TIMES AS STATED', 172, 117, 8.4, color=MUTED)
_kx = 706
caps('HOW SURE:', _kx - 58, 119, 7.2, color=INK)
for _n in ('OFFICIAL', 'REPORTED', 'CLAIM'):
    _kx = pill(_n, _kx, 116, 7.0) + 7

# ---------------------------------------------------------------- numbers strip
rule(34, 140, 990)
NUMS = [
    ('460+', 'DRONES RUSSIA SAYS IT SHOT DOWN OVERNIGHT, HEADING FOR MOSCOW'),
    ('$1.83BN', 'WHAT THE US DEPOSIT INSURANCE FUND LOSES WHEN A BANK CLOSES'),
    ('19.65M', 'VOTERS WHO PICKED TAIWAN\u2019S 22 COUNCILS AND 11,051 OFFICES'),
]
for i, (num, label) in enumerate(NUMS):
    NX = 34 + i * 324
    d.text((NX, 146), num, font=f(38, SERIF_B), fill=RED)
    body(label, NX, 186, 300, 8.4, 10.0, MUTED, SANS, 2)
    if i < 2:
        vline(NX + 312, 148, 204, color='#d5cdb8')

# ---------------------------------------------------------------- leads
LY = 210
LW = 306
LXS = [34, 358, 682]
rule(34, 206, 990, width=2)


def card_frame(x, y, h, fill='#efe7d4'):
    d.rectangle([x, y, x + LW, y + h], fill=fill)


# 1 Spain: ballot box + 350 seat arc
card_frame(LXS[0], LY, 92)
for i in range(20):
    ang = math.radians(200 - i * 6.0)
    px = LXS[0] + 150 + 74 * math.cos(ang)
    py = LY + 84 + 40 * math.sin(ang)
    d.rectangle([px - 2.2, py - 2.2, px + 2.2, py + 2.2], fill='#c9bda2')
d.rectangle([LXS[0] + 96, LY + 38, LXS[0] + 186, LY + 82], fill=INK)
d.rectangle([LXS[0] + 130, LY + 26, LXS[0] + 152, LY + 60], fill=PAPER, outline=INK)
d.line([(LXS[0] + 136, LY + 34), (LXS[0] + 146, LY + 34)], fill=RED, width=1)
d.line([(LXS[0] + 136, LY + 40), (LXS[0] + 146, LY + 40)], fill=RED, width=1)
d.line([(LXS[0] + 136, LY + 46), (LXS[0] + 143, LY + 46)], fill=RED, width=1)

# 2 Hormuz: tanker on fire over a sea band, mine in the water
card_frame(LXS[1], LY, 92, '#e7ebe4')
d.rectangle([LXS[1], LY + 56, LXS[1] + LW, LY + 92], fill=SEA)
d.polygon([(LXS[1] + 46, LY + 50), (LXS[1] + 210, LY + 50), (LXS[1] + 196, LY + 68), (LXS[1] + 60, LY + 68)], fill=INK)
d.rectangle([LXS[1] + 118, LY + 30, (LXS[1] + 156), LY + 50], fill=INK)
for i, (fx, fy) in enumerate([(150, 44), (166, 40), (158, 36), (176, 44)]):
    r = 6 + i
    d.ellipse([LXS[1] + fx - r, LY + fy - r, LXS[1] + fx + r, LY + fy + r], fill=GOLD)
for i in range(5):
    d.ellipse([LXS[1] + 146 + i * 5, LY + 12 + i * 3, LXS[1] + 168 + i * 5, LY + 20 + i * 3], fill='#c8c4b6')
for ang in range(0, 360, 45):
    r = 7 if ang % 90 == 0 else 4
    d.line([(LXS[1] + 252, LY + 74), (LXS[1] + 252 + r * math.cos(math.radians(ang)), LY + 74 + r * math.sin(math.radians(ang)))],
           fill=RED, width=2)
d.ellipse([LXS[1] + 246, LY + 68, LXS[1] + 258, LY + 80], fill=INK)

# 3 Taiwan: island with the 11-10 split written on it
card_frame(LXS[2], LY, 92, '#e7ebe4')
TAIWAN = [(0.02, 0.42), (0.10, 0.30), (0.22, 0.24), (0.34, 0.28), (0.44, 0.22), (0.58, 0.20),
          (0.72, 0.28), (0.80, 0.40), (0.86, 0.52), (0.78, 0.66), (0.62, 0.74), (0.48, 0.80),
          (0.36, 0.76), (0.26, 0.66), (0.14, 0.60), (0.06, 0.50)]
d.polygon([(LXS[2] + 60 + u * 190, LY + 8 + v * 76) for u, v in TAIWAN], fill=LAND, outline='#a9a392')
d.polygon([(LXS[2] + 60 + u * 190, LY + 8 + v * 76) for u, v in TAIWAN if v < 0.5], fill='#cfc7b0')
d.text((LXS[2] + 96, LY + 16), '11', font=f(20, SERIF_B), fill=BLUE)
d.text((LXS[2] + 186, LY + 46), '10', font=f(20, SERIF_B), fill=RED)

LEADS = [
    dict(x=LXS[0], tag='SPAIN', status='OFFICIAL',
         head=['Spaniards vote in a', 'snap election over housing'],
         dek='Polls close at 20:00 CET with 350 seats in play. S\u00e1nchez called it after Congress '
             'rejected his housing package and a general strike filled the streets.',
         src='REUTERS \u00b7 EL MUNDO \u00b7 BBC'),
    dict(x=LXS[1], tag='HORMUZ', status='CLAIM',
         head=['A tanker hits a mine', 'and the strait stays shut'],
         dek='Iran\u2019s army says one of three tankers that entered with transponders off burned and '
             'stopped; the others turned back. Tehran keeps the strait shut.',
         src='IRANIAN ARMY VIA ANADOLU \u00b7 DW'),
    dict(x=LXS[2], tag='TAIWAN', status='OFFICIAL',
         head=['KMT holds 11 seats,', 'the DPP\u2019s best in a decade'],
         dek='Eight of 22 counties and cities changed hands; the DPP took Taichung and lost Penghu. '
             'Chiang Wan-an keeps Taipei.',
         src='TAIWAN CEC \u00b7 REUTERS \u00b7 ZAOBAO'),
]

for i, c in enumerate(LEADS):
    x = c['x']
    d.rectangle([x, LY + 100, x + 18, LY + 116], fill=INK)
    d.text((x + 5.5, LY + 102.5), str(i + 1), font=f(10, SANS_B), fill=PAPER)
    tag(c['tag'], x + 22, LY + 100)
    pill(c['status'], x + tw(c['tag'], f(9.6, SANS_B)) + 44, LY + 100)
    y = LY + 122
    for line in c['head']:
        d.text((x, y), line, font=f(17, SERIF_B), fill=INK)
        y += 21
    body(c['dek'], x, y + 2, LW, 9.7, 12.2, BODY, SANS, 3)
    caps(c['src'], x, 420, 8.0)

# ---------------------------------------------------------------- six cards
CY = [440, 570]
CW = 306
cards = [
    dict(num=4, x=LXS[0], y=CY[0], place='RIYADH', status='CLAIM',
         head='Saudi jets stop a missile aimed at Riyadh',
         dek='The Houthis say they hit Riyadh airport and energy sites; a Sanaa strike wounded 15.',
         src='REUTERS \u00b7 AP'),
    dict(num=5, x=LXS[1], y=CY[0], place='KYIV \u00b7 MOSCOW', status='REPORTED',
         head='Drones hit both capitals as the war nears five years',
         dek='At least nine civilians died in Ukraine, which says it made its first laser kill of a jet drone.',
         src='EURONEWS \u00b7 WASHINGTON POST'),
    dict(num=6, x=LXS[2], y=CY[0], place='LOS ANGELES', status='OFFICIAL',
         head='A magnitude 5.0 quake shakes Los Angeles',
         dek='It struck offshore at 09:30 local; tiles fell at LAX and a Delta jet aborted its landing.',
         src='USGS \u00b7 LA FIRE DEPT'),
    dict(num=7, x=LXS[0], y=CY[1], place='INDIANA', status='OFFICIAL',
         head='United Fidelity is the biggest US bank failure in two years',
         dek='$5.9bn of assets and $4.5bn of deposits go to First Citizens at a $2.6bn asset discount.',
         src='OCC \u00b7 FDIC \u00b7 REUTERS'),
    dict(num=8, x=LXS[1], y=CY[1], place='MAGWAY, MYANMAR', status='CLAIM',
         head='A village school is bombed; at least 30 die',
         dek='Opposition groups say four 500lb bombs, 12 shells and seven drones hit a school and monastery.',
         src='NUG STATEMENT \u00b7 REUTERS'),
    dict(num=9, x=LXS[2], y=CY[1], place='VICTORIA, AUSTRALIA', status='REPORTED',
         head='Jess Wilson, 36, becomes Victoria\u2019s 51st premier',
         dek='The Coalition ends 12 years of Labor; she is the first woman to lead a party to victory here.',
         src='SBS NEWS \u00b7 ABC'),
]


def icon(n, x, y):
    """A small drawn vignette, 84 by 84, one per card."""
    s = 84
    d.rectangle([x, y, x + s, y + s], fill='#f2eee1')
    if n == 4:  # skyline + intercept arc + burst
        d.rectangle([x + 8, y + 52, x + 28, y + 76], fill=INK)
        d.rectangle([x + 32, y + 44, x + 56, y + 76], fill=INK)
        d.rectangle([x + 60, y + 58, x + 76, y + 76], fill=INK)
        for i in range(6):
            d.line([(x + 40 + i * 7, y + 44 - i * 3), (x + 46 + i * 7, y + 41 - i * 3)], fill=RED, width=2)
        for ang in range(0, 360, 45):
            r = 6 if ang % 90 == 0 else 3
            d.line([(x + 40, y + 18), (x + 40 + r * math.cos(math.radians(ang)), y + 18 + r * math.sin(math.radians(ang)))],
                   fill=GOLD, width=2)
    elif n == 5:  # two cities + drone triangles
        d.rectangle([x + 6, y + 54, x + 22, y + 76], fill=INK)
        d.rectangle([x + 24, y + 46, x + 40, y + 76], fill=INK)
        d.rectangle([x + 48, y + 56, x + 64, y + 76], fill=INK)
        d.rectangle([x + 66, y + 48, x + 80, y + 76], fill=INK)
        for dx, dy in [(14, 22), (34, 14), (56, 26), (44, 34)]:
            d.polygon([(x + dx, y + dy), (x + dx + 9, y + dy + 4), (x + dx, y + dy + 8)], fill=RED)
        d.line([(x + 4, y + 78), (x + 80, y + 78)], fill=MUTED, width=1)
    elif n == 6:  # quake: cracked ground, waves, a plane pulling up
        for i in range(4):
            d.arc([x + 4 + i * 7, y + 46 + i * 5, x + 80 - i * 7, y + 84], start=200, end=340, fill='#b9b3a1', width=1)
        d.line([(x + 8, y + 62), (x + 26, y + 66), (x + 20, y + 74), (x + 44, y + 70), (x + 58, y + 78)], fill=RED, width=2)
        d.polygon([(x + 46, y + 20), (x + 76, y + 12), (x + 78, y + 18), (x + 50, y + 26)], fill=INK)
        d.line([(x + 46, y + 24), (x + 34, y + 28)], fill=INK, width=2)
        for i in range(3):
            d.rectangle([x + 30 + i * 6, y + 6 + i * 4, x + 34 + i * 6, y + 10 + i * 4], fill=GOLD)
    elif n == 7:  # bank with columns and a red X
        d.polygon([(x + 10, y + 30), (x + 42, y + 12), (x + 74, y + 30)], fill=INK)
        for i in range(4):
            d.rectangle([x + 16 + i * 14, y + 34, x + 22 + i * 14, y + 64], fill=INK)
        d.rectangle([x + 10, y + 64, x + 74, y + 72], fill=INK)
        d.line([(x + 30, y + 34), (x + 56, y + 62)], fill=RED, width=4)
        d.line([(x + 56, y + 34), (x + 30, y + 62)], fill=RED, width=4)
    elif n == 8:  # school with a broken roof, smoke
        d.rectangle([x + 8, y + 40, x + 70, y + 74], fill=INK)
        d.polygon([(x + 4, y + 40), (x + 40, y + 22), (x + 74, y + 40)], fill=INK)
        d.polygon([(x + 40, y + 22), (x + 52, y + 27), (x + 44, y + 30)], fill=GOLD)
        for i in range(3):
            d.rectangle([x + 16 + i * 16, y + 46, x + 26 + i * 16, y + 56], fill=PAPER)
        for i in range(4):
            d.ellipse([x + 30 + i * 6, y + 4 + i * 3, x + 48 + i * 6, y + 12 + i * 3], fill='#c8c4b6')
    elif n == 9:  # Victoria's outline with a starred podium
        VIC = [(0.30, 0.10), (0.62, 0.06), (0.74, 0.26), (0.70, 0.46), (0.52, 0.52), (0.40, 0.62),
               (0.24, 0.52), (0.18, 0.34), (0.22, 0.20)]
        d.polygon([(x + 6 + u * 74, y + 4 + v * 62) for u, v in VIC], fill='#cfc8b4', outline=INK)
        for dx, dy, r in [(56, 58, 5), (46, 66, 4), (66, 68, 4)]:
            d.line([(x + dx - r, y + dy), (x + dx + r, y + dy)], fill=RED, width=2)
            d.line([(x + dx, y + dy - r), (x + dx, y + dy + r)], fill=RED, width=2)
        d.rectangle([x + 6, y + 70, x + 78, y + 78], fill=INK)


for c in cards:
    x, y = c['x'], c['y']
    icon(c['num'], x, y)
    tx = x + 94
    body(f"{c['place']}", tx, y + 1, 150, 8.6, 9.6, INK, SANS_B, 1)
    pill(c['status'], tx + tw(c['place'], f(8.6, SANS_B)) + 6, y - 0.5, 7.4)
    body(c['head'], tx, y + 14, 212, 12.6, 14.6, INK, SANS_B, 2)
    body(c['dek'], tx, y + 52, 212, 8.8, 10.9, BODY, SANS, 3)
    caps(c['src'], x, y + 88, 7.4)
    d.rectangle([x, y, x + 19, y + 15], fill=RED)
    d.text((x + 6, y + 2.5), str(c['num']), font=f(9.6, SANS_B), fill=PAPER)

# ---------------------------------------------------------------- map + date check
MY = 684
MH = 140
MX = 34
MW = 520
d.rectangle([MX, MY, MX + MW, MY + MH], fill='#eef1ea')

CONTINENTS = [
    [(-168, 65), (-160, 71), (-140, 70), (-125, 70), (-110, 68), (-95, 72), (-80, 70), (-60, 60), (-55, 50),
     (-65, 45), (-70, 42), (-75, 35), (-81, 25), (-97, 26), (-105, 20), (-115, 30), (-125, 40), (-125, 48),
     (-135, 58), (-150, 60), (-165, 55)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-35, -5), (-38, -15), (-48, -25), (-58, -35), (-62, -42),
     (-68, -52), (-75, -50), (-73, -40), (-71, -20), (-78, -8)],
    [(-10, 36), (0, 44), (5, 52), (10, 58), (20, 70), (30, 70), (40, 66), (30, 60), (30, 50), (28, 45),
     (20, 40), (12, 38)],
    [(-17, 15), (-10, 28), (0, 32), (10, 37), (20, 32), (32, 31), (35, 25), (43, 12), (51, 12), (42, -2),
     (40, -15), (35, -25), (25, -34), (18, -34), (12, -18), (9, 4), (-8, 5)],
    [(30, 70), (50, 70), (70, 75), (90, 76), (110, 75), (130, 72), (145, 70), (160, 68), (178, 65), (178, 55),
     (160, 55), (145, 45), (140, 35), (125, 30), (122, 22), (110, 20), (100, 10), (95, 15), (88, 22), (80, 10),
     (72, 20), (62, 25), (56, 25), (50, 30), (45, 38), (40, 45), (35, 50)],
    [(114, -22), (122, -18), (130, -12), (142, -11), (146, -19), (153, -25), (150, -37), (140, -38),
     (130, -32), (120, -34), (114, -28)],
]


def project(lon, lat):
    return MX + (lon + 180) / 360 * MW, MY + (90 - lat) / 180 * MH


for poly in CONTINENTS:
    d.polygon([project(lon, lat) for lon, lat in poly], fill=LAND, outline='#bdb6a4')

DOTS = [(-0.1, 51.5), (48.0, 29.4), (44.2, 15.4), (139.7, 35.7), (-15.6, 11.9), (19.8, 41.3),
        (-47.9, -15.8), (35.2, 31.8), (29.0, 41.0), (121.0, 14.6), (45.0, 12.8), (77.2, 28.6),
        (3.4, 6.5), (-99.1, 19.4), (-80.6, 28.4), (-3.0, 53.4), (147.3, -42.9), (36.8, -1.3)]
for lon, lat in DOTS:
    x, y = project(lon, lat)
    d.ellipse([x - 1.7, y - 1.7, x + 1.7, y + 1.7], fill=BLUE)

PINS = [(1, -3.7, 40.4), (2, 56.5, 26.5), (3, 121.2, 23.7), (4, 46.7, 24.7), (5, 30.5, 50.4),
        (6, -118.2, 34.0), (7, -86.1, 39.8), (8, 94.9, 20.2), (9, 145.0, -37.8)]
for num, lon, lat in PINS:
    x, y = project(lon, lat)
    r = 6.2
    d.ellipse([x - r, y - r, x + r, y + r], fill=RED)
    s = str(num)
    d.text((x - tw(s, f(7.4, SANS_B)) / 2, y - 4.6), s, font=f(7.4, SANS_B), fill=PAPER)
caps('NUMBERED PINS = THE NINE STORIES ABOVE  \u00b7  DOTS = THE BRIEFS BELOW', MX + 6, MY + MH + 2, 7.2, color=MUTED)
caps('WHERE IT HAPPENED', MX + 6, MY + 5, 8.2, color=INK)

# date check
DCX = 570
caps('NOT TODAY  \u00b7  WHAT THIS PAGE LEFT OUT', DCX, MY + 4, 8.2, color=RED)
rule(DCX, MY + 16, 990, color='#c9c2ae')
EXCLUDED = [
    ('20 NOV', 'Myanmar\u2019s genocide ruling at the ICJ in The Hague'),
    ('22 NOV', 'COP31 ended without a finance deal for the climate fund'),
    ('25 NOV', 'Brazil recalled its ambassador to Buenos Aires'),
    ('LATER', 'Spain\u2019s result: polls close 20:00 CET, counted after this page'),
    ('LATER', 'NG-25 docks at the station, days after today\u2019s launch'),
]
ey = MY + 16
for stamp, why in EXCLUDED:
    body(stamp, DCX, ey + 0.5, 40, 7.0, 8.4, MUTED, SANS_B, 1)
    body(why, DCX + 42, ey, 392, 7.6, 9.0, BODY, SANS, 2)
    ey += 20
caps('OFFICIAL = AN AUTHORITY\u2019S OWN COUNT  \u00b7  REPORTED = NAMED OUTLETS', DCX, MY + 122, 6.6, color=MUTED)
caps('CLAIM = ONE SIDE\u2019S WORD, NOT CONFIRMED', DCX, MY + 132, 6.6, color=MUTED)

# ---------------------------------------------------------------- briefs
BY = 840
rule(34, BY, 990, width=1)
caps('ALSO ON SUNDAY 29 NOVEMBER', 34, BY + 3, 9.0, color=INK)
caps('21 MORE STORIES ACROSS SEVEN REGIONS', 560, BY + 3, 7.8)

BRIEFS = [
    ('10', 'WASHINGTON', 'Goods deficit widened 10.7% to $149.5bn in October as imports set a record $365.3bn.'),
    ('11', 'MEXICO CITY', 'Sheinbaum files a formal complaint over the DEA\u2019s Sinaloa tip line.'),
    ('12', 'BRASILIA', 'Brazil keeps its envoy home; Milei says he wants no invitation to Lula\u2019s swearing-in.'),
    ('13', 'CAPE CANAVERAL', 'Northrop Grumman\u2019s NG-25 cargo ship is set to launch to the space station today.'),
    ('14', 'LONDON', 'The DWP says a cyber attack forced pension and benefit systems offline.'),
    ('15', 'TIRANA', 'At least 35 people were hurt in anti-government clashes in the Albanian capital.'),
    ('16', 'ISTANBUL', 'A fund collapse chills Turkish capital markets and brings calls to overhaul the regulators.'),
    ('17', 'LIVERPOOL', 'Everton host Liverpool at 12:00 GMT in the day\u2019s headline Premier League fixture.'),
    ('18', 'KUWAIT CITY', 'Kuwait summons Iran\u2019s ambassador over a strike that killed two Italian technicians.'),
    ('19', 'SANAA', 'Saudi strikes on the Houthi-held capital wounded at least 15, the Houthi ministry says.'),
    ('20', 'JERUSALEM', 'Netanyahu, trailing in the polls, appeals to his rival Eisenkot for a unity ticket.'),
    ('21', 'RAMALLAH', 'Eight foreign ministers urge the Palestinian Authority to hold elections by early 2027.'),
    ('22', 'GULF OF ADEN', 'Armed men who boarded a cargo ship off Yemen left it, and the crew is safe, UKMTO says.'),
    ('23', 'BEIJING', 'Industrial profits rose 20.1% year on year in October, the fastest pace in five months.'),
    ('24', 'TOKYO', 'Japan drafts three new security documents. An Osprey from Yokota is missing off Yakushima.'),
    ('25', 'NEW DELHI', 'A special session takes up the delimitation bill; Shiv Sena whips its MPs to attend.'),
    ('26', 'MANILA', 'Duterte\u2019s legal reckoning arrives as the Senate ends its budget debates.'),
    ('27', 'BISSAU', 'ECOWAS tells the transitional authorities to drop their timetable to 2028.'),
    ('28', 'NAIROBI', 'A new report finds only 19% of Africans have social protection.'),
    ('29', 'LAGOS', 'Troops freed 29 kidnapped children in Kaduna and Zamfara, and held 13 collaborators.'),
    ('30', 'HOBART', 'Tasmania will host its first NRL match, the league confirms.'),
]

col_w = 306
rows = 7
for i, (num, place, text) in enumerate(BRIEFS):
    col = i // rows
    row = i % rows
    x = 34 + col * 324
    y = BY + 18 + row * 16.6
    d.text((x, y), num, font=f(8.4, SANS_B), fill=RED)
    line = place + ' \u2014 ' + text
    body(line, x + 20, y - 0.4, 286, 7.6, 8.6, BODY, SANS, 2)

# ---------------------------------------------------------------- footer
rule(34, 974, 990, color='#c9c2ae')
body('Sources: Reuters, AP, AFP, BBC, Xinhua, Anadolu, DW, Asahi, Euronews, SBS, ABC, Philstar, '
     'Guardian Nigeria, Zaobao, NASA, USGS, FDIC, OCC, Taiwan\u2019s CEC, China\u2019s NBS, UKMTO.',
     34, 980, 620, 6.9, 8.2, MUTED, SANS, 2)
body('Every item is drawn here, not photographed, and every item names its place and its outlet. '
     'No other entrant\u2019s work was used.',
     34, 1004, 700, 6.9, 8.2, MUTED, SANS, 2)
d.text((884, 992), '29.11.26', font=f(15, SERIF_B), fill=RED)

# ---------------------------------------------------------------- audit
def audit():
    bad = []
    for x0, y0, x1, y1, t in BOXES:
        if x0 < 20 or x1 > 1004 or y0 < 0 or y1 > 1022:
            bad.append(('outside', t, round(x0), round(y0), round(x1), round(y1)))
    boxes = sorted(BOXES)
    for i in range(len(boxes)):
        a = boxes[i]
        for j in range(i + 1, len(boxes)):
            b = boxes[j]
            if b[0] >= a[2]:
                break
            if b[1] < a[3] - 1.5 and b[3] > a[1] + 1.5:
                bad.append(('overlap', a[4], b[4]))
    assert not bad, bad[:12]
    return len(BOXES)


if __name__ == '__main__':
    OUT.parent.mkdir(parents=True, exist_ok=True)
    print('text boxes:', audit())
    im.save(OUT, format='PNG', optimize=True)
    print('wrote', OUT, im.size, OUT.stat().st_size, 'bytes')
