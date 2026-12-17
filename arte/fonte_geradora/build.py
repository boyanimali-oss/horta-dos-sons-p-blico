"""Gera todo o pacote de arte em ./out (assets + mockups + manifest)."""
import json
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
from pixlib import scale, rgba, OUT, mirror
import characters as ch
import world as w
import sign as sg

ROOT = os.path.join(os.path.dirname(__file__), "out", "A_Fazenda_dos_Fonemas_arte")
A = os.path.join(ROOT, "assets")
M = os.path.join(ROOT, "mockups")
manifest = {"escala_base": "1 pixel de arte = 1 unidade; renderizar com nearest-neighbor, zoom inteiro (x3 ou x4)",
            "tile": 16, "resolucao_base": [320, 180], "arquivos": {}}


def save(img, rel, **info):
    p = os.path.join(A, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)
    manifest["arquivos"][rel] = {"tamanho": list(img.size), **info}
    return img


if os.path.exists(ROOT):
    shutil.rmtree(ROOT)
os.makedirs(M)

# ------------------------------------------------------------- PERSONAGENS
SHEET_INFO = dict(quadro=[16, 32], colunas=4, linhas=4,
                  linhas_ordem=["baixo", "esquerda", "direita", "cima"],
                  colunas_ordem=["parado", "passo_A", "parado", "passo_B"],
                  ancora_pes=[8, 30], fps_caminhada=8)
kid_sheets = {}
for name, opt in ch.kid_variants():
    img = ch.kid_sheet(**opt)
    kid_sheets[name] = img
    save(img, f"personagens/jogador/{name}.png", tipo="spritesheet", **SHEET_INFO, opcoes=opt)
adult_sheets = {}
for name in ch.ADULTS:
    img = ch.adult_sheet(name)
    adult_sheets[name] = img
    save(img, f"personagens/npcs/{name}.png", tipo="spritesheet", **SHEET_INFO)


def frame(sheet, row=0, col=0):
    return sheet.crop((col * 16, row * 32, col * 16 + 16, row * 32 + 32))


def head_crop(sheet, top, h=16):
    return frame(sheet).crop((0, top, 16, top + h))


