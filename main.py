#!/usr/bin/env python3
"""World news in one image: Sunday 6 December 2026 (UTC).

Pure stdlib. Writes one PNG, 1024x1024, to /output/entry.png.
No network, no clock, no randomness: two runs are byte-identical.
News is embedded in this file, from RESEARCH.md (cutoff 04:00 UTC).
"""
import os
import struct
import zlib
from pathlib import Path

W, H = 1024, 1024
PAPER = (253, 251, 240)
INK = (20, 20, 20)
RED = (178, 34, 34)
BLUE = (35, 80, 140)
DARKBLUE = (20, 45, 90)
SKY = (135, 190, 230)
SAND = (210, 180, 120)
BROWN = (120, 85, 50)
GREY = (110, 110, 110)
DARKGREY = (70, 70, 70)
GREEN = (60, 120, 70)
ORANGE = (220, 110, 30)
YELLOW = (240, 200, 60)
WHITE = (255, 255, 255)
LIGHTGREY = (230, 228, 220)

# 5x7 bitmap font, uppercase + digits + punctuation only.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
}


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * (W * H))

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def border(self, x, y, w, h, c, t=2):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e = 2 * err
            if e > -dy:
                err -= dy
                x0 += sx
            if e < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def char(self, x, y, ch, s, c):
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            for col in range(5):
                if g[r][col] == "1":
                    self.fill(x + col * s, y + r * s, s, s, c)

    def text(self, x, y, s, c, txt):
        for ch in txt:
            self.char(x, y, ch, s, c)
            x += 6 * s
        return x

    def text_w(self, txt, s):
        return len(txt) * 6 * s - s

    def wrap(self, txt, max_w, s):
        lines, cur = [], ""
        for word in txt.split(" "):
            cand = word if not cur else cur + " " + word
            if self.text_w(cand, s) <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, max_w, s, c, txt, lh=None):
        lh = lh or (7 * s + 4)
        for line in self.wrap(txt, max_w, s):
            self.text(x, y, s, c, line)
            y += lh
        return y


