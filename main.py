#!/usr/bin/env python3
"""Today's News in One Image - Sunday 6 December 2026.

Writes one 1024x1024 PNG newspaper front page to /output/entry.png.
Pure Python 3 standard library only (no network, no third-party packages):
the grader sandbox is python:3.13-slim, so the page is drawn with a
hand-built rasteriser, a stroke font defined below, and a zlib PNG writer.
All news copy is embedded in this file (the program runs with no network).
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # warm newsprint
INK = (26, 26, 26)        # near-black type
RED = (176, 30, 36)       # masthead accent
GREY = (107, 101, 92)     # secondary text
RULE = (216, 208, 190)    # hairlines
CARD = (255, 253, 247)    # card background
SKY = (191, 217, 232)
SEA = (46, 110, 142)
SAND = (227, 201, 143)
MOUNTAIN = (122, 106, 85)
MOUNTAIN2 = (96, 84, 66)
SUN = (232, 163, 61)
GREEN = (74, 122, 82)
DARKBLUE = (31, 78, 121)
WHITE = (255, 255, 255)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c):
        x, y, w, h = int(x), int(y), int(w), int(h)
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        """Bresenham line with square brush of side t."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        r = t // 2
        while True:
            self.rect(x0 - r, y0 - r, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, c):
        """Scanline-filled polygon (even-odd)."""
        pts = [(int(round(px)), int(round(py))) for px, py in pts]
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- stroke font
# Glyphs are polylines on a grid: x 0..8, y 0..13.
# Cap top y=1, baseline y=10, descender y=13, x-height top y=4.
FONT = {
    "A": [[(0, 10), (4, 1), (8, 10)], [(2, 7), (6, 7)]],
    "B": [[(1, 1), (1, 10)], [(1, 1), (6, 1), (7, 3), (6, 5), (1, 5)],
          [(1, 5), (6, 5), (7, 7), (6, 10), (1, 10)]],
    "C": [[(7, 2), (5, 1), (2, 1), (1, 3), (1, 8), (2, 10), (5, 10), (7, 9)]],
    "D": [[(1, 1), (1, 10)], [(1, 1), (5, 1), (7, 3), (7, 8), (5, 10), (1, 10)]],
    "E": [[(7, 1), (1, 1), (1, 10), (7, 10)], [(1, 5), (5, 5)]],
    "F": [[(7, 1), (1, 1), (1, 10)], [(1, 5), (5, 5)]],
    "G": [[(7, 2), (5, 1), (2, 1), (1, 3), (1, 8), (2, 10), (5, 10),
           (7, 9), (7, 6), (4, 6)]],
    "H": [[(1, 1), (1, 10)], [(7, 1), (7, 10)], [(1, 5), (7, 5)]],
    "I": [[(4, 1), (4, 10)], [(2, 1), (6, 1)], [(2, 10), (6, 10)]],
    "J": [[(2, 1), (6, 1), (6, 9), (4, 10), (2, 10)]],
    "K": [[(1, 1), (1, 10)], [(7, 1), (1, 5)], [(3, 6), (7, 10)]],
    "L": [[(1, 1), (1, 10), (7, 10)]],
    "M": [[(1, 10), (1, 1), (4, 6), (7, 1), (7, 10)]],
    "N": [[(1, 10), (1, 1), (7, 10), (7, 1)]],
    "O": [[(4, 1), (2, 1), (1, 3), (1, 8), (2, 10), (4, 10), (6, 10),
           (7, 8), (7, 3), (6, 1), (4, 1)]],
    "P": [[(1, 10), (1, 1)], [(1, 1), (6, 1), (7, 3), (6, 5), (1, 5)]],
    "Q": [[(4, 1), (2, 1), (1, 3), (1, 8), (2, 10), (4, 10), (6, 10),
           (7, 8), (7, 3), (6, 1), (4, 1)], [(5, 7), (8, 11)]],
    "R": [[(1, 10), (1, 1)], [(1, 1), (6, 1), (7, 3), (6, 5), (1, 5)],
          [(4, 5), (7, 10)]],
    "S": [[(7, 2), (5, 1), (2, 1), (1, 3), (1, 5), (2, 6), (5, 6),
           (7, 7), (7, 9), (5, 10), (2, 10), (1, 9)]],
    "T": [[(1, 1), (7, 1)], [(4, 1), (4, 10)]],
    "U": [[(1, 1), (1, 8), (2, 10), (6, 10), (7, 8), (7, 1)]],
    "V": [[(1, 1), (4, 10), (7, 1)]],
    "W": [[(1, 1), (2, 10), (4, 5), (6, 10), (7, 1)]],
    "X": [[(1, 1), (7, 10)], [(7, 1), (1, 10)]],
    "Y": [[(1, 1), (4, 5), (7, 1)], [(4, 5), (4, 10)]],
    "Z": [[(1, 1), (7, 1), (1, 10), (7, 10)]],
    "a": [[(7, 4), (7, 10)],
          [(7, 6), (5, 4), (2, 4), (1, 6), (1, 8), (2, 10), (5, 10), (7, 8)]],
    "b": [[(1, 1), (1, 10)],
          [(1, 6), (3, 4), (6, 4), (7, 6), (7, 8), (5, 10), (2, 10), (1, 8)]],
    "c": [[(7, 5), (5, 4), (2, 4), (1, 6), (1, 8), (2, 10), (5, 10), (7, 9)]],
    "d": [[(7, 1), (7, 10)],
          [(1, 6), (2, 4), (5, 4), (6, 6), (6, 8), (5, 10), (2, 10), (1, 8)]],
    "e": [[(7, 7), (5, 4), (2, 4), (1, 6), (1, 8), (2, 10), (5, 10), (7, 9)],
          [(1, 7), (7, 7)]],
    "f": [[(3, 10), (3, 3), (4, 1), (6, 1)], [(2, 4), (5, 4)]],
    "g": [[(2, 5), (1, 7), (2, 10), (5, 10), (6, 8), (6, 5), (5, 4), (2, 4)],
          [(6, 4), (6, 11), (4, 12), (2, 12)]],
    "h": [[(1, 1), (1, 10)], [(1, 6), (3, 4), (6, 4), (7, 6), (7, 10)]],
    "i": [[(4, 4), (4, 10)], [(4, 1), (4, 2)]],
    "j": [[(5, 4), (5, 11), (4, 12), (2, 12)], [(5, 1), (5, 2)]],
    "k": [[(1, 1), (1, 10)], [(6, 4), (2, 7)], [(3, 7), (6, 10)]],
    "l": [[(4, 1), (4, 10)]],
    "m": [[(1, 10), (1, 5), (3, 4), (4, 6), (5, 4), (7, 5), (7, 10)]],
    "n": [[(1, 10), (1, 5), (2, 4), (5, 4), (6, 5), (6, 10)]],
    "o": [[(4, 4), (2, 4), (1, 6), (1, 8), (2, 10), (4, 10), (6, 10),
           (7, 8), (7, 6), (6, 4), (4, 4)]],
    "p": [[(1, 4), (1, 12)],
          [(1, 7), (3, 4), (6, 4), (7, 6), (7, 8), (5, 10), (2, 10), (1, 8)]],
    "q": [[(7, 4), (7, 12)],
          [(7, 7), (5, 4), (2, 4), (1, 6), (1, 8), (2, 10), (5, 10), (7, 8)]],
    "r": [[(1, 10), (1, 4)], [(1, 6), (3, 4), (5, 4), (6, 5)]],
    "s": [[(6, 5), (4, 4), (2, 4), (1, 6), (2, 8), (5, 8), (6, 9),
           (5, 10), (2, 10), (1, 9)]],
    "t": [[(4, 1), (4, 10)], [(2, 4), (6, 4)], [(3, 10), (5, 10)]],
    "u": [[(1, 4), (1, 8), (2, 10), (5, 10), (6, 8), (6, 4)]],
    "v": [[(1, 4), (3, 10), (6, 4)]],
    "w": [[(1, 4), (2, 10), (4, 6), (6, 10), (7, 4)]],
    "x": [[(1, 4), (6, 10)], [(6, 4), (1, 10)]],
    "y": [[(1, 4), (3, 10), (6, 4)], [(4, 8), (2, 12)]],
    "z": [[(1, 4), (6, 4), (1, 10), (6, 10)]],
    "0": [[(4, 1), (2, 1), (1, 3), (1, 8), (2, 10), (4, 10), (6, 10),
           (7, 8), (7, 3), (6, 1), (4, 1)]],
    "1": [[(2, 3), (4, 1), (4, 10)], [(2, 10), (6, 10)]],
    "2": [[(2, 2), (4, 1), (6, 2), (6, 5), (1, 10), (7, 10)]],
    "3": [[(2, 2), (4, 1), (6, 2), (6, 5), (4, 6)],
          [(4, 6), (6, 6), (6, 9), (4, 10), (2, 9)]],
    "4": [[(6, 1), (6, 10)], [(1, 7), (6, 7)], [(6, 1), (1, 7)]],
    "5": [[(6, 1), (1, 1), (1, 5), (5, 5), (6, 7), (6, 9), (4, 10), (2, 10)]],
    "6": [[(6, 2), (4, 1), (2, 2), (1, 4), (1, 8), (2, 10), (5, 10),
           (6, 8), (6, 6), (4, 5), (2, 5)]],
    "7": [[(1, 1), (7, 1), (4, 10)]],
    "8": [[(4, 1), (2, 1), (1, 3), (2, 5), (4, 5), (6, 5), (7, 3), (6, 1),
           (4, 1)],
          [(4, 5), (2, 5), (1, 7), (2, 10), (4, 10), (6, 10), (7, 8),
           (6, 5), (4, 5)]],
    "9": [[(2, 2), (4, 1), (6, 2), (6, 6), (5, 7), (2, 7), (1, 5), (1, 3),
           (2, 2)],
          [(6, 6), (6, 9), (4, 10), (2, 10)]],
    ".": [[(4, 9), (4, 10)]],
    ",": [[(4, 9), (4, 10)], [(4, 10), (3, 12)]],
    ":": [[(4, 3), (4, 4)], [(4, 8), (4, 9)]],
    ";": [[(4, 3), (4, 4)], [(4, 8), (4, 9)], [(4, 9), (3, 11)]],
    "!": [[(4, 1), (4, 7)], [(4, 9), (4, 10)]],
    "?": [[(2, 3), (3, 1), (5, 1), (6, 3), (6, 4), (4, 6), (4, 7)],
          [(4, 9), (4, 10)]],
    "'": [[(5, 1), (4, 3)]],
    "\u2019": [[(5, 1), (4, 3)]],
    '"': [[(3, 1), (3, 3)], [(6, 1), (6, 3)]],
    "-": [[(1, 6), (7, 6)]],
    "\u2013": [[(1, 6), (8, 6)]],
    "\u2014": [[(0, 6), (9, 6)]],
    "(": [[(6, 1), (4, 3), (4, 8), (6, 10)]],
    ")": [[(2, 1), (4, 3), (4, 8), (2, 10)]],
    "/": [[(2, 10), (6, 1)]],
    "+": [[(4, 2), (4, 8)], [(1, 5), (7, 5)]],
    "=": [[(1, 4), (7, 4)], [(1, 7), (7, 7)]],
    "%": [[(1, 1), (7, 10)], [(2, 1), (2, 3)], [(6, 7), (6, 9)]],
    "#": [[(3, 1), (3, 10)], [(6, 1), (6, 10)], [(1, 4), (8, 4)],
          [(1, 7), (8, 7)]],
    "*": [[(4, 1), (4, 9)], [(1, 3), (7, 7)], [(7, 3), (1, 7)]],
    "\u2022": [[(3, 7), (5, 7)]],
    "\u00b0": [[(3, 1), (5, 1), (5, 3), (3, 3), (3, 1)]],
    "$": [[(4, 1), (4, 10)],
          [(6, 2), (4, 1), (2, 1), (1, 3), (1, 4), (2, 5), (5, 5), (6, 6),
           (6, 8), (4, 9), (2, 9)]],
}

