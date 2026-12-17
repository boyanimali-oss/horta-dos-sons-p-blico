"""Personagens: criança jogável (menino/menina + roupas), Tio David, pai e NPCs.
Cada spritesheet: 4 colunas (quadros) x 4 linhas (baixo, esquerda, direita, cima), quadro 16x32."""
from PIL import Image
from pixlib import render2 as render, overlay, place, mirror, check

FW, FH = 16, 32
E = "." * 16

# ---------------------------------------------------------------- CRIANÇA
KID_DOWN = [E] * 8 + [
    "....hhhhhhhh....",  # 8
    "...hhhhhhhhhh...",
    "..hhhhhhhhhhhh..",
    "..hhhhhhhhhhhh..",
    "..hhhsssssshhh..",  # 12
    "..hsssssssssss..".replace("..hsssssssssss..", "..hssssssssssh.."),
    "..hssessssessh..",
    "..hssessssessh..",
    "..srssssssssrs..",  # 16
    "...ssssmmssss...",
    "....ssssssss....",
    "....TTTssTTT....",  # 19
    "...TTTTTTTTTT...",
    "..ATTTTTTTTTTA..",
    "..ATTTTTTTTTTA..",
    "..sTTTTTTTTTTs..",
    "..sTTTTTTTTTTs..",
    "...UUUUUUUUUU...",  # 25
    "...UUUUUUUUUU...",
    "...UUUU..UUUU...",
    "...LLLL..LLLL...",
    "...LLLL..LLLL...",
    "...ffff..ffff...",  # 30
    E,
]

KID_UP = place(KID_DOWN, {
    12: "..hhhhhhhhhhhh..",
    13: "..hhhhhhhhhhhh..",
    14: "..hhhhhhhhhhhh..",
    15: "..hhhhhhhhhhhh..",
    16: "..shhhhhhhhhhs..",
    17: "...hhhhhhhhhh...",
    18: "....ssssssss....",
    19: "....TTTTTTTT....",
})

KID_RIGHT = [E] * 8 + [
    ".....hhhhhh.....",  # 8
    "....hhhhhhhh....",
    "...hhhhhhhhhh...",
    "...hhhhhhhhhh...",
    "...hhhhhhsssss..",  # 12
    "...hhhhhssssss..",
    "...hhhhssssses..",
    "...hhhhssssses..",
    "...hhhssssssrss.",  # 16
    "....hhssssssss..",
    ".....sssssss....",
    "......TTTs......",  # 19
    ".....TTTTTT.....",
    ".....TTTTTT.....",
    ".....TATTTT.....",
    ".....TATTTT.....",
    ".....TsTTTT.....",
    ".....UUUUUU.....",  # 25
    ".....UUUUUU.....",
    "......UUUU......",
    "......LLLL......",
    "......LLLL......",
    "......ffffff....",  # 30
    E,
]

KID_STEP_A = {29: "...ffff..LLLL...", 30: ".........ffff..."}
KID_STEP_B = {29: "...LLLL..ffff...", 30: "...ffff........."}
KID_SIDE_STRIDE = {27: ".....UUUUUU.....", 28: "....LLL..LLL....", 29: "...LLL....LLL...", 30: "..fff.....fff..."}
KID_SIDE_PASS = {27: ".....UUUUUU.....", 28: ".....LL.LLL.....", 29: "....LL...LL.....", 30: "...fff...fff...."}

# sobreposições
def rows(start, lst):
    g = [E] * 32
    for i, r in enumerate(lst):
        g[start + i] = r
    return g

