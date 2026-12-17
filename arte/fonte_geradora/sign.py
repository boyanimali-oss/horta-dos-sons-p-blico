"""Placa de madeira antiga na entrada da fazenda: portal (postes + viga) e placa pendurada."""
import random
from PIL import Image, ImageDraw
from pixlib import add_outline, rgba, OUT, shade_col
import world as w

WOOD_PL = [(150, 98, 56), (140, 90, 50), (158, 104, 60)]
GRAIN = (112, 70, 38)
LIGHT = (184, 130, 80)
DARK = (96, 58, 30)


def board(text1="A FAZENDA", text2="DOS FONEMAS", seed=7):
    r = random.Random(seed)
    W, H = 184, 60
    im = w.new(W, H)
    px = im.load()
    planks = [(2, 20), (21, 39), (40, 58)]
    for i, (y0, y1) in enumerate(planks):
        lo, ro = r.randint(0, 3), r.randint(0, 3)
        base = WOOD_PL[i % 3]
        for y in range(y0, y1 + 1):
            for x in range(lo, W - ro):
                c = base
                gy = (y - y0)
                if (gy + (x // 23) * 3 + int(2 * ((x * 0.07 + i) % 1))) % 6 == 0:
                    c = GRAIN
                if y == y0:
                    c = LIGHT
                if y == y1:
                    c = DARK
                if r.random() < 0.04:
                    c = shade_col(c, 0.85)
                px[x, y] = rgba(c)
        # nós da madeira
        for _ in range(2):
            kx, ky = r.randint(10, W - 14), r.randint(y0 + 4, y1 - 4)
            for dx in range(-2, 3):
                for dy in range(-1, 2):
                    if abs(dx) + abs(dy) <= 2:
                        px[kx + dx, ky + dy] = rgba(DARK if abs(dx) + abs(dy) == 2 else GRAIN)
        # rachaduras
        cx = r.randint(20, W - 20)
        for k in range(r.randint(4, 8)):
            px[cx + k, y0 + 3 + (k % 2)] = rgba(DARK)
        # pregos
        for nx in (lo + 4, W - ro - 6):
            ny = (y0 + y1) // 2
            px[nx, ny] = rgba((170, 170, 176))
            px[nx + 1, ny] = rgba((110, 110, 118))
            px[nx, ny + 1] = rgba((110, 110, 118))
            px[nx + 1, ny + 1] = rgba((80, 80, 88))
    # musgo / desgaste nas bordas
    for _ in range(60):
        x, y = r.randrange(W), r.choice([2, 3, 57, 58, r.randrange(2, 58)])
        if px[x, y][3] and (x < 12 or x > W - 12 or y in (2, 3, 57, 58)):
            px[x, y] = rgba((96, 120, 56) if r.random() < 0.5 else (120, 140, 64))
    add_outline(im)

    # letras pintadas (creme gasto), contorno escuro e sombra
    def line(t, y):
        tx = w.text_img(t, 2, top=(255, 244, 206), bottom=(232, 196, 120), outline=True, shadow_=True)
        tp = tx.load()
        for yy in range(tx.height):
            for xx in range(tx.width):
                p = tp[xx, yy]
                if p[3] and p[0] > 200 and r.random() < 0.06:
                    tp[xx, yy] = rgba((214, 176, 112))
        im.alpha_composite(tx, ((W - tx.width) // 2, y))
    line(text1, 3)
    line(text2, 29)
    return im


def log_v(h, seed=1):
    r = random.Random(seed)
    im = w.new(14, h)
    px = im.load()
    for y in range(h):
        for x in range(1, 13):
            c = (122, 80, 46)
            if x in (1, 2):
                c = (150, 102, 62)
            elif x in (11, 12):
                c = (90, 56, 30)
            elif (x * 5 + y // 7) % 4 == 0:
                c = (102, 64, 36)
            if r.random() < 0.05:
                c = shade_col(c, 0.85)
            px[x, y] = rgba(c)
    # topo cortado
    for x in range(1, 13):
        px[x, 0] = rgba((196, 150, 96))
        px[x, 1] = rgba((176, 128, 80))
    return im


def log_h(wd, seed=2):
    r = random.Random(seed)
    im = w.new(wd, 14)
    px = im.load()
    for x in range(wd):
        for y in range(1, 13):
            c = (128, 84, 48)
            if y in (1, 2):
                c = (160, 110, 66)
            elif y in (11, 12):
                c = (90, 56, 30)
            elif (y * 5 + x // 9) % 4 == 0:
                c = (104, 66, 36)
            if r.random() < 0.05:
                c = shade_col(c, 0.85)
            px[x, y] = rgba(c)
    # pontas com anéis do tronco
    for ex in (0, wd - 7):
        for x in range(ex, ex + 7):
            for y in range(1, 13):
                d = max(abs(x - (ex + 3)), abs(y - 6.5) * 0.6)
                px[x, y] = rgba((214, 170, 112) if int(d) % 2 == 0 else (176, 128, 78))
    return im


def vine(h, seed=3):
    r = random.Random(seed)
    im = w.new(18, h)
    px = im.load()
    for y in range(h):
        x = 8 + int(4 * __import__("math").sin(y / 6))
        px[x, y] = rgba((64, 120, 52))
        if y % 7 == 0:
            for dx, dy in ((1, 0), (2, 0), (1, -1), (2, 1), (3, 0)):
                s = 1 if r.random() < 0.5 else -1
                xx = x + dx * s
                if 0 <= xx < 18 and 0 <= y + dy < h:
                    px[xx, y + dy] = rgba((96, 172, 72))
        if y % 19 == 5:
            px[x + 1, y] = rgba((250, 210, 90))
            px[x - 1, y] = rgba((240, 120, 150))
    add_outline(im)
    return im


def portal(height=150):
    """Portal: 2 postes + viga em cima, com trepadeiras. A placa é separada (pendurada por correntes)."""
    W = 248
    im = w.new(W, height)
    beam = log_h(W - 4)
    pl, pr = 10, W - 24
    for x, sd in ((pl, 1), (pr, 5)):
        p = log_v(height - 10, sd)
        add_outline(p)
        im.alpha_composite(p, (x, 10))
    add_outline(beam)
    im.alpha_composite(beam, (2, 4))
    im.alpha_composite(vine(height - 30, 3), (pl - 2, 22))
    im.alpha_composite(vine(height - 50, 9), (pr - 2, 40))
    # brotinho em cima da viga
    sp = w.sprout(3)
    im.alpha_composite(sp, (W - 50, -6))
    # sombra no chão
    d = ImageDraw.Draw(im)
    for x in (pl, pr):
        d.ellipse((x - 4, height - 5, x + 18, height - 1), fill=(30, 40, 20, 70))
    return im


def chains(length):
    im = w.new(3, length)
    px = im.load()
    for y in range(length):
        if y % 4 in (0, 1):
            px[1, y] = rgba((150, 150, 158))
            px[0, y] = rgba((90, 90, 98))
        else:
            px[0, y] = rgba((120, 120, 128))
            px[2, y] = rgba((120, 120, 128))
    return im


def portal_with_board(height=150, drop=0):
    """Junta portal + correntes + placa. drop = deslocamento extra (para animar a placa descendo/balançando)."""
    p = portal(height)
    b = board()
    bx = (p.width - b.width) // 2
    by = 26 + drop
    for cx in (bx + 16, bx + b.width - 19):
        p.alpha_composite(chains(by - 14 + 4), (cx, 14))
    p.alpha_composite(b, (bx, by))
    return p