def scene_mine(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    cv.circle(x + w - 40, y + 22, 16, YELLOW)
    cv.poly([(x, y + h), (x + w // 3, y + 18), (x + 2 * w // 3, y + h)], BROWN)
    cv.poly([(x + w // 3, y + h), (x + 5 * w // 6, y + 8), (x + w, y + h)], DARKGREY)
    cv.fill(x, y + h - 34, w, 34, SAND)
    cv.fill(x + w // 2 - 34, y + h - 62, 68, 62, INK)
    cv.fill(x + w // 2 - 22, y + h - 50, 44, 50, (40, 40, 40))
    cv.fill(x + 24, y + h - 26, 70, 16, RED)
    cv.fill(x + 30, y + h - 20, 12, 10, WHITE)
    cv.fill(x + 48, y + h - 20, 12, 10, WHITE)


def scene_radar(cv, x, y, w, h):
    cv.fill(x, y, w, h, DARKBLUE)
    cx, cy = x + w // 2, y + h // 2
    r0 = max(8, min(w, h) // 2 - 4)
    for r in (r0, r0 * 2 // 3, r0 // 3):
        for a in range(0, 360, 4):
            import math
            cv.set(int(cx + r * math.cos(math.radians(a))),
                   int(cy + r * math.sin(math.radians(a))), (120, 180, 230))
    cv.line(cx - r0, cy, cx + r0, cy, (120, 180, 230))
    cv.line(cx, cy - r0, cx, cy + r0, (120, 180, 230))
    cv.circle(cx, cy, 5, RED)
    cv.circle(cx + r0 // 2, cy - r0 // 3, 3, YELLOW)
    cv.circle(cx - r0 // 2, cy + r0 // 3, 3, WHITE)


def scene_factory(cv, x, y, w, h):
    cv.fill(x, y, w, h, (60, 60, 60))
    gh = max(8, h // 4)
    cv.fill(x, y + h - gh, w, gh, DARKGREY)
    cv.fill(x + 20, y + h - gh - h // 3, 90, h // 3, (90, 90, 90))
    cv.fill(x + 130, y + 4, 14, h - gh - 4, (90, 90, 90))
    cv.fill(x + 160, y + 10, 14, h - gh - 10, (90, 90, 90))
    cv.circle(x + 90, y + h // 3, max(6, h // 4), ORANGE)
    cv.circle(x + 110, y + h // 3 + 6, max(5, h // 6), YELLOW)
    cv.circle(x + 70, y + h // 3 + 8, max(4, h // 8), RED)


def scene_jet(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    cv.circle(x + w - 36, y + 20, 14, YELLOW)
    cv.poly([(x + 20, y + h // 2), (x + 120, y + h // 2 - 8),
             (x + 150, y + h // 2), (x + 120, y + h // 2 + 8)], DARKGREY)
    cv.poly([(x + 70, y + h // 2 - 8), (x + 95, y + h // 2 - 28),
             (x + 105, y + h // 2 - 8)], DARKGREY)
    cv.fill(x, y + h - max(8, h // 4), w, max(8, h // 4), BLUE)
    for i in range(6):
        cv.line(x + 12 + i * 34, y + 6, x + 4 + i * 34, y + h // 3, WHITE)


def scene_storm(cv, x, y, w, h):
    cv.fill(x, y, w, h, (150, 160, 175))
    cv.circle(x + 40, y + h // 5, max(5, h // 6), GREY)
    cv.circle(x + 70, y + h // 4, max(4, h // 8), GREY)
    for i in range(9):
        cv.line(x + 10 + i * 26, y + 4, x + 2 + i * 26, y + h // 3, BLUE)
    gh = max(8, h // 4)
    cv.fill(x, y + h - gh, w, gh, SAND)
    for i, tx in enumerate((16, 96, 176)):
        cv.poly([(x + tx, y + h - gh), (x + tx + 28, y + h - gh - h // 3),
                 (x + tx + 56, y + h - gh)], (200, 200, 190))


def scene_flag(cv, x, y, w, h):
    cv.fill(x, y, w, h, WHITE)
    for i in range(5):
        cv.fill(x, y + i * (h // 5), w, h // 10, RED)
    cv.fill(x, y, w // 2, h // 2, DARKBLUE)
    for r in range(3):
        for c in range(4):
            cv.circle(x + 14 + c * 26, y + 10 + r * 16, 3, WHITE)


def card(cv, x, y, w, h, kicker, headline, body, source, scene):
    cv.fill(x, y, w, h, WHITE)
    cv.border(x, y, w, h, INK, 2)
    yy = y + 10
    yy = cv.para(x + 12, yy, w - 24, 2, RED, kicker) + 4
    yy = cv.para(x + 12, yy, w - 24, 3, INK, headline, lh=25) + 4
    yy = cv.para(x + 12, yy, w - 24, 2, INK, body) + 6
    scene_y = yy
    scene_h = (y + h - 26) - scene_y
    if scene_h > 0:
        scene(cv, x + 12, scene_y, w - 24, scene_h)
    cv.para(x + 12, y + h - 22, w - 24, 2, RED, source)


def build():
    cv = Canvas()
    # Masthead
    cv.fill(24, 16, 976, 4, RED)
    t = "WORLD IN ONE PAGE"
    cv.text((W - cv.text_w(t, 5)) // 2, 28, 5, INK, t)
    d = "SUNDAY 6 DECEMBER 2026 - WORLD NEWS AS REPORTED BY 11:00 WIB (04:00 UTC)"
    cv.text((W - cv.text_w(d, 2)) // 2, 72, 2, INK, d)
    cv.fill(24, 96, 976, 3, INK)

    card(cv, 24, 110, 640, 360, "LEAD STORY",
         "MINE ATTACK KILLS 8 IN PAKISTAN",
         "GUNMEN ATTACKED THE REKO DIQ COPPER-GOLD MINE IN PAKISTAN. "
         "EIGHT PEOPLE WERE KILLED - ONE AUSTRALIAN, TWO SOUTH AFRICANS "
         "AND FIVE PAKISTANIS. HOSTAGES WERE TAKEN. THE BALOCH LIBERATION "
         "FRONT CLAIMED THE ATTACK. BARRICK SUSPENDED ALL OPERATIONS.",
         "AFP 6 DEC 2026 - CNN 6 DEC 2026 - AP 6 DEC 2026", scene_mine)
    card(cv, 688, 110, 312, 360, "INTELLIGENCE",
         "MI6 WARNS OF RUSSIAN COGNITIVE WARFARE",
         "MI6 CHIEF BLAISE METREWELI WARNED AT THE DOHA FORUM OF RUSSIAN "
         "SABOTAGE AND AI MISINFORMATION. OVER 600,000 TROOPS KILLED.",
         "REUTERS 6 DEC 2026", scene_radar)
    card(cv, 24, 486, 480, 240, "UKRAINE WAR",
         "UKRAINE HITS RUSSIAN CHEMICAL PLANT",
         "UKRAINIAN DRONES HIT THE SANCTIONED REDKINO PLANT IN TVER. "
         "AT LEAST 10 EXPLOSIONS WERE REPORTED.",
         "KYIV INDEPENDENT 6 DEC 2026", scene_factory)
    card(cv, 520, 486, 480, 240, "US MILITARY",
         "US PROBES FRIENDLY FIRE IN F-16 CRASH",
         "THE US MILITARY IS PROBING WHETHER THE F-16 WAS HIT BY "
         "ANOTHER US AIRCRAFT. THE CRASH WAS 4 DEC - BACKGROUND.",
         "CNN 6 DEC 2026", scene_jet)
    card(cv, 24, 742, 480, 200, "MIDDLE EAST",
         "GAZA BRACES FOR ANOTHER STORM",
         "A NEW STORM IS APPROACHING GAZA AFTER STORMS DAMAGED 103,000 "
         "TENTS. 220,000 PALESTINIANS WERE AFFECTED.",
         "TRT WORLD 6 DEC 2026", scene_storm)
    card(cv, 520, 742, 480, 200, "UNITED STATES",
         "FIRST US MILITARY EXECUTION IN 65 YEARS",
         "THE US MILITARY EXECUTED NIDAL HASAN BY FIRING SQUAD. "
         "REPORTED 6 DEC 2026. EXECUTED 5 DEC - BACKGROUND.",
         "NBC NEWS 6 DEC 2026", scene_flag)

    cv.fill(24, 956, 976, 2, INK)
    cv.para(24, 966, 976, 2, INK,
            "ALL STORIES FIRST REPORTED 6 DECEMBER 2026 (UTC). "
            "SOURCES NAMED ON EACH CARD. RESEARCH CUTOFF 04:00 UTC.")
    return cv


def write_png(cv, path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(cv.px[yy * W * 3:(yy + 1) * W * 3])
    data = zlib.compress(bytes(raw), 9)

    def chunk(typ, payload):
        c = struct.pack(">I", len(payload)) + typ + payload
        return c + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(png)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    cv = build()
    write_png(cv, out)
    print(out)


if __name__ == "__main__":
    main()