KID_HAT_FRONT = rows(5, [
    ".....HHHHHH.....",
    "....HHHHHHHH....",
    "....HbbbbbbH....",
    ".HHHHHHHHHHHHHH.",
])
KID_HAT_SIDE = rows(5, [
    "......HHHHH.....",
    ".....HHHHHHH....",
    ".....HbbbbbH....",
    "..HHHHHHHHHHHHH.",
])
GIRL_HAIR_FRONT = rows(11, [
    ".h............h.",
    ".h............h.",
    ".h............h.",
    ".h............h.",
    ".h............h.",
    ".hh..........hh.",
    ".hh..........hh.",
    ".hh..........hh.",
    "..h..........h..",
])
GIRL_HAIR_BACK = rows(11, [
    ".h............h.",
    ".h............h.",
    ".h............h.",
    ".h............h.",
    ".h............h.",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    "..hhhhhhhhhhhh..",
    "..hhhhhhhhhhhh..",
    "...hhhhhhhhhh...",
])
GIRL_HAIR_SIDE = rows(11, [
    "..h.............",
    "..h.............",
    "..h.............",
    "..h.............",
    "..hh............",
    "..hh............",
    "..hhh...........",
    "..hhh...........",
    "...hh...........",
])
SKIRT_FRONT = rows(25, [
    "...UUUUUUUUUU...",
    "..UUUUUUUUUUUU..",
    "..UUUUUUUUUUUU..",
])
SKIRT_SIDE = rows(25, [
    ".....UUUUUU.....",
    "....UUUUUUUU....",
    "....UUUUUUUU....",
])

PAL_KID = {
    "skin": ((248, 202, 160), (222, 164, 124)),
    "eye": (40, 28, 24),
    "blush": (242, 146, 132),
    "mouth": (186, 84, 74),
    "hair_boy": ((112, 66, 36), (84, 48, 26), (150, 96, 54)),
    "hair_girl": ((96, 54, 30), (70, 38, 22), (138, 84, 46)),
    "shoes": ((96, 58, 38), (70, 42, 28)),
    "hat": ((236, 198, 112), (198, 154, 76), (250, 224, 150)),
    "band": (176, 62, 52),
}
SHIRTS = {
    "vermelha": (214, 72, 62),
    "azul": (72, 132, 212),
    "verde": (90, 170, 86),
    "rosa": (240, 140, 182),
}
BOTTOMS = {
    "jeans": ((70, 100, 164), (50, 74, 126)),
    "short": ((96, 156, 226), (70, 120, 190)),
    "saia": ((154, 104, 204), (118, 76, 166)),
}
DRESS = ((240, 140, 182), (206, 104, 148))


def shade(c, f=0.78):
    return tuple(int(v * f) for v in c)


def kid_grid(view, frame, girl, bottom, hat):
    base = {"down": KID_DOWN, "up": KID_UP, "right": KID_RIGHT}[view]
    if frame in (1, 3):
        if view == "right":
            base = place(base, KID_SIDE_STRIDE if frame == 1 else KID_SIDE_PASS)
        else:
            base = place(base, KID_STEP_A if frame == 1 else KID_STEP_B)
    g = base
    if girl:
        g = overlay(g, {"down": GIRL_HAIR_FRONT, "up": GIRL_HAIR_BACK, "right": GIRL_HAIR_SIDE}[view])
    if bottom in ("saia", "vestido"):
        g = overlay(g, SKIRT_SIDE if view == "right" else SKIRT_FRONT)
    if hat:
        g = overlay(g, KID_HAT_SIDE if view == "right" else KID_HAT_FRONT)
    return check(g, f"kid {view} {frame}")


def kid_palette(girl, shirt, bottom):
    p = PAL_KID
    sc = SHIRTS[shirt] if bottom != "vestido" else DRESS[0]
    pal = {
        "s": p["skin"], "e": p["eye"], "r": p["blush"], "m": p["mouth"],
        "h": p["hair_girl"] if girl else p["hair_boy"],
        "f": p["shoes"], "H": p["hat"], "b": p["band"],
        "T": (sc, shade(sc)), "A": shade(sc, 0.82),
    }
    if bottom == "vestido":
        pal["U"] = DRESS
        pal["L"] = p["skin"]
    else:
        pal["U"] = BOTTOMS[bottom]
        pal["L"] = BOTTOMS["jeans"] if bottom == "jeans" else p["skin"]
    return pal


