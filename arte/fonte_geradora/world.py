"""Tiles 16x16, objetos do mapa, itens coletáveis, interface e logo."""
import math
import random
from PIL import Image, ImageDraw
from pixlib import render, add_outline, OUT, rgba, pad, shade_col

T = 16

# ------------------------------------------------------------------ PALETA GERAL
GRASS = (104, 168, 70)
GRASS_D = (82, 140, 58)
GRASS_L = (134, 192, 88)
DIRT = (198, 152, 98)
DIRT_D = (168, 124, 76)
DIRT_L = (220, 180, 124)
WATER = (68, 144, 214)
WATER_D = (52, 118, 190)
WATER_L = (156, 210, 242)
BANK = (140, 100, 62)
SOIL = (124, 82, 52)
SOIL_D = (96, 62, 38)
SOIL_L = (146, 102, 66)
WOOD = (178, 122, 72)
WOOD_D = (132, 86, 50)
WOOD_L = (210, 158, 100)


def new(w, h, fill=None):
    return Image.new("RGBA", (w, h), rgba(fill) if fill else (0, 0, 0, 0))


# ------------------------------------------------------------------ CHÃO
def grass_tile(seed, flowers=0):
    r = random.Random(seed)
    im = new(T, T, GRASS)
    px = im.load()
    for _ in range(9):
        x, y = r.randrange(1, 15), r.randrange(2, 16)
        px[x, y] = rgba(GRASS_D)
        px[x - 1, y - 1] = rgba(GRASS_D)
        px[x + 1, y - 1] = rgba(GRASS_D)
    for _ in range(6):
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = rgba(GRASS_L)
    cols = [(250, 246, 232), (250, 214, 80), (240, 120, 150)]
    for i in range(flowers):
        x, y = r.randrange(2, 14), r.randrange(2, 14)
        c = cols[(seed + i) % 3]
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            px[x + dx, y + dy] = rgba(c)
        px[x, y] = rgba((250, 200, 60))
    return im


def dirt_tile(seed):
    r = random.Random(seed)
    im = new(T, T, DIRT)
    px = im.load()
    for _ in range(10):
        px[r.randrange(16), r.randrange(16)] = rgba(DIRT_D)
    for _ in range(6):
        px[r.randrange(16), r.randrange(16)] = rgba(DIRT_L)
    return im


def soil_tile(wet=False):
    base, d, l = (SOIL, SOIL_D, SOIL_L)
    if wet:
        base, d, l = shade_col(SOIL, 0.72), shade_col(SOIL_D, 0.72), shade_col(SOIL_L, 0.78)
    im = new(T, T, base)
    px = im.load()
    for y in range(T):
        for x in range(T):
            if y % 4 == 3:
                px[x, y] = rgba(d)
            elif y % 4 == 0:
                px[x, y] = rgba(l)
    for x in (0, 15):
        for y in range(T):
            px[x, y] = rgba(d)
    return im


