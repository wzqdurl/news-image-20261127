#!/usr/bin/env python3
"""The World in One Day -- Friday 27 November 2026.

Draws a dense newspaper front page summing up the world news of
Friday 27 November 2026, entirely in code: hand-written 5x7 bitmap font,
own PNG encoder (zlib + struct), standard library only, no network.
Deterministic: two runs write byte-identical files.

Usage: MAKEFUN_OUTPUT_DIR=out python3 main.py   (default /output)
"""
import hashlib
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
INK = (24, 22, 20)
RED = (158, 42, 28)
BLUE = (28, 66, 120)
DARKBLUE = (18, 44, 84)
SKY = (178, 208, 226)
SEA = (46, 98, 150)
TEAL = (18, 96, 92)
GREEN = (46, 110, 58)
GOLD = (198, 148, 32)
ORANGE = (214, 110, 28)
GREY = (110, 106, 98)
LGREY = (226, 220, 208)
MGREY = (200, 193, 180)
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
CREAM2 = (242, 235, 220)
YELLOW = (240, 200, 60)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 cells ('#' set, '.' clear).
FONT = {
'A': ("0###0", "#000#", "#000#", "#####", "#000#", "#000#", "#000#"),
'B': ("####0", "#000#", "#000#", "####0", "#000#", "#000#", "####0"),
'C': ("0####", "#0000", "#0000", "#0000", "#0000", "#0000", "0####"),
'D': ("####0", "#000#", "#000#", "#000#", "#000#", "#000#", "####0"),
'E': ("#####", "#0000", "#0000", "####0", "#0000", "#0000", "#####"),
'F': ("#####", "#0000", "#0000", "####0", "#0000", "#0000", "#0000"),
'G': ("0####", "#0000", "#0000", "#0###", "#000#", "#000#", "0###0"),
'H': ("#000#", "#000#", "#000#", "#####", "#000#", "#000#", "#000#"),
'I': ("#####", "00#00", "00#00", "00#00", "00#00", "00#00", "#####"),
'J': ("00###", "000#0", "000#0", "000#0", "000#0", "#00#0", "0##00"),
'K': ("#000#", "#00#0", "#0#00", "##000", "#0#00", "#00#0", "#000#"),
'L': ("#0000", "#0000", "#0000", "#0000", "#0000", "#0000", "#####"),
'M': ("#000#", "##0##", "#0#0#", "#0#0#", "#000#", "#000#", "#000#"),
'N': ("#000#", "##00#", "##00#", "#0#0#", "#00##", "#00##", "#000#"),
'O': ("0###0", "#000#", "#000#", "#000#", "#000#", "#000#", "0###0"),
'P': ("####0", "#000#", "#000#", "####0", "#0000", "#0000", "#0000"),
'Q': ("0###0", "#000#", "#000#", "#000#", "#0#0#", "#00#0", "0##0#"),
'R': ("####0", "#000#", "#000#", "####0", "#0#00", "#00#0", "#000#"),
'S': ("0####", "#0000", "#0000", "0###0", "0000#", "0000#", "####0"),
'T': ("#####", "00#00", "00#00", "00#00", "00#00", "00#00", "00#00"),
'U': ("#000#", "#000#", "#000#", "#000#", "#000#", "#000#", "0###0"),
'V': ("#000#", "#000#", "#000#", "#000#", "#000#", "0#0#0", "00#00"),
'W': ("#000#", "#000#", "#000#", "#0#0#", "#0#0#", "##0##", "#000#"),
'X': ("#000#", "#000#", "0#0#0", "00#00", "0#0#0", "#000#", "#000#"),
'Y': ("#000#", "#000#", "0#0#0", "00#00", "00#00", "00#00", "00#00"),
'Z': ("#####", "0000#", "000#0", "00#00", "0#000", "#0000", "#####"),
'a': ("00000", "00000", "0###0", "0000#", "0####", "#000#", "0###0"),
'b': ("#0000", "#0000", "####0", "#000#", "#000#", "#000#", "####0"),
'c': ("00000", "00000", "0####", "#0000", "#0000", "#0000", "0####"),
'd': ("0000#", "0000#", "0####", "#000#", "#000#", "#000#", "0####"),
'e': ("00000", "00000", "0###0", "#000#", "#####", "#0000", "0###0"),
'f': ("00##0", "0#00#", "0#000", "####0", "0#000", "0#000", "0#000"),
'g': ("00000", "00000", "0####", "#000#", "#000#", "0####", "0000#"),
'h': ("#0000", "#0000", "####0", "#000#", "#000#", "#000#", "#000#"),
'i': ("00000", "00#00", "00000", "0##00", "00#00", "00#00", "0###0"),
'j': ("00000", "000#0", "00000", "00##0", "000#0", "000#0", "000#0"),
'k': ("#0000", "#0000", "#00#0", "#0#00", "##000", "#0#00", "#00#0"),
'l': ("0##00", "00#00", "00#00", "00#00", "00#00", "00#00", "0###0"),
'm': ("00000", "00000", "##0#0", "#0#0#", "#0#0#", "#0#0#", "#0#0#"),
'n': ("00000", "00000", "####0", "#000#", "#000#", "#000#", "#000#"),
'o': ("00000", "00000", "0###0", "#000#", "#000#", "#000#", "0###0"),
'p': ("00000", "00000", "####0", "#000#", "#000#", "####0", "#0000"),
'q': ("00000", "00000", "0####", "#000#", "#000#", "0####", "0000#"),
'r': ("00000", "00000", "#0##0", "##00#", "#0000", "#0000", "#0000"),
's': ("00000", "00000", "0####", "#0000", "0###0", "0000#", "####0"),
't': ("0#000", "0#000", "####0", "0#000", "0#000", "0#00#", "00##0"),
'u': ("00000", "00000", "#000#", "#000#", "#000#", "#00##", "0##0#"),
'v': ("00000", "00000", "#000#", "#000#", "#000#", "0#0#0", "00#00"),
'w': ("00000", "00000", "#000#", "#0#0#", "#0#0#", "#0#0#", "0#0#0"),
'x': ("00000", "00000", "#000#", "0#0#0", "00#00", "0#0#0", "#000#"),
'y': ("00000", "00000", "#000#", "#000#", "#000#", "0####", "0000#"),
'z': ("00000", "00000", "#####", "000#0", "00#00", "0#000", "#####"),
'0': ("0###0", "#00##", "#0#0#", "##00#", "#000#", "#000#", "0###0"),
'1': ("00#00", "0##00", "00#00", "00#00", "00#00", "00#00", "0###0"),
'2': ("0###0", "#000#", "0000#", "000#0", "00#00", "0#000", "#####"),
'3': ("####0", "0000#", "0000#", "0###0", "0000#", "0000#", "####0"),
'4': ("000#0", "00##0", "0#0#0", "#00#0", "#####", "000#0", "000#0"),
'5': ("#####", "#0000", "####0", "0000#", "0000#", "#000#", "0###0"),
'6': ("0###0", "#0000", "#0000", "####0", "#000#", "#000#", "0###0"),
'7': ("#####", "0000#", "000#0", "000#0", "00#00", "00#00", "00#00"),
'8': ("0###0", "#000#", "#000#", "0###0", "#000#", "#000#", "0###0"),
'9': ("0###0", "#000#", "#000#", "0####", "0000#", "0000#", "0###0"),
' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
'.': ("00000", "00000", "00000", "00000", "00000", "0##00", "0##00"),
',': ("00000", "00000", "00000", "00000", "0##00", "0##00", "0#000"),
':': ("00000", "0##00", "0##00", "00000", "0##00", "0##00", "00000"),
';': ("00000", "0##00", "0##00", "00000", "0##00", "0##00", "0#000"),
'!': ("00#00", "00#00", "00#00", "00#00", "00#00", "00000", "00#00"),
'?': ("0###0", "#000#", "0000#", "000#0", "00#00", "00000", "00#00"),
"'": ("00#00", "00#00", "0#000", "00000", "00000", "00000", "00000"),
'"': ("0#0#0", "0#0#0", "0#0#0", "00000", "00000", "00000", "00000"),
'(': ("000#0", "00#00", "0#000", "0#000", "0#000", "00#00", "000#0"),
')': ("0#000", "00#00", "000#0", "000#0", "000#0", "00#00", "0#000"),
'-': ("00000", "00000", "00000", "0###0", "00000", "00000", "00000"),
'/': ("0000#", "0000#", "000#0", "00#00", "0#000", "#0000", "#0000"),
'%': ("##00#", "##0#0", "000#0", "00#00", "0#000", "#0##0", "#00##"),
'$': ("00#00", "0####", "#0#00", "0###0", "00#0#", "####0", "00#00"),
'+': ("00000", "00#00", "00#00", "#####", "00#00", "00#00", "00000"),
'=': ("00000", "00000", "#####", "00000", "#####", "00000", "00000"),
'&': ("0##00", "#00#0", "#00#0", "0#000", "#0#0#", "#00#0", "0##0#"),
'*': ("00000", "0#0#0", "00#00", "#####", "00#00", "0#0#0", "00000"),
'\u00b7': ("00000", "00000", "00000", "0##00", "0##00", "00000", "00000"),
'\u20ac': ("00###", "0#000", "#0000", "#0###", "#0000", "0#000", "00###"),
'~': ("00000", "00000", "0##0#", "#0#0#", "00000", "00000", "00000"),
'#': ("0#0#0", "0#0#0", "#####", "0#0#0", "#####", "0#0#0", "0#0#0"),
}