def sheet_from(frame_fn):
    """frame_fn(view, frame) -> Image 16x32. Linhas: baixo, esquerda, direita, cima."""
    sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
    order = [(0, "down", False), (1, "right", True), (2, "right", False), (3, "up", False)]
    for row, view, flip in order:
        for col, fr in enumerate([0, 1, 2, 3]):
            f = fr if fr != 2 else 0  # quadro 2 = parado (ciclo: parado, passo A, parado, passo B)
            img = frame_fn(view, f)
            if flip:
                img = mirror(img)
            sheet.paste(img, (col * FW, row * FH))
    return sheet


def kid_sheet(girl, shirt, bottom, hat):
    pal = kid_palette(girl, shirt, bottom)
    return sheet_from(lambda v, f: render(kid_grid(v, f, girl, bottom, hat), pal))


def kid_variants():
    out = []
    for hat in (False, True):
        hs = "chapeu" if hat else "semchapeu"
        for shirt in ("vermelha", "azul", "verde"):
            for bottom in ("jeans", "short"):
                out.append((f"menino_{shirt}_{bottom}_{hs}", dict(girl=False, shirt=shirt, bottom=bottom, hat=hat)))
        for shirt in ("vermelha", "azul", "verde", "rosa"):
            for bottom in ("jeans", "saia"):
                out.append((f"menina_{shirt}_{bottom}_{hs}", dict(girl=True, shirt=shirt, bottom=bottom, hat=hat)))
        out.append((f"menina_vestido-rosa_{hs}", dict(girl=True, shirt="rosa", bottom="vestido", hat=hat)))
    return out