# Advance width in grid units per character (proportional spacing).
WIDE = set("MWmw%")
NARROW = set("iljtf1.,:;!'()/-")


def adv(ch):
    if ch == " ":
        return 5
    if ch in WIDE:
        return 10
    if ch in NARROW:
        return 5
    return 8


def text_width(text, s):
    return sum(adv(ch) + 1 for ch in text) * s - s


def draw_text(cv, x, y, s, color, text):
    """Draw text; (x, y) is the top-left of the cap-height box (grid y=0).
    Returns the pixel width drawn."""
    t = max(1, int(round(s * 0.45)))
    cx = int(round(x))
    y = int(round(y))
    for ch in text:
        strokes = FONT.get(ch)
        if ch == " ":
            cx += adv(ch) * s + s
            continue
        if strokes is None:
            cx += adv(ch) * s + s
            continue
        for stroke in strokes:
            pts = [(cx + int(round(px * s)), y + int(round(py * s)))
                   for px, py in stroke]
            for i in range(len(pts) - 1):
                cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                        color, t)
        cx += adv(ch) * s + s
    return cx - x - s


def wrap(text, max_w, s):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, s) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, max_w, s, color, text, leading=None):
    """Draw a wrapped paragraph; returns y after the last line."""
    if leading is None:
        leading = int(round(13 * s))
    for line in wrap(text, max_w, s):
        draw_text(cv, x, y, s, color, line)
        y += leading
    return y

