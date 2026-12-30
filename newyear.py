#!/usr/bin/env python3
"""New Year screensaver for the terminal: eight animated scenes drawn on a sub-character pixel canvas,
a big clock, the date and a live system status table.

Needs screensaver.py in the same folder (status table, clock, keyboard and language are shared).
Linux, macOS, Windows 10+.  For richer stats:  pip install psutil

Keys (also in the Russian and Ukrainian layouts):
  O, M or Ctrl+O - settings menu (Up/Down - move, Left/Right/Space - change, Esc - close and save)
  P or Left/Right - next / previous scene    N or Ctrl+N - new variant of the scene
  G - blocks / braille dots / letters    U - language    L - garland mode
  S - status    C - time    D - date    Up/Down - animation speed
  Space - pause    any other key - exit

  python3 newyear.py
  python3 newyear.py --scene tree --stay
"""
import os, sys, time, random, math, shutil, signal, argparse, json, platform
import screensaver as S

SCENES = ["tree", "village", "countdown", "fireworks", "globe", "fireplace", "forest", "train"]
S.UK.update({
    "Scene": "Сцена", "Christmas tree": "Ялинка", "Village": "Зимове село", "Countdown": "Відлік",
    "Fireworks": "Салют", "Snow globe": "Снігова куля", "Fireplace": "Камін", "Northern lights": "Північне сяйво",
    "Gift train": "Поїзд із подарунками", "Garland": "Гірлянда", "twinkle": "мерехтить", "chase": "біжить",
    "steady": "горить", "Speed": "Швидкість", "Happy New Year %d!": "З Новим %d роком!",
    "Until %d": "До %d року", "%d days": "%d дн.", "garland": "гірлянда", "speed": "швидкість",
    "scene": "сцена",
})
T = S.T
CHOICES = {
    "lang": [("uk", "Українська"), ("en", "English")],
    "style": [("blocks", "blocks"), ("dots", "braille dots"), ("letters", "letters")],
    "scene": list(zip(SCENES, ["Christmas tree", "Village", "Countdown", "Fireworks", "Snow globe",
                               "Fireplace", "Northern lights", "Gift train"])),
    "cycle": [("off", "never"), ("1", "1 min"), ("5", "5 min"), ("15", "15 min"), ("60", "1 hour")],
    "regen": [("off", "never"), ("5", "5 min"), ("15", "15 min"), ("60", "1 hour")],
    "garland": [("twinkle", "twinkle"), ("chase", "chase"), ("steady", "steady")],
    "speed": [("0.5", "x0.5"), ("1", "x1"), ("1.5", "x1.5"), ("2", "x2")],
    "clockpos": S.CHOICES["clockpos"], "boxpos": S.CHOICES["boxpos"],
}
MENU = [("lang", "Language", 0), ("style", "Drawing", 0), ("scene", "Scene", 0), ("cycle", "switch every", 1),
        ("regen", "new one every", 1), ("new", "Generate new now", 1), ("garland", "Garland", 0),
        ("speed", "Speed", 0), ("clock", "Time", 0), ("clockpos", "position (with date)", 1),
        ("seconds", "seconds", 1), ("blink", "blinking colon", 1), ("date", "Date", 0),
        ("bigdate", "large digits", 1), ("status", "Status table", 0), ("boxpos", "position", 1)] + \
       [("st:" + n, n, 1) for n in S.STAT_ITEMS] + [("sky", "Sun, moon, stars", 0), ("snow", "Snow", 0)]
DEFAULTS = {k: True for k, _, _ in MENU if k != "new"}
DEFAULTS.update(lang="uk", style="blocks", scene="tree", cycle="1", regen="off", garland="twinkle", speed="1",
                clockpos="top-right", boxpos="bottom-left", seconds=True, bigdate=False)


def cfg_path():
    return os.path.join(os.path.dirname(S.cfg_path()), "newyear.json")


def load_cfg():
    cfg = dict(DEFAULTS)
    try:
        with open(cfg_path()) as f:
            for k, v in json.load(f).items():
                if k in CHOICES:
                    ok = v in [c for c, _ in CHOICES[k]]
                else:
                    ok = k in DEFAULTS and isinstance(v, bool)
                if ok:
                    cfg[k] = v
    except Exception:
        pass
    return cfg


def save_cfg(cfg):
    try:
        os.makedirs(os.path.dirname(cfg_path()), exist_ok=True)
        with open(cfg_path(), "w") as f:
            json.dump(cfg, f, indent=1)
    except Exception:
        pass


# ---------------------------------------------------------------- pixel canvas (2x4 pixels per character)
WHITE, SNOW, GREY, RED, GOLD, YELLOW, ORANGE, GREEN, DGREEN, BLUE, DBLUE, CYAN, PINK, PURPLE, BROWN, DGREY, NIGHT, LIME \
    = 231, 255, 245, 196, 220, 228, 208, 34, 22, 33, 18, 51, 205, 129, 94, 238, 24, 118
LAMPS = (RED, GOLD, CYAN, PINK, LIME, BLUE)


