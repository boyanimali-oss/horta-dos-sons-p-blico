"""Cidade dos NPCs (etapa 12): fachadas de comércio, chafariz, poste e retratos.
Mesmo estilo de world2 (casa v2). Gera direto em ../assets e atualiza ../manifest.json.
Uso: python3 cidade.py"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from pixlib import add_outline, scale, OUT
import world as w
import world2 as v
from world2 import Px, new, PLANK, BEAM, STONE, CREAM, GLASS, ROOFS, mix

ARTE = os.path.dirname(HERE)
A = os.path.join(ARTE, "assets")
MAN = os.path.join(ARTE, "manifest.json")
manifest = json.load(open(MAN, encoding="utf-8"))


def save(img, rel, **info):
    p = os.path.join(A, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)
    manifest["arquivos"][rel] = {"tamanho": list(img.size), **info}
    return img


STRIPES = {
    "padaria": [(236, 222, 196), (196, 84, 56)],
    "mercado": [(236, 232, 214), (70, 140, 74)],
    "roupas": [(246, 230, 236), (204, 92, 140)],
}
WALL = {
    "padaria": [(178, 128, 90), (222, 176, 130), (240, 206, 160)],   # reboco bege
    "mercado": [(150, 170, 186), (196, 214, 222), (226, 236, 240)],  # reboco azulado
    "roupas": [(196, 150, 176), (236, 196, 212), (250, 224, 232)],   # reboco rosado
}


def plaster(px, x0, y0, x1, y1, pal, seed):
    r = random.Random(seed)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = pal[1]
            if r.random() < 0.06:
                c = pal[0] if r.random() < 0.5 else pal[2]
            px.set(x, y, c)


def striped_awning(px, x0, x1, y, h, cols):
    for yy in range(y, y + h):
        for xx in range(x0, x1 + 1):
            band = ((xx - x0) // 6) % 2
            c = cols[band]
            if yy == y:
                c = mix(c, (255, 255, 255), 0.3)
            if yy >= y + h - 2:
                c = mix(c, (0, 0, 0), 0.25)
            px.set(xx, yy, c)
    # franja ondulada
    for xx in range(x0, x1 + 1):
        band = ((xx - x0) // 6) % 2
        k = (xx - x0) % 6
        if 1 <= k <= 4:
            px.set(xx, y + h, mix(cols[band], (0, 0, 0), 0.25))
        if 2 <= k <= 3:
            px.set(xx, y + h + 1, mix(cols[band], (0, 0, 0), 0.35))
    for xx in range(x0 - 1, x1 + 2):
        px.set(xx, y - 1, OUT[:3])


def shop_window(px, x, y, ww, hh, goods, seed):
    r = random.Random(seed)
    for yy in range(y - 2, y + hh + 2):
        for xx in range(x - 2, x + ww + 2):
            px.set(xx, yy, OUT[:3])
    for yy in range(y - 1, y + hh + 1):
        for xx in range(x - 1, x + ww + 1):
            px.set(xx, yy, BEAM[2])
    for yy in range(y, y + hh):
        for xx in range(x, x + ww):
            px.set(xx, yy, GLASS[1] if yy > y + hh // 2 else GLASS[2])
    # prateleira
    sy = y + hh - 5
    for xx in range(x, x + ww):
        px.set(xx, sy, BEAM[3])
        px.set(xx, sy + 1, BEAM[1])
    goods(px, x, sy, ww, r)
    for k in range(4):
        px.set(x + 2 + k, y + 5 - k, GLASS[3])
    mx = x + ww // 2
    for yy in range(y, y + hh):
        px.set(mx, yy, BEAM[2])
    # peitoril
    for xx in range(x - 3, x + ww + 3):
        px.set(xx, y + hh + 1, CREAM[2])
        px.set(xx, y + hh + 2, CREAM[0])
        px.set(xx, y + hh + 3, OUT[:3])


def goods_pao(px, x, sy, ww, r):
    for gx in range(x + 2, x + ww - 4, 6):
        if gx in range(x + ww // 2 - 3, x + ww // 2 + 2):
            continue
        for dx in range(5):
            for dy in range(3):
                c = (214, 150, 70) if dy else (240, 196, 110)
                if dx in (0, 4) and dy == 0:
                    continue
                px.set(gx + dx, sy - 3 + dy, c)
        px.set(gx + 1, sy - 2, (170, 104, 44))
        px.set(gx + 3, sy - 2, (170, 104, 44))


def goods_fruta(px, x, sy, ww, r):
    cols = [(220, 60, 50), (250, 170, 40), (110, 180, 60), (250, 220, 70)]
    for gx in range(x + 1, x + ww - 2, 3):
        if gx in range(x + ww // 2 - 2, x + ww // 2 + 1):
            continue
        c = cols[r.randrange(4)]
        for dx in range(3):
            for dy in range(2):
                px.set(gx + dx, sy - 2 + dy, c if dy else mix(c, (255, 255, 255), 0.3))


def goods_roupa(px, x, sy, ww, r):
    cols = [(220, 80, 120), (80, 130, 210), (250, 200, 70), (120, 190, 110)]
    # cabideiro
    for xx in range(x + 1, x + ww - 1):
        px.set(xx, sy - 11, (120, 120, 130))
    for i, gx in enumerate(range(x + 2, x + ww - 6, 7)):
        if gx in range(x + ww // 2 - 6, x + ww // 2 + 1):
            continue
        c = cols[i % 4]
        px.set(gx + 2, sy - 10, (120, 120, 130))
        for dy in range(8):
            wdt = 5 if dy > 1 else 3
            for dx in range(wdt):
                xx = gx + (5 - wdt) // 2 + dx
                px.set(xx, sy - 9 + dy, c if dx else mix(c, (255, 255, 255), 0.3))


def sign_board(px, x0, x1, y, text, bg, fg):
    tim = w.small_text(text, fg)
    h = tim.height + 4
    for yy in range(y, y + h):
        for xx in range(x0, x1 + 1):
            c = bg
            if yy == y or xx == x0:
                c = mix(bg, (255, 255, 255), 0.3)
            if yy == y + h - 1 or xx == x1:
                c = mix(bg, (0, 0, 0), 0.3)
            px.set(xx, yy, c)
    for xx in range(x0 - 1, x1 + 2):
        px.set(xx, y - 1, OUT[:3])
        px.set(xx, y + h, OUT[:3])
    for yy in range(y - 1, y + h + 1):
        px.set(x0 - 1, yy, OUT[:3])
        px.set(x1 + 1, yy, OUT[:3])
    tx = (x0 + x1 + 1 - tim.width) // 2
    px.im.alpha_composite(tim, (tx, y + 2))
    return h


def shop(kind, text, roof_color, door_color, goods, seed):
    W, H = 112, 100
    x0, x1, eave, wb = 8, 103, 40, 86
    im = new(W, H)
    px = Px(im)
    pal = ROOFS[roof_color]
    plaster(px, x0, eave, x1, wb, WALL[kind], seed)
    v.beam(px, x0, eave, wb)
    v.beam(px, x1 - 3, eave, wb)
    for x in range(x0, x1 + 1):
        for k, a in ((0, 0.55), (1, 0.4), (2, 0.25)):
            px.set(x, eave + k, mix(px.get(x, eave + k), (60, 30, 20), a))
    v.stones(px, x0 - 2, wb + 1, x1 + 2, wb + 7, seed + 2)
    v.roof(px, 6, eave - 1, x0 + 14, x1 - 14, x0 - 6, x1 + 6, pal, seed)
    # placa sobre o telhado/fachada
    tw = w.small_text(text).width
    half = max(28, tw // 2 + 6)
    sign_board(px, 56 - half, 55 + half, 16, text, (98, 60, 34), (250, 232, 180))
    # vitrine à esquerda e à direita da porta
    door_x = 56
    shop_window(px, 16, 58, 26, 18, goods, seed)
    shop_window(px, 70, 58, 26, 18, goods, seed + 1)
    # toldo listrado
    striped_awning(px, 12, 99, 45, 8, STRIPES[kind])
    v.door(px, door_x - 8, wb - 25, 16, 26, door_color)
    v.steps(px, door_x, wb + 2, 20)
    add_outline(im)
    sh = new(W, H)
    ImageDraw.Draw(sh).ellipse((x0 - 8, H - 12, x1 + 8, H - 2), fill=(20, 30, 10, 60))
    sh.alpha_composite(im)
    return sh, door_x


def fountain():
    im = new(48, 40)
    px = Px(im)
    cx = 24
    # bacia (elipse de pedra)
    for y in range(20, 38):
        for x in range(2, 46):
            d = ((x - cx) / 22) ** 2 + ((y - 29) / 8.5) ** 2
            if d <= 1:
                inner = ((x - cx) / 18) ** 2 + ((y - 27) / 5.5) ** 2
                if inner <= 1:
                    t = (y - 22) / 10
                    c = v.W_[2] if t > 0.4 else v.W_[3]
                    if (x + y * 3) % 11 == 0:
                        c = v.W_[4]
                else:
                    c = STONE[3] if y < 29 else STONE[1] if y > 33 else STONE[2]
                    if y >= 35:
                        c = STONE[0]
                px.set(x, y, c)
    # coluna
    for y in range(10, 28):
        for x in range(cx - 2, cx + 3):
            px.set(x, y, STONE[3] if x == cx - 2 else STONE[1] if x == cx + 2 else STONE[2])
    # prato de cima
    for y in range(9, 14):
        for x in range(cx - 9, cx + 10):
            if ((x - cx) / 9.5) ** 2 + ((y - 11) / 2.6) ** 2 <= 1:
                px.set(x, y, v.W_[3] if y < 11 else STONE[2])
    # jatos d'água
    for k, (dx, top) in enumerate(((0, 1), (-5, 5), (5, 5))):
        for y in range(top, 10):
            px.set(cx + dx, y, v.W_[4] if y % 3 else v.W_[3])
    for dx in (-10, -9, 9, 10):
        for y in range(12, 22):
            if (y + dx) % 3:
                px.set(cx + dx + (y - 12) // 4 * (1 if dx > 0 else -1), y, v.W_[4])
    add_outline(im)
    return im


def lamp_post():
    im = new(12, 40)
    px = Px(im)
    for y in range(10, 37):
        px.set(5, y, (60, 56, 64))
        px.set(6, y, (90, 86, 96))
    for y in range(36, 39):
        for x in range(3, 9):
            px.set(x, y, (60, 56, 64))
    for y in range(2, 11):
        for x in range(2, 10):
            c = (252, 226, 120) if 2 < x < 9 and 3 < y < 10 else (60, 56, 64)
            if y in (2, 3) and x in (2, 9):
                continue
            px.set(x, y, c)
    px.set(5, 1, (60, 56, 64))
    px.set(6, 1, (60, 56, 64))
    add_outline(im)
    return im


def bench():
    im = new(32, 20)
    px = Px(im)
    for y in (4, 5, 6, 9, 10, 11):
        for x in range(1, 31):
            px.set(x, y, PLANK[3] if y in (4, 9) else PLANK[1] if y in (6, 11) else PLANK[2])
    for x in (3, 27):
        for y in range(4, 19):
            px.set(x, y, BEAM[1])
            px.set(x + 1, y, BEAM[2])
    add_outline(im)
    return im


def flower_bed(seed=7):
    im = new(32, 16)
    px = Px(im)
    r = random.Random(seed)
    for y in range(6, 15):
        for x in range(1, 31):
            c = STONE[2] if y in (6, 14) or x in (1, 30) else (98, 62, 38)
            px.set(x, y, c)
    fl = [(236, 84, 110), (250, 210, 70), (248, 246, 240), (170, 110, 220)]
    for x in range(3, 29, 3):
        c = fl[r.randrange(4)]
        px.set(x, 9, (70, 142, 62))
        px.set(x + 1, 10, (46, 104, 52))
        px.set(x, 7, c)
        px.set(x + 1, 7, c)
        px.set(x, 8, c)
        px.set(x + 1, 8, (255, 255, 220))
    add_outline(im)
    return im


lojas = {
    "loja_padaria": ("padaria", "PADARIA", "vermelho", "madeira", goods_pao, 11),
    "loja_mercado": ("mercado", "MERCADO", "verde", "madeira", goods_fruta, 21),
    "loja_roupas": ("roupas", "LOJA DE ROUPAS", "azul", "vermelho", goods_roupa, 31),
}
for nome, (kind, txt, rc, dc, gd, sd) in lojas.items():
    img, dx = shop(kind, txt, rc, dc, gd, sd)
    save(img, f"objetos/cidade/{nome}.png", tipo="objeto", porta_x=dx, porta_largura=16,
         obs="fachada de comércio; porta no x indicado (centro)")
save(fountain(), "objetos/cidade/chafariz.png", tipo="objeto")
save(lamp_post(), "objetos/cidade/poste.png", tipo="objeto")
save(bench(), "objetos/cidade/banco.png", tipo="objeto")
save(flower_bed(), "objetos/cidade/canteiro.png", tipo="objeto")

# retratos dos NPCs (mesma receita de build.py)
def head(sheet, top):
    return sheet.crop((0, 0, 16, 32)).crop((0, top, 16, top + 16))


def portrait(img16, k=3, size=56):
    p = w.panel(size, size, (196, 226, 240))
    face = scale(img16, k)
    p.alpha_composite(face, ((size - face.width) // 2, size - face.height - 4))
    return p


for npc, top in (("seu_ze", 2), ("dona_rosa", 1), ("padeiro", 1)):
    sheet = Image.open(os.path.join(A, "personagens", "npcs", f"{npc}.png")).convert("RGBA")
    save(portrait(head(sheet, top)), f"ui/retrato_{npc}.png", tipo="retrato")

json.dump(manifest, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
