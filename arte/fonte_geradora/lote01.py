"""Lote 01: 30 palavras (mono -> di -> tri -> polissílabas). Desenho vetorial 256x256 -> pixelize (cartão 64, ícone 16)."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
import pixelize as PZ
import world as w1
from pixlib import scale

D = (43, 29, 20)
OW = 6
S = 256


def E(d, b, f, o=True, w=OW):
    d.ellipse(b, fill=f, outline=D if o else None, width=w if o else 0)


def P(d, pts, f, o=True, w=OW):
    d.polygon(pts, fill=f, outline=D if o else None, width=w if o else 0)


def R(d, b, f, r=0, o=True, w=OW):
    d.rounded_rectangle(b, radius=r, fill=f, outline=D if o else None, width=w if o else 0)


def L(d, pts, f=D, w=OW):
    d.line(pts, fill=f, width=w, joint="curve")


def HL(d, b, c=(255, 255, 255)):
    d.ellipse(b, fill=c)


def eye(d, x, y, r=7):
    d.ellipse((x - r, y - r, x + r, y + r), fill=D)
    d.ellipse((x - r // 3 - 1, y - r // 2 - 1, x, y - 1), fill=(255, 255, 255))


# ------------------------------------------------------------------ OBJETOS
def pa(d):
    R(d, (98, 6, 158, 44), (150, 100, 58), 10)
    R(d, (113, 16, 143, 32), (0, 0, 0, 0), 6)
    R(d, (117, 40, 139, 150), (176, 120, 72))
    L(d, [(122, 48), (122, 140)], (214, 160, 100), 4)
    P(d, [(76, 140), (180, 140), (180, 200), (128, 250), (76, 200)], (176, 182, 196))
    P(d, [(88, 150), (110, 150), (110, 200), (92, 196)], (224, 228, 238), False)


def pao(d):
    E(d, (20, 70, 236, 200), (214, 150, 76))
    E(d, (40, 80, 216, 150), (232, 180, 104), False)
    L(d, [(60, 150), (110, 110), (170, 100), (210, 90)], (246, 214, 150), 14)
    L(d, [(60, 150), (110, 110), (170, 100), (210, 90)], (166, 104, 46), 4)
    E(d, (60, 160, 200, 196), (184, 118, 56), False)


def sol(d):
    for k in range(8):
        a = k * math.pi / 4
        cx, cy = 128 + math.cos(a) * 112, 128 + math.sin(a) * 112
        p1 = (128 + math.cos(a - 0.22) * 70, 128 + math.sin(a - 0.22) * 70)
        p2 = (128 + math.cos(a + 0.22) * 70, 128 + math.sin(a + 0.22) * 70)
        P(d, [p1, (cx, cy), p2], (246, 150, 40))
    E(d, (52, 52, 204, 204), (252, 210, 60))
    HL(d, (74, 70, 110, 100), (255, 240, 160))
    eye(d, 104, 120, 9)
    eye(d, 152, 120, 9)
    d.arc((96, 120, 160, 172), 20, 160, fill=D, width=6)
    E(d, (78, 138, 98, 152), (246, 140, 110), False)
    E(d, (158, 138, 178, 152), (246, 140, 110), False)


def flor(d):
    L(d, [(128, 130), (124, 190), (128, 252)], (70, 140, 60), 12)
    P(d, [(126, 200), (70, 170), (60, 200), (100, 214)], (96, 170, 70))
    P(d, [(130, 180), (190, 150), (200, 176), (160, 196)], (96, 170, 70))
    for k in range(6):
        a = k * math.pi / 3 - math.pi / 2
        cx, cy = 128 + math.cos(a) * 44, 84 + math.sin(a) * 44
        E(d, (cx - 32, cy - 32, cx + 32, cy + 32), (236, 96, 130))
        HL(d, (cx - 18, cy - 20, cx - 4, cy - 8), (250, 170, 196))
    E(d, (98, 54, 158, 114), (252, 206, 60))
    HL(d, (108, 62, 126, 78), (255, 240, 160))


def legs(d, xs, y0, y1, c, wdt=20, hoof=None):
    for x in xs:
        R(d, (x, y0, x + wdt, y1), c, 4)
        if hoof:
            R(d, (x, y1 - 12, x + wdt, y1), hoof, 3)


def boi(d):
    L(d, [(40, 110), (24, 180)], D, 6)
    E(d, (12, 172, 34, 196), (60, 40, 30))
    legs(d, (60, 92, 160, 190), 160, 238, (150, 96, 58), 22, (50, 36, 30))
    E(d, (96, 64, 160, 124), (136, 84, 50))  # cupim
    R(d, (36, 96, 214, 186), (160, 104, 64), 36)
    E(d, (60, 160, 200, 186), (130, 80, 46), False)
    P(d, [(188, 64), (150, 30), (172, 64)], (240, 226, 190))
    P(d, [(236, 64), (252, 26), (222, 70)], (240, 226, 190))
    E(d, (176, 56, 250, 136), (160, 104, 64))
    E(d, (196, 104, 252, 146), (110, 70, 44))
    d.ellipse((212, 118, 220, 126), fill=D)
    d.ellipse((232, 118, 240, 126), fill=D)
    eye(d, 204, 86, 7)


def trem(d):
    for i in range(3):
        E(d, (74 + i * 22, 30 - i * 14, 110 + i * 26, 60 - i * 12), (210, 210, 216))
    R(d, (66, 56, 96, 120), (60, 56, 64))
    R(d, (30, 110, 160, 196), (206, 56, 48), 14)
    L(d, [(40, 130), (150, 130)], (240, 110, 90), 6)
    R(d, (150, 70, 226, 196), (52, 100, 180), 6)
    R(d, (166, 86, 210, 126), (170, 220, 246), 4)
    R(d, (20, 190, 236, 206), (90, 90, 100), 4)
    for x0, r in ((40, 26), (100, 26), (180, 26)):
        E(d, (x0, 186, x0 + 2 * r, 186 + 2 * r), (50, 48, 56))
        E(d, (x0 + 16, 202, x0 + 2 * r - 16, 186 + 2 * r - 16), (190, 190, 200))


def vaca(d):
    L(d, [(44, 110), (28, 176)], D, 6)
    E(d, (16, 168, 40, 196), D)
    legs(d, (60, 92, 160, 190), 160, 238, (246, 244, 236), 22, (60, 50, 50))
    R(d, (36, 96, 214, 186), (246, 244, 236), 36)
    for b in ((62, 106, 108, 140), (128, 118, 172, 160), (92, 150, 128, 178)):
        E(d, b, (40, 36, 40), False)
    E(d, (118, 170, 156, 204), (244, 160, 176))
    P(d, [(184, 60), (176, 36), (194, 58)], (240, 226, 190))
    P(d, [(226, 58), (240, 34), (234, 62)], (240, 226, 190))
    E(d, (168, 54, 192, 80), (40, 36, 40))
    E(d, (176, 50, 246, 130), (246, 244, 236))
    E(d, (194, 98, 252, 142), (244, 170, 180))
    d.ellipse((210, 114, 218, 122), fill=D)
    d.ellipse((230, 114, 238, 122), fill=D)
    eye(d, 202, 82, 7)


def pato(d):
    E(d, (10, 180, 246, 236), (80, 150, 220))
    L(d, [(40, 206), (90, 206)], (180, 220, 246), 5)
    E(d, (30, 100, 200, 210), (252, 210, 60))
    P(d, [(36, 130), (10, 100), (50, 120)], (252, 210, 60))
    d.arc((70, 120, 160, 190), 20, 170, fill=(214, 160, 30), width=6)
    E(d, (138, 36, 214, 112), (252, 210, 60))
    E(d, (196, 74, 250, 100), (246, 140, 40))
    eye(d, 184, 64, 8)


def porco(d):
    legs(d, (64, 96, 156, 186), 170, 232, (240, 156, 168), 22, (200, 110, 120))
    d.arc((14, 90, 54, 130), 0, 300, fill=D, width=6)
    E(d, (30, 76, 214, 200), (246, 170, 180))
    HL(d, (60, 92, 120, 120), (252, 206, 212))
    P(d, [(150, 80), (166, 44), (186, 84)], (240, 150, 160))
    E(d, (196, 112, 250, 164), (236, 130, 146))
    d.ellipse((212, 130, 222, 144), fill=(120, 50, 60))
    d.ellipse((228, 130, 238, 144), fill=(120, 50, 60))
    eye(d, 186, 106, 7)


def sapo(d):
    E(d, (20, 160, 90, 230), (80, 160, 70))
    E(d, (166, 160, 236, 230), (80, 160, 70))
    E(d, (44, 96, 212, 226), (100, 182, 80))
    E(d, (84, 150, 172, 222), (196, 226, 130), False)
    for x in (58, 146):
        E(d, (x, 52, x + 52, 104), (100, 182, 80))
        E(d, (x + 10, 60, x + 42, 92), (255, 255, 255))
        d.ellipse((x + 20, 66, x + 34, 84), fill=D)
    d.arc((76, 104, 180, 152), 20, 160, fill=D, width=6)
    E(d, (64, 120, 84, 132), (240, 150, 150), False)
    E(d, (172, 120, 192, 132), (240, 150, 150), False)


def rato(d):
    L(d, [(60, 190), (24, 160), (20, 110), (44, 80)], (236, 160, 170), 8)
    E(d, (50, 120, 200, 220), (166, 166, 178))
    P(d, [(170, 140), (250, 186), (186, 214)], (166, 166, 178))
    E(d, (238, 178, 254, 194), (236, 120, 140))
    E(d, (120, 70, 186, 136), (166, 166, 178))
    E(d, (134, 84, 172, 122), (240, 170, 180), False)
    eye(d, 206, 168, 6)
    for dy in (-6, 6):
        L(d, [(228, 190), (252, 190 + dy * 2)], D, 2)
    legs(d, (90, 170), 206, 226, (236, 160, 170), 18)


def ovo(d):
    E(d, (16, 170, 240, 236), (150, 104, 54))
    for x in range(30, 230, 18):
        L(d, [(x, 186), (x + 24, 222)], (196, 150, 84), 4)
    E(d, (66, 30, 190, 210), (250, 244, 228))
    HL(d, (88, 60, 112, 104), (255, 255, 255))
    E(d, (140, 120, 180, 200), (226, 214, 190), False)


def uva(d):
    L(d, [(128, 50), (128, 6)], (110, 70, 40), 8)
    P(d, [(130, 24), (200, 4), (220, 40), (170, 56)], (96, 170, 70))
    rows = [(4, 60), (4, 96), (3, 132), (2, 166), (1, 198)]
    for n, y in rows:
        for i in range(n):
            x = 128 + (i - (n - 1) / 2) * 38
            E(d, (x - 22, y - 22, x + 22, y + 22), (130, 66, 170))
            HL(d, (x - 12, y - 14, x - 2, y - 6), (200, 150, 226))


def milho(d):
    E(d, (84, 10, 172, 236), (250, 206, 60))
    for y in range(30, 220, 18):
        L(d, [(92, y), (164, y)], (214, 160, 30), 3)
    for x in (106, 128, 150):
        L(d, [(x, 20), (x, 228)], (214, 160, 30), 3)
    P(d, [(128, 250), (60, 120), (70, 60), (110, 200)], (100, 176, 70))
    P(d, [(128, 250), (196, 120), (186, 60), (146, 200)], (80, 150, 60))


def balde(d):
    d.arc((40, 6, 216, 170), 195, 345, fill=(100, 100, 110), width=8)
    P(d, [(46, 84), (210, 84), (190, 236), (66, 236)], (170, 178, 194))
    L(d, [(56, 130), (200, 130)], (130, 138, 156), 6)
    L(d, [(64, 200), (192, 200)], (130, 138, 156), 6)
    P(d, [(70, 100), (92, 100), (98, 220), (82, 220)], (214, 222, 236), False)
    E(d, (42, 66, 214, 104), (140, 148, 164))
    E(d, (56, 74, 200, 98), (90, 160, 220), False)


def cavalo(d):
    P(d, [(46, 100), (14, 150), (20, 196), (40, 130)], (80, 50, 30))
    legs(d, (60, 92, 158, 186), 150, 246, (166, 104, 60), 20, (50, 36, 30))
    R(d, (40, 92, 200, 170), (176, 112, 64), 36)
    P(d, [(160, 110), (196, 40), (226, 50), (200, 130)], (176, 112, 64))
    P(d, [(194, 36), (250, 86), (240, 112), (196, 76)], (176, 112, 64))
    P(d, [(166, 104), (190, 36), (178, 30), (150, 96)], (80, 50, 30))
    P(d, [(196, 30), (204, 12), (212, 36)], (176, 112, 64))
    eye(d, 214, 64, 6)
    d.ellipse((236, 96, 244, 104), fill=D)


def galinha(d):
    for x in (100, 140):
        L(d, [(x, 190), (x, 236)], (240, 170, 40), 8)
        L(d, [(x - 14, 238), (x + 14, 238)], (240, 170, 40), 8)
    P(d, [(56, 120), (20, 50), (50, 60), (40, 30), (80, 70), (90, 110)], (230, 226, 216))
    E(d, (40, 90, 200, 200), (246, 244, 236))
    d.arc((70, 110, 160, 180), 20, 170, fill=(200, 196, 186), width=6)
    E(d, (148, 46, 214, 112), (246, 244, 236))
    for x in (156, 172, 188):
        E(d, (x, 26, x + 22, 54), (220, 50, 46))
    P(d, [(208, 70), (240, 82), (208, 92)], (246, 170, 40))
    E(d, (196, 92, 218, 124), (220, 50, 46))
    eye(d, 186, 70, 6)


def cachorro(d):
    L(d, [(48, 130), (24, 90), (30, 70)], (196, 140, 80), 14)
    legs(d, (64, 92, 150, 178), 150, 236, (214, 166, 104), 22)
    R(d, (40, 110, 200, 180), (214, 166, 104), 30)
    E(d, (60, 120, 130, 160), (236, 200, 146), False)
    E(d, (150, 40, 232, 122), (214, 166, 104))
    E(d, (198, 86, 254, 126), (236, 200, 146))
    E(d, (232, 88, 254, 106), D)
    E(d, (148, 46, 182, 120), (150, 96, 54))
    eye(d, 200, 74, 7)
    L(d, [(152, 122), (206, 126)], (214, 50, 50), 10)


def coelho(d):
    for x in (84, 140):
        E(d, (x, 2, x + 34, 112), (236, 236, 240))
        E(d, (x + 9, 16, x + 25, 96), (244, 176, 190), False)
    E(d, (50, 130, 206, 246), (236, 236, 240))
    E(d, (70, 60, 186, 170), (236, 236, 240))
    E(d, (90, 170, 166, 236), (252, 252, 252), False)
    eye(d, 104, 110, 8)
    eye(d, 152, 110, 8)
    P(d, [(120, 128), (136, 128), (128, 138)], (236, 120, 140))
    d.arc((108, 130, 128, 150), 0, 160, fill=D, width=4)
    d.arc((128, 130, 148, 150), 20, 180, fill=D, width=4)
    E(d, (60, 220, 110, 248), (236, 236, 240))
    E(d, (146, 220, 196, 248), (236, 236, 240))


def cenoura(d):
    for x0 in (88, 114, 140):
        P(d, [(x0 + 14, 70), (x0, 6), (x0 + 28, 6)], (96, 170, 70))
    P(d, [(76, 78), (180, 78), (140, 226), (128, 250), (116, 226)], (246, 140, 40))
    E(d, (76, 60, 180, 100), (246, 140, 40))
    for y, x0, x1 in ((110, 96, 120), (140, 136, 160), (170, 108, 128), (200, 128, 140)):
        L(d, [(x0, y), (x1, y)], (196, 96, 30), 5)
    P(d, [(92, 84), (108, 84), (116, 170), (104, 150)], (255, 190, 110), False)


def banana(d):
    out, inn = [], []
    for k in range(25):
        a = math.radians(30 + k * 120 / 24)
        out.append((128 + math.cos(a) * 118, 40 + math.sin(a) * 170))
    for k in range(25):
        a = math.radians(150 - k * 120 / 24)
        inn.append((128 + math.cos(a) * 96, 6 + math.sin(a) * 130))
    P(d, out + inn, (250, 216, 70))
    L(d, [(60, 160), (128, 186), (196, 160)], (255, 240, 150), 10)
    L(d, [(46, 150), (128, 196), (210, 150)], (214, 170, 40), 5)
    P(d, [out[0], (240, 60), (252, 70), out[0]], (110, 80, 40))
    R(d, (222, 44, 250, 74), (120, 86, 44), 6)
    E(d, (22, 100, 40, 118), (90, 60, 30))


def tomate(d):
    E(d, (26, 56, 230, 246), (226, 50, 42))
    HL(d, (60, 86, 100, 130), (252, 140, 120))
    pts = []
    for k in range(10):
        a = k * math.pi / 5 - math.pi / 2
        r = 52 if k % 2 == 0 else 20
        pts.append((128 + math.cos(a) * r, 74 + math.sin(a) * r * 0.6))
    P(d, pts, (90, 170, 66))
    R(d, (122, 20, 136, 70), (90, 150, 60), 4)


def regador(d):
    d.arc((60, 40, 170, 150), 180, 360, fill=(60, 120, 70), width=14)
    P(d, [(170, 200), (236, 90), (250, 104), (186, 220)], (90, 160, 90))
    E(d, (226, 70, 254, 116), (80, 150, 80))
    R(d, (40, 92, 186, 236), (90, 170, 96), 22)
    R(d, (56, 110, 80, 220), (150, 210, 140), 8, False)
    L(d, [(40, 130), (186, 130)], (60, 120, 70), 6)


def borboleta(d):
    for side in (-1, 1):
        cx = 128 + side * 56
        E(d, (cx - 54, 30, cx + 54, 136), (246, 140, 40))
        E(d, (cx - 22, 60, cx + 10, 92), (252, 220, 80), False)
        E(d, (cx - 40, 120, cx + 30, 210), (236, 96, 60))
        E(d, (cx - 16, 150, cx + 6, 172), (252, 220, 80), False)
    E(d, (116, 40, 140, 220), (60, 46, 50))
    L(d, [(122, 44), (100, 6)], D, 5)
    L(d, [(134, 44), (156, 6)], D, 5)
    E(d, (92, 0, 106, 14), D)
    E(d, (150, 0, 164, 14), D)


def melancia(d):
    d.chord((10, 10, 246, 246), 0, 180, fill=(60, 130, 60), outline=D, width=OW)
    d.chord((24, 24, 232, 232), 0, 180, fill=(220, 240, 180))
    d.chord((34, 34, 222, 222), 0, 180, fill=(232, 64, 70))
    L(d, [(10, 128), (246, 128)], D, OW)
    for x, y in ((80, 150), (128, 160), (176, 150), (104, 190), (152, 190), (128, 214)):
        E(d, (x - 6, y - 8, x + 6, y + 8), (40, 30, 30), False)


def abacaxi(d):
    for a in (-60, -30, 0, 30, 60):
        rad = math.radians(a - 90)
        tip = (128 + math.cos(rad) * 110, 100 + math.sin(rad) * 100)
        P(d, [(116, 100), tip, (140, 100)], (80, 160, 70))
    body = Image.new("L", (S, S), 0)
    ImageDraw.Draw(body).ellipse((64, 90, 192, 250), fill=255)
    E(d, (64, 90, 192, 250), (240, 176, 50))
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for k in range(-200, 400, 28):
        ld.line([(k, 90), (k + 160, 250)], fill=(176, 116, 30, 255), width=4)
        ld.line([(k + 160, 90), (k, 250)], fill=(176, 116, 30, 255), width=4)
    d._image.paste(lay, (0, 0), Image.composite(lay, Image.new("RGBA", (S, S)), body))
    d.ellipse((64, 90, 192, 250), outline=D, width=OW)


def tartaruga(d):
    legs(d, (56, 160), 176, 226, (150, 196, 96), 30)
    P(d, [(26, 180), (6, 196), (30, 194)], (150, 196, 96))
    L(d, [(200, 170), (226, 150)], D, 30)
    L(d, [(200, 170), (226, 150)], (150, 196, 96), 18)
    E(d, (206, 116, 254, 166), (150, 196, 96))
    eye(d, 234, 136, 6)
    d.arc((222, 140, 246, 158), 20, 150, fill=D, width=3)
    d.chord((24, 50, 222, 250), 180, 360, fill=(70, 140, 70), outline=D, width=OW)
    R(d, (20, 146, 226, 178), (200, 176, 100), 12)
    hexes = [(123, 90), (78, 116), (168, 116), (123, 128)]
    for cx, cy in hexes:
        pts = [(cx + math.cos(math.radians(60 * k)) * 26, cy + math.sin(math.radians(60 * k)) * 18) for k in range(6)]
        P(d, pts, (100, 170, 90), True, 4)


def joaninha(d):
    for y in (100, 150, 196):
        L(d, [(30, y - 10), (226, y + 10)], D, 6)
    L(d, [(108, 40), (90, 4)], D, 5)
    L(d, [(148, 40), (166, 4)], D, 5)
    E(d, (92, 24, 164, 84), (40, 36, 40))
    E(d, (46, 56, 210, 236), (226, 46, 40))
    L(d, [(128, 62), (128, 234)], D, 6)
    for x, y in ((90, 100), (166, 100), (80, 160), (176, 160), (104, 206), (152, 206)):
        E(d, (x - 16, y - 16, x + 16, y + 16), (40, 36, 40), False)
    HL(d, (70, 76, 100, 96), (252, 130, 120))


def espantalho(d):
    R(d, (118, 90, 138, 252), (150, 100, 58))
    R(d, (20, 120, 236, 138), (150, 100, 58))
    for x in (20, 236):
        for k in (-14, 0, 14):
            L(d, [(x, 130), (x + (-20 if x < 128 else 20), 130 + k)], (240, 200, 90), 6)
    P(d, [(60, 112), (196, 112), (184, 210), (72, 210)], (210, 60, 50))
    for x in range(78, 190, 24):
        L(d, [(x, 114), (x - 4, 208)], (150, 36, 34), 5)
    for y in range(130, 210, 24):
        L(d, [(64, y), (192, y)], (150, 36, 34), 5)
    for x in range(80, 180, 12):
        L(d, [(x, 208), (x + 3, 232)], (240, 200, 90), 5)
    E(d, (88, 40, 168, 120), (226, 196, 150))
    E(d, (104, 68, 118, 82), D)
    E(d, (138, 68, 152, 82), D)
    L(d, [(108, 100), (148, 100)], D, 4)
    for x in range(112, 148, 8):
        L(d, [(x, 94), (x, 106)], D, 3)
    E(d, (50, 34, 206, 60), (236, 198, 112))
    R(d, (92, 2, 164, 48), (236, 198, 112), 14)
    L(d, [(94, 38), (162, 38)], (176, 62, 52), 8)


def bicicleta(d):
    for cx in (58, 198):
        d.ellipse((cx - 52, 128, cx + 52, 232), outline=D, width=10)
        d.ellipse((cx - 44, 136, cx + 44, 224), outline=(120, 120, 130), width=3)
        for a in range(0, 180, 45):
            r = math.radians(a)
            L(d, [(cx - math.cos(r) * 44, 180 - math.sin(r) * 44), (cx + math.cos(r) * 44, 180 + math.sin(r) * 44)],
              (160, 160, 170), 3)
    red = (214, 56, 48)
    for seg in (((58, 180), (108, 104)), ((108, 104), (128, 180)), ((58, 180), (128, 180)),
                ((108, 104), (186, 100)), ((128, 180), (186, 100)), ((186, 100), (198, 180))):
        L(d, list(seg), D, 16)
        L(d, list(seg), red, 9)
    L(d, [(186, 100), (180, 70), (206, 64)], D, 8)
    E(d, (84, 88, 132, 106), (50, 46, 54))
    E(d, (116, 168, 140, 192), (120, 120, 130))


WORDS = [
    # (id, palavra, silabas, categoria, sons, func)
    ("pa", "pá", "pá", "objeto", ["/p/ início"], pa),
    ("pao", "pão", "pão", "alimento", ["/p/ início"], pao),
    ("sol", "sol", "sol", "natureza", ["/s/ início", "L final (som de u)"], sol),
    ("flor", "flor", "flor", "natureza", ["encontro /fl/ início", "R final"], flor),
    ("boi", "boi", "boi", "animal", ["/b/ início"], boi),
    ("trem", "trem", "trem", "objeto", ["encontro /tr/ início"], trem),
    ("vaca", "vaca", "va-ca", "animal", ["/v/ início", "/k/ meio"], vaca),
    ("pato", "pato", "pa-to", "animal", ["/p/ início", "/t/ meio"], pato),
    ("porco", "porco", "por-co", "animal", ["/p/ início", "R final de sílaba", "/k/ meio"], porco),
    ("sapo", "sapo", "sa-po", "animal", ["/s/ início", "/p/ meio"], sapo),
    ("rato", "rato", "ra-to", "animal", ["R forte início", "/t/ meio"], rato),
    ("ovo", "ovo", "o-vo", "alimento", ["/v/ meio"], ovo),
    ("uva", "uva", "u-va", "alimento", ["/v/ meio"], uva),
    ("milho", "milho", "mi-lho", "alimento", ["/m/ início", "LH meio"], milho),
    ("balde", "balde", "bal-de", "objeto", ["/b/ início", "L final de sílaba", "/d/ meio"], balde),
    ("cavalo", "cavalo", "ca-va-lo", "animal", ["/k/ início", "/v/ meio", "/l/ meio"], cavalo),
    ("galinha", "galinha", "ga-li-nha", "animal", ["/g/ início", "/l/ meio", "NH meio"], galinha),
    ("cachorro", "cachorro", "ca-chor-ro", "animal", ["/k/ início", "CH meio", "R forte meio"], cachorro),
    ("coelho", "coelho", "co-e-lho", "animal", ["/k/ início", "LH meio"], coelho),
    ("cenoura", "cenoura", "ce-nou-ra", "alimento", ["/s/ início", "/n/ meio", "R fraco meio"], cenoura),
    ("banana", "banana", "ba-na-na", "alimento", ["/b/ início", "/n/ meio"], banana),
    ("tomate", "tomate", "to-ma-te", "alimento", ["/t/ início", "/m/ meio"], tomate),
    ("regador", "regador", "re-ga-dor", "objeto", ["R forte início", "/g/ meio", "/d/ meio", "R final"], regador),
    ("borboleta", "borboleta", "bor-bo-le-ta", "animal", ["/b/ início", "R final de sílaba", "/l/ meio", "/t/ meio"], borboleta),
    ("melancia", "melancia", "me-lan-ci-a", "alimento", ["/m/ início", "/l/ meio", "/s/ meio"], melancia),
    ("abacaxi", "abacaxi", "a-ba-ca-xi", "alimento", ["/b/ meio", "/k/ meio", "X (som de CH) meio"], abacaxi),
    ("tartaruga", "tartaruga", "tar-ta-ru-ga", "animal", ["/t/ início", "R final de sílaba", "R fraco meio", "/g/ meio"], tartaruga),
    ("joaninha", "joaninha", "jo-a-ni-nha", "animal", ["J início", "/n/ meio", "NH meio"], joaninha),
    ("espantalho", "espantalho", "es-pan-ta-lho", "fazenda", ["S final de sílaba", "/p/ meio", "/t/ meio", "LH meio"], espantalho),
    ("bicicleta", "bicicleta", "bi-ci-cle-ta", "objeto", ["/b/ início", "/s/ meio", "encontro /kl/ meio", "/t/ meio"], bicicleta),
]


def build(out_root):
    pal = PZ.load_palette(os.path.join(HERE, "docs", "paleta.json"))
    pal += [(252, 210, 60), (246, 140, 40), (226, 50, 42), (130, 66, 170), (236, 96, 130), (244, 170, 180),
            (166, 166, 178), (246, 244, 236), (100, 182, 80), (80, 150, 220), (40, 36, 40), (214, 166, 104)]
    lib_dir = os.path.join(out_root, "assets", "biblioteca", "lote01")
    src_dir = os.path.join(lib_dir, "originais_256")
    os.makedirs(src_dir, exist_ok=True)
    data, cards = [], []
    for wid, word, syl, cat, sons, fn in WORDS:
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        fn(ImageDraw.Draw(im))
        im.save(os.path.join(src_dir, f"{wid}.png"))
        card = PZ.outline(PZ.quantize(PZ.fit(im, 64, 3), pal))
        icon = PZ.outline(PZ.quantize(PZ.fit(im, 16, 1), pal))
        card.save(os.path.join(lib_dir, f"{wid}_cartao.png"))
        icon.save(os.path.join(lib_dir, f"{wid}_icone.png"))
        n = len(syl.split("-"))
        data.append({"id": f"{wid}-01", "palavra": word, "silabas": syl, "num_silabas": n,
                     "tipo_silabico": {1: "monossílaba", 2: "dissílaba", 3: "trissílaba"}.get(n, "polissílaba"),
                     "categoria": cat, "sons": sons,
                     "cartao": f"arte/assets/biblioteca/lote01/{wid}_cartao.png",
                     "icone": f"arte/assets/biblioteca/lote01/{wid}_icone.png",
                     "origem": "lote01", "aprovado_por": None, "ativo": True})
        cards.append((word, card, icon))
    with open(os.path.join(out_root, "biblioteca_lote01.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    # folha de revisão
    cw, chh = 80, 104
    sheet = Image.new("RGBA", (6 * cw + 8, 5 * chh + 8), (238, 222, 184, 255))
    sd = ImageDraw.Draw(sheet)
    grass = [__import__("world2").grass(i) for i in range(2)]
    for i, (word, card, icon) in enumerate(cards):
        x, y = 4 + (i % 6) * cw, 4 + (i // 6) * chh
        sd.rectangle((x + 2, y + 2, x + cw - 3, y + chh - 3), outline=(150, 110, 70))
        sheet.alpha_composite(card, (x + 8, y + 6))
        for k in range(2):
            sheet.paste(grass[k], (x + 8 + k * 16, y + 74))
        sheet.alpha_composite(icon, (x + 16, y + 74))
        t = w1.small_text(word.upper())
        sheet.alpha_composite(t, (x + (cw - t.width) // 2, y + 92))
    return sheet


if __name__ == "__main__":
    root = os.path.join(HERE, "out", "lote01_tmp")
    sh = build(root)
    scale(sh, 2).save("/tmp/lote01.png")