# ---------------------------------------------------------------- ADULTOS
AD_DOWN = [
    E,
    E,
    "....hhhhhhhh....",  # 2
    "...hhhhhhhhhh...",
    "...hhhhhhhhhh...",
    "...hhhhhhhhhh...",  # 5
    "...hssssssssh...",
    "...ssessssess...",
    "...ssessssess...",
    "...ssssssssss...",
    "...ssssmmssss...",  # 10
    "....ssssssss....",
    ".....wssssw.....",
    ".wwwwRwwwwRwwww.",  # 13
    ".wwwwRRRRRRwwww.",
    ".wwwRRRRRRRRwww.",
    ".sssRRRyyRRRsss.",
    ".sssRRRRRRRRsss.",
    ".sssRRRRRRRRsss.",
    "..ssRRRRRRRRss..",
    "....RRRRRRRR....",  # 20
    "....QQQQQQQQ....",
    "....QQQ..QQQ....",
    "....QQQ..QQQ....",
    "....QQQ..QQQ....",
    "....QQQ..QQQ....",
    "....QQQ..QQQ....",
    "....QQQ..QQQ....",
    "....QQQ..QQQ....",
    "....fff..fff....",
    "...ffff..ffff...",  # 30
    E,
]
AD_UP = place(AD_DOWN, {
    6: "...hhhhhhhhhh...",
    7: "...hhhhhhhhhh...",
    8: "...hhhhhhhhhh...",
    9: "...hhhhhhhhhh...",
    10: "...shhhhhhhhs...",
    11: "....ssssssss....",
    12: ".....wwwwww.....",
    13: ".wwwwRwwwwRwwww.",
    14: ".wwwwwRwwRwwwww.",
    15: ".wwwwRRRRRRwwww.",
    16: ".sssRRRRRRRRsss.",
})
AD_RIGHT = [
    E,
    E,
    ".....hhhhhhh....",
    "....hhhhhhhhh...",
    "....hhhhhhhhh...",
    "....hhhhhhhhs...",  # 5
    "....hhhssssss...",
    "....hhsssssess..",
    "....hhsssssesss.",
    "....hsssssssss..",
    "....sssssssmss..",  # 10
    ".....ssssssss...",
    "......wssss.....",
    ".....wwwwwww....",
    ".....wwRRRRw....",
    ".....wwRRRRR....",
    ".....RwwRRRR....",
    ".....RssRRRR....",
    ".....RssRRRR....",
    ".....RssRRRR....",
    ".....RRRRRRR....",  # 20
    ".....QQQQQQQ....",
    "......QQQQQ.....",
    "......QQQQQ.....",
    "......QQQQQ.....",
    "......QQQQQ.....",
    "......QQQQQ.....",
    "......QQQQQ.....",
    "......QQQQQ.....",
    "......ffffff....",
    "......fffffff...",  # 30
    E,
]
AD_STEP_A = {28: "....fff..QQQ....", 29: "...ffff..fff....", 30: ".........ffff..."}
AD_STEP_B = {28: "....QQQ..fff....", 29: "....fff..ffff...", 30: "...ffff........."}
AD_SIDE_STRIDE = {
    21: ".....QQQQQQQ....", 22: ".....QQQ.QQQ....", 23: "....QQQ...QQQ...", 24: "....QQQ...QQQ...",
    25: "...QQQ.....QQQ..", 26: "...QQQ.....QQQ..", 27: "...QQQ.....QQQ..", 28: "..QQQ.......QQQ.",
    29: "..fff.......fff.", 30: ".fff........fff.",
}
AD_SIDE_PASS = {
    21: ".....QQQQQQQ....", 22: "......QQQQQ.....", 23: "......QQ.QQ.....", 24: ".....QQQ.QQQ....",
    25: ".....QQ...QQ....", 26: ".....QQ...QQ....", 27: "....QQQ...QQQ...", 28: "....QQ.....QQ...",
    29: "...fff.....fff..", 30: E,
}
AD_HAT_FRONT = rows(1, [
    ".....HHHHHH.....",
    "....HHHHHHHH....",
    "..._HbbbbbbH_...",
    ".HHHHHHHHHHHHHH.",
])
AD_HAT_SIDE = rows(1, [
    "......HHHHH.....",
    ".....HHHHHHH....",
    "...._HbbbbbH_...",
    "..HHHHHHHHHHHHH.",
])
AD_LONGHAIR_FRONT = rows(5, [".." + "h" + "." * 10 + "h" + ".."] * 9)
AD_LONGHAIR_BACK = rows(5, [".." + "h" + "." * 10 + "h" + ".."] * 6 + ["..hhhhhhhhhhhh.."] * 2 + ["...hhhhhhhhhh..."] * 2)
AD_LONGHAIR_SIDE = rows(5, ["...h............"] * 6 + ["...hh..........."] * 4 + ["....hh.........."])
AD_BEARD_FRONT = rows(9, ["...hssssssssh...", "...hhsmmmmshh...", "....hhhhhhhh...."])
AD_BEARD_SIDE = rows(9, ["....hsssssssss..", "....hhhssssmhs..", ".....hhhhhhhh..."])


DAVID_FRONT = rows(7, [
    "...sGLGGGLGGs...",
    "...sGGssssGGs...",
    ".....wssssw.....",
    ".....wssssw.....",
    ".....wssssw.....",
    ".....wssssw.....",
    ".wwwwRwXXwRwwww.",
    ".wwwwRwKKwRwwww.",
    ".wwwwRXKKXRwwww.",
    ".ssswRwFFwRwsss.",
    ".sssRRRRRRRRsss.",
    ".sssRRRyyRRRsss.",
])
DAVID_FRONT = DAVID_FRONT[:9] + [E] * 4 + DAVID_FRONT[13:]  # só óculos (7-8) e tronco (13-18)
DAVID_SIDE = rows(7, ["....hhsGGGGGGs..", "....hhssssGGsss."])


def adult_grid(view, frame, hat=False, longhair=False, beard=False, david=False):
    base = {"down": AD_DOWN, "up": AD_UP, "right": AD_RIGHT}[view]
    if frame in (1, 3):
        if view == "right":
            base = place(base, AD_SIDE_STRIDE if frame == 1 else AD_SIDE_PASS)
        else:
            base = place(base, AD_STEP_A if frame == 1 else AD_STEP_B)
    g = base
    if longhair:
        g = overlay(g, {"down": AD_LONGHAIR_FRONT, "up": AD_LONGHAIR_BACK, "right": AD_LONGHAIR_SIDE}[view])
    if beard and view != "up":
        g = overlay(g, AD_BEARD_SIDE if view == "right" else AD_BEARD_FRONT)
    if david and view != "up":
        g = overlay(g, DAVID_SIDE if view == "right" else DAVID_FRONT)
    if hat:
        g = overlay(g, AD_HAT_SIDE if view == "right" else AD_HAT_FRONT)
    return check(g, f"adult {view} {frame}")


