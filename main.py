#!/usr/bin/env python3
"""Draws a one-page newspaper front page summing up the world news of
Sunday 29 November 2026, and writes it as a PNG.

Standard library only. Deterministic: no clock, no randomness, no network.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 240, 224)
INK = (26, 26, 32)
RED = (178, 34, 34)
BLUE = (28, 62, 118)
TEAL = (18, 110, 110)
GOLD = (184, 134, 11)
CARD = (255, 253, 246)
GREY = (64, 64, 70)

buf = bytearray(bytes(PAPER) * (W * H))


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W - 1, x1), min(H - 1, y1)
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def frame(x0, y0, x1, y1, c, t=3):
    rect(x0, y0, x1, y0 + t - 1, c)
    rect(x0, y1 - t + 1, x1, y1, c)
    rect(x0, y0, x0 + t - 1, y1, c)
    rect(x1 - t + 1, y0, x1, y1, c)


def circle(cx, cy, r, c, fill=True):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if fill and d2 <= r * r:
                px(x, y, c)
            elif not fill and r * r - 2 * r <= d2 <= r * r:
                px(x, y, c)


def line(x0, y0, x1, y1, c, t=2):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        for oy in range(t):
            for ox in range(t):
                px(x + ox, y + oy, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if y0 == y1:
                continue
            if min(y0, y1) <= y < max(y0, y1):
                xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y, c)


FONT = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'I': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    'J': ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'N': ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'Q': [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    'X': ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    'Z': ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    '0': [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    '1': ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"],
    '2': [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    '3': ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    '4': ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    '5': ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    '6': ["..#..", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    '7': ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    '8': [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    '9': [".###.", "#...#", "#...#", ".####", "....#", "...#.", "..#.."],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ',': [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ':': [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ';': [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    '!': ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    '?': [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '(': ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ')': [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    '-': [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    '+': [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    '/': ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    '&': [".#...", "#.#..", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    '%': ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
    '|': ["..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    ' ': [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def text(x, y, s, scale, c):
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(g):
            for gx, cell in enumerate(row):
                if cell == '#':
                    rect(x + gx * scale, y + gy * scale,
                         x + gx * scale + scale - 1, y + gy * scale + scale - 1, c)
        x += 6 * scale


def text_c(cx, y, s, scale, c):
    text(cx - text_w(s, scale) // 2, y, s, scale, c)


def plane_shape(x, y, c):
    poly([(x, y + 26), (x + 90, y), (x + 150, y - 18), (x + 158, y - 10),
          (x + 96, y + 18), (x + 40, y + 38)], c)
    poly([(x + 30, y + 30), (x + 78, y + 66), (x + 96, y + 64), (x + 62, y + 26)], c)
    poly([(x + 2, y + 20), (x + 30, y + 2), (x + 40, y + 6), (x + 22, y + 30)], c)


def draw_plane(x, y, c):
    # white jet with a dark offset outline, climbing to the right
    plane_shape(x + 3, y + 3, INK)
    plane_shape(x, y, (248, 250, 252))
    for i in range(5):
        circle(x + 96 + i * 11, y - 2 - i * 3, 3, BLUE)


def draw_scene(x0, y0, x1, y1):
    # sky bands
    bands = [(120, 180, 225), (145, 195, 232), (170, 210, 240), (200, 228, 248)]
    bh = (y1 - y0) // 4
    for i, b in enumerate(bands):
        rect(x0, y0 + i * bh, x1, y0 + (i + 1) * bh, b)
    circle(x0 + 90, y0 + 46, 26, (250, 205, 80))
    circle(x0 + 90, y0 + 46, 34, (250, 205, 80), fill=False)
    ground_y = y1 - 44
    rect(x0, ground_y, x1, y1, (96, 76, 58))
    rect(x0, ground_y, x1, ground_y + 4, (70, 54, 40))
    # skyline, tops knocked sideways by the shaking
    buildings = [
        (30, 120, 64), (104, 170, 54), (166, 96, 70), (246, 150, 58),
        (314, 200, 66), (390, 118, 52), (452, 160, 72), (534, 104, 56),
        (600, 178, 62), (672, 130, 58), (740, 158, 66), (816, 112, 60),
    ]
    for bx, bhgt, bw in buildings:
        top = ground_y - bhgt
        lean = 7 if bx % 3 else -6
        poly([(x0 + bx, ground_y), (x0 + bx + lean, top),
              (x0 + bx + bw + lean, top), (x0 + bx + bw, ground_y)], (38, 46, 66))
        for wy in range(top + 12, ground_y - 14, 22):
            for wx in range(x0 + bx + 8, x0 + bx + bw - 10, 18):
                if (wx * 7 + wy * 3) % 5:
                    rect(wx, wy, wx + 7, wy + 9, (250, 222, 130))
        # shake marks
        line(x0 + bx - 8, top + 16, x0 + bx - 16, top + 24, INK, 3)
        line(x0 + bx + bw + 8, top + 30, x0 + bx + bw + 16, top + 38, INK, 3)
    # crack across the ground
    pts = [(x0 + 40, y1 - 12), (x0 + 200, y1 - 26), (x0 + 330, y1 - 10),
           (x0 + 500, y1 - 30), (x0 + 660, y1 - 12), (x0 + 820, y1 - 24),
           (x1 - 30, y1 - 10)]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], (30, 22, 16), 4)
    # jet climbing away
    draw_plane(x1 - 360, y0 + 30, (30, 34, 48))
    # seismograph strip
    sy = y1 - 58
    rect(x0 + 16, sy - 16, x1 - 16, sy + 16, (20, 20, 24))
    wave = []
    for i in range(0, (x1 - x0 - 40) // 8):
        amp = [2, 3, 2, 4, 3, 9, 14, 6, 12, 4, 8, 3, 5, 2][i % 14]
        wave.append((x0 + 24 + i * 8, sy + (amp if i % 2 else -amp)))
    for i in range(len(wave) - 1):
        line(wave[i][0], wave[i][1], wave[i + 1][0], wave[i + 1][1], (80, 230, 120), 2)
    # magnitude badge
    circle(x1 - 56, y0 + 52, 40, RED)
    circle(x1 - 56, y0 + 52, 40, (255, 255, 255), fill=False)
    text_c(x1 - 56, y0 + 38, "M5.0", 3, (255, 255, 255))


def card(x, y, w, h, region, color, head_lines, body_lines, icon):
    rect(x, y, x + w, y + h, CARD)
    frame(x, y, x + w, y + h, INK, 3)
    rect(x, y, x + w, y + 34, color)
    text_c(x + w // 2, y + 7, region, 3, (255, 255, 255))
    icon(x + w // 2, y + 70)
    hy = y + 108
    for ln in head_lines:
        text_c(x + w // 2, hy, ln, 3, INK)
        hy += 26
    hy += 2
    for ln in body_lines:
        text_c(x + w // 2, hy, ln, 2, GREY)
        hy += 18


def icon_ballot(cx, cy):
    rect(cx - 34, cy - 2, cx + 34, cy + 36, BLUE)
    frame(cx - 34, cy - 2, cx + 34, cy + 36, INK, 3)
    rect(cx - 16, cy - 30, cx + 16, cy - 2, (255, 255, 255))
    frame(cx - 16, cy - 30, cx + 16, cy - 2, INK, 2)
    line(cx - 9, cy - 19, cx - 2, cy - 10, RED, 4)
    line(cx - 2, cy - 10, cx + 10, cy - 25, RED, 4)


def icon_flags(cx, cy):
    line(cx - 30, cy - 34, cx - 30, cy + 34, INK, 4)
    line(cx + 30, cy - 34, cx + 30, cy + 34, INK, 4)
    rect(cx - 28, cy - 36, cx + 6, cy - 14, BLUE)
    rect(cx + 32, cy - 36, cx + 32 + 34, cy - 14, RED)


def icon_atom(cx, cy):
    circle(cx, cy, 8, RED)
    for ang in (0, 60, 120):
        pts = []
        for t in range(0, 360, 12):
            import math
            r = math.radians(t)
            ex, ey = 36 * math.cos(r), 13 * math.sin(r)
            a = math.radians(ang)
            pts.append((cx + int(ex * math.cos(a) - ey * math.sin(a)),
                        cy + int(ex * math.sin(a) + ey * math.cos(a))))
        for i in range(len(pts)):
            p0, p1 = pts[i], pts[(i + 1) % len(pts)]
            line(p0[0], p0[1], p1[0], p1[1], BLUE, 2)


def icon_satellite(cx, cy):
    rect(cx - 14, cy - 13, cx + 14, cy + 13, GOLD)
    frame(cx - 14, cy - 13, cx + 14, cy + 13, INK, 3)
    rect(cx - 52, cy - 9, cx - 18, cy + 9, BLUE)
    rect(cx + 18, cy - 9, cx + 52, cy + 9, BLUE)
    frame(cx - 52, cy - 9, cx - 18, cy + 9, INK, 2)
    frame(cx + 18, cy - 9, cx + 52, cy + 9, INK, 2)
    for r in (18, 28, 38):
        for t in range(-50, 55, 8):
            import math
            a = math.radians(t)
            px(cx + int(r * math.sin(a)), cy + 22 + int(r * math.cos(a) * 0.6), RED)
            px(cx + int(r * math.sin(a)) + 1, cy + 22 + int(r * math.cos(a) * 0.6), RED)


def icon_crowd(cx, cy):
    line(cx, cy - 40, cx, cy + 6, INK, 4)
    rect(cx + 2, cy - 40, cx + 38, cy - 18, RED)
    for dx in (-46, -28, -10, 8, 26, 44):
        circle(cx + dx, cy + 18, 7, INK)
        rect(cx + dx - 6, cy + 25, cx + dx + 6, cy + 40, INK)


def wide_card(x, y, w, h, region, color, head, body, icon):
    rect(x, y, x + w, y + h, CARD)
    frame(x, y, x + w, y + h, INK, 3)
    rect(x, y, x + w, y + 34, color)
    text_c(x + w // 2, y + 7, region, 3, (255, 255, 255))
    icon(x + 56, y + 96)
    text(x + 118, y + 50, head[0], 3, INK)
    text(x + 118, y + 76, head[1], 3, INK)
    by = y + 108
    for ln in body:
        text(x + 118, by, ln, 2, GREY)
        by += 18


def main():
    # masthead
    rect(36, 26, 988, 29, INK)
    text_c(512, 44, "THE SUNDAY WORLD", 8, INK)
    text_c(512, 118, "SUNDAY 29 NOVEMBER 2026", 4, RED)
    rect(36, 156, 988, 162, INK)
    rect(36, 168, 988, 170, INK)

    # lead story
    frame(36, 182, 988, 548, INK, 4)
    draw_scene(40, 186, 984, 420)
    text_c(512, 434, "QUAKE SHAKES LOS ANGELES", 5, INK)
    text_c(512, 484, "MAGNITUDE 5.0 OFF MANHATTAN BEACH", 2, GREY)
    text_c(512, 504, "DELTA JET ABORTS LANDING AT LAX; AFTERSHOCKS FOLLOW", 2, GREY)
    text_c(512, 524, "AIRPORT DAMAGED, REFINERY FIRE REPORTED", 2, GREY)

    # row 1 cards
    card(36, 560, 306, 220, "ISRAEL", BLUE,
         ["NETANYAHU OFFERS", "ROTATION DEAL"],
         ["RIVAL EISENKOT TO", "SERVE FIRST AS PM;", "COALITION TALKS SUNDAY"],
         icon_flags)
    card(358, 560, 306, 220, "SPAIN", RED,
         ["SPAIN VOTES IN", "SNAP ELECTION"],
         ["38.7M VOTERS; 350", "SEATS; 176 NEEDED", "FOR A MAJORITY"],
         icon_ballot)
    card(680, 560, 308, 220, "TAIWAN", TEAL,
         ["KMT WINS LOCAL", "VOTE; NUCLEAR YES"],
         ["11 OF 22 POSTS;", "REFERENDUM PASSES", "WITH 62% YES VOTE"],
         icon_atom)

    # row 2 wide cards
    wide_card(36, 792, 468, 170, "IRAN / USA", (120, 60, 140),
              ["IRAN USED STARLINK", "TO ATTACK US FORCES"],
              ["WASHINGTON POST CITES", "SOURCES ON THE STRIKES"],
              icon_satellite)
    wide_card(520, 792, 468, 170, "ALBANIA", (160, 40, 40),
              ["POLICE CLASH WITH", "PROTESTS IN TIRANA"],
              ["THOUSANDS RALLY AGAINST", "GOVERNMENT; CLASHES ERUPT"],
              icon_crowd)

    # footer
    rect(36, 976, 988, 1012, INK)
    text_c(512, 986, "SUNDAY 29 NOVEMBER 2026 - WORLD NEWS IN ONE PAGE", 2, PAPER)
    text_c(512, 964, "SOURCES: USGS, REUTERS, NDTV, WASHINGTON POST", 1, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")

    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote", path, len(png), "bytes")


if __name__ == "__main__":
    main()