# ---------------------------------------------------------------- scenes
def frame(cv, x, y, w, h):
    cv.hline(x, y, w, RULE)
    cv.hline(x, y + h - 1, w, RULE)
    cv.vline(x, y, h, RULE)
    cv.vline(x + w - 1, y, h, RULE)


def scene_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + w - 34, y + 30, 18, SUN)
    cv.poly([(x, y + h), (x + w * 0.35, y + h * 0.25), (x + w * 0.62, y + h),
             ], MOUNTAIN2)
    cv.poly([(x + w * 0.4, y + h), (x + w * 0.72, y + h * 0.35),
             (x + w, y + h)], MOUNTAIN)
    cv.rect(x, y + int(h * 0.72), w, h - int(h * 0.72), SAND)
    # mine headframe: A-frame tower with cross bracing
    bx, by = x + int(w * 0.14), y + h - 8
    top = (bx + 26, y + int(h * 0.30))
    cv.line(bx, by, top[0], top[1], INK, 3)
    cv.line(bx + 52, by, top[0], top[1], INK, 3)
    cv.line(bx + 8, by - 34, top[0] - 12, top[1] + 22, INK, 2)
    cv.line(bx + 44, by - 34, top[0] + 12, top[1] + 22, INK, 2)
    cv.line(bx, by - 18, bx + 52, by - 18, INK, 2)
    cv.rect(bx + 18, top[1] - 6, 16, 8, INK)  # wheel house
    # low buildings + fence
    cv.rect(x + int(w * 0.62), y + h - 34, 52, 26, (210, 196, 170))
    cv.rect(x + int(w * 0.62) + 60, y + h - 26, 34, 18, (210, 196, 170))
    for fx in range(x + 8, x + w - 8, 26):
        cv.vline(fx, y + h - 52, 22, INK, 2)
    cv.line(x + 8, y + h - 48, x + w - 8, y + h - 48, INK, 1)
    cv.line(x + 8, y + h - 36, x + w - 8, y + h - 36, INK, 1)