ADULTS = {
    # Tio David: moreno claro, alto, forte, cabelo curto preto, macacão vermelho, chapéu de fazendeiro
    "tio_david": dict(
        hat=True, david=True,
        pal={
            "G": (24, 22, 28), "L": (110, 116, 140), "X": (222, 62, 52), "K": (80, 140, 220), "F": (252, 168, 48),
            "s": ((214, 158, 110), (182, 126, 84)), "e": (34, 24, 20), "m": (150, 74, 60),
            "h": ((36, 32, 38), (22, 20, 24), (70, 64, 76)),
            "w": ((242, 234, 216), (206, 196, 176)),
            "R": ((204, 52, 46), (156, 36, 34)), "Q": ((204, 52, 46), (156, 36, 34)),
            "y": (252, 212, 82), "f": ((92, 56, 34), (66, 40, 24)),
            "H": PAL_KID["hat"], "b": PAL_KID["band"],
        },
    ),
    # Pai da criança (cena de abertura)
    "pai": dict(
        beard=True,
        pal={
            "s": ((240, 190, 146), (208, 154, 114)), "e": (34, 24, 20), "m": (160, 80, 66),
            "h": ((120, 76, 42), (90, 56, 30), (156, 104, 62)),
            "w": ((96, 150, 84), (72, 118, 64)), "R": ((96, 150, 84), (72, 118, 64)),
            "y": (96, 150, 84), "Q": BOTTOMS["jeans"], "f": ((92, 56, 34), (66, 40, 24)),
        },
    ),
    "seu_ze": dict(
        hat=True,
        pal={
            "s": ((196, 136, 92), (164, 108, 70)), "e": (34, 24, 20), "m": (140, 70, 56),
            "h": ((176, 176, 180), (140, 140, 146), (210, 210, 214)),
            "w": ((222, 196, 120), (190, 162, 92)), "R": ((70, 110, 170), (52, 82, 130)),
            "Q": ((70, 110, 170), (52, 82, 130)), "y": (252, 212, 82), "f": ((92, 56, 34), (66, 40, 24)),
            "H": PAL_KID["hat"], "b": (70, 110, 170),
        },
    ),
    "dona_rosa": dict(
        longhair=True,
        pal={
            "s": ((232, 176, 132), (200, 140, 100)), "e": (34, 24, 20), "m": (196, 70, 90),
            "h": ((70, 40, 26), (50, 28, 18), (110, 66, 40)),
            "w": ((172, 104, 200), (134, 78, 160)), "R": ((172, 104, 200), (134, 78, 160)),
            "y": (172, 104, 200), "Q": ((60, 62, 110), (44, 46, 84)), "f": ((120, 40, 60), (90, 30, 44)),
        },
    ),
    "padeiro": dict(
        pal={
            "s": ((150, 98, 64), (120, 76, 48)), "e": (24, 18, 16), "m": (110, 56, 44),
            "h": ((30, 26, 30), (18, 16, 20), (60, 54, 62)),
            "w": ((246, 244, 236), (210, 206, 196)), "R": ((246, 244, 236), (210, 206, 196)),
            "y": (210, 206, 196), "Q": ((110, 84, 60), (84, 62, 44)), "f": ((60, 40, 30), (44, 30, 22)),
        },
    ),
}


def adult_sheet(name):
    d = ADULTS[name]
    return sheet_from(lambda v, f: render(
        adult_grid(v, f, hat=d.get("hat", False), longhair=d.get("longhair", False), beard=d.get("beard", False),
                   david=d.get("david", False)),
        d["pal"]))