# ---------------------------------------------------------------- canvas
BOXES = []  # registered text boxes (x0, y0, x1, y1, label) for overlap check


def reg_box(x, y, w, h, label):
    BOXES.append((x, y, x + w, y + h, label))


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0, y0, 1, 1, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            inner = int(((r - t) * (r - t) - dy * dy) ** 0.5) if abs(dy) < r - t else 0
            self.fill_rect(cx - dx, cy + dy, dx - inner, 1, c)
            self.fill_rect(cx + inner, cy + dy, dx - inner + 1, 1, c)

    def polygon(self, pts, c):
        # scanline fill, pts = [(x, y), ...]
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        self.polygon([(x0, y0), (x1, y1), (x2, y2)], c)

    def blit(self, src, dx, dy):
        for yy in range(src.h):
            sy = dy + yy
            if 0 <= sy < self.h:
                i0 = (sy * self.w + dx) * 3
                j0 = yy * src.w * 3
                self.px[i0:i0 + src.w * 3] = src.px[j0:j0 + src.w * 3]


# ------------------------------------------------------------------- text
def text_width(s, scale):
    for ch in s:
        if ch not in FONT:
            raise ValueError("missing glyph for %r" % ch)
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color, bold=False, label="text", register=True):
    """Draw text at top-left (x, y); glyph cell is 5x7 * scale. Returns width."""
    for ch in s:
        if ch not in FONT:
            raise ValueError("missing glyph for %r" % ch)
    w = text_width(s, scale)
    cx = x
    for ch in s:
        rows = FONT[ch]
        for ry in range(7):
            row = rows[ry]
            for rx in range(5):
                if row[rx] == '#':
                    cv.fill_rect(cx + rx * scale, y + ry * scale, scale, scale, color)
                    if bold:
                        cv.fill_rect(cx + rx * scale + 1, y + ry * scale, scale, scale, color)
        cx += 6 * scale
    if register:
        reg_box(x, y, w + (1 if bold else 0), 7 * scale, label)
    return w + (1 if bold else 0)