def scene_gambia(cv, x, y, w, h):
    cv.rect(x, y, w, h, (233, 226, 205))
    # voting drum: cylinder sized to the scene, marbles dropping in
    dw, dh = 54, max(30, int(h * 0.58))
    dx, dy = x + int(w * 0.38), y + h - dh - 4
    cv.rect(dx, dy + 8, dw, dh - 8, DARKBLUE)
    cv.rect(dx, dy, dw, 10, (70, 110, 150))
    cv.rect(dx, dy + 10, dw, 3, WHITE)
    cv.rect(dx + 5, dy + int(dh * 0.45), dw - 10, 3, WHITE)
    cv.rect(dx + 5, dy + int(dh * 0.70), dw - 10, 3, WHITE)
    # falling marbles
    for mx, my, r, c in [(dx + dw // 2, dy - 12, 7, RED),
                         (dx - 26, dy + 2, 6, SUN),
                         (dx + dw + 24, dy - 6, 6, GREEN)]:
        cv.disc(mx, my, r, c)
        cv.disc(mx - 2, my - 2, 2, WHITE)
    # marbles resting at the base
    for mx, my, r, c in [(x + 20, y + h - 12, 6, RED), (x + 36, y + h - 10, 5, SUN),
                         (x + w - 24, y + h - 12, 6, GREEN),
                         (x + w - 42, y + h - 10, 5, SEA)]:
        cv.disc(mx, my, r, c)


def scene_hormuz(cv, x, y, w, h):
    cv.rect(x, y, w, int(h * 0.55), SKY)
    cv.disc(x + w - 30, y + 24, 15, SUN)
    cv.rect(x, y + int(h * 0.55), w, h - int(h * 0.55), SEA)
    # jet: slim delta silhouette
    jx, jy = x + int(w * 0.24), y + int(h * 0.20)
    cv.poly([(jx, jy + 8), (jx + 56, jy + 12), (jx + 56, jy + 15),
             (jx + 6, jy + 15)], INK)
    cv.poly([(jx + 22, jy), (jx + 34, jy + 11), (jx + 22, jy + 12)], INK)
    cv.poly([(jx + 44, jy + 12), (jx + 56, jy + 20), (jx + 48, jy + 15)], INK)
    # waves
    for wy in range(y + int(h * 0.60), y + h - 6, 12):
        for wx in range(x + 6, x + w - 30, 46):
            cv.line(wx, wy, wx + 22, wy, (255, 255, 255), 2)
    # drone boat
    bx, by = x + int(w * 0.58), y + int(h * 0.72)
    cv.poly([(bx, by), (bx + 58, by), (bx + 50, by + 14), (bx + 8, by + 14)],
            (40, 40, 40))
    cv.line(bx + 28, by, bx + 28, by - 22, (40, 40, 40), 2)
    cv.disc(bx + 28, by - 26, 4, RED)


def scene_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, (198, 208, 216))
    cv.disc(x + 30, y + 18, 14, WHITE)
    cv.disc(x + 52, y + 14, 18, WHITE)
    cv.disc(x + w - 40, y + 22, 12, WHITE)
    for rx in range(x + 10, x + w - 10, 34):
        cv.line(rx, y + 8, rx - 8, y + 34, (120, 140, 160), 2)
    # tents
    for tx, tc in [(x + 16, SAND), (x + w // 2 - 30, (196, 178, 138)),
                   (x + w - 76, SAND)]:
        cv.poly([(tx, y + h - 8), (tx + 30, y + h - 52), (tx + 60, y + h - 8)],
                tc)
        cv.line(tx + 30, y + h - 52, tx + 30, y + h - 8, INK, 1)
    cv.rect(x, y + h - 8, w, 8, (150, 138, 110))


def scene_nvidia(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 238, 232))
    cx, cy, s = x + w // 2 - 26, y + h // 2 - 22, 52
    cv.rect(cx, cy, s, s, DARKBLUE)
    cv.rect(cx + 12, cy + 12, s - 24, s - 24, (70, 110, 150))
    for i in range(4):
        cv.rect(cx + 8 + i * 12, cy - 8, 5, 8, INK)
        cv.rect(cx + 8 + i * 12, cy + s, 5, 8, INK)
        cv.rect(cx - 8, cy + 8 + i * 12, 8, 5, INK)
        cv.rect(cx + s, cy + 8 + i * 12, 8, 5, INK)
    # falling arrow
    ax = x + w - 46
    cv.line(ax, y + 16, ax, y + h - 30, RED, 3)
    cv.poly([(ax - 9, y + h - 42), (ax, y + h - 24), (ax + 9, y + h - 42)], RED)