def water_fill(px, x, y, frame):
    v = (x + (y // 4) * 5 + frame * 3) % 12
    c = WATER
    if (y % 4 == 1) and v < 3:
        c = WATER_L
    elif (y % 4 == 3) and 6 <= v < 8:
        c = WATER_D
    px[x, y] = rgba(c)


def edge_tile(fill_fn, outer_tile, n=False, s=False, w=False, e=False, corner=None, bank=BANK):
    """Autotile: preenche com fill_fn e coloca grama nas bordas pedidas (n,s,w,e) ou num canto interno."""
    im = outer_tile.copy()
    px = im.load()
    for y in range(T):
        for x in range(T):
            wob = 1 if ((x * 7 + y * 3) % 5 == 0) else 0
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
                px[x, y] = rgba(bank)
            else:
                fill_fn(px, x, y)
    return im


AUTOTILE_LAYOUT = [
    # (nome, n, s, w, e, canto)
    ("nw", 1, 0, 1, 0, None), ("n", 1, 0, 0, 0, None), ("ne", 1, 0, 0, 1, None), ("inner_nw", 0, 0, 0, 0, "nw"),
    ("w", 0, 0, 1, 0, None), ("c", 0, 0, 0, 0, None), ("e", 0, 0, 0, 1, None), ("inner_ne", 0, 0, 0, 0, "ne"),
    ("sw", 0, 1, 1, 0, None), ("s", 0, 1, 0, 0, None), ("se", 0, 1, 0, 1, None), ("inner_sw", 0, 0, 0, 0, "sw"),
    ("single", 1, 1, 1, 1, None), ("ns", 1, 1, 0, 0, None), ("we", 0, 0, 1, 1, None), ("inner_se", 0, 0, 0, 0, "se"),
]


def autotile_sheet(fill_fn, bank):
    sheet = new(T * 4, T * 4)
    g = grass_tile(1)
    names = {}
    for i, (name, n, s, w, e, c) in enumerate(AUTOTILE_LAYOUT):
        t = edge_tile(fill_fn, g, n, s, w, e, c, bank)
        sheet.paste(t, ((i % 4) * T, (i // 4) * T))
        names[name] = [(i % 4) * T, (i // 4) * T]
    return sheet, names


def water_sheets():
    frames = []
    for f in range(2):
        sh, names = autotile_sheet(lambda px, x, y, f=f: water_fill(px, x, y, f), BANK)
        frames.append(sh)
    return frames, names


def path_sheet():
    r = random.Random(3)
    noise = {(x, y): r.random() for x in range(16) for y in range(16)}

    def fill(px, x, y):
        v = noise[(x, y)]
        px[x, y] = rgba(DIRT_D if v < 0.1 else DIRT_L if v > 0.93 else DIRT)
    return autotile_sheet(fill, DIRT_D)


# ------------------------------------------------------------------ OBJETOS
def bridge_tile():
    im = new(T, T, WOOD)
    px = im.load()
    for y in range(T):
        for x in range(T):
            if x % 4 == 3:
                px[x, y] = rgba(WOOD_D)
            elif x % 4 == 0:
                px[x, y] = rgba(WOOD_L)
        for x in range(T):
            if y in (0, 15):
                px[x, y] = rgba(OUT[:3])
            elif y in (1, 14):
                px[x, y] = rgba(WOOD_D)
    return im


def blob(w, h, circles, colors, seed=0, texture=True):
    """Copa de árvore/arbusto: união de círculos com luz vinda de cima-esquerda."""
    base, dark, light = colors
    im = new(w, h)
    px = im.load()
    r = random.Random(seed)
    for y in range(h):
        for x in range(w):
            inside = [(cx, cy, rr) for cx, cy, rr in circles if (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr]
            if not inside:
                continue
            cx, cy, rr = min(inside, key=lambda c: c[1])
            ny = (y - cy) / rr
            nx = (x - cx) / rr
            lum = -(nx * 0.6 + ny * 0.8)
            c = light if lum > 0.45 else dark if lum < -0.35 else base
            if texture and r.random() < 0.08:
                c = dark if c != dark else base
            px[x, y] = rgba(c)
    return im


def shadow(im, cx, cy, rx, ry, alpha=70):
    sh = new(im.width, im.height)
    d = ImageDraw.Draw(sh)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(30, 40, 20, alpha))
    sh.alpha_composite(im)
    return sh


LEAVES = ((70, 146, 64), (48, 110, 50), (110, 180, 80))
FRUITS = {
    "macieira": ((214, 48, 44), (250, 170, 160)),
    "laranjeira": ((242, 140, 34), (255, 210, 140)),
    "mangueira": ((240, 196, 60), (255, 236, 160)),
}


def tree(fruit=None, seed=5):
    w, h = 32, 48
    im = new(w, h)
    d = ImageDraw.Draw(im)
    # tronco
    d.rectangle((13, 28, 18, 43), fill=rgba(WOOD_D))
    d.rectangle((13, 28, 14, 43), fill=rgba(WOOD))
    d.rectangle((11, 42, 20, 43), fill=rgba(WOOD_D))
    canopy = blob(w, h, [(16, 13, 11), (8, 20, 8), (24, 20, 8), (16, 23, 9)], LEAVES, seed)
    if fruit:
        fc, fl = FRUITS[fruit]
        r = random.Random(seed + 11)
        cp = canopy.load()
        spots = []
        tries = 0
        while len(spots) < 8 and tries < 400:
            tries += 1
            x, y = r.randrange(5, 26), r.randrange(5, 27)
            ok = all(cp[x + dx, y + dy][3] and cp[x + dx + 1, y + dy + 1][3] for dx in (-2, 2) for dy in (-2, 2))
            if ok and all(abs(x - a) + abs(y - b) > 5 for a, b in spots):
                spots.append((x, y))
        for x, y in spots:
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                cp[x + dx, y + dy] = rgba(fc)
            cp[x, y] = rgba(fl)
            cp[x + 1, y + 2] = rgba(shade_col(fc, 0.7))
    im.alpha_composite(canopy)
    add_outline(im)
    return shadow(im, 16, 44, 11, 3)


def bush(seed=2, berries=False):
    im = blob(16, 16, [(8, 9, 6), (4, 11, 4), (12, 11, 4)], LEAVES, seed)
    if berries:
        px = im.load()
        for x, y in ((5, 8), (10, 7), (8, 11), (12, 11)):
            px[x, y] = rgba((220, 50, 70))
    add_outline(im)
    return im


def rock():
    g = [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "......gggg......",
        "....gLgggggg....",
        "...gLLgggggggg..",
        "...gLgggggggggg.",
        "..gggggggggggg..",
        "..gggggggggggg..",
        "...gggggggggg...",
        "................",
        "................",
        "................",
    ]
    return render(g, {"g": ((150, 150, 156), (112, 112, 120)), "L": (196, 196, 202)})


def fence_pieces():
    """Retorna dict: horizontal, vertical, poste."""
    out = {}
    pal = {"w": (WOOD, WOOD_D, WOOD_L), "p": (WOOD_L, WOOD_D)}
    out["cerca_horizontal"] = render([
        "................", "................", "................", "................",
        "......pppp......", "......pppp......",
        "wwwwwwpppwwwwwww", "wwwwwwpppwwwwwww",
        "......pppp......",
        "wwwwwwpppwwwwwww", "wwwwwwpppwwwwwww",
        "......pppp......", "......pppp......", "......pppp......",
        "................", "................",
    ], pal)
    out["cerca_vertical"] = render([
        "......ww........", "......ww........", "......ww........", "......ww........",
        "......pppp......", "......pppp......", "......pppp......", "......pppp......",
        "......pppp......", "......pppp......", "......pppp......",
        "......ww........", "......ww........", "......ww........", "......ww........", "......ww........",
    ], pal)
    out["cerca_poste"] = render([
        "................", "................", "................", "................",
        "......pppp......", "......pppp......", "......pppp......", "......pppp......",
        "......pppp......", "......pppp......", "......pppp......", "......pppp......",
        "......pppp......", "................", "................", "................",
    ], pal)
    return out


def gate(open_=False):
    pal = {"w": (WOOD, WOOD_D, WOOD_L), "p": ((150, 98, 58), (110, 70, 40)), "m": (150, 150, 160)}
    if not open_:
        g = [
            "................................",
            "................................",
            "pppp........................pppp",
            "pppp........................pppp",
            "ppppwwwwwwwwwwwwwwwwwwwwwwwwpppp",
            "ppppwwwwwwwwwwwwwwwwwwwwwwwwpppp",
            "ppppww..ww....ww....ww..wwwmpppp",
            "ppppww...ww...ww...ww...wwwmpppp",
            "ppppwwwwwwwwwwwwwwwwwwwwwwwwpppp",
            "ppppwwwwwwwwwwwwwwwwwwwwwwwwpppp",
            "ppppww...ww...ww...ww...wwwmpppp",
            "ppppww..ww....ww....ww..wwwmpppp",
            "ppppwwwwwwwwwwwwwwwwwwwwwwwwpppp",
            "ppppwwwwwwwwwwwwwwwwwwwwwwwwpppp",
            "pppp........................pppp",
            "................................",
        ]
    else:
        g = [
            "................................",
            "................................",
            "pppp........................pppp",
            "ppppw.......................pppp",
            "ppppww......................pppp",
            "ppppwww.....................pppp",
            "ppppwwww....................pppp",
            "ppppwwwww...................pppp",
            "ppppw.www...................pppp",
            "ppppw..ww...................pppp",
            "ppppwwwww...................pppp",
            ".ppwwwwww...................pppp",
            "..pwwwwww...................pppp",
            "...wwwww....................pppp",
            "............................pppp",
            "................................",
        ]
    return render(g, pal)


def mailbox(flag_up=False):
    g = [
        "................",
        "................",
        "................",
        "................",
        "................" if not flag_up else "............rr..",
        "................" if not flag_up else "............rrr.",
        "....bbbbbbb.....",
        "...bLbbbbbbb....",
        "...bLbbbbbbbr..." if flag_up else "...bLbbbbbbb....",
        "...bbbbbbbbbr..." if flag_up else "...bbbbbbbbbrrr.",
        "...bbbbbbbbbr..." if flag_up else "...bbbbbbbbbrrr.",
        "...bddddddbb....",
        "...bbbbbbbbb....",
        "......ww........",
        "......ww........",
        "......ww........",
        "......ww........",
        "......ww........",
        "......ww........",
        "......ww........",
        "......ww........",
        ".....wwww.......",
        "................",
        "................",
    ]
    g = ["." * 16] * 8 + g
    pal = {"b": ((70, 112, 184), (52, 84, 146), (110, 150, 214)), "L": (130, 170, 226), "d": (44, 66, 116),
           "r": ((220, 56, 48), (170, 40, 36)), "w": (WOOD, WOOD_D)}
    return shadow(render(g, pal), 8, 29, 5, 2)


def sign():
    g = [
        "................", "................", "................",
        "..wwwwwwwwwwww..", "..wLLLLLLLLLLw..", "..wLddLdddLdLw..", "..wLLLLLLLLLLw..",
        "..wLdddLddLddw..", "..wLLLLLLLLLLw..", "..wwwwwwwwwwww..",
        "......pp........", "......pp........", "......pp........", "......pp........",
        "................", "................",
    ]
    return render(g, {"w": (WOOD_D, (110, 70, 40)), "L": WOOD_L, "d": WOOD_D, "p": (WOOD, WOOD_D)})


def sprout(stage):
    gs = {
        1: ["...........", "....l.l....", ".....s.....", ".....s....."],
        2: ["..ll...ll..", "...llsll...", ".....s.....", ".....s.....", ".....s....."],
        3: ["...lll.....", "..lllll.ll.", "...llslll..", ".ll..s.....", "..llss.....", ".....s.....", ".....s....."],
    }
    return render(pad(gs[stage], 16, 16, 3), {"l": ((110, 190, 80), (70, 140, 60), (160, 220, 110)), "s": (70, 140, 60)})


def house():
    w, h = 80, 80
    im = new(w, h)
    d = ImageDraw.Draw(im)
    # paredes
    d.rectangle((8, 38, 71, 74), fill=rgba((206, 150, 96)))
    for y in range(40, 74, 4):
        d.line((8, y, 71, y), fill=rgba((170, 118, 72)))
    d.rectangle((8, 38, 9, 74), fill=rgba((170, 118, 72)))
    d.rectangle((70, 38, 71, 74), fill=rgba((150, 100, 60)))
    # fundação
    d.rectangle((6, 73, 73, 77), fill=rgba((150, 148, 150)))
    for x in range(8, 72, 7):
        d.line((x, 73, x, 77), fill=rgba((112, 110, 118)))
    # chaminé
    d.rectangle((56, 6, 64, 24), fill=rgba((160, 150, 150)))
    d.rectangle((54, 4, 66, 7), fill=rgba((128, 120, 122)))
    # telhado
    d.polygon([(2, 42), (77, 42), (67, 12), (12, 12)], fill=rgba((196, 64, 52)))
    def xl(y): return int(2 + (42 - y) / 3) + 1
    def xr(y): return int(77 - (42 - y) / 3) - 1
    for i, y in enumerate(range(16, 42, 5)):
        d.line((xl(y), y, xr(y), y), fill=rgba((156, 44, 40)))
        for x in range(8 + (i % 2) * 4, 74, 8):
            if xl(y - 4) < x < xr(y - 4):
                d.line((x, y - 4, x, y - 1), fill=rgba((156, 44, 40)))
    d.line((12, 12, 67, 12), fill=rgba((236, 110, 90)))
    d.line((13, 13, 66, 13), fill=rgba((236, 110, 90)))
    d.rectangle((2, 41, 77, 43), fill=rgba((130, 36, 34)))
    # porta
    d.rectangle((33, 52, 46, 74), fill=rgba((120, 72, 40)))
    d.rectangle((35, 54, 44, 72), fill=rgba((150, 94, 52)))
    d.line((39, 54, 39, 72), fill=rgba((120, 72, 40)))
    d.rectangle((42, 63, 43, 64), fill=rgba((250, 210, 80)))
    d.rectangle((31, 50, 48, 51), fill=rgba((110, 66, 36)))
    # janelas
    for x0 in (14, 54):
        d.rectangle((x0, 48, x0 + 12, 60), fill=rgba((110, 70, 40)))
        d.rectangle((x0 + 1, 49, x0 + 11, 59), fill=rgba((150, 210, 240)))
        d.line((x0 + 6, 49, x0 + 6, 59), fill=rgba((110, 70, 40)))
        d.line((x0 + 1, 54, x0 + 11, 54), fill=rgba((110, 70, 40)))
        d.line((x0 + 2, 50, x0 + 4, 50), fill=rgba((230, 246, 252)))
        d.rectangle((x0 - 1, 61, x0 + 13, 64), fill=rgba((132, 86, 50)))
        for i, fx in enumerate(range(x0, x0 + 13, 3)):
            d.point((fx, 60), fill=rgba([(240, 90, 110), (250, 214, 80), (250, 246, 232)][i % 3]))
    add_outline(im)
    return shadow(im, 40, 77, 38, 3, 60)


def bus(door_open=False):
    w, h = 96, 48
    im = new(w, h)
    d = ImageDraw.Draw(im)
    body, body_d = (246, 246, 238), (206, 206, 200)
    blue, blue_d = (52, 112, 196), (36, 82, 150)
    d.rounded_rectangle((3, 6, 92, 38), radius=4, fill=rgba(body))
    d.rectangle((3, 30, 92, 38), fill=rgba(blue))
    d.rectangle((3, 36, 92, 38), fill=rgba(blue_d))
    d.rectangle((3, 24, 92, 26), fill=rgba(blue))
    d.rectangle((88, 8, 92, 36), fill=rgba(body_d))
    # janelas
    for x in range(8, 70, 12):
        d.rectangle((x, 10, x + 9, 20), fill=rgba((90, 150, 200)))
        d.line((x + 1, 11, x + 3, 11), fill=rgba((200, 232, 250)))
    # para-brisa e porta
    d.rectangle((84, 10, 90, 22), fill=rgba((90, 150, 200)))
    if door_open:
        d.rectangle((72, 10, 81, 36), fill=rgba((40, 40, 46)))
        d.rectangle((70, 10, 71, 36), fill=rgba((90, 150, 200)))
    else:
        d.rectangle((72, 10, 81, 36), fill=rgba((90, 150, 200)))
        d.line((76, 10, 76, 36), fill=rgba((60, 100, 150)))
        d.line((73, 11, 74, 11), fill=rgba((200, 232, 250)))
    d.rectangle((90, 28, 92, 31), fill=rgba((252, 226, 120)))
    d.rectangle((3, 28, 4, 31), fill=rgba((220, 60, 50)))
    for cx in (22, 70):
        d.ellipse((cx - 7, 32, cx + 7, 46), fill=rgba((40, 38, 44)))
        d.ellipse((cx - 3, 36, cx + 3, 42), fill=rgba((170, 170, 178)))
    add_outline(im)
    return im


# ------------------------------------------------------------------ ITENS COLETÁVEIS (16x16)
ITEMS = {
    "maca": (["......g.....", "......gll...", "...rrrgrrr..", "..rrrrrrrrr.", "..rWrrrrrrr.", "..rWrrrrrrr.",
              "..rrrrrrrrr.", "..rrrrrrrrr.", "...rrrrrrr..", "....rr.rr..."],
             {"g": (110, 70, 40), "l": (90, 170, 70), "r": ((220, 50, 46), (170, 36, 34)), "W": (255, 180, 170)}),
    "banana": (["..........b.", ".........yy.", "........yyy.", ".......yyy..", "......yyyy..", "yy...yyyy...",
                ".yyyyyyyy...", "..yyyyyy...."],
               {"b": (110, 70, 40), "y": ((250, 216, 70), (214, 170, 40), (255, 240, 150))}),
    "uva": (["....g....", "...ggll..", "..ppppp..", ".ppppppp.", ".pWppppp.", "..ppppp..", "..ppppp..",
             "...ppp...", "....p...."],
            {"g": (110, 70, 40), "l": (90, 170, 70), "p": ((140, 70, 170), (100, 48, 128)), "W": (200, 150, 220)}),
    "cenoura": (["..l..l..l..", "...l.l.l...", "....lll....", "..ooooooo..", "..oWooooo..", "...oooooo..",
                 "...ooooo...", "....oooo...", "....ooo....", ".....oo....", ".....o....."],
                {"l": (90, 170, 70), "o": ((246, 140, 40), (206, 100, 30)), "W": (255, 196, 120)}),
    "milho": (["....yyyy....", "...yyyyyy...", "..LyWyyyyL..", "..LyWyyyyL..", "..LLyyyyLL..", "...LyyyyL...",
               "...LLyyLL...", "....LLLL....", ".....LL....."],
              {"y": ((250, 216, 70), (214, 170, 40)), "W": (255, 240, 150), "L": ((110, 180, 80), (76, 140, 60))}),
    "ovo": (["....eeee....", "...eWeeee...", "..eWeeeeee..", "..eeeeeeee..", "..eeeeeeee..", "..eeeeeeee..",
             "...eeeeee...", "....eeee...."],
            {"e": ((250, 244, 228), (214, 204, 184)), "W": (255, 255, 255)}),
    "peixe": (["......bbbb......", "....bbbbbbb..bb.", "..bebbbbbbbbbbb.", ".bbbbbbbbbbbbb..", "..wwwwwwwwbbbbb.",
               "....wwwwww...bb."],
              {"b": ((80, 150, 210), (56, 112, 170)), "w": (210, 234, 246), "e": (30, 30, 40)}),
    "chave": ([".yyy........", "y...y.......", "y...yyyyyyyy", "y...y...y..y", ".yyy....y..."],
              {"y": ((250, 200, 60), (206, 156, 40))}),
    "balde": (["..hhhhhhhh..", ".h........h.", ".gggggggggg.", ".bbbbbbbbbb.", ".bWbbbbbbbb.", "..bbbbbbbb..",
               "..bbbbbbbb..", "..bbbbbbbb..", "...bbbbbb..."],
              {"h": (110, 110, 120), "g": (200, 204, 214), "b": ((150, 160, 176), (110, 118, 134)), "W": (220, 226, 236)}),
    "pa": (["...hhh....", "...h.h....", "....w.....", "....w.....", "....w.....", "....w.....", "...ggg....",
            "..ggggg...", "..gWggg...", "..ggggg...", "...ggg....", "....g....."],
           {"h": WOOD_D, "w": (WOOD, WOOD_D), "g": ((180, 186, 198), (130, 136, 150)), "W": (230, 236, 244)}),
    "sino": ([".....y.....", "....yyy....", "...yyyyy...", "...yWyyy...", "..yyyyyyy..", "..yWyyyyy..",
              "..yyyyyyy..", ".yyyyyyyyy.", "yyyyyyyyyyy", ".....b.....", "....bbb...."],
             {"y": ((250, 200, 60), (206, 156, 40)), "W": (255, 240, 170), "b": (170, 120, 40)}),
}


def ball():
    im = new(16, 16)
    px = im.load()
    cols = [(220, 60, 52), (250, 246, 236), (60, 120, 210), (250, 210, 60)]
    cx, cy, r = 7.5, 8.5, 5.6
    for y in range(16):
        for x in range(16):
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy <= r * r:
                a = (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
                c = cols[int(a * 4) % 4]
                if dx + dy > 4:
                    c = shade_col(c, 0.8)
                px[x, y] = rgba(c)
    px[5, 6] = rgba((255, 255, 255))
    add_outline(im)
    return im


def item(name):
    if name == "bola":
        return ball()
    g, pal = ITEMS[name]
    w = max(len(r) for r in g)
    g = [r.ljust(w, ".") for r in g]
    from pixlib import render2
    return render2(pad(g, 16, 16, 2), pal)


ITEM_NAMES = ["maca", "banana", "uva", "cenoura", "milho", "ovo", "peixe", "chave", "balde", "pa", "sino", "bola"]
ITEM_LABELS = {"maca": "maçã", "banana": "banana", "uva": "uva", "cenoura": "cenoura", "milho": "milho",
               "ovo": "ovo", "peixe": "peixe", "chave": "chave", "balde": "balde", "pa": "pá", "sino": "sino",
               "bola": "bola"}


def sparkle_sheet():
    sheet = new(64, 16)
    sizes = [1, 3, 5, 3]
    for i, s in enumerate(sizes):
        f = new(16, 16)
        px = f.load()
        for k in range(-s, s + 1):
            px[8 + k, 8] = rgba((255, 250, 200))
            px[8, 8 + k] = rgba((255, 250, 200))
        if s >= 3:
            for k in (-1, 1):
                px[8 + k, 8 + k] = rgba((255, 230, 120))
                px[8 + k, 8 - k] = rgba((255, 230, 120))
        px[8, 8] = rgba((255, 255, 255))
        sheet.paste(f, (i * 16, 0))
    return sheet


# ------------------------------------------------------------------ INTERFACE
PARCH = (250, 232, 190)
PARCH_D = (226, 200, 150)


def panel(w=24, h=24, inner=PARCH):
    im = new(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=rgba(OUT[:3]))
    d.rectangle((1, 1, w - 2, h - 2), fill=rgba((176, 114, 62)))
    d.line((2, 1, w - 3, 1), fill=rgba((214, 158, 96)))
    d.line((1, 2, 1, h - 3), fill=rgba((214, 158, 96)))
    d.line((2, h - 2, w - 3, h - 2), fill=rgba((124, 76, 40)))
    d.rectangle((3, 3, w - 4, h - 4), fill=rgba((124, 76, 40)))
    d.rectangle((4, 4, w - 5, h - 5), fill=rgba(inner))
    d.line((4, 4, w - 5, 4), fill=rgba(shade_col(inner, 0.9)))
    px = im.load()
    for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        px[x, y] = (0, 0, 0, 0)
    return im


def nine_slice(src, w, h, c=8):
    out = new(w, h)
    sw, sh = src.size
    def part(x0, y0, x1, y1):
        return src.crop((x0, y0, x1, y1))
    mid = part(c, c, sw - c, sh - c).resize((w - 2 * c, h - 2 * c), Image.NEAREST)
    out.paste(mid, (c, c))
    out.paste(part(c, 0, sw - c, c).resize((w - 2 * c, c), Image.NEAREST), (c, 0))
    out.paste(part(c, sh - c, sw - c, sh).resize((w - 2 * c, c), Image.NEAREST), (c, h - c))
    out.paste(part(0, c, c, sh - c).resize((c, h - 2 * c), Image.NEAREST), (0, c))
    out.paste(part(sw - c, c, sw, sh - c).resize((c, h - 2 * c), Image.NEAREST), (w - c, c))
    out.paste(part(0, 0, c, c), (0, 0))
    out.paste(part(sw - c, 0, sw, c), (w - c, 0))
    out.paste(part(0, sh - c, c, sh), (0, h - c))
    out.paste(part(sw - c, sh - c, sw, sh), (w - c, h - c))
    return out


def slot(selected=False):
    im = panel(22, 22, PARCH_D)
    if selected:
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 21, 21), outline=rgba((255, 226, 90)))
        d.rectangle((1, 1, 20, 20), outline=rgba((255, 246, 180)))
    return im


def coin_frames():
    sheet = new(64, 16)
    widths = [10, 7, 2, 7]
    for i, wd in enumerate(widths):
        f = new(16, 16)
        d = ImageDraw.Draw(f)
        x0 = 8 - wd // 2
        if wd <= 2:
            d.rectangle((7, 3, 8, 12), fill=rgba((214, 150, 30)))
        else:
            d.ellipse((x0, 3, x0 + wd - 1, 12), fill=rgba((250, 200, 50)))
            d.ellipse((x0 + 2, 5, x0 + wd - 3, 10), outline=rgba((214, 150, 30)))
            d.point((x0 + 2, 5), fill=rgba((255, 246, 190)))
            if wd >= 7:
                d.line((8, 6, 8, 9), fill=rgba((214, 150, 30)))
        add_outline(f)
        sheet.paste(f, (i * 16, 0))
    return sheet


def key_icon(label_w=22):
    """Tecla genérica (espaço/enter): caixa clara com borda; o texto vai por cima no jogo."""
    w, h = label_w, 12
    im = new(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=2, fill=rgba(OUT[:3]))
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=2, fill=rgba((150, 140, 132)))
    d.rounded_rectangle((1, 1, w - 2, h - 4), radius=2, fill=rgba((236, 230, 220)))
    return im


def arrow(right=True):
    g = ["..o.....", "..oo....", "..ooo...", "..oooo..", "..ooo...", "..oo....", "..o....."]
    from pixlib import render as rd
    im = rd(pad(g, 12, 12, 2), {"o": ((250, 220, 90), (214, 170, 50))})
    return im if right else im.transpose(Image.FLIP_LEFT_RIGHT)


def swatch(color, selected=False):
    im = new(14, 14)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 13, 13), fill=rgba(OUT[:3]))
    d.rectangle((1, 1, 12, 12), fill=rgba(color))
    d.line((2, 2, 5, 2), fill=rgba(tuple(min(255, v + 50) for v in color)))
    if selected:
        d.rectangle((0, 0, 13, 13), outline=rgba((255, 236, 120)))
    return im


def map_pin(color=(220, 60, 52)):
    g = ["..rrrrr..", ".rrrrrrr.", "rrrwwwrrr", "rrwwwwwrr", "rrwdwdwrr", "rrwwwwwrr", ".rrrrrrr.", "..rrrrr..",
         "...rrr...", "....r...."]
    return render(pad(g, 12, 16, 1), {"r": (color, shade_col(color, 0.75)), "w": (250, 246, 236), "d": (120, 80, 50)})


def city_icon():
    im = new(24, 24)
    d = ImageDraw.Draw(im)
    blds = [(2, 10, 8, 21, (230, 140, 110)), (8, 5, 15, 21, (120, 170, 220)), (15, 12, 21, 21, (250, 210, 110))]
    for x0, y0, x1, y1, c in blds:
        d.rectangle((x0, y0, x1, y1), fill=rgba(c))
        for wy in range(y0 + 2, y1 - 2, 3):
            for wx in range(x0 + 1, x1 - 1, 3):
                d.point((wx, wy), fill=rgba((250, 246, 220)))
    d.polygon([(8, 5), (11, 1), (15, 5)], fill=rgba((196, 64, 52)))
    d.rectangle((1, 21, 22, 22), fill=rgba((110, 160, 80)))
    add_outline(im)
    return im


# ------------------------------------------------------------------ FONTE DO LOGO (5x7)
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "Ç": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###.", "..#..", ".##.."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "É": ["...#.", "..#..", "#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "Ê": ["..#..", ".#.#.", "#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "Ã": [".#.#.", "#.#..", ".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "Á": ["...#.", "..#..", ".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["#...#", "#...#", "#...#", "#####", "....#", "....#", "....#"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ",": ["..", "..", "..", "..", "..", ".#", "#."],
    ":": [".", "#", ".", ".", ".", "#", "."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "-": ["...", "...", "...", "###", "...", "...", "..."],
}


ACCENT_UP = {"É", "Ê", "Ã", "Á"}


def text_img(text, px_size=1, top=(255, 232, 110), bottom=(246, 150, 50), outline=True, shadow_=True):
    gw = sum(len(GLYPHS[c][0]) + 1 for c in text) - 1
    gh = 11
    im = new(gw * px_size + 4, gh * px_size + 4)
    d = ImageDraw.Draw(im)
    x = 2
    for c in text:
        g = GLYPHS[c]
        up = 2 if c in ACCENT_UP else 0
        for gy0, row in enumerate(g):
            gy = gy0 - up + 2
            t = max(0, min(1, (gy - 2) / 6))
            col = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
            for gx, ch in enumerate(row):
                if ch == "#":
                    X, Y = x + gx * px_size, gy * px_size
                    d.rectangle((X, Y, X + px_size - 1, Y + px_size - 1), fill=rgba(col))
        x += (len(g[0]) + 1) * px_size
    if outline:
        add_outline(im)
    if shadow_:
        sh = new(im.width + 1, im.height + 1)
        dark = Image.new("RGBA", im.size, (90, 50, 30, 255))
        sh.paste(dark, (1, 1), im)
        sh.alpha_composite(im)
        im = sh
    return im


def logo():
    l1 = text_img("A FAZENDA", 2)
    l2 = text_img("DOS FONEMAS", 2, top=(255, 250, 230), bottom=(250, 200, 120))
    w = max(l1.width, l2.width) + 8
    im = new(w, l1.height + l2.height + 2)
    im.alpha_composite(l1, ((w - l1.width) // 2, 0))
    im.alpha_composite(l2, ((w - l2.width) // 2, l1.height + 2))
    return im


def star(full=True):
    g = ["...y...", "...y...", "yyyyyyy", ".yyyyy.", "..yyy..", ".yy.yy.", ".y...y."]
    c = ((250, 210, 60), (214, 160, 40)) if full else ((196, 186, 170), (160, 150, 136))
    return render(pad(g, 10, 10, 1), {"y": c})


def funny_icon():
    g = ["..yyyyy..", ".yyyyyyy.", "yyeyyyeyy", "yyyyyyyyy", "yrryyyrry", "yyttttyyy".replace("yyttttyyy", "yyttttyyy"),
         ".yyttttyy".replace(".yyttttyy", ".yyyttyyy"), "..yyyyy.."]
    g = [r.ljust(9, ".")[:9] for r in g]
    return render(pad(g, 12, 12, 1), {"y": ((250, 210, 60), (214, 160, 40)), "e": (40, 28, 24),
                                      "r": (242, 120, 120), "t": (186, 60, 60)})


def font_sheet():
    """Exporta a fonte bitmap 5x7 (maiúsculas, números, acentos usados) como folha + mapa de larguras."""
    chars = [c for c in GLYPHS]
    cell_w, cell_h = 6, 10
    sheet = new(cell_w * 16, cell_h * ((len(chars) + 15) // 16))
    px = sheet.load()
    meta = {}
    for i, c in enumerate(chars):
        g = GLYPHS[c]
        ox, oy = (i % 16) * cell_w, (i // 16) * cell_h
        for gy, row in enumerate(g):
            for gx, ch in enumerate(row):
                if ch == "#":
                    px[ox + gx, oy + gy] = (255, 255, 255, 255)
        meta[c] = {"x": ox, "y": oy, "w": len(g[0]), "h": len(g)}
    return sheet, meta


def small_text(text, color=(60, 40, 24), outline=None):
    """Texto 5x7 de 1px, sem gradiente (para HUD e mockups)."""
    return text_img(text, 1, top=color, bottom=color, outline=bool(outline), shadow_=False) if not outline else \
        _outlined(text, color, outline)


def _outlined(text, color, oc):
    im = text_img(text, 1, top=color, bottom=color, outline=False, shadow_=False)
    add_outline(im, rgba(oc))
    return im