def draw_text_centered(cv, cx, y, s, scale, color, bold=False, label="text"):
    w = text_width(s, scale) + (1 if bold else 0)
    return draw_text(cv, cx - w // 2, y, s, scale, color, bold=bold, label=label)


def wrap_text(s, max_w, scale, max_lines):
    """Greedy wrap by measured glyph width. Raises if it cannot fit."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if not cur:
                raise ValueError("single word too wide: %r" % word)
            lines.append(cur)
            cur = word
            if len(lines) >= max_lines:
                raise ValueError("text needs more than %d lines: %r" % (max_lines, s))
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError("text needs more than %d lines: %r" % (max_lines, s))
    return lines


def draw_block(cv, x, y, s, scale, color, max_w, max_lines, line_h,
               bold=False, label="block"):
    """Wrap and draw a block of text. Returns block height."""
    lines = wrap_text(s, max_w, scale, max_lines)
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * line_h, ln, scale, color, bold=bold, label=label)
    return len(lines) * line_h


# -------------------------------------------------------------- self checks
def check_no_overlap():
    for i in range(len(BOXES)):
        a = BOXES[i]
        for j in range(i + 1, len(BOXES)):
            b = BOXES[j]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                raise ValueError("text boxes overlap: %r %r vs %r %r" % (a, b, a[4], b[4]))

# ---------------------------------------------------------------- content
# All facts from NEWS.md only. REPORTED items are labelled as such.

PANELS = [
    ("BLOCKADE", "US disables ship off Iran",
     "Munitions hit the stern of the M/V Pacific Archer; crew unharmed. "
     "Iran vows the Strait of Hormuz stays shut.",
     "ship"),
    ("UKRAINE", "155 drones overnight",
     "155 drones fired; 110 downed; hits at 27 sites; 1 killed, power "
     "out in 6 regions; Estonia scrambles jets.",
     "drones"),
    ("EU", "Summit ends with no deal",
     "After 12+ hours in Brussels, leaders fail to agree the 2028-34 "
     "budget; 24 of 27 back a EUR 45bn loan for Ukraine.",
     "eu"),
    ("MECCA PACT", "Erdogan signs defence pact",
     "Turkey approves the Mecca Joint Defence Agreement with Pakistan and "
     "Saudi Arabia; talks in Islamabad Fri-Sat.",
     "flags"),
    ("YEMEN", "Riyadh hit again; 11 killed in Taiz",
     "Coalition downs 2 drones over Riyadh, a missile aimed at Makkah. "
     "Houthis say a strike kills 11 in Taiz. REPORTED.",
     "intercept"),
    ("NEW ZEALAND", "Hung parliament",
     "Ruling coalition holds 65 of 130 seats, one short of a majority; "
     "Opportunity Party, new with 7 seats, is kingmaker.",
     "seats"),
    ("KARACHI", "Collapse toll rises to 8",
     "Six-storey building under construction collapsed Wed in Baloch "
     "Colony; 13 still missing, 14 hurt; chief sacked.",
     "collapse"),
    ("OIL", "Brent $97.71, first gain in 4 weeks",
     "Brent +1.2% to $97.71; WTI $86.27; gold ~$3,565 near a 15-month "
     "low; OPEC+ meets Sunday.",
     "oil"),
    ("USA", "Thanksgiving storm knocks out power",
     "Storm batters the US East Coast on Thanksgiving; 800,000+ without "
     "power; flooding, heavy snow and flight delays.",
     "storm"),
    ("SPAIN", "Snap vote Sunday",
     "Campaign ends ahead of Sunday's snap vote; Vox could be the first "
     "far-right party in government since Franco.",
     "ballot"),
    ("CYBER", "FIFA and AFP hit",
     "FIFA hit by a criminal cyberattack; hackers get personal and "
     "business data. AFP shuts its content platform.",
     "cyber"),
    ("DUTERTE", "ICC trial opens Monday",
     "Duterte's trial on three counts of crimes against humanity opens "
     "Monday in The Hague; he denies the charges.",
     "court"),
    ("TRADE", "US goods deficit widens sharply",
     "The US goods trade deficit widens sharply in October; Republicans "
     "rethink tariffs, giving Democrats an opening.",
     "trade"),
]

ALSO = [
    "Washington pushed Venezuela, Iraq to consider leaving OPEC.",
    "Nvidia halts server shipments to 4 Southeast Asian countries.",
    "Nvidia Blackwell chips turn up at China site tied to Alice Huang.",
    "JP Morgan: 24 million jobs at risk globally over 5 years due to AI.",
    "SAP to cut 10,000 jobs.",
    "Zelenskyy questions Trump's 'friend' reference to Putin.",
    "Chinese stocks post biggest daily rise in about 2 years.",
    "Taiwan local elections: Taipei mayoral race a cliffhanger.",
    "Russian hybrid attacks could cause a mass-casualty event in Europe, report warns.",
    "India mega-wedding: ~500,000 attend, with helipads, horses, 500 chefs.",
    "FAO/WFP: hunger to worsen in 16 hotspots; famine risk in Sudan, South Sudan.",
    "Iraq closes unofficial border crossings with Iran; crackdown on armed factions.",
    "Armenia: Russian border guards depart.",
    "South Korea repatriates North Korean nationals.",
    "REPORTED: Ukraine says North Korea suspended missile shipments to Russia.",
    "Ecuador accuses Colombian forces of bombing inside its territory.",
    "Ethiopia accuses Eritrea of backing hostile groups.",
    "Cargo ship sinks off Cuba: 1 dead, 3 missing.",
    "Mexico's Sheinbaum backs Cuba, opposes blockades.",
    "Russia and Ukraine exchange bodies of fallen soldiers at Nova Guta.",
    "Finland extends Border Security Act to end-2028; Russia border stays shut.",
    "Spain backs Pablo Hernandez de Cos for ECB president.",
    "REPORTED: US deploys a second aircraft carrier to the Middle East.",
]

DATECHECK = [
    "Kuwait drones kill 2 Italians (Thu 26 Nov)",
    "Jazan refinery hit, 1 Nepali worker killed (Thu 26 Nov)",
    "Gaza: 10 killed Thu (26 Nov)",
    "Bangkok refinery blast, 9 hurt (Thu 26 Nov)",
    "Ebola passes 12,000 cases, 5,904 deaths (Thu 26 Nov)",
    "Trump details Mar-a-Lago talks with NATO chief Rutte (Thu 26 Nov)",
    "Trump tariff salvo on 14 trading partners (Wed 25 Nov)",
    "Egypt highway fire kills 30 near Cairo (Wed 25 Nov)",
    "Macy's 100th Thanksgiving parade marches (Thu 26 Nov)",
    "UK net migration falls to 77,000 (Thu 26 Nov)",
    "Dow's first close above 50,000 (Tue 24 Nov)",
]

NUMBERS = [
    ("BRENT $97.71 +1.2%", "WTI $86.27 +3.1% - GOLD ~$3,565"),
    ("155 DRONES OVERNIGHT", "110 DOWNED - 27 HITS - 1 KILLED"),
    ("KARACHI: 8 KILLED, 13 MISSING", "NZ 65 OF 130 - EU EUR 45BN"),
    ("TAIZ: 11 KILLED - 2 DRONES DOWNED", "800,000 WITHOUT POWER IN US"),
]

FILL_CELLS = [
    ("THE DAY IN NUMBERS", [
        "155 drones fired at Ukraine",
        "110 drones downed",
        "27 sites hit - 1 killed",
        "8 killed in Karachi collapse",
        "13 still missing in Karachi",
        "800,000+ without power in US",
    ]),
    ("MARKETS", [
        "Brent $97.71 +1.2%",
        "WTI $86.27 +3.1%",
        "Gold ~$3,565, near 15-month low",
        "First weekly gain in 4 weeks",
        "OPEC+ meets Sunday",
    ]),
    ("WORLD AT A GLANCE", [
        "24 of 27 EU states back EUR 45bn loan",
        "Opportunity Party: 7 seats, kingmaker",
        "2 drones downed over Riyadh",
        "~500,000 attend India mega-wedding",
        "24 million jobs at risk over 5 years",
    ]),
]

SOURCES = ("SOURCES: Reuters - AP - AFP - Al Jazeera - Kyiv Post - "
           "Kyiv Independent - Ukrainska Pravda - Dawn - Arab News - "
           "Xinhua - Economic Times - Daily Mirror. All stories verified "
           "27 November 2026.")

# Map pins: (story number, lat, lon, badge offset dx, dy from true point)
PINS = [
    (1, 25.5, 58.5, -34, -26),    # Gulf of Oman
    (2, 50.45, 30.52, 10, -14),   # Kyiv
    (3, 50.85, 4.35, -30, 8),    # Brussels
    (4, 39.93, 32.86, 12, 12),    # Ankara
    (5, 24.71, 46.68, -30, 16),   # Riyadh
    (6, -41.29, 174.78, -44, -10),  # Wellington
    (7, 24.86, 67.01, 8, -26),    # Karachi
    (8, 26.5, 56.3, 22, 8),       # Strait of Hormuz
    (9, 40.71, -74.0, -36, -24),  # New York
    (10, 40.42, -3.70, -10, 20),  # Madrid
    (11, 48.86, 2.35, -44, -14),  # Paris
    (12, 52.07, 4.32, 14, -10),   # The Hague
    (13, 38.9, -77.04, -8, 18),   # Washington
]

# Coarse continent outlines in (lon, lat), equirectangular.
CONTINENTS = [
    [(-166, 68), (-158, 71), (-148, 70), (-140, 70), (-132, 68),
     (-125, 71), (-118, 73), (-110, 72), (-105, 68), (-100, 69),
     (-95, 69), (-90, 73), (-85, 74), (-80, 73), (-78, 70), (-75, 68),
     (-72, 62), (-68, 58), (-64, 60), (-60, 55), (-55, 52), (-53, 47),
     (-59, 45), (-65, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-87, 30), (-90, 29), (-94, 29), (-97, 26),
     (-97, 22), (-94, 18), (-90, 16), (-86, 13), (-83, 9), (-79, 8),
     (-81, 7), (-84, 10), (-87, 13), (-90, 14), (-93, 15), (-96, 16),
     (-100, 18), (-104, 20), (-107, 23), (-110, 24), (-114, 28),
     (-117, 32), (-120, 34), (-123, 38), (-124, 42), (-124, 46),
     (-126, 49), (-130, 54), (-135, 57), (-140, 60), (-148, 60),
     (-155, 58), (-162, 58), (-166, 60)],
    [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74),
     (-28, 78), (-40, 80), (-55, 78), (-60, 74), (-58, 68)],
    [(-79, 8), (-77, 5), (-75, 10), (-72, 12), (-68, 11), (-64, 10),
     (-60, 8), (-55, 6), (-52, 4), (-50, 0), (-48, -2), (-44, -3),
     (-40, -5), (-35, -8), (-37, -11), (-39, -15), (-40, -20),
     (-42, -23), (-46, -24), (-48, -27), (-52, -32), (-55, -35),
     (-58, -38), (-62, -41), (-65, -45), (-68, -50), (-70, -54),
     (-73, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -23),
     (-70, -18), (-75, -15), (-78, -10), (-80, -6), (-81, -3),
     (-80, 0), (-79, 4)],
    [(-17, 15), (-16, 20), (-14, 25), (-10, 29), (-6, 33), (-2, 35),
     (3, 37), (10, 37), (15, 33), (20, 32), (25, 32), (30, 31),
     (32, 31), (34, 28), (35, 24), (37, 20), (39, 16), (41, 12),
     (43, 11), (48, 11), (51, 10), (48, 5), (46, 0), (42, -3),
     (40, -8), (39, -13), (38, -18), (36, -23), (34, -26), (32, -29),
     (28, -33), (24, -34), (19, -35), (16, -32), (14, -28), (12, -22),
     (13, -17), (12, -12), (10, -6), (9, 0), (9, 4), (4, 6), (-2, 5),
     (-8, 4), (-12, 8), (-15, 11)],
    [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50),
     (0, 50), (2, 51), (4, 53), (7, 54), (8, 57), (10, 59), (6, 60),
     (5, 62), (8, 64), (12, 66), (16, 68), (20, 70), (25, 71),
     (30, 70), (32, 68), (35, 66), (40, 67), (45, 68), (50, 69),
     (55, 69), (60, 69), (65, 68), (68, 70), (72, 72), (75, 73),
     (80, 73), (85, 74), (90, 75), (95, 76), (100, 77), (105, 77),
     (110, 74), (115, 73), (120, 72), (125, 72), (130, 71), (135, 71),
     (140, 72), (145, 72), (150, 70), (155, 69), (160, 69), (165, 66),
     (170, 66), (175, 65), (178, 65), (175, 62), (170, 60), (165, 59),
     (162, 56), (160, 52), (158, 51), (156, 52), (150, 59), (145, 59),
     (142, 55), (140, 52), (138, 46), (135, 43), (132, 42), (129, 40),
     (127, 39), (124, 38), (122, 37), (120, 34), (118, 30), (115, 25),
     (112, 22), (110, 20), (108, 18), (106, 14), (104, 10), (102, 8),
     (100, 7), (98, 9), (97, 12), (95, 16), (93, 18), (91, 22),
     (89, 22), (87, 21), (85, 19), (83, 17), (80, 14), (78, 9),
     (76, 10), (74, 14), (72, 19), (70, 21), (68, 23), (66, 25),
     (63, 25), (60, 25), (57, 26), (55, 26), (52, 26), (50, 28),
     (48, 30), (46, 30), (43, 29), (40, 30), (38, 32), (36, 36),
     (34, 36), (31, 36), (28, 38), (26, 40), (23, 38), (22, 37),
     (20, 40), (18, 42), (15, 44), (12, 44), (10, 44), (7, 44),
     (4, 43), (1, 42), (-1, 40), (-3, 38), (-6, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 58), (0, 54), (1, 52),
     (-2, 50)],
    [(130, 31), (131, 33), (133, 34), (135, 35), (137, 36), (139, 37),
     (140, 39), (141, 41), (142, 43), (144, 44), (143, 42), (141, 39),
     (140, 36), (138, 35), (136, 34), (133, 33)],
    [(113, -22), (113, -26), (114, -30), (115, -33), (118, -35),
     (122, -34), (126, -32), (129, -32), (132, -32), (135, -35),
     (137, -35), (140, -38), (143, -39), (146, -39), (149, -37),
     (151, -34), (153, -31), (153, -28), (151, -24), (149, -20),
     (146, -19), (143, -16), (142, -13), (141, -11), (138, -12),
     (136, -12), (135, -15), (132, -12), (130, -13), (127, -14),
     (124, -15), (121, -17), (118, -20), (115, -21)],
    [(166, -46), (168, -44), (170, -43), (172, -41), (174, -40),
     (176, -38), (178, -37), (176, -38), (174, -40), (172, -42),
     (170, -44), (168, -46)],
    [(44, -16), (46, -14), (49, -15), (50, -17), (49, -20), (48, -23),
     (46, -25), (44, -25), (43, -22), (43, -18)],
    [(109, 1), (111, 3), (114, 4), (117, 6), (119, 3), (118, 0),
     (116, -2), (113, -3), (110, -2)],
    [(95, 5), (97, 4), (99, 2), (101, 0), (103, -2), (105, -4),
     (106, -6), (104, -6), (102, -4), (100, -1), (98, 2), (96, 4)],
    [(105, -6), (107, -7), (110, -7), (113, -7), (114, -8), (112, -8),
     (109, -8), (106, -7)],
    [(131, -1), (134, -2), (137, -2), (140, -3), (143, -4), (146, -6),
     (148, -8), (150, -9), (147, -9), (144, -8), (141, -8), (138, -7),
     (135, -5), (132, -3)],
]

# ------------------------------------------------------------------ scenes
def scene_ship(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y + h - 12, w, 12, SEA)
    cv.fill_rect(x, y + h - 14, w, 2, (200, 220, 235))
    # hull
    cv.polygon([(x + 8, y + h - 14), (x + w - 14, y + h - 14),
                (x + w - 26, y + h - 2), (x + 16, y + h - 2)], INK)
    cv.fill_rect(x + 20, y + h - 22, 34, 8, (120, 30, 22))
    cv.fill_rect(x + 28, y + h - 26, 18, 4, WHITE)
    cv.fill_rect(x + 60, y + h - 28, 3, 14, INK)  # mast
    cv.fill_rect(x + 58, y + h - 30, 10, 3, RED)  # flag
    # explosion at stern (kept inside the scene box)
    cx, cy = x + 12, y + 10
    for (dx, dy, r, c) in [(0, 0, 6, ORANGE), (-4, -3, 4, YELLOW),
                           (4, -3, 4, RED), (-3, 3, 3, YELLOW),
                           (5, 2, 3, ORANGE)]:
        cv.circle(cx + dx, cy + dy, r, c)
    for (dx, dy) in [(-8, -7), (8, -8), (-9, 1), (9, 4)]:
        cv.line(cx, cy, cx + dx, cy + dy, YELLOW)


def scene_drones(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, DARKBLUE)
    # skyline
    base = y + h
    for (bx, bw, bh) in [(0, 18, 16), (20, 14, 24), (36, 20, 12),
                          (58, 14, 20), (74, 18, 14), (94, 16, 22)]:
        cv.fill_rect(x + bx, base - bh, bw, bh, (8, 20, 44))
    for (bx, bw, bh) in [(0, 18, 16), (20, 14, 24), (36, 20, 12),
                          (58, 14, 20), (74, 18, 14), (94, 16, 22)]:
        for wy in range(base - bh + 3, base - 2, 6):
            cv.fill_rect(x + bx + 4, wy, 3, 3, YELLOW)
    # drones: small X bodies with rotor dots
    for (dx, dy) in [(24, 8), (58, 4), (88, 12)]:
        cx, cy = x + dx, y + dy
        cv.line(cx - 5, cy - 3, cx + 5, cy + 3, WHITE)
        cv.line(cx - 5, cy + 3, cx + 5, cy - 3, WHITE)
        cv.circle(cx - 6, cy - 4, 2, LGREY)
        cv.circle(cx + 6, cy - 4, 2, LGREY)
        cv.circle(cx - 6, cy + 4, 2, LGREY)
        cv.circle(cx + 6, cy + 4, 2, LGREY)
    # intercept flashes
    cv.circle(x + 40, y + 18, 3, RED)
    cv.circle(x + 78, y + 22, 3, ORANGE)


def scene_eu(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (214, 226, 240))
    # building facade
    cv.fill_rect(x + 12, y + 14, w - 24, h - 14, (210, 198, 176))
    cv.fill_rect(x + 12, y + 14, w - 24, 6, (150, 138, 118))
    for i in range(5):
        cv.fill_rect(x + 20 + i * 18, y + 24, 8, h - 26, (150, 138, 118))
    cv.fill_rect(x + 12, y + h - 4, w - 24, 4, (150, 138, 118))
    # circle of stars on blue disc (kept inside the scene box)
    cx, cy = x + w // 2, y + 8
    cv.circle(cx, cy, 7, BLUE)
    import math as _m
    for k in range(12):
        a = 2 * _m.pi * k / 12 - _m.pi / 2
        cv.circle(int(cx + 5 * _m.cos(a)), int(cy + 5 * _m.sin(a)), 1, YELLOW)


def scene_flags(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, CREAM2)
    # three abstract flags on poles
    flags = [(RED, WHITE, None), (GREEN, WHITE, None), (RED, WHITE, GREEN)]
    for i, (c1, c2, c3) in enumerate(flags):
        fx = x + 8 + i * 36
        cv.fill_rect(fx, y + 6, 3, h - 10, INK)
        cv.fill_rect(fx + 3, y + 6, 28, 16, c1)
        if c3 is not None:
            cv.fill_rect(fx + 3, y + 14, 28, 8, c3)
        else:
            cv.fill_rect(fx + 3, y + 12, 28, 4, c2)
        cv.circle(fx + 17, y + 14, 4, c2)
    # table arc below
    cv.fill_rect(x + 6, y + h - 8, w - 12, 5, (120, 90, 60))
    cv.fill_rect(x + 10, y + h - 3, 4, 3, (120, 90, 60))
    cv.fill_rect(x + w - 14, y + h - 3, 4, 3, (120, 90, 60))


def scene_intercept(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (30, 24, 40))
    # city lights
    for (bx, bw, bh) in [(0, 20, 10), (24, 16, 14), (44, 22, 8),
                          (70, 18, 12), (92, 16, 9)]:
        cv.fill_rect(x + bx, y + h - bh, bw, bh, (60, 52, 70))
        cv.fill_rect(x + bx + 4, y + h - bh + 3, 3, 3, YELLOW)
    # incoming drone + interceptor trails
    cv.line(x + 12, y + 6, x + 40, y + 22, ORANGE)
    cv.line(x + 96, y + 4, x + 66, y + 20, YELLOW)
    cv.circle(x + 40, y + 22, 3, ORANGE)
    cv.circle(x + 66, y + 20, 3, YELLOW)
    cv.circle(x + 53, y + 14, 2, WHITE)
    # small drone shape
    cv.line(x + 8, y + 4, x + 16, y + 8, WHITE)
    cv.line(x + 16, y + 4, x + 8, y + 8, WHITE)


def scene_seats(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, CREAM2)
    # parliament: 130 seats as 13x10 grid, centred, kept inside the box
    gx, gy = x + (w - 13 * 8) // 2, y
    for row in range(10):
        for col in range(13):
            n = row * 13 + col
            if n < 65:
                c = RED
            elif n < 65 + 7:
                c = GOLD
            else:
                c = MGREY
            cv.fill_rect(gx + col * 8, gy + row * 3, 6, 2, c)


def scene_collapse(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (232, 222, 204))
    # standing frame, tilted slabs, rubble
    cv.fill_rect(x + 10, y + 2, 4, h - 14, (140, 128, 108))
    cv.fill_rect(x + 34, y + 6, 4, h - 18, (140, 128, 108))
    cv.polygon([(x + 8, y + 8), (x + 46, y + 2), (x + 48, y + 8),
                (x + 10, y + 14)], (170, 158, 136))
    cv.polygon([(x + 12, y + 22), (x + 52, y + 16), (x + 54, y + 22),
                (x + 14, y + 28)], (150, 138, 118))
    cv.polygon([(x + 20, y + h - 12), (x + 60, y + h - 22),
                (x + 96, y + h - 10), (x + 70, y + h - 2),
                (x + 30, y + h - 2)], (120, 108, 88))
    cv.triangle(x + 70, y + h - 14, x + 84, y + h - 26, x + 96, y + h - 12,
                (140, 128, 108))
    cv.fill_rect(x + 58, y + h - 30, 10, 4, (100, 88, 70))
    # dust
    cv.circle(x + 88, y + 10, 3, (210, 200, 182))
    cv.circle(x + 96, y + 16, 2, (210, 200, 182))


def scene_oil(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (238, 228, 210))
    # derrick
    bx = x + 12
    cv.polygon([(bx, y + h - 4), (bx + 8, y + 4), (bx + 16, y + h - 4)],
               (90, 70, 50))
    cv.fill_rect(bx + 6, y + 4, 4, 6, (90, 70, 50))
    cv.line(bx + 10, y + 6, bx + 26, y + 2, (90, 70, 50))
    cv.fill_rect(bx + 24, y + 2, 4, 8, (90, 70, 50))
    # barrel
    cv.fill_rect(x + 34, y + h - 14, 12, 14, RED)
    cv.fill_rect(x + 34, y + h - 11, 12, 1, INK)
    cv.fill_rect(x + 34, y + h - 5, 12, 1, INK)
    # rising chart (kept inside the scene box)
    pts = [(x + 54, y + h - 8), (x + 66, y + h - 12), (x + 78, y + h - 10),
           (x + 90, y + h - 18), (x + 102, y + h - 22)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], GREEN)
    for p in pts:
        cv.circle(p[0], p[1], 2, GREEN)
    cv.triangle(x + 100, y + h - 26, x + 108, y + h - 26, x + 104, y + h - 20,
                GREEN)


def scene_storm(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (200, 208, 220))
    # houses first (bottom), then cloud and lightning in front
    for (hx, hw) in [(6, 26), (38, 26), (70, 26)]:
        cv.fill_rect(x + hx, y + h - 12, hw, 12, (90, 70, 60))
        cv.triangle(x + hx - 2, y + h - 12, x + hx + hw // 2, y + h - 18,
                    x + hx + hw + 2, y + h - 12, (60, 48, 42))
        cv.fill_rect(x + hx + 6, y + h - 8, 5, 5, (20, 20, 24))
    # dark cloud (kept inside the scene box)
    for (cx, cy, r) in [(28, 8, 7), (48, 8, 8), (68, 8, 7), (88, 10, 6)]:
        cv.circle(x + cx, y + cy, r, (70, 74, 84))
    cv.fill_rect(x + 18, y + 10, 80, 6, (70, 74, 84))
    # lightning (kept inside the scene box)
    cv.polygon([(x + 52, y + 16), (x + 58, y + 16), (x + 53, y + 21),
                (x + 58, y + 21), (x + 50, y + 27), (x + 53, y + 21),
                (x + 48, y + 21)], YELLOW)
    # rain in the gaps between houses
    for rx in [2, 34, 66, 100]:
        cv.line(x + rx, y + 18, x + rx - 3, y + 24, (120, 140, 160))


def scene_ballot(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, CREAM2)
    # flag stripes behind (kept inside the scene box)
    cv.fill_rect(x, y, w, 3, RED)
    cv.fill_rect(x, y + 3, w, 3, YELLOW)
    cv.fill_rect(x, y + 6, w, 3, RED)
    # hand dropping the ballot
    cv.fill_rect(x + 56, y + 4, 6, 6, (210, 170, 130))
    # ballot going in
    cv.fill_rect(x + 50, y + 10, 12, 6, WHITE)
    cv.rect(x + 50, y + 10, 12, 6, INK, 1)
    cv.fill_rect(x + 53, y + 12, 6, 2, RED)
    # ballot box
    cv.fill_rect(x + 30, y + 16, 52, 3, (100, 74, 48))
    cv.fill_rect(x + 50, y + 16, 12, 2, INK)
    cv.fill_rect(x + 34, y + 19, 44, 11, (120, 90, 60))


def scene_cyber(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (16, 22, 34))
    # monitor (kept inside the scene box)
    cv.rect(x + 8, y + 2, w - 16, h - 4, (90, 110, 140), 2)
    cv.fill_rect(x + 8, y + 2, w - 16, h - 4, (24, 34, 52))
    # lock
    cv.ring(x + w // 2, y + 12, 8, YELLOW, 2)
    cv.fill_rect(x + w // 2 - 6, y + 12, 12, 9, YELLOW)
    cv.fill_rect(x + w // 2 - 1, y + 14, 2, 4, INK)
    # warning triangle
    cv.triangle(x + 14, y + h - 2, x + 28, y + h - 2, x + 21, y + h - 14,
                ORANGE)
    cv.fill_rect(x + 20, y + h - 9, 2, 4, INK)
    cv.fill_rect(x + 20, y + h - 4, 2, 2, INK)
    # binary dots
    for i in range(8):
        cv.fill_rect(x + w - 26 + (i % 4) * 5, y + h - 10 + (i // 4) * 5,
                     3, 3, GREEN if i % 2 == 0 else LGREY)


def scene_court(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (226, 220, 206))
    # pediment + columns
    cv.triangle(x + 8, y + 12, x + w - 8, y + 12, x + w // 2, y + 2,
                (150, 138, 118))
    cv.fill_rect(x + 8, y + 12, w - 16, 3, (150, 138, 118))
    for i in range(4):
        cx = x + 18 + i * 26
        cv.fill_rect(cx, y + 15, 6, h - 18, (170, 158, 136))
        cv.fill_rect(cx - 2, y + 15, 10, 2, (150, 138, 118))
        cv.fill_rect(cx - 2, y + h - 5, 10, 2, (150, 138, 118))
    cv.fill_rect(x + 8, y + h - 3, w - 16, 3, (150, 138, 118))
    # scales of justice, small, in pediment
    cx = x + w // 2
    cv.vline(cx, y + 5, 6, INK)
    cv.hline(cx - 4, y + 6, 8, INK)
    cv.triangle(cx - 6, y + 8, cx - 2, y + 8, cx - 4, y + 11, INK)
    cv.triangle(cx + 2, y + 8, cx + 6, y + 8, cx + 4, y + 11, INK)


def scene_trade(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (214, 226, 238))
    # stacked containers
    cols = [RED, BLUE, GREEN, ORANGE, TEAL, (120, 90, 60)]
    for i, c in enumerate(cols):
        cx = x + 6 + (i % 3) * 36
        cy = y + h - 14 - (i // 3) * 12
        cv.fill_rect(cx, cy, 32, 10, c)
        cv.rect(cx, cy, 32, 10, INK, 1)
        cv.vline(cx + 10, cy, 10, INK)
        cv.vline(cx + 21, cy, 10, INK)
    # falling arrow
    cv.line(x + 78, y + 6, x + 108, y + 26, RED)
    cv.triangle(x + 102, y + 22, x + 110, y + 22, x + 108, y + 30, RED)


SCENES = {
    "ship": scene_ship, "drones": scene_drones, "eu": scene_eu,
    "flags": scene_flags, "intercept": scene_intercept,
    "seats": scene_seats, "collapse": scene_collapse, "oil": scene_oil,
    "storm": scene_storm, "ballot": scene_ballot, "cyber": scene_cyber,
    "court": scene_court, "trade": scene_trade,
}

# ------------------------------------------------------------------ layout
M = 12
X0, X1 = M, W - M
CW = X1 - X0  # 1000


def draw_masthead(cv, y):
    draw_text_centered(cv, W // 2, y + 2, "THE WORLD IN ONE DAY", 4, INK,
                       bold=True, label="masthead")
    cv.hline(X0, y + 34, CW, INK, 2)
    draw_text_centered(cv, W // 2, y + 40,
                       "FRIDAY 27 NOVEMBER 2026 - 36 STORIES FROM ONE DAY",
                       2, RED, bold=True, label="dateline")
    cv.hline(X0, y + 58, CW, INK, 1)
    return y + 62


def draw_numbers(cv, y):
    h = 32
    cw = (CW - 3 * 6) // 4
    for i, (l1, l2) in enumerate(NUMBERS):
        x = X0 + i * (cw + 6)
        cv.fill_rect(x, y, cw, h, LGREY)
        cv.rect(x, y, cw, h, MGREY, 1)
        draw_text(cv, x + 6, y + 5, l1, 1, RED, bold=True, label="num1")
        draw_text(cv, x + 6, y + 18, l2, 1, INK, label="num2")
    return y + h


def draw_panel(cv, px, py, pw, ph, idx, kicker, headline, sub, scene):
    cv.fill_rect(px, py, pw, ph, WHITE)
    cv.rect(px, py, pw, ph, MGREY, 1)
    cv.fill_rect(px, py, pw, 3, RED)
    tx = px + 6
    tw = pw - 12
    draw_text(cv, tx, py + 7, "%d. %s" % (idx, kicker), 1, RED, bold=True,
              label="kicker")
    draw_block(cv, tx, py + 16, headline, 2, INK, tw, 2, 15, bold=True,
               label="headline")
    sy = py + 48
    sh = 32
    cv.rect(tx, sy, tw, sh, MGREY, 1)
    # scenes draw into a sub-canvas, so no scene pixel can escape its box
    sc = Canvas(tw - 2, sh - 2, (0, 0, 0))
    SCENES[scene](sc, 0, 0, tw - 2, sh - 2)
    cv.blit(sc, tx + 1, sy + 1)
    draw_block(cv, tx, py + 82, sub, 1, INK, tw, 3, 9, label="sub")


def draw_fill_cell(cv, px, py, pw, ph, title, lines):
    cv.fill_rect(px, py, pw, ph, CREAM2)
    cv.rect(px, py, pw, ph, MGREY, 1)
    cv.fill_rect(px, py, pw, 3, BLUE)
    draw_text(cv, px + 6, py + 7, title, 1, BLUE, bold=True, label="filltitle")
    yy = py + 20
    for ln in lines:
        yy += draw_block(cv, px + 6, yy, ln, 1, INK, pw - 12, 2, 9,
                         label="fill")


def draw_also(cv, y):
    draw_text(cv, X0, y, "ALSO TODAY", 2, INK, bold=True, label="also-h")
    cv.hline(X0, y + 16, CW, INK, 2)
    colw = (CW - 12) // 2
    left = ALSO[:12]
    right = ALSO[12:]
    y0 = y + 22
    lh = 10
    for col, items in ((X0, left), (X0 + colw + 12, right)):
        yy = y0
        for i, item in enumerate(items):
            n = i + 1 if col == X0 else i + 13
            txt = "%d. %s" % (n, item)
            lines = wrap_text(txt, colw, 1, 2)
            for ln in lines:
                draw_text(cv, col, yy, ln, 1, INK, label="also")
                yy += lh
    # left column: 12 items, 2 of them wrap -> 14 lines
    return y0 + 14 * lh + 4


def draw_map(cv, y):
    draw_text(cv, X0, y, "THE WORLD - 13 STORIES, 13 PLACES", 2, INK,
              bold=True, label="map-h")
    cv.hline(X0, y + 16, CW, INK, 2)
    mx, my, mw, mh = X0, y + 22, CW, 128
    cv.fill_rect(mx, my, mw, mh, (176, 208, 228))
    cv.rect(mx, my, mw, mh, MGREY, 1)
    # graticule
    for gx in range(mx + 100, mx + mw, 100):
        cv.vline(gx, my, mh, (150, 185, 210), 1)
    for gy in range(my + 27, my + mh, 27):
        cv.hline(mx, gy, mw, (150, 185, 210), 1)

    def to_xy(lon, lat):
        px = mx + int((lon + 180) / 360.0 * mw)
        py = my + int((78.0 - lat) / 136.0 * mh)
        return (max(mx, min(mx + mw - 1, px)),
                max(my, min(my + mh - 1, py)))

    for poly in CONTINENTS:
        cv.polygon([to_xy(lon, lat) for lon, lat in poly], (196, 188, 158))
    # pin dots + leader lines + badges
    badges = []
    for num, lat, lon, dx, dy in PINS:
        px, py = to_xy(lon, lat)
        bx, by = px + dx, py + dy
        cv.line(bx, by, px, py, RED)
        cv.circle(px, py, 4, WHITE)
        cv.circle(px, py, 3, RED)
        cv.circle(bx, by, 9, RED)
        cv.ring(bx, by, 9, WHITE, 1)
        s = str(num)
        tw = text_width(s, 1)
        draw_text(cv, bx - tw // 2, by - 3, s, 1, WHITE, bold=True,
                  label="pinnum", register=False)
        badges.append((bx - 9, by - 9, bx + 9, by + 9, "pin%d" % num))
    for i in range(len(badges)):
        for j in range(i + 1, len(badges)):
            a, b = badges[i], badges[j]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                raise ValueError("map pin badges collide: %r vs %r" % (a, b))
    return my + mh


def draw_datecheck(cv, y):
    draw_text(cv, X0, y, "DATE CHECK - NOT 27 NOVEMBER NEWS", 2, RED,
              bold=True, label="dc-h")
    draw_text(cv, X0 + 430, y, "These happened on other days - do not mistake them for today.",
              1, GREY, label="dc-note")
    cv.hline(X0, y + 16, CW, RED, 2)
    colw = (CW - 12) // 2
    left = DATECHECK[:6]
    right = DATECHECK[6:]
    y0 = y + 22
    lh = 10
    for col, items in ((X0, left), (X0 + colw + 12, right)):
        yy = y0
        for item in items:
            draw_text(cv, col, yy, "- " + item, 1, INK, label="dc")
            yy += lh
    return y0 + 6 * lh + 2


def draw_sources(cv, y):
    h = draw_block(cv, X0, y, SOURCES, 1, GREY, CW, 2, 9, label="sources")
    return y + h


# --------------------------------------------------------------------- png
def encode_png(cv):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        return struct.pack(">I", len(data)) + typ + data + struct.pack(
            ">I", zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    return png


def validate_png(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("bad PNG signature")
    if len(data) >= 1048576:
        raise ValueError("PNG over 1 MiB: %d bytes" % len(data))
    pos = 8
    types = []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        crc = struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0]
        if zlib.crc32(typ + body) & 0xffffffff != crc:
            raise ValueError("bad CRC in chunk %r" % typ)
        types.append(typ)
        if typ == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
            if (w, h) != (W, H):
                raise ValueError("bad dimensions %dx%d" % (w, h))
        pos += 12 + ln
    for need in (b"IHDR", b"IDAT", b"IEND"):
        if need not in types:
            raise ValueError("missing chunk %r" % need)
    if pos != len(data):
        raise ValueError("trailing bytes after IEND")


# -------------------------------------------------------------------- main
def build():
    assert len(PANELS) == 13, "need 13 panels, got %d" % len(PANELS)
    assert len(ALSO) == 23, "need 23 ALSO stories, got %d" % len(ALSO)
    assert len(DATECHECK) == 11, "need 11 DATE CHECK items, got %d" % len(DATECHECK)
    assert len(PINS) == 13, "need 13 map pins, got %d" % len(PINS)
    for kicker, headline, sub, scene in PANELS:
        if scene not in SCENES:
            raise ValueError("unknown scene %r" % scene)

    cv = Canvas(W, H, PAPER)
    y = draw_masthead(cv, M)
    y = draw_numbers(cv, y + 6)
    # panels grid: 4 cols x 4 rows, 13 panels + 3 fill cells
    pw = (CW - 3 * 6) // 4
    ph = 110
    gx, gy = X0, y + 6
    cells = []
    for r in range(4):
        for c in range(4):
            cells.append((X0 + c * (pw + 6), gy + r * (ph + 6)))
    for i, (kicker, headline, sub, scene) in enumerate(PANELS):
        px, py = cells[i]
        draw_panel(cv, px, py, pw, ph, i + 1, kicker, headline, sub, scene)
    for j, (title, lines) in enumerate(FILL_CELLS):
        px, py = cells[13 + j]
        draw_fill_cell(cv, px, py, pw, ph, title, lines)
    y = gy + 4 * ph + 3 * 6
    y = draw_also(cv, y + 6)
    y = draw_map(cv, y + 6)
    y = draw_datecheck(cv, y + 6)
    y = draw_sources(cv, y + 6)
    if y > H:
        raise ValueError("layout overflows page: ends at y=%d" % y)
    check_no_overlap()
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    data = encode_png(cv)
    validate_png(data)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s  %d bytes  sha256=%s" % (
        path, len(data), hashlib.sha256(data).hexdigest()))
    print("self-checks: OK (13 panels, 23 ALSO, 11 DATE CHECK, 13 pins)")


if __name__ == "__main__":
    main()