def scene_heat(cv, x, y, w, h):
    cv.rect(x, y, w, h, (247, 226, 182))
    cv.disc(x + w - 42, y + 30, 20, SUN)
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        cv.line(x + w - 42 + int(26 * math.cos(a)),
                y + 30 + int(26 * math.sin(a)),
                x + w - 42 + int(36 * math.cos(a)),
                y + 30 + int(36 * math.sin(a)), SUN, 3)
    # skyline
    base = y + h - 8
    for bx, bw, bh in [(x + 8, 26, 34), (x + 40, 20, 48), (x + 66, 30, 28),
                       (x + 102, 22, 42)]:
        cv.rect(bx, base - bh, bw, bh, (120, 96, 70))
    # thermometer
    tx = x + w // 2 + 6
    cv.rect(tx, y + 18, 12, h - 44, WHITE)
    cv.disc(tx + 6, y + h - 26, 11, RED)
    cv.rect(tx + 4, y + 34, 4, h - 62, RED)


# ---------------------------------------------------------------- cards
def card(cv, x, y, w, h, kicker, headline, body, source,
         scene=None, scene_h=0, hscale=3, bscale=2, scene_pos="top"):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, 1, RULE)
    cv.rect(x, y + h - 1, w, 1, RULE)
    cv.rect(x, y, 1, h, RULE)
    cv.rect(x + w - 1, y, 1, h, RULE)
    cx = x + 14
    inner = w - 28
    ty = y + 10
    if scene is not None and scene_pos == "top":
        scene(cv, x + 1, y + 1, w - 2, scene_h)
        ty = y + scene_h + 12
    # kicker
    draw_text(cv, cx, ty, 2, RED, kicker)
    ty += 26
    # headline
    for line in wrap(headline, inner, hscale):
        draw_text(cv, cx, ty, hscale, INK, line)
        ty += int(round(12.5 * hscale))
    ty += 4
    # body
    if body:
        ty = draw_para(cv, cx, ty, inner, bscale, INK, body)
    # scene at the bottom (lead layout)
    if scene is not None and scene_pos == "right":
        pass  # handled by the caller layout
    # source line, bottom-anchored
    sy = y + h - 22
    draw_text(cv, cx, sy, 1.5, GREY, source)
    return ty


