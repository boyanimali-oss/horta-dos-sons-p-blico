"""Estilo v2: mais detalhe (inspirado no visual de fazendinhas pixel art, arte original).
Casa em 3 níveis de melhoria + cores de telhado, árvores em tufos, chão texturizado, cerca, água, solo, plantações."""
import math
import random
from PIL import Image, ImageDraw
from pixlib import add_outline, rgba, OUT

T = 16


def new(w, h, fill=None):
    return Image.new("RGBA", (w, h), rgba(fill) if fill else (0, 0, 0, 0))


def jit(c, r, amt=8):
    k = r.randint(-amt, amt)
    return tuple(max(0, min(255, v + k)) for v in c[:3])


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


class Px:
    def __init__(self, im):
        self.im, self.p, self.w, self.h = im, im.load(), im.width, im.height

    def set(self, x, y, c, a=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[x, y] = (c[0], c[1], c[2], a)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.p[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


# =================================================================== CASA
ROOFS = {
    "vermelho": [(98, 30, 30), (142, 44, 38), (186, 66, 48), (222, 102, 70), (246, 142, 100)],
    "azul": [(28, 40, 86), (42, 66, 128), (62, 100, 170), (96, 140, 206), (146, 184, 232)],
    "verde": [(30, 62, 40), (44, 92, 52), (66, 128, 68), (102, 164, 90), (150, 200, 120)],
    "marrom": [(66, 40, 26), (96, 58, 36), (132, 84, 50), (170, 116, 70), (206, 154, 100)],
}
PLANK = [(116, 70, 40), (168, 112, 66), (204, 150, 96), (228, 180, 120), (246, 210, 150)]
BEAM = [(80, 48, 30), (120, 76, 44), (150, 98, 58), (182, 126, 78)]
STONE = [(78, 74, 84), (112, 108, 118), (148, 144, 152), (186, 182, 188), (214, 210, 214)]
CREAM = [(170, 150, 120), (226, 210, 176), (248, 238, 212)]
GLASS = [(40, 70, 118), (66, 112, 168), (110, 164, 214), (196, 232, 248)]
SHUTTER = [(46, 86, 54), (70, 124, 72), (100, 158, 92)]
DOOR = {"vermelho": [(96, 30, 28), (150, 48, 40), (188, 72, 54), (220, 110, 80)],
        "madeira": [(88, 52, 30), (130, 80, 46), (164, 108, 64), (196, 140, 88)]}


def roof(px, top, bottom, xl_top, xr_top, xl_bot, xr_bot, pal, seed=1):
    r = random.Random(seed)
    deep, dark, base, light, hi = pal

    def xl(y):
        return xl_bot + (xl_top - xl_bot) * (bottom - y) / max(1, bottom - top)

    def xr(y):
        return xr_bot + (xr_top - xr_bot) * (bottom - y) / max(1, bottom - top)

    rows = list(range(top + 3, bottom, 5))
    for ri, y0 in reversed(list(enumerate(rows))):
        off = (ri % 2) * 3
        for sx in range(int(xl_bot) - 12, int(xr_bot) + 12, 6):
            x0 = sx + off
            tone = jit(base, r, 10)
            tone_l = jit(light, r, 8)
            for dy in range(7):
                for dx in range(6):
                    x, y = x0 + dx, y0 + dy
                    if y >= bottom or y < top + 3:
                        continue
                    if not (xl(y) <= x <= xr(y)):
                        continue
                    if dy == 6 and dx in (0, 5):
                        continue
                    if dy == 6:
                        c = deep
                    elif dy == 5 and dx in (0, 5):
                        c = deep
                    elif dy == 5:
                        c = dark
                    elif dx == 0:
                        c = dark
                    elif dy == 0:
                        c = mix(tone, dark, 0.5)
                    elif dx == 1 and dy < 4:
                        c = tone_l
                    elif dx == 2 and dy == 1:
                        c = hi
                    else:
                        c = tone
                    px.set(x, y, c)
    # cumeeira
    for y in range(top, top + 4):
        for x in range(int(xl(y)), int(xr(y)) + 1):
            c = [hi, light, dark, deep][y - top]
            px.set(x, y, c)
    # bordas laterais (tábuas de beiral)
    for y in range(top, bottom + 1):
        for k, c in ((0, OUT[:3]), (1, BEAM[2]), (2, BEAM[1])):
            px.set(int(xl(y)) + k, y, c)
            px.set(int(xr(y)) - k, y, c)
    # beiral
    for x in range(int(xl_bot) - 1, int(xr_bot) + 2):
        px.set(x, bottom, BEAM[3])
        px.set(x, bottom + 1, BEAM[2])
        px.set(x, bottom + 2, BEAM[1])
        px.set(x, bottom + 3, OUT[:3])


def planks(px, x0, y0, x1, y1, seed=2):
    r = random.Random(seed)
    y = y0
    while y <= y1:
        tone = PLANK[2]
        joints = sorted(r.sample(range(x0 + 6, x1 - 6), 2)) if x1 - x0 > 20 else []
        seg_tones = [jit(tone, r, 10) for _ in range(len(joints) + 1)]
        for x in range(x0, x1 + 1):
            si = sum(1 for j in joints if x >= j)
            t = seg_tones[si]
            for dy in range(5):
                yy = y + dy
                if yy > y1:
                    break
                if dy == 0:
                    c = PLANK[3]
                elif dy == 4:
                    c = PLANK[0]
                elif dy == 3:
                    c = PLANK[1]
                else:
                    c = t
                if x in joints:
                    c = PLANK[0] if dy else PLANK[1]
                if x - 1 in joints and 0 < dy < 4:
                    c = PLANK[3]
                if r.random() < 0.025 and 0 < dy < 3:
                    c = PLANK[1]
                px.set(x, yy, c)
        y += 5


def beam(px, x, y0, y1, w=4):
    for y in range(y0, y1 + 1):
        for k in range(w):
            c = BEAM[3] if k == 0 else BEAM[1] if k == w - 1 else BEAM[2]
            px.set(x + k, y, c)
    for k in range(w):
        px.set(x + k, y0, BEAM[3])


def stones(px, x0, y0, x1, y1, seed=3):
    r = random.Random(seed)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            px.set(x, y, STONE[0])
    rowh = 5
    y = y0
    row = 0
    while y <= y1:
        x = x0 - (row % 2) * 4
        while x <= x1:
            w = r.randint(6, 10)
            tone = jit(STONE[2], r, 10)
            for dx in range(w - 1):
                for dy in range(rowh - 1):
                    xx, yy = x + dx, y + dy
                    if xx < x0 or xx > x1 or yy > y1:
                        continue
                    if (dx in (0, w - 2)) and (dy in (0, rowh - 2)):
                        continue
                    c = tone
                    if dy == 0 or dx == 0:
                        c = STONE[3]
                    if dy == 0 and dx == 1:
                        c = STONE[4]
                    if dy == rowh - 2 or dx == w - 2:
                        c = STONE[1]
                    px.set(xx, yy, c)
            x += w
        y += rowh
        row += 1


def window(px, x, y, w=14, h=14, shutters=True, flowers=True, seed=4):
    r = random.Random(seed)
    if shutters:
        for sx in (x - 6, x + w + 1):
            for yy in range(y, y + h):
                for k in range(5):
                    c = SHUTTER[1]
                    if k == 0:
                        c = SHUTTER[2]
                    if k == 4:
                        c = SHUTTER[0]
                    if (yy - y) % 4 == 3:
                        c = SHUTTER[0]
                    px.set(sx + k, yy, c)
            for yy in (y - 1, y + h):
                for k in range(5):
                    px.set(sx + k, yy, OUT[:3])
            for yy in range(y - 1, y + h + 1):
                px.set(sx - 1, yy, OUT[:3])
                px.set(sx + 5, yy, OUT[:3])
    # moldura
    for yy in range(y - 2, y + h + 2):
        for xx in range(x - 2, x + w + 2):
            px.set(xx, yy, OUT[:3])
    for yy in range(y - 1, y + h + 1):
        for xx in range(x - 1, x + w + 1):
            px.set(xx, yy, CREAM[1])
    for xx in range(x - 1, x + w + 1):
        px.set(xx, y - 1, CREAM[2])
    # vidro
    for yy in range(y + 1, y + h - 1):
        for xx in range(x + 1, x + w - 1):
            t = (yy - y) / h
            c = GLASS[1] if t > 0.45 else GLASS[2]
            if yy == y + 1:
                c = GLASS[0]
            px.set(xx, yy, c)
    # reflexo diagonal
    for k in range(4):
        px.set(x + 2 + k, y + 5 - k, GLASS[3])
        px.set(x + w - 6 + k, y + h - 3 - k, GLASS[3])
    # cruz
    mx, my = x + w // 2, y + h // 2
    for yy in range(y, y + h):
        px.set(mx - 1, yy, CREAM[1])
        px.set(mx, yy, CREAM[0])
    for xx in range(x, x + w):
        px.set(xx, my, CREAM[1])
    # peitoril
    for xx in range(x - 3, x + w + 3):
        px.set(xx, y + h + 1, CREAM[2])
        px.set(xx, y + h + 2, CREAM[0])
        px.set(xx, y + h + 3, OUT[:3])
    if flowers:
        for xx in range(x - 2, x + w + 2):
            for yy in range(y + h + 4, y + h + 8):
                c = BEAM[2] if yy < y + h + 7 else BEAM[0]
                if yy == y + h + 4:
                    c = BEAM[3]
                px.set(xx, yy, c)
            px.set(xx, y + h + 8, OUT[:3])
        px.set(x - 3, y + h + 5, OUT[:3])
        px.set(x + w + 2, y + h + 5, OUT[:3])
        fl = [(236, 84, 110), (250, 210, 70), (248, 246, 240), (170, 110, 220)]
        for xx in range(x - 2, x + w + 2, 3):
            col = fl[r.randrange(4)]
            px.set(xx, y + h + 1, (80, 150, 64))
            px.set(xx + 1, y + h + 1, (60, 120, 52))
            px.set(xx, y + h, col)
            px.set(xx + 1, y + h, col)
            px.set(xx, y + h - 1, (255, 255, 230) if col != fl[2] else (250, 210, 70))


def door(px, x, y, w=14, h=22, color="vermelho"):
    d = DOOR[color]
    for yy in range(y - 3, y + h):
        for xx in range(x - 3, x + w + 3):
            px.set(xx, yy, OUT[:3])
    for yy in range(y - 2, y + h):
        for xx in range(x - 2, x + w + 2):
            c = BEAM[2]
            if xx == x - 2 or yy == y - 2:
                c = BEAM[3]
            if xx == x + w + 1:
                c = BEAM[1]
            px.set(xx, yy, c)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            c = d[2]
            if xx == x:
                c = d[3]
            if xx == x + w - 1 or yy == y:
                c = d[1]
            px.set(xx, yy, c)
    # painéis
    for (py0, py1) in ((y + 3, y + 9), (y + 12, y + h - 3)):
        for (px0, px1) in ((x + 2, x + w // 2 - 2), (x + w // 2 + 1, x + w - 3)):
            for yy in range(py0, py1 + 1):
                for xx in range(px0, px1 + 1):
                    c = d[2]
                    if yy == py0 or xx == px0:
                        c = d[0]
                    elif yy == py1 or xx == px1:
                        c = d[3]
                    px.set(xx, yy, c)
    px.set(x + w - 3, y + h // 2 + 1, (252, 220, 90))
    px.set(x + w - 3, y + h // 2 + 2, (190, 140, 40))


def chimney(px, x, y0, y1, w=10):
    stones(px, x, y0 + 3, x + w - 1, y1, seed=9)
    for xx in range(x - 1, x + w + 1):
        px.set(xx, y0, STONE[4])
        px.set(xx, y0 + 1, STONE[3])
        px.set(xx, y0 + 2, STONE[1])
    for xx in range(x + 1, x + w - 1):
        px.set(xx, y0 - 1, (40, 36, 40))


def steps(px, cx, y, w):
    for i, (yy, ww) in enumerate(((y, w), (y + 3, w + 4))):
        for x in range(cx - ww // 2, cx + ww // 2):
            for dy in range(3):
                c = STONE[3] if dy == 0 else STONE[2] if dy == 1 else STONE[1]
                px.set(x, yy + dy, c)


def awning(px, x0, x1, y, pal):
    for xx in range(x0 + 2, x1 - 1, 1):
        for yy in range(y, y + 3):
            pass
    roof(px, y, y + 9, x0 + 4, x1 - 4, x0, x1, pal, seed=21)
    for x in (x0 + 2, x1 - 4):
        for yy in range(y + 13, y + 34):
            for k in range(3):
                px.set(x + k, yy, BEAM[3] if k == 0 else BEAM[2] if k == 1 else BEAM[1])


def bushes_base(px, x0, x1, y, seed=5):
    r = random.Random(seed)
    for cx in range(x0, x1, 9):
        rad = r.randint(4, 6)
        cy = y - rad + 2
        for yy in range(cy - rad, cy + rad + 1):
            for xx in range(cx - rad, cx + rad + 1):
                d = math.hypot(xx - cx, yy - cy)
                if d <= rad:
                    t = ((xx - cx) + (yy - cy)) / (2 * rad)
                    c = LEAF[3] if t < -0.35 else LEAF[1] if t > 0.3 else LEAF[2]
                    if d > rad - 1:
                        c = LEAF[0]
                    px.set(xx, yy, c)
        if r.random() < 0.6:
            col = [(236, 84, 110), (250, 210, 70), (248, 246, 240)][r.randrange(3)]
            px.set(cx - 1, cy - 2, col)
            px.set(cx + 2, cy, col)


def lamp(px, x, y):
    for yy in range(y, y + 7):
        for xx in range(x, x + 5):
            c = (252, 226, 120) if 0 < xx - x < 4 and 1 < yy - y < 6 else (60, 56, 64)
            px.set(xx, yy, c)
    px.set(x + 2, y - 1, (60, 56, 64))


def house(level=1, roof_color="vermelho", door_color="vermelho", seed=1):
    cfg = {
        1: dict(W=96, H=100, x0=12, x1=83, rt=12, eave=48, wb=86, wins=[(20, 58)], door=52, chim=(62, 2), shut=False,
                flowers=False),
        2: dict(W=128, H=112, x0=12, x1=115, rt=10, eave=50, wb=96, wins=[(26, 60), (88, 60)], door=57, chim=(90, 0),
                shut=True, flowers=True),
        3: dict(W=160, H=136, x0=12, x1=147, rt=6, eave=60, wb=116, wins=[(26, 72), (120, 72)], door=73, chim=(116, 0),
                shut=True, flowers=True),
    }[level]
    W, H = cfg["W"], cfg["H"]
    im = new(W, H)
    px = Px(im)
    pal = ROOFS[roof_color]
    x0, x1, wb, eave = cfg["x0"], cfg["x1"], cfg["wb"], cfg["eave"]
    # chaminé (atrás do telhado)
    cx, cy = cfg["chim"]
    # paredes
    planks(px, x0, eave, x1, wb, seed)
    beam(px, x0, eave, wb)
    beam(px, x1 - 3, eave, wb)
    if level == 3:
        beam(px, (x0 + x1) // 2 - 30, eave, wb, 3)
        beam(px, (x0 + x1) // 2 + 28, eave, wb, 3)
    # sombra do beiral na parede
    for x in range(x0, x1 + 1):
        for k, a in ((0, 0.55), (1, 0.4), (2, 0.25)):
            p = px.get(x, eave + k)
            px.set(x, eave + k, mix(p, (60, 30, 20), a))
    # fundação
    stones(px, x0 - 2, wb + 1, x1 + 2, wb + 7, seed + 2)
    # telhado
    roof(px, cfg["rt"], eave - 1, x0 + 12, x1 - 12, x0 - 8, x1 + 8, pal, seed)
    chimney(px, cx, cy + 2, cfg["rt"] + 18)
    # janela de sótão (nível 3)
    if level == 3:
        mx = (x0 + x1) // 2
        roof(px, 24, 44, mx - 12, mx + 12, mx - 18, mx + 18, pal, seed + 5)
        window(px, mx - 7, 32, 14, 11, shutters=False, flowers=False)
        planks(px, mx - 14, 44, mx + 14, 48, seed + 6)
    # janelas
    for wx, wy in cfg["wins"]:
        window(px, wx, wy, 16 if level > 1 else 14, 14, shutters=cfg["shut"], flowers=cfg["flowers"], seed=wx)
    # porta
    dx = cfg["door"]
    dw, dh = (14, 22) if level == 1 else (16, 26)
    door(px, dx - dw // 2, wb - dh + 1, dw, dh, door_color)
    if level >= 2:
        awning(px, dx - 16, dx + 16, wb - dh - 10, pal)
        lamp(px, dx - 16, wb - dh + 2)
    if level == 3:
        lamp(px, dx + 12, wb - dh + 2)
    steps(px, dx, wb + 2, dw + 4)
    if level == 3:
        # varanda de madeira com corrimão
        for x in range(x0 - 4, x1 + 5):
            for y in range(wb + 6, wb + 13):
                c = PLANK[2] if (x // 6) % 2 else PLANK[3]
                if y == wb + 6:
                    c = PLANK[4]
                if y == wb + 12:
                    c = PLANK[0]
                if x % 6 == 0:
                    c = PLANK[1]
                px.set(x, y, c)
        steps(px, dx, wb + 13, dw + 8)
        for side in ((x0 - 4, dx - 14), (dx + 14, x1 + 4)):
            for x in range(side[0], side[1]):
                px.set(x, wb - 2, BEAM[3])
                px.set(x, wb - 1, BEAM[1])
                if (x - side[0]) % 5 == 0:
                    for y in range(wb, wb + 6):
                        px.set(x, y, BEAM[2])
                        px.set(x + 1, y, BEAM[1])
    if cfg["flowers"]:
        bushes_base(px, x0 + 2, (dx - 16), wb + 6, seed)
        bushes_base(px, dx + 20, x1 - 2, wb + 6, seed + 1)
    add_outline(im)
    # sombra no chão
    sh = new(W, H)
    ImageDraw.Draw(sh).ellipse((x0 - 10, H - 12, x1 + 10, H - 2), fill=(20, 30, 10, 60))
    sh.alpha_composite(im)
    return sh


# =================================================================== VEGETAÇÃO
LEAF = [(30, 72, 44), (46, 104, 52), (70, 142, 62), (110, 180, 76), (160, 210, 100)]
BARK = [(62, 38, 26), (96, 62, 38), (130, 88, 54), (164, 118, 74)]


def clump(px, cx, cy, rad, r, pal=LEAF):
    for yy in range(cy - rad - 1, cy + rad + 2):
        for xx in range(cx - rad - 1, cx + rad + 2):
            d = math.hypot(xx - cx, (yy - cy) * 1.1)
            if d > rad + 0.3:
                continue
            nx, ny = (xx - cx) / rad, (yy - cy) / rad
            l = -(nx * 0.55 + ny * 0.85)
            if d > rad - 1:
                c = pal[0] if l < -0.2 else pal[1] if l < 0.3 else pal[2]
            elif l > 0.55:
                c = pal[4] if r.random() < 0.5 else pal[3]
            elif l > 0.1:
                c = pal[3]
            elif l > -0.4:
                c = pal[2]
            else:
                c = pal[1]
            if r.random() < 0.06 and d < rad - 1:
                c = pal[max(0, pal.index(c) - 1)] if c in pal else c
            px.set(xx, yy, c)


FRUIT_C = {
    "macieira": [(140, 24, 30), (214, 48, 44), (250, 140, 130)],
    "laranjeira": [(176, 84, 20), (242, 142, 36), (255, 210, 130)],
    "mangueira": [(178, 120, 30), (240, 190, 60), (255, 236, 160)],
}


def tree(fruit=None, seed=3, blossoms=False):
    W, H = 48, 80
    im = new(W, H)
    px = Px(im)
    r = random.Random(seed)
    # tronco
    for y in range(40, 74):
        wdt = 9 if y < 66 else 9 + (y - 66) // 2
        x0 = 24 - wdt // 2
        for x in range(x0, x0 + wdt):
            k = (x - x0) / wdt
            c = BARK[3] if k < 0.2 else BARK[1] if k > 0.7 else BARK[2]
            if (x * 3 + y // 3) % 7 == 0:
                c = BARK[1]
            px.set(x, y, c)
    for y in range(44, 70, 5):
        px.set(22 + r.randint(0, 3), y, BARK[0])
        px.set(22 + r.randint(0, 3), y + 1, BARK[0])
    # copa em tufos (de trás pra frente)
    blobs = []
    for _ in range(26):
        a = r.random() * math.tau
        rr = r.random() ** 0.6
        cx = 24 + int(math.cos(a) * 14 * rr)
        cy = 25 + int(math.sin(a) * 16 * rr)
        blobs.append((cy, cx, r.randint(7, 10)))
    blobs += [(10, 24, 9), (22, 10, 8), (22, 38, 8), (38, 12, 8), (38, 36, 8), (44, 24, 9)]
    for cy, cx, rad in sorted(blobs):
        clump(px, cx, cy, rad, r)
    # frutas
    if fruit:
        fd, fb, fl = FRUIT_C[fruit]
        placed = []
        for _ in range(300):
            if len(placed) >= 9:
                break
            x, y = r.randint(9, 38), r.randint(10, 44)
            if px.get(x, y)[3] == 0 or px.get(x + 3, y + 3)[3] == 0 or px.get(x - 1, y - 1)[3] == 0:
                continue
            if any(abs(x - a) + abs(y - b) < 7 for a, b in placed):
                continue
            placed.append((x, y))
            for dy in range(5):
                for dx in range(5):
                    if (dx, dy) in ((0, 0), (4, 0), (0, 4), (4, 4)):
                        continue
                    c = fb
                    if dx == 4 or dy == 4 or (dx == 3 and dy == 3):
                        c = fd
                    px.set(x + dx, y + dy, c)
            px.set(x + 1, y + 1, fl)
            px.set(x + 1, y - 1, (90, 60, 30))
    if blossoms:
        for _ in range(14):
            x, y = r.randint(8, 40), r.randint(6, 44)
            if px.get(x, y)[3]:
                px.set(x, y, (255, 250, 240))
                px.set(x + 1, y, (250, 220, 230))
    add_outline(im)
    sh = new(W, H)
    ImageDraw.Draw(sh).ellipse((8, 70, 40, 78), fill=(20, 34, 12, 70))
    sh.alpha_composite(im)
    return sh


def bush(seed=2, berries=None):
    im = new(24, 24)
    px = Px(im)
    r = random.Random(seed)
    for cy, cx, rad in sorted([(14, 7, 6), (14, 17, 6), (10, 12, 7), (16, 12, 6)]):
        clump(px, cx, cy, rad, r)
    if berries:
        for x, y in ((6, 12), (12, 8), (16, 13), (10, 16), (18, 17)):
            px.set(x, y, berries)
            px.set(x + 1, y, berries)
            px.set(x, y - 1, (255, 220, 220))
    add_outline(im)
    return im


# =================================================================== CHÃO
G = [(58, 118, 52), (78, 146, 60), (98, 168, 70), (126, 192, 84), (160, 214, 104)]


def grass(seed=0, flowers=0):
    r = random.Random(seed)
    im = new(T, T, G[2])
    px = Px(im)
    for _ in range(40):
        x, y = r.randrange(16), r.randrange(16)
        px.set(x, y, G[1] if r.random() < 0.6 else G[3])
    for _ in range(7):  # tufinhos
        x, y = r.randrange(1, 15), r.randrange(2, 16)
        px.set(x, y, G[1])
        px.set(x - 1, y - 1, G[3])
        px.set(x + 1, y - 1, G[3])
        px.set(x, y - 2, G[4])
    cols = [(248, 246, 236), (250, 214, 80), (236, 110, 140), (170, 130, 230)]
    for i in range(flowers):
        x, y = r.randrange(2, 14), r.randrange(2, 14)
        c = cols[r.randrange(4)]
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            px.set(x + dx, y + dy, c)
        px.set(x, y, (250, 200, 60))
        px.set(x, y + 2, G[0])
    return im


def tall_grass(seed=0):
    r = random.Random(seed)
    im = new(T, T)
    px = Px(im)
    for i in range(9):
        x = 2 + i + r.randint(-1, 1)
        h = r.randint(7, 12)
        lean = r.choice((-1, 0, 1))
        for k in range(h):
            xx = x + (lean if k > h * 0.6 else 0)
            c = G[4] if k > h - 3 else G[3] if k > h // 2 else G[1]
            px.set(xx, 15 - k, c)
    add_outline(im, (34, 70, 36, 255))
    return im


DIRT = [(140, 92, 48), (186, 128, 66), (214, 160, 88), (232, 188, 112), (244, 212, 148)]


def dirt(seed=0):
    r = random.Random(seed)
    im = new(T, T, DIRT[2])
    px = Px(im)
    for _ in range(26):
        x, y = r.randrange(16), r.randrange(16)
        px.set(x, y, DIRT[1] if r.random() < 0.5 else DIRT[3])
    for _ in range(3):  # pedrinhas
        x, y = r.randrange(1, 15), r.randrange(1, 15)
        px.set(x, y, DIRT[4])
        px.set(x, y + 1, DIRT[0])
    return im


def cobble(seed=0):
    """Caminho de pedras sobre terra."""
    r = random.Random(seed)
    im = dirt(seed + 50)
    px = Px(im)
    for (cx, cy) in ((4, 4), (11, 3), (3, 11), (10, 10), (7, 7) if r.random() < 0.5 else (14, 13)):
        cx += r.randint(-1, 1)
        cy += r.randint(-1, 1)
        rw, rh = r.randint(3, 4), r.randint(2, 3)
        tone = jit((200, 190, 170), r, 10)
        for y in range(cy - rh, cy + rh + 1):
            for x in range(cx - rw, cx + rw + 1):
                if ((x - cx) / rw) ** 2 + ((y - cy) / rh) ** 2 <= 1.0:
                    c = tone
                    if y == cy - rh or x == cx - rw:
                        c = (230, 222, 204)
                    elif y == cy + rh or x == cx + rw:
                        c = (150, 140, 124)
                    px.set(x, y, c)
        for x in range(cx - rw + 1, cx + rw):
            px.set(x, cy + rh + 1, (120, 84, 50))
    return im


SOIL = [(70, 42, 26), (98, 62, 38), (122, 80, 50), (146, 100, 64)]


def tilled(wet=False, seed=0):
    r = random.Random(seed)
    k = 0.75 if wet else 1.0
    S = [tuple(int(v * k) for v in c) for c in SOIL]
    im = new(T, T, S[2])
    px = Px(im)
    for _ in range(30):
        x, y = r.randrange(16), r.randrange(16)
        px.set(x, y, S[1] if r.random() < 0.5 else S[3])
    for (cx, cy) in ((3, 4), (10, 3), (6, 9), (12, 11), (3, 13)):  # torrões
        px.set(cx, cy, S[3])
        px.set(cx + 1, cy, S[3])
        px.set(cx, cy + 1, S[1])
        px.set(cx + 1, cy + 1, S[0])
    for x in range(16):
        px.set(x, 0, S[1])
        px.set(x, 15, S[0])
    for y in range(16):
        px.set(0, y, S[1])
        px.set(15, y, S[0])
    return im


def crop(kind, stage=3):
    im = new(T, 24)
    px = Px(im)
    r = random.Random(hash(kind) % 100)
    if kind == "cenoura":
        for i, (x, lean) in enumerate(((6, -1), (8, 0), (10, 1))):
            for k in range(6 + stage * 2):
                px.set(x + (lean if k > 4 else 0), 20 - k, LEAF[3] if k > 6 else LEAF[2])
                if k % 3 == 2:
                    px.set(x + lean * 2, 20 - k, LEAF[4])
        for x in range(6, 11):
            px.set(x, 21, (242, 140, 40))
            px.set(x, 22, (206, 100, 30))
    elif kind == "milho":
        for k in range(4 + stage * 5):
            px.set(8, 22 - k, LEAF[2])
            px.set(9, 22 - k, LEAF[1])
        for k in range(0, 4 + stage * 5, 4):
            for d in range(4):
                px.set(9 + d, 20 - k - d // 2, LEAF[3])
                px.set(7 - d, 18 - k - d // 2, LEAF[3])
        if stage >= 3:
            for y in range(9, 14):
                px.set(10, y, (250, 214, 70))
                px.set(11, y, (220, 176, 40))
    else:  # alface/repolho
        for cy, cx, rad in ((17, 8, 5), (15, 6, 3), (15, 10, 3)):
            clump(px, cx, cy, rad if stage > 1 else rad - 2, r,
                  [(40, 90, 40), (70, 140, 60), (120, 190, 80), (170, 220, 110), (210, 240, 150)])
    add_outline(im)
    return im


# =================================================================== ÁGUA
W_ = [(30, 70, 140), (40, 96, 176), (54, 124, 206), (96, 170, 230), (200, 236, 250)]


def water_fill(px, x, y, frame):
    v = (x * 3 + y * 7 + frame * 5) % 23
    c = W_[2]
    if (y + frame) % 6 == 0 and v < 6:
        c = W_[3]
    elif (y + frame) % 6 == 3 and 10 <= v < 13:
        c = W_[1]
    if v == 17 and y % 5 == 1:
        c = W_[4]
    px.set(x, y, c)


def water_edge(n, s, w, e, corner, frame, grass_tile):
    im = grass_tile.copy()
    px = Px(im)
    for y in range(T):
        for x in range(T):
            wob = 1 if (x * 5 + y * 3) % 7 == 0 else 0
            d = 99
            if n: d = min(d, y)
            if s: d = min(d, 15 - y)
            if w: d = min(d, x)
            if e: d = min(d, 15 - x)
            if corner:
                cx = 0 if "w" in corner else 15
                cy = 0 if "n" in corner else 15
                d = min(d, int(math.hypot(x - cx, y - cy)) - 1)
            edge = 3 + wob
            if d < edge:
                continue
            if d == edge:
                px.set(x, y, (78, 56, 34))       # barranco
            elif d == edge + 1:
                px.set(x, y, (120, 92, 58))
            elif d == edge + 2:
                px.set(x, y, W_[0])
            elif d == edge + 3:
                px.set(x, y, W_[1])
            else:
                water_fill(px, x, y, frame)
    return im


LAYOUT = [
    ("nw", 1, 0, 1, 0, None), ("n", 1, 0, 0, 0, None), ("ne", 1, 0, 0, 1, None), ("inner_nw", 0, 0, 0, 0, "nw"),
    ("w", 0, 0, 1, 0, None), ("c", 0, 0, 0, 0, None), ("e", 0, 0, 0, 1, None), ("inner_ne", 0, 0, 0, 0, "ne"),
    ("sw", 0, 1, 1, 0, None), ("s", 0, 1, 0, 0, None), ("se", 0, 1, 0, 1, None), ("inner_sw", 0, 0, 0, 0, "sw"),
    ("single", 1, 1, 1, 1, None), ("ns", 1, 1, 0, 0, None), ("we", 0, 0, 1, 1, None), ("inner_se", 0, 0, 0, 0, "se"),
]


def water_sheet(frame):
    sh = new(64, 64)
    names = {}
    g = grass(5)
    for i, (nm, n, s, w, e, c) in enumerate(LAYOUT):
        sh.paste(water_edge(n, s, w, e, c, frame, g), ((i % 4) * 16, (i // 4) * 16))
        names[nm] = [(i % 4) * 16, (i // 4) * 16]
    return sh, names


def lily():
    im = new(T, T)
    px = Px(im)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 8, (y - 9) * 1.3)
            if d < 5 and not (x > 8 and abs(y - 9) < 1.5):
                px.set(x, y, LEAF[3] if (x + y) < 15 else LEAF[2])
    px.set(6, 7, (250, 200, 220))
    px.set(7, 7, (240, 150, 190))
    px.set(6, 6, (255, 240, 246))
    add_outline(im, (30, 60, 40, 255))
    return im


# =================================================================== CERCA
def fence_h():
    im = new(T, 24)
    px = Px(im)
    for x in range(16):
        for y, c in ((10, BEAM[3]), (11, BEAM[2]), (12, BEAM[1]), (16, BEAM[3]), (17, BEAM[2]), (18, BEAM[1])):
            px.set(x, y, c)
    post(px, 6, 4, 22)
    add_outline(im)
    return im


def post(px, x, y0, y1):
    for y in range(y0, y1):
        for k in range(4):
            c = BEAM[3] if k == 0 else BEAM[1] if k == 3 else BEAM[2]
            px.set(x + k, y, c)
    for k in range(4):
        px.set(x + k, y0, (200, 150, 100))
    px.set(x + 1, y0 + 6, BEAM[0])


def fence_v():
    im = new(T, 24)
    px = Px(im)
    for y in range(0, 24):
        px.set(7, y, BEAM[3])
        px.set(8, y, BEAM[1])
    post(px, 6, 8, 22)
    add_outline(im)
    return im


def fence_post():
    im = new(T, 24)
    post(Px(im), 6, 6, 22)
    add_outline(im)
    return im


def well():
    im = new(32, 48)
    px = Px(im)
    stones(px, 4, 28, 27, 42, seed=12)
    for x in range(4, 28):
        px.set(x, 27, STONE[4])
    for x in range(7, 25):
        for y in range(29, 31):
            px.set(x, y, (30, 40, 60))
    for x in (5, 24):
        for y in range(10, 28):
            for k in range(3):
                px.set(x + k, y, BEAM[3] if k == 0 else BEAM[1] if k == 2 else BEAM[2])
    roof(px, 2, 14, 10, 22, 1, 31, ROOFS["vermelho"], seed=33)
    for x in range(8, 24):
        px.set(x, 18, BEAM[1])
    for y in range(19, 25):
        px.set(16, y, (150, 150, 160))
    for y in range(25, 29):
        for x in range(14, 19):
            px.set(x, y, BEAM[2] if y > 25 else BEAM[3])
    add_outline(im)
    return im


# =================================================================== OBJETOS EXTRA (v2)
def rock(seed=1, big=False):
    S = 24 if big else 16
    im = new(S, S)
    px = Px(im)
    r = random.Random(seed)
    cx, cy = S / 2, S * 0.62
    rx, ry = S * 0.4, S * 0.3
    for y in range(S):
        for x in range(S):
            nx, ny = (x - cx) / rx, (y - cy) / ry
            d = nx * nx + ny * ny + 0.15 * math.sin(x * 1.7 + seed)
            if d <= 1:
                l = -(nx * 0.5 + ny * 0.9)
                c = STONE[4] if l > 0.8 else STONE[3] if l > 0.25 else STONE[2] if l > -0.4 else STONE[1]
                if r.random() < 0.06:
                    c = STONE[1]
                px.set(x, y, c)
    for k in range(3):
        px.set(int(cx) - 1 + k, int(cy) + k - 1, STONE[1])
    add_outline(im)
    return im


def mailbox(flag_up=False):
    im = new(16, 32)
    px = Px(im)
    for y in range(14, 30):
        for k, c in ((6, BEAM[3]), (7, BEAM[2]), (8, BEAM[1])):
            px.set(k, y, c)
    for x in range(4, 11):
        px.set(x, 29, BEAM[1])
    B = [(40, 66, 120), (62, 100, 170), (88, 132, 206), (150, 190, 236)]
    for y in range(6, 15):
        for x in range(2, 14):
            if y == 6 and x in (2, 13):
                continue
            c = B[2]
            if y in (6, 7):
                c = B[3]
            if x == 13 or y == 14:
                c = B[1]
            if x == 2:
                c = B[3]
            px.set(x, y, c)
    for y in range(8, 14):
        px.set(3, y, B[0])
    px.set(3, 9, (220, 220, 230))
    if flag_up:
        for y in range(2, 10):
            px.set(14, y, (90, 90, 96))
        for y in range(2, 5):
            for x in range(10, 14):
                px.set(x, y, (226, 60, 50) if y < 4 else (170, 40, 36))
    else:
        for x in range(10, 16):
            px.set(x, 10, (90, 90, 96))
        for y in range(10, 13):
            for x in range(13, 16):
                px.set(x, y, (226, 60, 50) if y < 12 else (170, 40, 36))
    add_outline(im)
    sh = new(16, 32)
    ImageDraw.Draw(sh).ellipse((3, 28, 12, 31), fill=(20, 30, 10, 70))
    sh.alpha_composite(im)
    return sh


def gate(open_=False):
    im = new(32, 24)
    px = Px(im)
    post(px, 0, 4, 22)
    post(px, 28, 4, 22)
    if not open_:
        for y, c in ((8, BEAM[3]), (9, BEAM[2]), (10, BEAM[1]), (15, BEAM[3]), (16, BEAM[2]), (17, BEAM[1])):
            for x in range(4, 28):
                px.set(x, y, c)
        for x in range(4, 28):  # travessa diagonal
            y = 17 - int((x - 4) * 7 / 24)
            px.set(x, y, BEAM[3])
            px.set(x, y + 1, BEAM[1])
        for x in (4, 15, 27):
            for y in range(8, 18):
                px.set(x, y, BEAM[2] if x != 27 else BEAM[1])
        px.set(25, 12, (170, 170, 180))
        px.set(25, 13, (110, 110, 120))
    else:
        for y in range(8, 20):
            for x in range(4, 9):
                c = BEAM[2]
                if x == 4:
                    c = BEAM[3]
                if x == 8:
                    c = BEAM[1]
                if y in (9, 16):
                    c = BEAM[3]
                px.set(x, y, c)
    add_outline(im)
    return im


def bridge():
    im = new(T, T)
    px = Px(im)
    r = random.Random(3)
    for x in range(16):
        tone = jit(PLANK[2], r, 8) if x % 4 else PLANK[0]
        for y in range(16):
            c = tone
            if x % 4 == 1:
                c = PLANK[3]
            px.set(x, y, c)
        if x % 4 == 2:
            px.set(x, 4, PLANK[0])
            px.set(x, 11, PLANK[0])
    for x in range(16):
        for y, c in ((0, OUT[:3]), (1, BEAM[3]), (2, BEAM[1]), (13, BEAM[3]), (14, BEAM[1]), (15, OUT[:3])):
            px.set(x, y, c)
    return im


def signpost():
    im = new(T, 24)
    px = Px(im)
    for y in range(10, 22):
        for k, c in ((7, BEAM[3]), (8, BEAM[1])):
            px.set(k, y, c)
    planks(px, 1, 3, 14, 12, seed=8)
    for x in range(1, 15):
        px.set(x, 3, PLANK[4])
    for x, y in ((3, 6), (12, 6), (3, 10), (12, 10)):
        px.set(x, y, (120, 120, 130))
    add_outline(im)
    return im


def bus(door_open=False):
    Wd, Hd = 112, 56
    im = new(Wd, Hd)
    px = Px(im)
    WH = [(196, 196, 196), (226, 228, 226), (246, 246, 242), (255, 255, 255)]
    BL = [(26, 58, 112), (40, 88, 160), (60, 120, 200), (110, 164, 230)]
    GL = [(36, 60, 90), (70, 120, 170), (120, 176, 220), (210, 238, 250)]
    x0, x1, y0, y1 = 3, 108, 6, 44
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x - x0 < 3 and y - y0 < 3) or (x1 - x < 4 and y - y0 < 4):
                continue
            c = WH[2]
            if y < y0 + 2:
                c = WH[3]
            if y > 30:
                c = BL[2] if y < 41 else BL[1]
            if y in (27, 28):
                c = BL[2]
            if x > x1 - 5:
                c = mix(c, (0, 0, 0), 0.15)
            px.set(x, y, c)
    for x in range(x0, x1):
        px.set(x, 31, BL[3])
    # janelas
    for wx in range(9, 78, 14):
        for y in range(11, 24):
            for x in range(wx, wx + 11):
                c = GL[1] if y > 16 else GL[2]
                if y == 11:
                    c = GL[0]
                px.set(x, y, c)
        for k in range(4):
            px.set(wx + 2 + k, 15 - k, GL[3])
    # para-brisa
    for y in range(10, 26):
        for x in range(98, 106):
            px.set(x, y, GL[2] if y < 17 else GL[1])
    px.set(100, 12, GL[3])
    px.set(101, 11, GL[3])
    # porta
    for y in range(10, 42):
        for x in range(84, 95):
            if door_open:
                c = (40, 40, 48) if y > 11 else (30, 30, 36)
            else:
                c = GL[1] if y < 30 else BL[1]
                if x == 89:
                    c = WH[0]
            px.set(x, y, c)
    for y in range(10, 42):
        px.set(83, y, WH[0])
        px.set(95, y, WH[0])
    # faróis, para-choque
    for y in range(33, 37):
        for x in range(104, 108):
            px.set(x, y, (255, 232, 140))
    for y in range(33, 36):
        px.set(3, y, (220, 60, 50))
        px.set(4, y, (220, 60, 50))
    for x in range(2, 110):
        px.set(x, 44, (70, 70, 78))
        px.set(x, 45, (50, 50, 58))
    # rodas
    for cx in (24, 84):
        for y in range(38, 54):
            for x in range(cx - 9, cx + 10):
                d = math.hypot(x - cx, y - 46)
                if d <= 8.5:
                    c = (34, 32, 38)
                    if d <= 4.5:
                        c = (176, 176, 186) if (x - cx) + (y - 46) < 0 else (130, 130, 140)
                    if d <= 1.5:
                        c = (80, 80, 90)
                    if 6 < d <= 7 and (x + y) % 3 == 0:
                        c = (60, 58, 66)
                    px.set(x, y, c)
    add_outline(im)
    sh = new(Wd, Hd)
    ImageDraw.Draw(sh).ellipse((4, 49, 108, 55), fill=(20, 30, 10, 70))
    sh.alpha_composite(im)
    return sh


def char_shadow():
    im = new(16, 6)
    ImageDraw.Draw(im).ellipse((2, 1, 13, 5), fill=(20, 30, 10, 80))
    return im