class Canvas:
    def __init__(self, W, H):
        self.w, self.h = W * 2, H * 4
        self.p = [[0] * self.w for _ in range(self.h)]

    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = c

    def span(self, x0, x1, y, c):
        y = int(y)
        if 0 <= y < self.h:
            a, b = max(0, int(x0)), min(self.w, int(x1) + 1)
            if b > a:
                self.p[y][a:b] = [c] * (b - a)

    def rect(self, x, y, w, h, c):
        for j in range(int(y), int(y + h)):
            self.span(x, x + w - 1, j, c)

    def disc(self, cx, cy, r, c, ry=None):
        ry = ry or r
        for j in range(int(-ry), int(ry) + 1):
            d = r * math.sqrt(max(0.0, 1 - (j / ry) ** 2))
            self.span(cx - d, cx + d, cy + j, c)

    def ring(self, cx, cy, r, c, a0=0.0, a1=2 * math.pi):
        n = int(r * (a1 - a0) * 1.3) + 8
        for i in range(n):
            a = a0 + (a1 - a0) * i / n
            self.px(cx + r * math.cos(a), cy + r * math.sin(a), c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            if thick > 1:
                self.rect(x - thick // 2, y - thick // 2, thick, thick, c)
            else:
                self.px(x, y, c)

    def tri(self, cx, top, half, height, c):
        for j in range(int(height) + 1):
            d = half * j / max(1, height)
            self.span(cx - d, cx + d, top + j, c)

    def text(self, cx, y, s, size, c):
        """Big digits from the shared 5x5 font, centred on cx."""
        widths = [(len(S.DIG[ch][0]) + 1) * size for ch in s]
        x = cx - (sum(widths) - size) / 2
        for ch, adv in zip(s, widths):
            for j, row in enumerate(S.DIG[ch]):
                for i, v in enumerate(row):
                    if v != " ":
                        self.rect(x + i * size, y + j * size, size, size, c)
            x += adv


def lamp(i, t, mode):
    """Colour of garland lamp number i, 0 = off."""
    col = LAMPS[i % len(LAMPS)]
    if mode == "steady":
        return col
    if mode == "chase":
        return col if (i - int(t * 6)) % 3 else 0
    return col if math.sin(t * 3 + i * 2.4) > -0.5 else GREY


def star(cv, cx, cy, r, c):
    pts = [(cx + math.sin(k * math.pi / 5) * (r if k % 2 == 0 else r * 0.45),
            cy - math.cos(k * math.pi / 5) * (r if k % 2 == 0 else r * 0.45)) for k in range(11)]
    for y in range(int(cy - r), int(cy + r) + 1):
        xs = sorted(x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    for (x0, y0), (x1, y1) in zip(pts, pts[1:]) if (y0 <= y < y1) or (y1 <= y < y0))
        for a, b in zip(xs[::2], xs[1::2]):
            cv.span(a, b, y, c)


def fir(cv, x, base, h, c=DGREEN, snow=True):
    cv.rect(x - max(1, h // 20), base - h // 8, max(2, h // 10), h // 8 + 1, BROWN)
    for k in range(3):
        top = base - h + k * h * 0.22
        half, th = h * (0.16 + 0.07 * k), h * 0.42
        cv.tri(x, top, half, th, c)
        if snow:
            cv.line(x, top, x - half * 0.5, top + th * 0.5, SNOW)


def ground(cv, level, amp, seed, c=SNOW):
    r = random.Random(seed)
    a, b = r.uniform(0, 6), r.uniform(0, 6)
    tops = []
    for x in range(cv.w):
        y = int(level + amp * (math.sin(x / cv.w * 7 + a) + 0.5 * math.sin(x / cv.w * 17 + b)))
        tops.append(y)
        for j in range(max(0, y), cv.h):
            cv.p[j][x] = c if j < y + 3 or (x * 7 + j * 13) % 29 else GREY
    return tops


def snowman(cv, x, base, s, t, wave=True):
    cv.disc(x, base - s * 1.0, s * 1.0, SNOW)
    cv.disc(x, base - s * 2.4, s * 0.72, SNOW)
    cv.disc(x, base - s * 3.5, s * 0.52, SNOW)
    cv.rect(x - s * 0.55, base - s * 4.15, s * 1.1, max(1, s * 0.22), RED)
    cv.rect(x - s * 0.35, base - s * 4.7, s * 0.7, s * 0.6, RED)
    for dx in (-0.18, 0.18):
        cv.disc(x + s * dx, base - s * 3.62, max(0.6, s * 0.08), DGREY)
    cv.line(x, base - s * 3.45, x + s * 0.55, base - s * 3.35, ORANGE, max(1, int(s * 0.1)))
    cv.rect(x - s * 0.55, base - s * 3.05, s * 1.1, max(1, s * 0.22), GREEN)
    for k in range(3):
        cv.disc(x, base - s * (2.7 - 0.4 * k), max(0.6, s * 0.08), DGREY)
    up = math.sin(t * 4) * s * 0.4 if wave else 0
    cv.line(x - s * 0.6, base - s * 2.5, x - s * 1.5, base - s * 2.0, BROWN)
    cv.line(x + s * 0.6, base - s * 2.5, x + s * 1.5, base - s * 3.0 + up, BROWN)


def house(cv, x, base, w, h, wall, t, r_seed, mode):
    cv.rect(x, base - h, w, h, wall)
    cv.rect(x + w * 0.68, base - h - w * 0.42, w * 0.12, w * 0.3, DGREY)
    cv.tri(x + w / 2, base - h - w * 0.45, w * 0.62, w * 0.45, SNOW)
    r = random.Random(r_seed)
    for i in range(2):
        for j in range(max(1, int(h // (w * 0.45)))):
            lit = r.random() < 0.8
            wx, wy = x + w * (0.14 + 0.48 * i), base - h + h * 0.14 + j * w * 0.42
            cv.rect(wx, wy, w * 0.22, w * 0.22, GOLD if lit else DBLUE)
            cv.line(wx + w * 0.11, wy, wx + w * 0.11, wy + w * 0.21, wall)
    for k in range(int(w // 4) + 1):
        cv.disc(x + k * 4, base - h + 1 + (k % 2), 1, lamp(k, t, mode))
    for k in range(5):                                     # chimney smoke
        ph = (t * 0.35 + k / 5 + r_seed % 7 / 7) % 1
        cv.disc(x + w * 0.74 + ph * w * 0.3 + math.sin(t + k) * 1.5, base - h - w * 0.45 - ph * w * 0.6,
                1 + ph * w * 0.07, GREY if ph < 0.6 else DGREY)


def sleigh(cv, x, y, s, t):
    """Santa's sleigh with two reindeer, flying to the right."""
    bob = lambda k: math.sin(t * 3 + k) * s * 0.25
    for k in (1, 2):
        dx, dy = x + s * (2.5 + 3.2 * k), y + bob(k)
        cv.disc(dx, dy, s * 1.1, BROWN, s * 0.55)
        cv.disc(dx + s * 1.2, dy - s * 0.7, s * 0.45, BROWN)
        cv.line(dx + s * 1.2, dy - s * 1.1, dx + s * 0.7, dy - s * 1.9, GOLD)
        cv.line(dx + s * 1.2, dy - s * 1.1, dx + s * 1.8, dy - s * 1.8, GOLD)
        leg = math.sin(t * 9 + k * 2) * s * 0.5
        cv.line(dx - s * 0.7, dy + s * 0.4, dx - s * 1.1 - leg, dy + s * 1.3, BROWN)
        cv.line(dx + s * 0.7, dy + s * 0.4, dx + s * 1.1 + leg, dy + s * 1.3, BROWN)
        if k == 2:
            cv.disc(dx + s * 1.65, dy - s * 0.65, max(1, s * 0.2), RED)
        cv.line(x + s * 1.5, y + bob(0), dx - s, dy, GOLD)
    y += bob(0)
    cv.rect(x - s * 1.6, y - s * 0.3, s * 3, s * 1.1, RED)
    cv.disc(x - s * 1.1, y - s * 0.9, s * 0.8, BROWN)      # sack
    cv.disc(x + s * 0.3, y - s * 0.8, s * 0.65, RED)       # Santa
    cv.disc(x + s * 0.3, y - s * 1.6, s * 0.4, PINK)
    cv.disc(x + s * 0.4, y - s * 1.35, s * 0.35, WHITE)
    cv.tri(x + s * 0.2, y - s * 2.6, s * 0.45, s * 0.8, RED)
    cv.line(x - s * 2, y + s * 1.3, x + s * 1.8, y + s * 1.3, GOLD)
    cv.line(x + s * 1.8, y + s * 1.3, x + s * 2.3, y + s * 0.6, GOLD)


# ---------------------------------------------------------------- scenes
class World:
    """State that survives between frames: particles and the random seed of the variant."""
    def __init__(self, seed):
        self.seed = seed
        self.r = random.Random(seed)
        self.rockets, self.sparks, self.next = [], [], 0.0

    def fireworks(self, cv, t, dt, rate=0.7, top=0.15, low=0.55):
        r, W, H = self.r, cv.w, cv.h
        self.next -= dt
        if self.next <= 0:
            self.next = r.uniform(0.3, 1.0) / rate
            self.rockets.append([r.uniform(W * 0.1, W * 0.9), H * 0.95, r.uniform(H * top, H * low),
                                 r.choice(LAMPS + (WHITE,))])
        for k in self.rockets[:]:
            k[1] -= H * 0.8 * dt
            for i in range(5):
                cv.px(k[0], k[1] + i * 2, GOLD if i < 2 else ORANGE)
            if k[1] <= k[2]:
                self.rockets.remove(k)
                col, n, v = k[3], r.randint(50, 90), r.uniform(0.12, 0.22) * H
                two = r.random() < 0.4 and r.choice(LAMPS)
                for i in range(n):
                    a, s = i / n * 2 * math.pi, v * (1 if i % 3 else 0.55)
                    self.sparks.append([k[0], k[1], math.cos(a) * s, math.sin(a) * s,
                                        two if two and i % 3 == 0 else col, r.uniform(1.1, 2.0)])
        for p in self.sparks[:]:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[2] *= 1 - 0.9 * dt
            p[3] = p[3] * (1 - 0.9 * dt) + H * 0.07 * dt
            p[5] -= dt
            if p[5] <= 0:
                self.sparks.remove(p)
                continue
            cv.px(p[0], p[1], p[4])
            if p[5] > 0.5:
                cv.px(p[0] - p[2] * 0.05, p[1] - p[3] * 0.05, p[4])
                cv.px(p[0] + 1, p[1], p[4])


def moon(cv, x, y, r):
    cv.disc(x, y, r, YELLOW)
    cv.disc(x + r * 0.45, y - r * 0.2, r * 0.85, 0)


def draw_tree(cv, w, t, dt, cfg):
    W, H, m = cv.w, cv.h, cfg["garland"]
    cx, base = W // 2, int(H * 0.88)
    ground(cv, base, H * 0.012, w.seed)
    h = int(min(H * 0.74, W * 0.8))
    top = base - h
    cv.rect(cx - h * 0.05, base - h * 0.1, h * 0.1, h * 0.11, BROWN)
    tiers = 4
    for k in range(tiers):
        y = top + h * (0.04 + 0.19 * k)
        half, th = h * (0.17 + 0.075 * k), h * 0.3
        cv.tri(cx, y, half, th, DGREEN)
        cv.tri(cx, y, half * 0.55, th * 0.75, GREEN)
        sag, n = th * 0.16, max(5, int(half / 3))
        for i in range(n + 1):
            u = i / n * 2 - 1
            gx, gy = cx + u * half * 0.82, y + th * 0.74 + sag * (1 - u * u)
            cv.disc(gx, gy, max(1, h * 0.011), lamp(i + k, t, m) or DGREEN)
        for side in (-1, 1):
            cv.disc(cx + side * half * 0.34, y + th * 0.52, h * 0.022, (RED, BLUE, GOLD, PURPLE)[(k + side) % 4])
            cv.px(cx + side * half * 0.34 - 1, y + th * 0.52 - 1, WHITE)
    star(cv, cx, top + h * 0.02, h * (0.065 + 0.006 * math.sin(t * 4)), GOLD)
    r = random.Random(w.seed)
    for k in range(7):
        bw, bh = h * r.uniform(0.09, 0.15), h * r.uniform(0.07, 0.12)
        x = cx + (k - 3) * h * 0.14 + r.uniform(-3, 3) - bw / 2
        c, ribbon = r.choice(((RED, GOLD), (BLUE, WHITE), (PURPLE, CYAN), (GOLD, RED), (GREEN, RED)))
        y = base + H * 0.04 - bh
        cv.rect(x, y, bw, bh, c)
        cv.rect(x + bw * 0.42, y, max(1, bw * 0.16), bh, ribbon)
        cv.ring(x + bw * 0.35, y - 2, bw * 0.14, ribbon)
        cv.ring(x + bw * 0.65, y - 2, bw * 0.14, ribbon)


def draw_village(cv, w, t, dt, cfg):
    W, H, m = cv.w, cv.h, cfg["garland"]
    r = random.Random(w.seed)
    if cfg["sky"]:
        moon(cv, W * 0.14, H * 0.16, H * 0.07)
    ground(cv, H * 0.66, H * 0.03, w.seed + 1, GREY)
    base = int(H * 0.86)
    for i in range(int(W / (H * 0.2)) + 2):
        fir(cv, int(i * H * 0.2 + r.uniform(-8, 8)), int(H * 0.72 + r.uniform(-4, 6)), int(H * r.uniform(0.12, 0.2)))
    ground(cv, base, H * 0.012, w.seed)
    x = r.randint(2, 10)
    while x < W - 10:
        hw = int(H * r.uniform(0.17, 0.27))
        house(cv, x, base + r.randint(-2, 3), hw, int(hw * r.uniform(0.7, 1.1)),
              r.choice((94, 130, 88, 60, 23)), t, r.randrange(10 ** 6), m)
        x += hw + int(H * r.uniform(0.07, 0.2))
    snowman(cv, W * 0.5 + r.uniform(-W * 0.2, W * 0.2), H * 0.97, H * 0.028, t)
    s = max(2.0, H * 0.022)
    sleigh(cv, (t * W * 0.07) % (W + 30 * s) - 15 * s, H * 0.22 + math.sin(t * 0.7) * H * 0.04, s, t)


def next_newyear(now):
    """(year being greeted or awaited, seconds left; 0 during January 1-7)."""
    if now.tm_mon == 1 and now.tm_mday <= 7:
        return now.tm_year, 0
    target = time.mktime((now.tm_year + 1, 1, 1, 0, 0, 0, 0, 0, -1))
    return now.tm_year + 1, max(0, target - time.mktime(now))


def draw_countdown(cv, w, t, dt, cfg):
    W, H = cv.w, cv.h
    year, left = next_newyear(time.localtime(t if t > 1e6 else time.time()))
    w.fireworks(cv, t, dt, rate=1.6 if not left else 0.35, top=0.05, low=0.35)
    d, rest = divmod(int(left), 86400)
    s = "%02d:%02d:%02d" % (rest // 3600, rest % 3600 // 60, rest % 60) if left else str(year)
    size = max(1, int(min(W / (len(s) * 6.5), H / 14)))
    y = H * 0.48
    cv.text(W / 2 + size * 0.3, y + size * 0.5, s, size, DGREY)
    cv.text(W / 2, y, s, size, GOLD if not left or int(left) % 2 else YELLOW)
    for i in range(0, W, 7):
        u = i / W
        cv.disc(i, H * 0.04 + math.sin(u * math.pi * 6) * H * 0.02, 1.5, lamp(i // 7, t, cfg["garland"]))
    for k, x in enumerate((0.08, 0.2, 0.8, 0.92)):
        fir(cv, int(W * x), int(H * (0.97 if k % 2 else 0.93)), int(H * 0.22))
    ground(cv, H * 0.95, H * 0.008, w.seed)


def draw_fireworks(cv, w, t, dt, cfg):
    W, H = cv.w, cv.h
    r = random.Random(w.seed)
    w.fireworks(cv, t, dt, rate=1.8, top=0.08, low=0.5)
    year, _ = next_newyear(time.localtime())
    size = max(1, int(min(W / 34, H / 16)))
    x = 0
    while x < W:
        bw, bh = r.randint(10, 24), int(H * r.uniform(0.1, 0.3))
        cv.rect(x, H - bh, bw, bh, 236)
        for j in range(H - bh + 3, H - 3, 6):
            for i in range(x + 2, x + bw - 3, 5):
                if r.random() < 0.4:
                    cv.rect(i, j, 2, 3, GOLD)
        x += bw + 1
    cv.text(W / 2, H * 0.52, str(year), size, lamp(int(t * 1.5), 0, "steady"))


def draw_globe(cv, w, t, dt, cfg):
    W, H, m = cv.w, cv.h, cfg["garland"]
    R = min(H * 0.4, W * 0.42)
    cx, cy = W / 2, H * 0.45
    shake = math.sin(t * 40) * 2 if t % 12 < 0.8 else 0
    cx += shake
    floor = cy + R * 0.6
    for x in range(int(cx - R), int(cx + R)):
        d = math.sqrt(max(0, R * R - (x - cx) ** 2))
        for y in range(int(floor + 3 * math.sin((x - cx) / R * 5)), int(cy + d)):
            cv.px(x, y, SNOW)
    house(cv, int(cx - R * 0.55), int(floor + 2), int(R * 0.42), int(R * 0.33), 88, t, w.seed, m)
    fir(cv, int(cx + R * 0.52), int(floor + 3), int(R * 0.85))
    snowman(cv, cx + R * 0.14, floor + R * 0.14, R * 0.085, t)
    r = random.Random(w.seed)
    boost = 3 if t % 12 < 3 else 1
    for i in range(int(R * 1.4)):
        a, d, v = r.uniform(0, 6.28), math.sqrt(r.random()) * R * 0.93, r.uniform(2, 7)
        x = cx + math.cos(a) * d + math.sin(t * boost * 0.8 + i) * 3 * boost
        y = cy - R * 0.9 + (math.sin(a) * d + R + t * v * boost) % (R * 1.6)
        if cfg["snow"] and (x - cx) ** 2 + (y - cy) ** 2 < (R - 3) ** 2:
            cv.px(x, y, WHITE)
    cv.ring(cx, cy, R, CYAN)
    cv.ring(cx, cy, R + 1, BLUE)
    cv.ring(cx, cy, R * 0.86, WHITE, math.pi * 1.08, math.pi * 1.38)
    by = cy + R * 0.9
    for j in range(int(R * 0.35)):
        half = R * 0.62 + j * 0.35
        cv.span(cx - half, cx + half, by + j, GOLD if j < 2 or j > int(R * 0.35) - 3 else BROWN)
    year, _ = next_newyear(time.localtime())
    size = max(1, int(R * 0.22 / 5))
    cv.text(cx, by + (R * 0.35 - 5 * size) / 2, str(year), size, YELLOW)


def draw_fireplace(cv, w, t, dt, cfg):
    W, H, m = cv.w, cv.h, cfg["garland"]
    cx, base = W // 2, int(H * 0.9)
    fw, fh = int(min(W * 0.6, H * 1.1)), int(H * 0.55)
    x0, y0 = cx - fw // 2, base - fh
    cv.rect(0, base, W, H - base, 58)
    for j in range(y0, base, 7):                              # brick wall
        for i in range(x0 - (j // 7 % 2) * 7, x0 + fw, 14):
            cv.rect(max(i, x0), j, min(13, x0 + fw - max(i, x0)), 6, 88 if (i + j) % 3 else 124)
    iw, ih = int(fw * 0.6), int(fh * 0.66)
    cv.rect(cx - iw // 2, base - ih, iw, ih, 232)
    cv.disc(cx, base - ih, iw / 2, 232, fh * 0.14)
    r = random.Random(int(t * 10) * 7919 + w.seed)            # flames
    for i in range(-iw // 2 + 5, iw // 2 - 5, 2):
        u = 1 - abs(i) / (iw / 2)
        flame = ih * u * (0.55 + 0.2 * math.sin(t * 6 + i * 0.23) + 0.25 * r.random())
        for j in range(int(flame)):
            k = j / max(1, flame)
            if r.random() > k * 0.55:
                c = YELLOW if k < 0.25 else GOLD if k < 0.45 else ORANGE if k < 0.7 else RED
                cv.rect(cx + i + math.sin(t * 5 + j * 0.3) * k * 3, base - 6 - j, 2, 1, c)
    for dx, tilt in ((-0.22, 5), (0.22, -5)):
        cv.line(cx + iw * dx - iw * 0.2, base - 5 - tilt, cx + iw * dx + iw * 0.2, base - 5 + tilt, BROWN, 5)
    for i in range(8):                                        # sparks
        ph = (t * 0.6 + i / 8) % 1
        cv.px(cx + math.sin(i * 3 + t * 2) * iw * 0.25, base - ih * (0.3 + 0.75 * ph), GOLD)
    cv.rect(x0 - fw * 0.08, y0 - 5, fw * 1.16, 6, BROWN)
    n = 26
    for i in range(n + 1):
        x = x0 - fw * 0.08 + fw * 1.16 * i / n
        y = y0 + 3 + abs(math.sin(i / n * math.pi * 4)) * fh * 0.08
        cv.disc(x, y, 3, DGREEN)
        cv.disc(x, y + 2, 1.3, lamp(i, t, m) or DGREEN)
    for k, dx in enumerate((-0.36, -0.14, 0.14, 0.36)):       # stockings
        x, y, s = cx + fw * dx, y0 + fh * 0.1, fh * 0.04
        c = (RED, GREEN, RED, GREEN)[k]
        cv.rect(x - s, y, s * 2, s * 3.2, c)
        cv.disc(x + s, y + s * 3.2, s * 1.6, c, s)
        cv.rect(x - s - 1, y, s * 2 + 2, s * 0.8, WHITE)
    for dx in (-0.4, -0.3, 0.32):                             # candles
        x, y = cx + fw * dx, y0 - 5
        ch = fh * 0.12
        cv.rect(x - 2, y - ch, 5, ch, WHITE)
        cv.disc(x, y - ch - 4 + math.sin(t * 9 + dx * 9), 2, GOLD, 3.5)
    cv.ring(cx + fw * 0.08, y0 - 5 - fh * 0.2, fh * 0.13, GOLD)   # clock on the mantel
    now = time.localtime()
    for ang, ln in ((now.tm_hour % 12 / 12 + now.tm_min / 720, 0.07), (now.tm_min / 60, 0.11)):
        a = ang * 2 * math.pi
        cv.line(cx + fw * 0.08, y0 - 5 - fh * 0.2, cx + fw * 0.08 + math.sin(a) * fh * ln,
                y0 - 5 - fh * 0.2 - math.cos(a) * fh * ln, WHITE)
    fir(cv, int(cx - fw * 0.82), base, int(H * 0.55), snow=False)
    for i in range(12):
        ph = random.Random(i)
        cv.disc(cx - fw * 0.82 + ph.uniform(-0.1, 0.1) * H, base - H * ph.uniform(0.1, 0.4), 1.5,
                lamp(i, t, m) or DGREEN)
    snowman_x = cx + fw * 0.82
    cv.rect(snowman_x - H * 0.1, H * 0.2, H * 0.2, H * 0.26, BROWN)     # window with falling snow
    cv.rect(snowman_x - H * 0.085, H * 0.215, H * 0.17, H * 0.23, DBLUE)
    for i in range(30):
        q = random.Random(w.seed + i)
        cv.px(snowman_x + q.uniform(-0.08, 0.08) * H, H * 0.22 + (q.random() * 0.22 * H + t * 6) % (H * 0.22), WHITE)
    cv.line(snowman_x, H * 0.215, snowman_x, H * 0.44, BROWN)
    cv.line(snowman_x - H * 0.085, H * 0.33, snowman_x + H * 0.085, H * 0.33, BROWN)


def draw_forest(cv, w, t, dt, cfg):
    W, H = cv.w, cv.h
    r = random.Random(w.seed)
    if cfg["sky"]:
        for k, c in enumerate((48, 43, 99)):                  # aurora curtains
            for x in range(0, W, 2):
                y = H * (0.12 + 0.07 * k) + math.sin(x * 0.02 + t * 0.4 + k * 2) * H * 0.06 \
                    + math.sin(x * 0.047 - t * 0.6 + k) * H * 0.03
                ln = H * 0.09 * (1 + math.sin(x * 0.09 + t + k))
                for j in range(0, int(ln), 2):
                    if (x // 2 + j // 2 + k) % (1 + j * 3 // max(1, int(ln))) == 0:
                        cv.px(x, y - j, c)
    for row, (lv, hs, c) in enumerate(((0.68, 0.16, 23), (0.8, 0.24, 22), (0.96, 0.34, DGREEN))):
        ground(cv, H * (lv - 0.02), H * 0.02, w.seed + row, (GREY, 250, SNOW)[row])
        x = r.uniform(0, H * 0.1)
        while x < W:
            fir(cv, int(x), int(H * lv + r.uniform(-4, 4)), int(H * hs * r.uniform(0.6, 1.15)), c, row > 0)
            x += H * hs * r.uniform(0.35, 1.1 if row < 2 else 2.2)
        if row == 1:                                          # a deer walks between the trees
            s = max(2.0, H * 0.025)
            x = (t * W * 0.025) % (W + 12 * s) - 6 * s
            y = H * 0.86
            cv.disc(x, y - s * 1.6, s * 1.5, BROWN, s * 0.75)
            cv.line(x + s, y - s * 1.8, x + s * 2, y - s * 3, BROWN, max(1, int(s * 0.6)))
            cv.disc(x + s * 2.3, y - s * 3.2, s * 0.6, BROWN, s * 0.45)
            for side in (-0.6, 0.8):
                cv.line(x + s * 2, y - s * 3.5, x + s * (2 + side), y - s * 4.7, GOLD)
                cv.line(x + s * (2 + side * 0.5), y - s * 4.1, x + s * (2 + side * 1.5), y - s * 4.3, GOLD)
            for i, lx in enumerate((-1.1, -0.5, 0.5, 1.1)):
                sw = math.sin(t * 5 + i * 1.6) * s * 0.4
                cv.line(x + s * lx, y - s * 1.2, x + s * lx + sw, y + s * 0.3, BROWN)
    snowman(cv, W * 0.72, H * 0.97, H * 0.03, t)


def draw_train(cv, w, t, dt, cfg):
    W, H, m = cv.w, cv.h, cfg["garland"]
    r = random.Random(w.seed)
    if cfg["sky"]:
        moon(cv, W * 0.85, H * 0.14, H * 0.06)
    ground(cv, H * 0.6, H * 0.05, w.seed + 1, 250)
    for i in range(int(W / (H * 0.16)) + 2):
        x = (i * H * 0.16 - t * 4) % (W + H * 0.3) - H * 0.15
        fir(cv, int(x), int(H * (0.66 + 0.04 * (i % 3))), int(H * (0.12 + 0.05 * (i % 2))))
    rail = int(H * 0.82)
    ground(cv, rail + 4, 0, w.seed)
    cv.rect(0, rail + 1, W, 2, GREY)
    for x in range(-int(t * 30) % 12, W, 12):
        cv.rect(x, rail + 3, 5, 3, BROWN)
    s = max(2.0, min(H * 0.035, W / 60))
    cars = 5
    length = s * 12 + cars * s * 8
    head = (t * W * 0.06) % (W + length + s * 4)

    def wheels(xs, rad):
        for x in xs:
            cv.disc(x, rail - rad, rad, DGREY)
            a = t * 8
            cv.line(x - math.cos(a) * rad * 0.8, rail - rad - math.sin(a) * rad * 0.8,
                    x + math.cos(a) * rad * 0.8, rail - rad + math.sin(a) * rad * 0.8, GREY)

    x = head - s * 10                                         # locomotive
    cv.rect(x, rail - s * 4.5, s * 7, s * 3, RED)
    cv.rect(x - s * 1, rail - s * 7, s * 4, s * 5.5, GREEN)
    cv.rect(x - s * 0.3, rail - s * 6.2, s * 2.6, s * 2, GOLD)
    cv.rect(x - s * 1.6, rail - s * 7.8, s * 5.2, s, RED)
    cv.rect(x + s * 4.8, rail - s * 6.6, s * 1.2, s * 2.2, DGREY)
    cv.disc(x + s * 7, rail - s * 3, s * 1.5, RED)
    cv.disc(x + s * 8.4, rail - s * 3.6, s * 0.5, YELLOW)
    cv.tri(x + s * 8.5, rail - s * 2, s * 1.4, s * 1.6, GOLD)
    wheels((x + s * 0.8, x + s * 3.6, x + s * 6.2), s * 1.2)
    for k in range(7):
        ph = (t * 0.9 + k / 7) % 1
        cv.disc(x + s * 5.4 - ph * s * 14, rail - s * 7.4 - ph * s * 7 + math.sin(k + t * 3), s * (0.5 + ph * 1.6),
                SNOW if ph < 0.45 else GREY)
    for i in range(cars):
        cxr = x - s * 2 - (i + 1) * s * 8 + s
        c = (BLUE, PURPLE, ORANGE, RED, GREEN)[i]
        cv.rect(cxr, rail - s * 3, s * 7, s * 1.6, c)
        cv.line(cxr + s * 7, rail - s * 2, cxr + s * 8, rail - s * 2, GREY)
        for g in range(2):
            gc, rb = r.choice(((RED, GOLD), (CYAN, WHITE), (PINK, PURPLE), (GOLD, RED), (LIME, RED)))
            gw, gh = s * r.uniform(2.2, 3), s * r.uniform(1.8, 3.4)
            gx = cxr + s * (0.4 + g * 3.4)
            cv.rect(gx, rail - s * 3 - gh, gw, gh, gc)
            cv.rect(gx + gw * 0.4, rail - s * 3 - gh, max(1, gw * 0.2), gh, rb)
            cv.disc(gx + gw / 2, rail - s * 3 - gh, s * 0.35, rb)
        for j in range(4):
            cv.disc(cxr + s * (0.6 + j * 1.9), rail - s * 2.2, max(1, s * 0.25), lamp(i * 4 + j, t, m) or c)
        wheels((cxr + s * 1.3, cxr + s * 5.7), s * 0.9)


DRAW = dict(zip(SCENES, (draw_tree, draw_village, draw_countdown, draw_fireworks, draw_globe,
                         draw_fireplace, draw_forest, draw_train)))


def draw_sky(cv, seed, t):
    r = random.Random(seed + 99)
    for i in range(cv.w * cv.h // 700):
        x, y = r.randrange(cv.w), r.randrange(max(1, int(cv.h * 0.7)))
        v = math.sin(t * r.uniform(0.5, 2) + i)
        cv.px(x, y, WHITE if v > 0.6 else GREY if v > -0.4 else DGREY)
        if v > 0.93:
            for dx, dy in ((1, 0), (-1, 0), (0, 2), (0, -2)):
                cv.px(x + dx, y + dy, GREY)


def draw_snow(cv, flakes, t, dt):
    for f in flakes:
        f[1] += f[2] * cv.h * 0.05 * dt
        f[0] += math.sin(t + f[3]) * 3 * dt
        if f[1] >= cv.h:
            f[0], f[1] = random.uniform(0, cv.w), 0.0
        cv.px(f[0] % cv.w, f[1], WHITE if f[2] > 0.7 else 250)
        if f[2] > 1.2:
            cv.px(f[0] % cv.w + 1, f[1], WHITE)


# ---------------------------------------------------------------- canvas -> characters
QUAD = " ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"          # index bits: 1 top left, 2 top right, 4 bottom left, 8 bottom right
BRAILLE_BITS = (1, 8, 2, 16, 4, 32, 64, 128)


def basic16(c):
    """Nearest of the 16 console colours for a 256-colour index."""
    if c >= 232:
        return 30 + (7 if c > 243 else 0), c > 250 or c <= 243
    c -= 16
    r, g, b = c // 36, c // 6 % 6, c % 6
    m = max(r, g, b)
    bits = (r > m / 2) | (g > m / 2) << 1 | (b > m / 2) << 2
    return 30 + bits, m >= 4


def sgr(fg, bg=0, console=False):
    if console:
        code, bold = basic16(fg)
        return "\033[0;%s%dm" % ("1;" if bold else "", code)
    return "\033[0;38;5;%d%sm" % (fg, ";48;5;%d" % bg if bg else "")


def common(values):
    """Most frequent non-empty colour, 0 if the cell is empty."""
    best, n = 0, 0
    for v in values:
        if v and values.count(v) > n:
            best, n = v, values.count(v)
    return best


def encode_cell(px, style, console):
    """8 pixels (rows of 2) -> (character, colour sequence)."""
    if not any(px):
        return " ", "\033[0m"
    if style == "dots":
        return chr(0x2800 + sum(b for v, b in zip(px, BRAILLE_BITS) if v)), sgr(common(px), console=console)
    if style == "letters":
        n = sum(1 for v in px if v)
        return ".::+*##@@"[n], sgr(common(px), console=console)
    q = [common((px[0], px[2])), common((px[1], px[3])), common((px[4], px[6])), common((px[5], px[7]))]
    if not any(q):
        return " ", "\033[0m"
    fg = common(q)
    rest = [v for v in q if v != fg]
    bg = common(rest) if rest and all(rest) else 0      # an empty quadrant must stay background
    mask = sum(1 << i for i, v in enumerate(q) if v and v != bg)
    return QUAD[mask], sgr(fg, bg, console)


def encode(cv, style, console, cache):
    ch, co = [], []
    for y in range(cv.h // 4):
        a, b, c, d = cv.p[y * 4:y * 4 + 4]
        row, crow = [], []
        for cell in zip(a[0::2], a[1::2], b[0::2], b[1::2], c[0::2], c[1::2], d[0::2], d[1::2]):
            v = cache.get(cell)
            if v is None:
                v = cache[cell] = encode_cell(cell, style, console)
            row.append(v[0])
            crow.append(v[1])
        ch.append(row)
        co.append(crow)
    return ch, co


def render(ch, co, prev, W, H):
    buf, last, cur = [], None, None
    for y in range(H):
        row, crow = ch[y], co[y]
        prow = prev[y] if prev else None
        for x in range(W - 1 if y == H - 1 else W):
            c, k = row[x], crow[x]
            if prow is not None and prow[x] == (c, k):
                continue
            if cur != (x, y):
                buf.append("\033[%d;%dH" % (y + 1, x + 1))
            if k != last:
                buf.append(k)
                last = k
            buf.append(c)
            cur = (x + 1, y)
    return "".join(buf)


# ---------------------------------------------------------------- menu and main loop
def draw_menu(put, cfg, sel, W, H):
    mw = min(50, W)
    vis = max(1, min(len(MENU), H - 7))
    top = min(max(0, sel - vis // 2), len(MENU) - vis)
    mh = vis + 6
    mx, my = (W - mw) // 2, max(0, (H - mh) // 2)
    put(mx, my, "┌" + "─" * (mw - 2) + "┐", "box")
    for y in range(my + 1, my + mh - 1):
        put(mx, y, "│" + " " * (mw - 2) + "│", "box")
    put(mx, my + mh - 1, "└" + "─" * (mw - 2) + "┘", "box")
    put(mx + 3, my + 1, T("Settings"), "title")
    for i in range(vis):
        n = top + i
        key, label, ind = MENU[n]
        if key == "new":
            line = "  " * ind + ">>  " + T(label)
        elif key in CHOICES:
            line = "  " * ind + T(label) + ":  < %s >" % T(dict(CHOICES[key])[cfg[key]])
        else:
            line = "  " * ind + "[%s] " % ("x" if cfg[key] else " ") + T(label)
        put(mx + 3, my + 3 + i, line[:mw - 6].ljust(mw - 6), "sel" if n == sel else ("val" if ind == 0 else "lbl"))
    put(mx + 3, my + mh - 2, T("Arrows Space  Esc - save & close")[:mw - 6], "hint")


def change(cfg, key, step):
    if key in CHOICES:
        vals = [v for v, _ in CHOICES[key]]
        cfg[key] = vals[(vals.index(cfg[key]) + step) % len(vals)]
    else:
        cfg[key] = not cfg[key]


def run(a, out, keys, cfg, console=False):
    stats = S.Stats(a.disk)
    title = a.title or platform.node() or "this computer"
    seeds = random.Random(a.seed)
    colors = {k: v for k, v in S.C.items()}
    W = H = 0
    prev, st, st_t, menu, world, want_new, born = None, [], 0.0, None, None, True, 0.0
    cache, cache_style, flakes = {}, None, []
    frame = 1.0 / max(1, a.fps)
    start = last_t = switched = time.time()
    ta, paused = start, False
    while True:
        t0 = time.time()
        dt, last_t = max(0.0, min(t0 - last_t, 0.5)), t0
        if a.seconds and t0 - start >= a.seconds:
            return
        S.LANG = cfg["lang"]
        adt = 0.0 if paused else dt * float(cfg["speed"])
        ta += adt
        if cfg["cycle"] != "off" and not paused and menu is None and t0 - switched >= int(cfg["cycle"]) * 60:
            change(cfg, "scene", 1)
            switched, want_new = t0, True
        if cfg["regen"] != "off" and t0 - born >= int(cfg["regen"]) * 60:
            want_new = True

        w, h = shutil.get_terminal_size((100, 30))
        if (w, h) != (W, H):
            W, H = max(w, 10), max(h, 5)
            flakes = [[random.uniform(0, W * 2), random.uniform(0, H * 4), random.uniform(0.4, 1.5),
                       random.uniform(0, 6)] for _ in range(W * H // 45)]
            prev = None
            out.write("\033[0m\033[2J")
        LH = H - 1                                    # the last row belongs to the key hint
        if want_new or world is None:
            world, born, want_new = World(seeds.randrange(2 ** 30)), t0, False
        if cfg["status"] and t0 - st_t >= 3:
            st, st_t = stats.collect(cfg), t0
        if cache_style != cfg["style"] or len(cache) > 60000:
            cache, cache_style = {}, cfg["style"]

        cv = Canvas(W, LH)
        if cfg["sky"]:
            draw_sky(cv, world.seed, ta)
        DRAW[cfg["scene"]](cv, world, ta, adt, cfg)
        if cfg["snow"] and cfg["scene"] not in ("fireplace", "globe"):
            draw_snow(cv, flakes, ta, adt)
        ch, co = encode(cv, cfg["style"], console, cache)
        ch.append([" "] * W)
        co.append(["\033[0m"] * W)

        def put(x, y, s, c):
            if 0 <= y < H:
                for i, cc in enumerate(s):
                    if 0 <= x + i < W:
                        ch[y][x + i] = cc
                        co[y][x + i] = colors[c]

        rows = st if cfg["status"] else []
        bh, box = len(rows) + 4, None
        if rows and W >= S.BW + 6 and LH >= bh + 3:
            bp = cfg["boxpos"]
            box = (2 if "left" in bp else W - S.BW - 2, 1 if bp.startswith("top") else LH - 1 - bh)

        now = time.localtime(t0)
        time_rows, date_rows = S.clock_rows(cfg, now, t0, W, LH)
        digit = {"blocks": "█", "dots": "⣿", "letters": "#"}[cfg["style"]]
        block = [l.replace("#", digit) for l in time_rows + ([""] if time_rows and date_rows else []) + date_rows]
        if block:
            bw_, bh_ = max(len(l) for l in block), len(block)
            cx, cy = S.clock_pos(cfg["clockpos"], W, LH, bw_, bh_, t0)
            if box and S.overlap((cx - 2, cy - 1, bw_ + 4, bh_ + 2), (box[0], box[1], S.BW, bh)):
                cy = box[1] - bh_ - 2 if box[1] > cy else box[1] + bh + 1
                cy = max(0, min(cy, LH - bh_))
            for i, l in enumerate(block):
                x = cx + (bw_ - len(l)) // 2
                for j, c_ in enumerate(l):                # transparent spaces: the scene stays visible
                    if c_ != " ":
                        put(x + j, cy + i, c_, "clock" if i < len(time_rows) else "date")

        if box:
            bx, by = box
            put(bx, by, "┌" + "─" * (S.BW - 2) + "┐", "box")
            for y in range(by + 1, by + bh - 1):
                put(bx, y, "│" + " " * (S.BW - 2) + "│", "box")
            put(bx, by + bh - 1, "└" + "─" * (S.BW - 2) + "┘", "box")
            put(bx + 3, by + 1, title[:S.BW - 6], "title")
            for i, (k, v, bad) in enumerate(rows):
                put(bx + 3, by + 3 + i, S.T_label(k)[:12], "lbl")
                put(bx + 16, by + 3 + i, str(v)[:S.BW - 18], "warn" if bad else "val")

        year, left = next_newyear(now)
        if cfg["scene"] == "countdown" and left:
            msg = " %s  -  %s " % (T("Until %d") % year, T("%d days") % (left // 86400))
            put((W - len(msg)) // 2, int(LH * 0.42), msg, "title")
        elif cfg["scene"] in ("countdown", "fireworks", "tree"):
            msg = " %s " % (T("Happy New Year %d!") % year)
            put((W - len(msg)) // 2, LH - 1, msg, "title")

        if menu is not None:
            draw_menu(put, cfg, menu, W, LH)
        hint = S.hint_text(W, [("O", "menu"), ("P", "next"), ("N", "new"), ("G", "drawing"), ("L", "garland"),
                               ("S", "status"), ("C", "time"), ("D", "date"), ("U", "language"),
                               ("\u2191\u2193", "speed"), ("Space", "pause")], a.stay)
        put(max(0, (W - len(hint)) // 2), H - 1, hint, "lbl")

        out.write(render(ch, co, prev, W, H))
        out.flush()
        prev = [list(zip(ch[y], co[y])) for y in range(H)]

        for k in keys.wait(max(0.0, frame - (time.time() - t0))):
            if len(k) == 1:
                k = S.LAYOUT.get(k.lower(), k.lower())
            if k == "\x03":
                return
            key, step = None, -1 if k == "left" else 1
            if menu is not None:
                if k in ("esc", "ctrl-o", "o", "m", "q"):
                    menu = None
                    save_cfg(cfg)
                elif k in ("up", "k", "w"):
                    menu = (menu - 1) % len(MENU)
                elif k in ("down", "j", "s"):
                    menu = (menu + 1) % len(MENU)
                elif k in ("space", "enter", "left", "right"):
                    key = MENU[menu][0]
            elif k in ("ctrl-o", "o", "m"):
                menu = 0
            elif k in ("n", "ctrl-n"):
                key = "new"
            elif k in ("p", "left", "right"):
                key = "scene"
            elif k in ("g", "u", "l", "s", "c", "d"):
                key = {"g": "style", "u": "lang", "l": "garland", "s": "status", "c": "clock", "d": "date"}[k]
            elif k in ("up", "down"):
                vals = [v for v, _ in CHOICES["speed"]]
                i = vals.index(cfg["speed"]) + (1 if k == "up" else -1)
                cfg["speed"] = vals[max(0, min(len(vals) - 1, i))]
                save_cfg(cfg)
            elif k == "space":
                paused = not paused
            elif not a.stay:
                return
            if key == "new":
                want_new = True
            elif key:
                change(cfg, key, step)
                st_t = 0.0
                if key == "scene":
                    want_new = True
                if key in ("scene", "cycle"):
                    switched = t0
                if menu is None:
                    save_cfg(cfg)


def main():
    p = argparse.ArgumentParser(description="New Year screensaver. O - settings, P - next scene.")
    for name in ("scene", "style", "lang", "garland", "speed"):
        p.add_argument("--" + name, choices=[c for c, _ in CHOICES[name]])
    p.add_argument("--seed", type=int, help="random seed for the scene variants")
    p.add_argument("--fps", type=int, default=8, help="frames per second (default 8)")
    p.add_argument("--disk", action="append", help="disk/mount to show (repeatable)")
    p.add_argument("--title", help="status box title (default: hostname)")
    p.add_argument("--no-status", action="store_true")
    p.add_argument("--no-snow", action="store_true")
    p.add_argument("--stay", action="store_true", help="do not exit on key press (only Ctrl+C)")
    p.add_argument("--seconds", type=float, default=0, help="exit automatically after N seconds")
    p.add_argument("--reset", action="store_true", help="forget saved settings")
    a = p.parse_args()

    cfg = dict(DEFAULTS) if a.reset else load_cfg()
    if a.reset:
        save_cfg(cfg)
    console = os.environ.get("TERM") == "linux"
    if console:
        cfg["style"] = "letters"
    for name in ("scene", "style", "lang", "garland", "speed"):
        if getattr(a, name):
            cfg[name] = getattr(a, name)
    if a.scene:
        cfg["cycle"] = "off"
    if a.no_status:
        cfg["status"] = False
    if a.no_snow:
        cfg["snow"] = False

    S.enable_vt()
    out = sys.stdout
    if hasattr(out, "reconfigure"):
        out.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    out.write("\033[?1049h\033[?25l\033[2J" + ("\033[9;0]" if console else ""))
    out.flush()
    try:
        with S.Keys() as keys:
            run(a, out, keys, cfg, console)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\033[0m\033[2J\033[H\033[?25h\033[?1049l" + ("\033[9;10]" if console else ""))
        out.flush()


if __name__ == "__main__":
    main()