# ---------------------------------------------------------------- page
def build_page(variant=1):
    cv = Canvas(W, H, PAPER)
    MX = 28
    CW = W - 2 * MX

    # ---- masthead
    title = "THE SUNDAY WORLD"
    tw = text_width(title, 7)
    draw_text(cv, (W - tw) // 2, 16, 7, INK, title)
    cv.hline(MX, 96, CW, INK, 3)
    cv.hline(MX, 102, CW, INK, 1)
    dateline = "SUNDAY, 6 DECEMBER 2026"
    dw = text_width(dateline, 2)
    draw_text(cv, MX, 110, 2, INK, dateline)
    tag = "WORLD NEWS IN ONE PAGE"
    draw_text(cv, W - MX - text_width(tag, 2), 110, 2, GREY, tag)

    if variant == 1:
        # ---- lead: text left, scene right
        lx, ly, lw, lh = MX, 136, CW, 288
        cv.rect(lx, ly, lw, lh, CARD)
        cv.rect(lx, ly, lw, 1, RULE)
        cv.rect(lx, ly + lh - 1, lw, 1, RULE)
        cv.rect(lx, ly, 1, lh, RULE)
        cv.rect(lx + lw - 1, ly, 1, lh, RULE)
        tx = lx + 16
        ty = ly + 12
        draw_text(cv, tx, ty, 2, RED, "LEAD STORY \u2014 PAKISTAN")
        ty += 28
        for line in wrap("GUNMEN STORM DESERT MINE", 540, 4):
            draw_text(cv, tx, ty, 4, INK, line)
            ty += 50
        ty += 6
        ty = draw_para(cv, tx, ty, 540, 1.75, INK,
                       "Gunmen stormed Barrick's Reko Diq camp on Saturday, "
                       "killing five and seizing dozens of workers, among "
                       "them two Australians. Troops moved in as 950 people "
                       "were led to safety.")
        draw_text(cv, tx, ly + lh - 24, 1.5, GREY,
                  "AP, Reuters, AAP \u2014 6 December 2026")
        scene_mine(cv, lx + 580, ly + 12, lw - 596, lh - 24)
        frame(cv, lx + 580, ly + 12, lw - 596, lh - 24)

        # ---- row 2: two cards, scene on top
        ry, rh = 436, 292
        rw = (CW - 20) // 2
        card(cv, MX, ry, rw, rh, "AFRICA \u2014 THE GAMBIA",
             "MARBLES COUNTED, GAMBIA WAITS",
             "Voters dropped marbles into drums to pick a president. "
             "Barrow seeks a third term; results due tonight.",
             "Reuters \u2014 6 December 2026",
             scene=scene_gambia, scene_h=56, hscale=3, bscale=1.75)
        card(cv, MX + rw + 20, ry, rw, rh, "THE GULF \u2014 HORMUZ",
             "PILOT SAVED BY A ROBOT BOAT",
             "An F-16 went down near the strait on Friday. A drone boat "
             "saved the pilot; Washington and Tehran trade blame.",
             "BBC, AP \u2014 6 December 2026",
             scene=scene_hormuz, scene_h=56, hscale=3, bscale=1.75)

        # ---- row 3: three text cards with a coloured top rule
        ry3, rh3 = 740, 204
        rw3 = (CW - 32) // 3
        card(cv, MX, ry3, rw3, rh3, "MIDDLE EAST",
             "RAIN FLOODS GAZA'S TENTS",
             "Heavy rain swamps shelters and wards.",
             "AP \u2014 6 December 2026",
             hscale=2.5, bscale=1.75)
        cv.rect(MX + 1, ry3 + 1, rw3 - 2, 5, SEA)
        card(cv, MX + rw3 + 16, ry3, rw3, rh3, "BUSINESS",
             "NVIDIA LATE WITH FILING",
             "The chipmaker delays its quarterly report.",
             "Reuters \u2014 6 December 2026",
             hscale=2.5, bscale=1.75)
        cv.rect(MX + rw3 + 17, ry3 + 1, rw3 - 2, 5, DARKBLUE)
        card(cv, MX + 2 * (rw3 + 16), ry3, rw3, rh3, "WEATHER",
             "AUSTRALIA AT 40 DEGREES",
             "Heatwave tops 40\u00b0C in every mainland state.",
             "BoM \u2014 6 December 2026",
             hscale=2.5, bscale=1.75)
        cv.rect(MX + 2 * (rw3 + 16) + 1, ry3 + 1, rw3 - 2, 5, SUN)

    elif variant == 2:
        # ---- lead left (2/3), right column stacks Gambia over Hormuz
        lx, ly, lw, lh = MX, 134, 620, 580
        cv.rect(lx, ly, lw, lh, CARD)
        cv.rect(lx, ly, lw, 1, RULE)
        cv.rect(lx, ly + lh - 1, lw, 1, RULE)
        cv.rect(lx, ly, 1, lh, RULE)
        cv.rect(lx + lw - 1, ly, 1, lh, RULE)
        tx = lx + 16
        ty = ly + 12
        draw_text(cv, tx, ty, 2, RED, "LEAD STORY  -  BALOCHISTAN, PAKISTAN")
        ty += 28
        for line in wrap("HOSTAGES HELD AT DESERT MINE", lw - 32, 4):
            draw_text(cv, tx, ty, 4, INK, line)
            ty += 50
        ty += 6
        ty = draw_para(cv, tx, ty, lw - 32, 2, INK,
                       "Gunmen stormed Barrick's Reko Diq copper camp before "
                       "dawn on Saturday, killing five. About two dozen "
                       "workers - among them two Australians - are still held "
                       "as troops press a rescue and Pakistan rules out talks "
                       "with the militants.")
        scene_mine(cv, lx + 16, ty + 12, lw - 32, 200)
        frame(cv, lx + 16, ty + 12, lw - 32, 200)
        draw_text(cv, tx, ly + lh - 24, 1.5, GREY,
                  "Source: Associated Press, Reuters, AAP - 6 December 2026")
        rx = MX + 620 + 20
        rw2 = CW - 620 - 20
        card(cv, rx, ly, rw2, 280, "AFRICA  -  THE GAMBIA",
             "MARBLES COUNTED, GAMBIA WAITS",
             "Voters dropped marbles into drums on Saturday to choose a "
             "president. Adama Barrow seeks a third term; final results are "
             "due tonight.",
             "Reuters - 6 December 2026",
             scene=scene_gambia, scene_h=74, hscale=3, bscale=2)
        card(cv, rx, ly + 300, rw2, 280, "THE GULF  -  STRAIT OF HORMUZ",
             "PILOT SAVED BY A ROBOT BOAT",
             "A US F-16 went down near the strait on Friday. An unmanned "
             "boat pulled the pilot from the sea as Washington and Tehran "
             "trade blame.",
             "BBC, Associated Press - 6 December 2026",
             scene=scene_hormuz, scene_h=74, hscale=3, bscale=2)
        ry3, rh3 = 728, 222
        rw3 = (CW - 32) // 3
        card(cv, MX, ry3, rw3, rh3, "MIDDLE EAST  -  GAZA",
             "RAIN FLOODS GAZA'S TENTS",
             "Heavy rain swamps shelters and hospital wards. A US-backed "
             "board says an international force could enter within a month.",
             "AP - 6 December 2026",
             scene=scene_gaza, scene_h=56, hscale=2.5, bscale=2)
        card(cv, MX + rw3 + 16, ry3, rw3, rh3, "BUSINESS  -  WALL STREET",
             "NVIDIA MISSES ITS FILING",
             "The chipmaker delays its quarterly report over weak financial "
             "controls. Shares fell sharply as AI worries spread.",
             "AP, Reuters - 6 December 2026",
             scene=scene_nvidia, scene_h=56, hscale=2.5, bscale=2)
        card(cv, MX + 2 * (rw3 + 16), ry3, rw3, rh3, "WEATHER  -  AUSTRALIA",
             "AUSTRALIA SWEATS AT 40 DEGREES",
             "The first summer heatwave tops 40 C in every mainland state. "
             "Mildura is forecast to reach 40 C today.",
             "Bureau of Meteorology - 6 December 2026",
             scene=scene_heat, scene_h=56, hscale=2.5, bscale=2)

    else:  # variant 3: lead with scene band at the bottom, then 3 + 2 rows
        lx, ly, lw, lh = MX, 134, CW, 330
        cv.rect(lx, ly, lw, lh, CARD)
        cv.rect(lx, ly, lw, 1, RULE)
        cv.rect(lx, ly + lh - 1, lw, 1, RULE)
        cv.rect(lx, ly, 1, lh, RULE)
        cv.rect(lx + lw - 1, ly, 1, lh, RULE)
        tx = lx + 16
        ty = ly + 12
        draw_text(cv, tx, ty, 2, RED, "LEAD STORY  -  BALOCHISTAN, PAKISTAN")
        ty += 28
        for line in wrap("HOSTAGES HELD AT DESERT MINE", 540, 4):
            draw_text(cv, tx, ty, 4, INK, line)
            ty += 50
        ty += 6
        draw_para(cv, tx, ty, 540, 2, INK,
                  "Gunmen stormed Barrick's Reko Diq copper camp before "
                  "dawn on Saturday, killing five. About two dozen "
                  "workers - among them two Australians - are still held "
                  "as troops press a rescue and Pakistan rules out talks "
                  "with the militants.")
        draw_text(cv, tx, ly + lh - 24, 1.5, GREY,
                  "Source: Associated Press, Reuters, AAP - 6 December 2026")
        scene_mine(cv, lx + 580, ly + 12, lw - 596, lh - 24)
        frame(cv, lx + 580, ly + 12, lw - 596, lh - 24)
        ry, rh = 478, 236
        rw3 = (CW - 32) // 3
        card(cv, MX, ry, rw3, rh, "AFRICA  -  THE GAMBIA",
             "MARBLES COUNTED, GAMBIA WAITS",
             "Voters dropped marbles into drums on Saturday to choose a "
             "president. Adama Barrow seeks a third term; final results are "
             "due tonight.",
             "Reuters - 6 December 2026",
             scene=scene_gambia, scene_h=64, hscale=2.5, bscale=2)
        card(cv, MX + rw3 + 16, ry, rw3, rh, "THE GULF  -  STRAIT OF HORMUZ",
             "PILOT SAVED BY A ROBOT BOAT",
             "A US F-16 went down near the strait on Friday. An unmanned "
             "boat pulled the pilot from the sea as Washington and Tehran "
             "trade blame.",
             "BBC, Associated Press - 6 December 2026",
             scene=scene_hormuz, scene_h=64, hscale=2.5, bscale=2)
        card(cv, MX + 2 * (rw3 + 16), ry, rw3, rh, "MIDDLE EAST  -  GAZA",
             "RAIN FLOODS GAZA'S TENTS",
             "Heavy rain swamps shelters and hospital wards. A US-backed "
             "board says an international force could enter within a month.",
             "AP - 6 December 2026",
             scene=scene_gaza, scene_h=64, hscale=2.5, bscale=2)
        ry3, rh3 = 728, 222
        rw2 = (CW - 20) // 2
        card(cv, MX, ry3, rw2, rh3, "BUSINESS  -  WALL STREET",
             "NVIDIA MISSES ITS FILING",
             "The chipmaker delays its quarterly report over weak financial "
             "controls. Shares fell sharply as AI worries spread.",
             "AP, Reuters - 6 December 2026",
             scene=scene_nvidia, scene_h=56, hscale=3, bscale=2)
        card(cv, MX + rw2 + 20, ry3, rw2, rh3, "WEATHER  -  AUSTRALIA",
             "AUSTRALIA SWEATS AT 40 DEGREES",
             "The first summer heatwave tops 40 C in every mainland state. "
             "Mildura is forecast to reach 40 C today.",
             "Bureau of Meteorology - 6 December 2026",
             scene=scene_heat, scene_h=56, hscale=3, bscale=2)

    # ---- footer
    cv.hline(MX, 956, CW, INK, 2)
    draw_text(cv, MX, 966, 1.5, GREY,
              "All stories reported Sunday, 6 December 2026 (UTC).")
    draw_text(cv, MX, 986, 1.5, GREY,
              "Sources: Associated Press, Reuters, BBC, AAP, Bureau of Meteorology.")
    return cv


def main():
    variant = 1
    out = "/output/entry.png"
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--variant" and i + 1 < len(args):
            variant = int(args[i + 1])
            i += 2
        elif args[i] == "--out" and i + 1 < len(args):
            out = args[i + 1]
            i += 2
        else:
            i += 1
    cv = build_page(variant)
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    n = write_png(out, cv)
    print("wrote %s (%d bytes, %dx%d)" % (out, n, W, H))


if __name__ == "__main__":
    main()