# retratos (diálogo e seleção)
def portrait(img16, k=3, size=56):
    p = w.panel(size, size, (196, 226, 240))
    face = scale(img16, k)
    p.alpha_composite(face, ((size - face.width) // 2, size - face.height - 4))
    return p

port_david = save(portrait(head_crop(adult_sheets["tio_david"], 2)), "ui/retrato_tio_david.png", tipo="retrato")
port_pai = save(portrait(head_crop(adult_sheets["pai"], 0)), "ui/retrato_pai.png", tipo="retrato")
port_boy = save(portrait(head_crop(kid_sheets["menino_vermelha_jeans_semchapeu"], 5)), "ui/retrato_menino.png", tipo="retrato")
port_girl = save(portrait(head_crop(kid_sheets["menina_rosa_saia_semchapeu"], 5)), "ui/retrato_menina.png", tipo="retrato")

# ------------------------------------------------------------- TILES
for i in range(3):
    save(w.grass_tile(i * 7 + 1), f"tiles/grama_{i + 1}.png", tipo="tile")
for i in range(2):
    save(w.grass_tile(30 + i, flowers=2), f"tiles/grama_flores_{i + 1}.png", tipo="tile")
save(w.dirt_tile(4), "tiles/terra.png", tipo="tile")
save(w.soil_tile(), "tiles/solo_arado.png", tipo="tile", obs="área onde o jogador pode plantar")
save(w.soil_tile(True), "tiles/solo_arado_molhado.png", tipo="tile")
save(w.bridge_tile(), "tiles/ponte.png", tipo="tile", obs="atravessa rio vertical; colisão liberada")
water_frames, at_names = w.water_sheets()
for i, f in enumerate(water_frames):
    save(f, f"tiles/agua_autotile_quadro{i + 1}.png", tipo="autotile_4x4", nomes=at_names,
         obs="alternar quadro 1 e 2 a cada 500 ms; nomes indicam de que lado fica a grama")
path_sh, _ = w.path_sheet()
save(path_sh, "tiles/caminho_autotile.png", tipo="autotile_4x4", nomes=at_names)
for s in (1, 2, 3):
    save(w.sprout(s), f"tiles/broto_estagio{s}.png", tipo="planta")

# ------------------------------------------------------------- OBJETOS
save(w.house(), "objetos/casa_fazenda.png", tipo="objeto", colisao="retângulo inferior 64x30 (x 8-72, y 44-76)",
     porta=[40, 74])
save(w.tree(), "objetos/arvore.png", tipo="objeto", ancora=[16, 44], colisao="tronco 8x6 na base")
for f in w.FRUITS:
    save(w.tree(f), f"objetos/arvore_{f}.png", tipo="objeto", ancora=[16, 44], colisao="tronco 8x6 na base")
save(w.bush(), "objetos/arbusto.png", tipo="objeto")
save(w.bush(berries=True), "objetos/arbusto_frutinhas.png", tipo="objeto")
save(w.rock(), "objetos/pedra.png", tipo="objeto")
for k, v in w.fence_pieces().items():
    save(v, f"objetos/{k}.png", tipo="objeto")
save(w.gate(False), "objetos/porteira_fechada.png", tipo="objeto", obs="ocupa 2 tiles; saída para o corredor")
save(w.gate(True), "objetos/porteira_aberta.png", tipo="objeto")
save(w.mailbox(False), "objetos/caixa_correio.png", tipo="objeto", ancora=[8, 29])
save(w.mailbox(True), "objetos/caixa_correio_com_carta.png", tipo="objeto", ancora=[8, 29])
save(w.sign(), "objetos/placa.png", tipo="objeto")
save(w.bus(False), "objetos/onibus.png", tipo="objeto", obs="virado para a direita; espelhar para a esquerda")
save(w.bus(True), "objetos/onibus_porta_aberta.png", tipo="objeto")

# ------------------------------------------------------------- ITENS
for n in w.ITEM_NAMES:
    save(w.item(n), f"itens/{n}.png", tipo="item_coletavel", palavra=w.ITEM_LABELS[n])
save(w.sparkle_sheet(), "itens/brilho_4quadros.png", tipo="animacao", quadro=[16, 16], quadros=4,
     obs="desenhar sobre o item no chão para indicar que pode ser pego")

# ------------------------------------------------------------- UI
save(w.panel(), "ui/painel_9slice.png", tipo="9slice", borda=8)
save(w.slot(False), "ui/slot_bolsa.png", tipo="ui")
save(w.slot(True), "ui/slot_bolsa_selecionado.png", tipo="ui")
save(w.coin_frames(), "ui/moeda_4quadros.png", tipo="animacao", quadro=[16, 16], quadros=4, fps=8)
save(w.key_icon(30), "ui/tecla_espaco.png", tipo="ui", obs="escrever ESPAÇO por cima")
save(w.key_icon(22), "ui/tecla_enter.png", tipo="ui", obs="escrever ENTER por cima")
save(w.arrow(True), "ui/seta_direita.png", tipo="ui")
save(w.arrow(False), "ui/seta_esquerda.png", tipo="ui")
for name, c in ch.SHIRTS.items():
    save(w.swatch(c), f"ui/cor_{name}.png", tipo="botao_cor", cor="#%02x%02x%02x" % c)
    save(w.swatch(c, True), f"ui/cor_{name}_selecionada.png", tipo="botao_cor")
save(w.map_pin(), "ui/pino_mapa_jogador.png", tipo="ui", obs="marca a cidade de cada criança no mapa do Brasil")
save(w.map_pin((60, 120, 210)), "ui/pino_mapa_voce.png", tipo="ui", obs="a cidade do próprio jogador")
save(w.city_icon(), "ui/icone_cidade_npcs.png", tipo="ui")
save(w.star(True), "ui/estrela_cheia.png", tipo="ui", obs="contador de repetições DTTC (10 estrelas)")
save(w.star(False), "ui/estrela_vazia.png", tipo="ui")
save(w.funny_icon(), "ui/icone_modo_engracado.png", tipo="ui", obs="indica as 10 repetições 'de forma engraçada'")
logo = save(sg.portal_with_board(), "ui/logo_placa_completa.png", tipo="logo",
            obs="portal de madeira + placa pendurada, já montados")
save(sg.board(), "ui/placa_titulo.png", tipo="logo", obs="só a placa, para animar descendo pelas correntes e balançando")
save(sg.portal(), "ui/portal_entrada.png", tipo="logo", obs="postes + viga; a placa fica centralizada, topo em y=26")
save(sg.chains(16), "ui/corrente.png", tipo="ui", obs="repetir na vertical para pendurar a placa")
save(w.logo(), "ui/logo_texto_simples.png", tipo="logo")
fs, fmeta = w.font_sheet()
save(fs, "fonte/fonte_5x7.png", tipo="fonte_bitmap", celula=[6, 10], glifos=fmeta,
     obs="só maiúsculas: títulos, botões e números. Textos longos: usar fonte Pixelify Sans")


# ------------------------------------------------------------- MOCKUPS
def text(img, s, xy, color=(60, 40, 24), outline=None, center=False):
    t = w.small_text(s, color, outline)
    x, y = xy
    if center:
        x -= t.width // 2
    img.alpha_composite(t, (x, y))
    return t


def grass_canvas(cols, rows, seed=0):
    r = random.Random(seed)
    im = w.new(cols * 16, rows * 16)
    tiles = [w.grass_tile(i * 7 + 1) for i in range(3)] + [w.grass_tile(30, 2), w.grass_tile(31, 2)]
    for y in range(rows):
        for x in range(cols):
            k = r.random()
            t = tiles[3 + (x + y) % 2] if k < 0.06 else tiles[int(k * 100) % 3]
            im.paste(t, (x * 16, y * 16))
    return im


def autotile_layer(im, cells, sheet_img, names):
    s = set(cells)
    for (x, y) in cells:
        n, so, we, e = (x, y - 1) not in s, (x, y + 1) not in s, (x - 1, y) not in s, (x + 1, y) not in s
        key = None
        table = {(1, 0, 1, 0): "nw", (1, 0, 0, 0): "n", (1, 0, 0, 1): "ne", (0, 0, 1, 0): "w", (0, 0, 0, 0): "c",
                 (0, 0, 0, 1): "e", (0, 1, 1, 0): "sw", (0, 1, 0, 0): "s", (0, 1, 0, 1): "se", (1, 1, 1, 1): "single",
                 (1, 1, 0, 0): "ns", (0, 0, 1, 1): "we"}
        key = table.get((int(n), int(so), int(we), int(e)), "c")
        if key == "c":
            for nm, dx, dy in (("inner_nw", -1, -1), ("inner_ne", 1, -1), ("inner_sw", -1, 1), ("inner_se", 1, 1)):
                if (x + dx, y + dy) not in s:
                    key = nm
                    break
        sx, sy = names[key]
        im.paste(sheet_img.crop((sx, sy, sx + 16, sy + 16)), (x * 16, y * 16))


def draw_sorted(im, sprites):
    """sprites: (img, x, y_base) — desenha em ordem de profundidade (y da base)."""
    for img, x, yb in sorted(sprites, key=lambda s: s[2]):
        im.alpha_composite(img, (int(x), int(yb - img.height)))


def hud(view, coins="1250", items=("maca", "banana", None, None, None), sel=0):
    # moedas: canto superior direito
    pw = w.nine_slice(w.panel(), 62, 20)
    view.alpha_composite(pw, (view.width - 66, 4))
    view.alpha_composite(w.coin_frames().crop((0, 0, 16, 16)), (view.width - 63, 6))
    text(view, coins, (view.width - 44, 9), (60, 40, 24))
    # bolsa: 5 slots no centro inferior
    n = 5
    total = n * 22 + (n - 1) * 2
    x0 = (view.width - total) // 2
    y0 = view.height - 26
    for i in range(n):
        view.alpha_composite(w.slot(i == sel), (x0 + i * 24, y0))
        if items[i]:
            view.alpha_composite(w.item(items[i]), (x0 + i * 24 + 3, y0 + 3))


def save_mock(img, name, k=3):
    img.save(os.path.join(M, f"{name}_base.png"))
    scale(img, k).save(os.path.join(M, f"{name}_x{k}.png"))


# 1) TELA DE TÍTULO -------------------------------------------------
def title_bg(with_sign=False):
    im = w.new(320, 180)
    d = ImageDraw.Draw(im)
    top, bot = (110, 182, 236), (206, 234, 250)
    for y in range(0, 130, 6):
        t = y / 130
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        d.rectangle((0, y, 319, y + 5), fill=rgba(c))
    for cx, cy, s in ((40, 20, 1.0), (285, 14, 1.2), (160, 6, 0.7)):
        cl = w.blob(int(48 * s), int(20 * s), [(int(14 * s), int(12 * s), int(9 * s)), (int(26 * s), int(9 * s), int(11 * s)),
                                              (int(36 * s), int(12 * s), int(8 * s))],
                    ((250, 252, 255), (214, 230, 244), (255, 255, 255)), texture=False)
        im.alpha_composite(cl, (cx - cl.width // 2, cy))
    d.ellipse((-60, 96, 180, 210), fill=rgba((92, 156, 84)))
    d.ellipse((120, 90, 400, 220), fill=rgba((84, 146, 76)))
    im.alpha_composite(grass_canvas(20, 5, 3), (0, 126))
    autotile_layer_offset = w.new(320, 64)
    autotile_layer(autotile_layer_offset, [(x, y) for x in (9, 10) for y in range(4)], path_sh, at_names)
    im.alpha_composite(autotile_layer_offset.crop((0, 0, 320, 54)), (0, 126))
    draw_sorted(im, [(w.house(), 120, 126), (w.tree("laranjeira"), 70, 128), (w.tree(), 206, 126),
                     (w.mailbox(True), 196, 128)])
    fence = w.fence_pieces()["cerca_horizontal"]
    for x in range(0, 320, 16):
        if not 36 <= x < 284:
            im.alpha_composite(fence, (x, 124))
    draw_sorted(im, [(w.tree("macieira"), -8, 150), (w.tree("mangueira"), 296, 152)])
    for x, yb, n in ((40, 172, 1), (250, 170, 2), (90, 176, 3), (210, 178, 1)):
        im.alpha_composite(w.sprout(n), (x, yb - 16))
    if with_sign:
        p = sg.portal_with_board(150)
        im.alpha_composite(p, ((320 - p.width) // 2, 140 - p.height + 12))
    return im

tb = title_bg()
save(tb, "telas/titulo_fundo.png", tipo="fundo", obs="tela de abertura sem a placa e sem textos")
tm = title_bg(True)
t = w.small_text("APERTE ENTER PARA COMEÇAR", (255, 255, 255), (43, 29, 20))
tm.alpha_composite(t, ((320 - t.width) // 2, 163))
save_mock(tm, "01_tela_titulo")

# 2) HISTÓRIA (3 quadros) --------------------------------------------
def story_box(im):
    box = w.nine_slice(w.panel(), 300, 40)
    im.alpha_composite(box, (10, 136))


def story1():
    im = grass_canvas(20, 12, 5)
    draw_sorted(im, [(w.house(), 20, 92), (w.tree("mangueira"), 250, 80), (w.bush(), 120, 88),
                     (mirror(frame(adult_sheets["pai"], 2)), 150, 122),
                     (frame(kid_sheets["menino_azul_short_semchapeu"], 2, 1), 196, 126),
                     (w.item("bola"), 222, 128)])
    story_box(im)
    text(im, "VOCÊ É UMA CRIANÇA MUITO DIVERTIDA...", (20, 146))
    return im


def story2():
    im = grass_canvas(20, 12, 8)
    draw_sorted(im, [(w.house(), 20, 92), (w.mailbox(True), 108, 96),
                     (frame(adult_sheets["pai"], 2), 132, 122),
                     (frame(kid_sheets["menina_vestido-rosa_semchapeu"], 1), 172, 122)])
    k = w.item("chave")
    im.alpha_composite(k, (152, 100))
    im.alpha_composite(w.sparkle_sheet().crop((32, 0, 48, 16)), (158, 92))
    story_box(im)
    text(im, "SEU PAI TE DEU DE PRESENTE UMA FAZENDA!", (20, 146))
    return im


def story3():
    im = grass_canvas(20, 12, 11)
    road = [(x, y) for x in range(20) for y in (6, 7)]
    autotile_layer(im, road, path_sh, at_names)
    fence = w.fence_pieces()["cerca_horizontal"]
    for x in range(0, 320, 16):
        im.alpha_composite(fence, (x, 64))
    draw_sorted(im, [(w.bus(True), 150, 124), (frame(kid_sheets["menino_verde_jeans_chapeu"], 0), 232, 126),
                     (w.tree("macieira"), 30, 66), (w.tree(), 270, 66)])
    story_box(im)
    text(im, "E LÁ VAI VOCÊ PARA A FAZENDA DOS FONEMAS!", (20, 146))
    return im

save_mock(story1(), "02a_historia_quadro1")
save_mock(story2(), "02b_historia_quadro2")
save_mock(story3(), "02c_historia_quadro3")

# 3) SELEÇÃO DE PERSONAGEM -------------------------------------------
def selection():
    im = w.new(320, 180, (122, 176, 90))
    g = grass_canvas(20, 12, 2)
    im.alpha_composite(g)
    im.alpha_composite(w.nine_slice(w.panel(), 308, 168), (6, 6))
    text(im, "ESCOLHA SEU FAZENDEIRO", (160, 14), (120, 60, 30), center=True)
    # cards menino/menina
    for i, (port, sel) in enumerate(((port_boy, True), (port_girl, False))):
        x = 18 + i * 62
        im.alpha_composite(port, (x, 30))
        if sel:
            d = ImageDraw.Draw(im)
            d.rectangle((x - 2, 28, x + 57, 87), outline=rgba((255, 220, 80)))
            d.rectangle((x - 1, 29, x + 56, 86), outline=rgba((255, 246, 180)))
    # prévia grande
    prev = scale(frame(kid_sheets["menino_azul_jeans_chapeu"]), 3)
    im.alpha_composite(prev, (136, 22))
    im.alpha_composite(w.arrow(False), (130, 116))
    im.alpha_composite(w.arrow(True), (178, 116))
    # cores de camisa
    text(im, "CAMISA", (18, 96))
    for i, (nm, c) in enumerate(list(ch.SHIRTS.items())[:3]):
        im.alpha_composite(w.swatch(c, nm == "azul"), (18 + i * 18, 106))
    text(im, "ROUPA", (18, 126))
    opts = ["menino_azul_jeans_semchapeu", "menino_azul_short_semchapeu"]
    for i, o in enumerate(opts):
        s = w.slot(i == 0)
        im.alpha_composite(s, (18 + i * 26, 135))
        im.alpha_composite(frame(kid_sheets[o]).crop((0, 16, 16, 32)), (21 + i * 26, 138))
    text(im, "CHAPÉU", (80, 126))
    for i, o in enumerate(["menino_azul_jeans_chapeu", "menino_azul_jeans_semchapeu"]):
        s = w.slot(i == 0)
        im.alpha_composite(s, (80 + i * 26, 135))
        im.alpha_composite(frame(kid_sheets[o]).crop((0, 4, 16, 20)), (83 + i * 26, 138))
    # campos
    d = ImageDraw.Draw(im)
    for i, lbl in enumerate(("NOME", "IDADE", "ESTADO", "CIDADE")):
        y = 30 + i * 28
        text(im, lbl, (204, y))
        d.rectangle((204, y + 9, 302, y + 21), fill=rgba((255, 248, 226)), outline=rgba((124, 76, 40)))
        if lbl in ("ESTADO", "CIDADE"):
            d.polygon([(292, y + 13), (298, y + 13), (295, y + 17)], fill=rgba((124, 76, 40)))
    text(im, "LUCAS", (207, 42))
    text(im, "7", (207, 70))
    text(im, "MG", (207, 98))
    text(im, "BELO HORIZONTE", (207, 126))
    btn = w.nine_slice(w.panel(24, 24, (120, 190, 90)), 70, 20)
    im.alpha_composite(btn, (232, 148))
    text(im, "PRONTO!", (267, 155), (255, 255, 255), (43, 29, 20), center=True)
    return im

save_mock(selection(), "03_selecao_personagem")

# 4) MAPA DA FAZENDA (30x20 tiles) -----------------------------------
COLS, ROWS = 30, 20
farm = grass_canvas(COLS, ROWS, 1)
river = [(x, y) for x in (24, 25, 26) for y in range(ROWS)]
pond = [(x, y) for x in range(2, 6) for y in range(11, 14)]
autotile_layer(farm, river + pond, water_frames[0], at_names)
farm_path = [(x, y) for x in (13, 14) for y in range(6, 19)] + [(x, y) for x in range(5, 13) for y in (6, 7)]
autotile_layer(farm, farm_path, path_sh, at_names)
for y in range(ROWS):
    pass
bridge = w.bridge_tile()
for x in (24, 25, 26):
    farm.paste(bridge, (x * 16, 9 * 16))
soil = w.soil_tile()
plots = [(x, y) for x in range(16, 22) for y in range(9, 13)]
for x, y in plots:
    farm.paste(soil, (x * 16, y * 16))
spr = []
for i, (x, y) in enumerate(plots[:9]):
    spr.append((w.sprout(1 + i % 3), x * 16, y * 16 + 16))
fence = w.fence_pieces()
for x in range(COLS):
    if x in (13, 14) or x in (24, 25, 26):
        continue
    spr.append((fence["cerca_horizontal"], x * 16, 19 * 16 + 14))
spr.append((w.gate(False), 13 * 16, 19 * 16 + 14))
for y in range(1, 19):
    spr.append((fence["cerca_vertical"], 0, y * 16 + 16))
    spr.append((fence["cerca_vertical"], 29 * 16, y * 16 + 16))
spr += [
    (w.house(), 3 * 16, 6 * 16 - 2),
    (w.mailbox(True), 10 * 16, 6 * 16 + 4),
    (w.sign(), 15 * 16, 17 * 16),
    (w.tree(), 1 * 16, 3 * 16), (w.tree("macieira"), 9 * 16, 3 * 16 + 8), (w.tree(), 18 * 16, 3 * 16),
    (w.tree("laranjeira"), 21 * 16, 5 * 16), (w.tree(), 27 * 16, 4 * 16), (w.tree("mangueira"), 27 * 16, 13 * 16),
    (w.tree(), 1 * 16, 18 * 16), (w.tree("macieira"), 7 * 16, 18 * 16), (w.tree(), 21 * 16, 18 * 16),
    (w.bush(), 7 * 16, 10 * 16), (w.bush(berries=True), 22 * 16, 15 * 16), (w.rock(), 11 * 16, 15 * 16),
    (w.rock(), 28 * 16, 9 * 16), (w.bush(), 16 * 16, 6 * 16),
    (frame(adult_sheets["tio_david"]), 15 * 16, 8 * 16 + 14),
    (frame(kid_sheets["menina_verde_saia_chapeu"], 2), 12 * 16, 13 * 16 + 14),
]
sp = w.sparkle_sheet().crop((32, 0, 48, 16))
for n, (x, y) in zip(("maca", "banana", "uva", "cenoura", "milho"), ((6, 9), (19, 14), (28, 16), (9, 16), (22, 8))):
    spr.append((w.item(n), x * 16, y * 16 + 16))
    spr.append((sp, x * 16 + 6, y * 16 + 8))
draw_sorted(farm, spr)
save_mock(farm, "04_mapa_fazenda_completo", 2)

# viewport com HUD
view = farm.crop((96, 64, 96 + 320, 64 + 180))
hud(view)
save_mock(view, "05_fazenda_com_interface")

# 5) DIÁLOGO COM TIO DAVID -------------------------------------------
dlg = farm.crop((96, 64, 96 + 320, 64 + 180))
hud(dlg)
box = w.nine_slice(w.panel(), 300, 62)
dlg.alpha_composite(box, (10, 92))
dlg.alpha_composite(port_david, (16, 95))
tag = w.nine_slice(w.panel(24, 24, (250, 214, 110)), 62, 18)
dlg.alpha_composite(tag, (16, 80))
text(dlg, "TIO DAVID", (47, 85), (90, 40, 20), center=True)
text(dlg, "OI! QUAL SOM VAMOS TREINAR HOJE?", (78, 102))
for i, ph in enumerate(("/R/", "/L/", "/S/", "/CH/", "/LH/")):
    b = w.nine_slice(w.panel(24, 24, (255, 248, 226) if i else (255, 226, 120)), 36, 18)
    dlg.alpha_composite(b, (78 + i * 40, 118))
    text(dlg, ph, (96 + i * 40, 124), center=True)
save_mock(dlg, "06_dialogo_tio_david")

# 6) TREINO DTTC -------------------------------------------------------
dt = farm.crop((96, 64, 96 + 320, 64 + 180))
hud(dt, items=("maca", "banana", "uva", "cenoura", "milho"))
dt.alpha_composite(w.nine_slice(w.panel(), 300, 62), (10, 92))
dt.alpha_composite(port_david, (16, 95))
dt.alpha_composite(tag, (16, 80))
text(dt, "TIO DAVID", (47, 85), (90, 40, 20), center=True)
big = scale(w.item("maca"), 2)
dt.alpha_composite(big, (78, 100))
text(dt, "FALE: MAÇÃ", (116, 104))
text(dt, "AGORA DE UM JEITO ENGRAÇADO!", (116, 116))
for i in range(10):
    dt.alpha_composite(w.star(i < 6), (116 + i * 11, 130))
dt.alpha_composite(w.funny_icon(), (232, 128))
text(dt, "6/10", (248, 132))
save_mock(dt, "07_treino_dttc")

# 7) CORREDOR DE ÁRVORES FRUTÍFERAS -----------------------------------
cor = grass_canvas(20, 12, 9)
autotile_layer(cor, [(x, y) for x in range(20) for y in (5, 6)], path_sh, at_names)
spr = []
kinds = ["macieira", "laranjeira", "mangueira"]
for i, x in enumerate(range(-8, 320, 30)):
    spr.append((w.tree(kinds[i % 3], seed=i), x, 76 + (i % 2) * 4))
    spr.append((w.tree(kinds[(i + 1) % 3], seed=i + 20), x + 12, 166 - (i % 2) * 4))
for x in range(4, 320, 52):
    spr.append((w.bush(seed=x), x + 18, 130))
spr.append((frame(kid_sheets["menino_vermelha_short_chapeu"], 2, 1), 70, 110))
draw_sorted(cor, spr)
save_mock(cor, "08_corredor_frutiferas")

# 8) MAPA DO BRASIL (layout de referência, sem o desenho do mapa) ----
mp = w.new(320, 180, (122, 176, 90))
mp.alpha_composite(grass_canvas(20, 12, 4))
mp.alpha_composite(w.nine_slice(w.panel(24, 24, (240, 220, 170)), 308, 168), (6, 6))
d = ImageDraw.Draw(mp)
for y in range(22, 166, 6):
    for x in range(22, 298, 6):
        if (x + y) % 12 == 0:
            d.point((x, y), fill=rgba((214, 190, 140)))
d.rectangle((60, 28, 260, 160), outline=rgba((180, 150, 100)))
text(mp, "MAPA DO BRASIL AQUI", (160, 40), (170, 140, 90), center=True)
for x, y in ((150, 70), (190, 100), (120, 120), (210, 60)):
    mp.alpha_composite(w.map_pin(), (x, y))
mp.alpha_composite(w.map_pin((60, 120, 210)), (170, 120))
mp.alpha_composite(w.city_icon(), (230, 120))
tip = w.nine_slice(w.panel(), 92, 30)
mp.alpha_composite(tip, (156, 84 - 30 + 10))
text(mp, "LUCAS", (162, 70))
text(mp, "TERAPEUTA: ANA", (162, 79), (120, 70, 40))
save_mock(mp, "09_mapa_brasil_layout")

# folha de todas as roupas do jogador (referência)
names = list(kid_sheets)
ref = w.new(len(names) // 2 * 20 + 8, 2 * 44 + 8, (120, 172, 90))
for i, n in enumerate(names):
    ref.alpha_composite(frame(kid_sheets[n]), (4 + (i % (len(names) // 2)) * 20, 4 + (i // (len(names) // 2)) * 44))
save_mock(ref, "10_todas_as_roupas", 4)

with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=1)
docs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
if os.path.isdir(docs):
    for f in os.listdir(docs):
        shutil.copy(os.path.join(docs, f), ROOT)
print(len(manifest["arquivos"]), "assets;", len(os.listdir(M)), "mockups")
