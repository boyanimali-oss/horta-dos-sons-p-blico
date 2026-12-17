"""Gera o pacote completo (estilo v2) em ./out/A_Fazenda_dos_Fonemas_arte."""
import json
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from pixlib import scale, rgba, mirror
import characters as ch
import world as w     # interface, itens, fonte
import world2 as v    # cenário v2
import sign as sg

ROOT = os.path.join(HERE, "out", "A_Fazenda_dos_Fonemas_arte")
A = os.path.join(ROOT, "assets")
M = os.path.join(ROOT, "mockups")
manifest = {"versao": "2 (estilo detalhado)",
            "escala_base": "1 pixel de arte = 1 unidade; renderizar com nearest-neighbor, zoom inteiro (x3 ou x4)",
            "tile": 16, "resolucao_base": [320, 180],
            "ancora_objetos": "salvo indicação, objetos são posicionados pela BASE (y da base = linha de baixo da imagem)",
            "arquivos": {}}


def save(img, rel, **info):
    p = os.path.join(A, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)
    manifest["arquivos"][rel] = {"tamanho": list(img.size), **info}
    return img


if os.path.exists(ROOT):
    shutil.rmtree(ROOT)
os.makedirs(M)

# ============================================================ PERSONAGENS
SHEET_INFO = dict(quadro=[16, 32], colunas=4, linhas=4,
                  linhas_ordem=["baixo", "esquerda", "direita", "cima"],
                  colunas_ordem=["parado", "passo_A", "parado", "passo_B"],
                  ancora_pes=[8, 30], fps_caminhada=8)
kid_sheets, adult_sheets = {}, {}
for name, opt in ch.kid_variants():
    kid_sheets[name] = save(ch.kid_sheet(**opt), f"personagens/jogador/{name}.png", tipo="spritesheet",
                            **SHEET_INFO, opcoes=opt)
for name in ch.ADULTS:
    adult_sheets[name] = save(ch.adult_sheet(name), f"personagens/npcs/{name}.png", tipo="spritesheet", **SHEET_INFO)
save(v.char_shadow(), "personagens/sombra_personagem.png", tipo="sombra",
     obs="desenhar embaixo de todo personagem, centralizada nos pés")


def frame(sheet, row=0, col=0):
    return sheet.crop((col * 16, row * 32, col * 16 + 16, row * 32 + 32))


def head_crop(sheet, top, h=16):
    return frame(sheet).crop((0, top, 16, top + h))


def portrait(img16, k=3, size=56):
    p = w.panel(size, size, (196, 226, 240))
    face = scale(img16, k)
    p.alpha_composite(face, ((size - face.width) // 2, size - face.height - 4))
    return p


port_david = save(portrait(head_crop(adult_sheets["tio_david"], 2)), "ui/retrato_tio_david.png", tipo="retrato")
save(portrait(head_crop(adult_sheets["pai"], 0)), "ui/retrato_pai.png", tipo="retrato")
port_boy = save(portrait(head_crop(kid_sheets["menino_vermelha_jeans_semchapeu"], 5)), "ui/retrato_menino.png",
                tipo="retrato")
port_girl = save(portrait(head_crop(kid_sheets["menina_rosa_saia_semchapeu"], 5)), "ui/retrato_menina.png",
                 tipo="retrato")

# ============================================================ TILES
GR = [v.grass(i * 5 + 1) for i in range(4)]
for i in range(3):
    save(GR[i], f"tiles/grama_{i + 1}.png", tipo="tile")
for i in range(2):
    save(v.grass(40 + i, 2), f"tiles/grama_flores_{i + 1}.png", tipo="tile", obs="usar em ~5% dos tiles")
save(v.tall_grass(1), "tiles/capim_alto.png", tipo="decoracao", obs="por cima da grama; sem colisão")
save(v.dirt(1), "tiles/terra.png", tipo="tile")
COB = [v.cobble(i) for i in range(3)]
for i in range(3):
    save(COB[i], f"tiles/caminho_pedras_{i + 1}.png", tipo="tile", obs="variar as 3 versões ao longo do caminho")
save(v.tilled(), "tiles/solo_arado.png", tipo="tile", obs="área onde o jogador pode plantar")
save(v.tilled(True), "tiles/solo_arado_molhado.png", tipo="tile")
save(v.bridge(), "tiles/ponte.png", tipo="tile", obs="atravessa rio vertical; colisão liberada")
save(v.lily(), "tiles/vitoria_regia.png", tipo="decoracao", obs="por cima da água")
WATER = []
for fr in (0, 1):
    ws, at_names = v.water_sheet(fr)
    WATER.append(ws)
    save(ws, f"tiles/agua_autotile_quadro{fr + 1}.png", tipo="autotile_4x4", nomes=at_names,
         obs="alternar quadro 1 e 2 a cada 500 ms; o nome diz de que lado fica a grama")
for s in (1, 2, 3):
    save(w.sprout(s), f"plantacoes/broto_estagio{s}.png", tipo="planta")
for k in ("cenoura", "milho", "alface"):
    save(v.crop(k), f"plantacoes/{k}.png", tipo="planta", tamanho_tile=[16, 24], obs="base no fundo do tile de solo")

# ============================================================ OBJETOS
HOUSE_INFO = {1: "cabana inicial", 2: "casa (1ª melhoria)", 3: "casarão (2ª melhoria)"}
for lv in (1, 2, 3):
    for rc in v.ROOFS:
        for dc in ("vermelho", "madeira"):
            save(v.house(lv, rc, dc), f"objetos/casa/casa_nivel{lv}_telhado-{rc}_porta-{dc}.png", tipo="casa",
                 nivel=lv, descricao=HOUSE_INFO[lv], telhado=rc, porta=dc,
                 obs="colisão: retângulo das paredes; a porta é a entrada da casa")
for f in (None, "macieira", "laranjeira", "mangueira"):
    save(v.tree(f, seed=7 if f is None else len(f), blossoms=(f == "laranjeira")),
         f"objetos/arvore{'_' + f if f else ''}.png", tipo="objeto", ancora_base=[24, 74],
         colisao="só o tronco: 10x6 px na base")
save(v.bush(), "objetos/arbusto.png", tipo="objeto")
save(v.bush(berries=(200, 40, 80)), "objetos/arbusto_frutinhas.png", tipo="objeto")
save(v.rock(1), "objetos/pedra.png", tipo="objeto")
save(v.rock(2, True), "objetos/pedra_grande.png", tipo="objeto")
save(v.well(), "objetos/poco.png", tipo="objeto")
save(v.fence_h(), "objetos/cerca_horizontal.png", tipo="objeto", obs="16x24: a base fica no fundo do tile")
save(v.fence_v(), "objetos/cerca_vertical.png", tipo="objeto")
save(v.fence_post(), "objetos/cerca_poste.png", tipo="objeto")
save(v.gate(False), "objetos/porteira_fechada.png", tipo="objeto", obs="ocupa 2 tiles; saída para o corredor")
save(v.gate(True), "objetos/porteira_aberta.png", tipo="objeto")
save(v.mailbox(False), "objetos/caixa_correio.png", tipo="objeto")
save(v.mailbox(True), "objetos/caixa_correio_com_carta.png", tipo="objeto")
save(v.signpost(), "objetos/placa.png", tipo="objeto")
save(v.bus(False), "objetos/onibus.png", tipo="objeto", obs="virado para a direita; espelhar para a esquerda")
save(v.bus(True), "objetos/onibus_porta_aberta.png", tipo="objeto")

# ============================================================ ITENS
for n in w.ITEM_NAMES:
    save(w.item(n), f"itens/{n}.png", tipo="item_coletavel", palavra=w.ITEM_LABELS[n])
save(w.sparkle_sheet(), "itens/brilho_4quadros.png", tipo="animacao", quadro=[16, 16], quadros=4,
     obs="desenhar sobre o item no chão para indicar que pode ser pego")

# ============================================================ UI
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
save(w.map_pin(), "ui/pino_mapa_jogador.png", tipo="ui")
save(w.map_pin((60, 120, 210)), "ui/pino_mapa_voce.png", tipo="ui")
save(w.city_icon(), "ui/icone_cidade_npcs.png", tipo="ui")
save(w.star(True), "ui/estrela_cheia.png", tipo="ui", obs="contador de repetições DTTC (10 estrelas)")
save(w.star(False), "ui/estrela_vazia.png", tipo="ui")
save(w.funny_icon(), "ui/icone_modo_engracado.png", tipo="ui")
save(sg.portal_with_board(), "ui/logo_placa_completa.png", tipo="logo", obs="portal + correntes + placa montados")
save(sg.board(), "ui/placa_titulo.png", tipo="logo", obs="só a placa, para animar descendo e balançando")
save(sg.portal(), "ui/portal_entrada.png", tipo="logo", obs="postes + viga; placa centralizada, topo em y=26")
save(sg.chains(16), "ui/corrente.png", tipo="ui", obs="repetir na vertical; presa na viga em y≈14")
save(w.logo(), "ui/logo_texto_simples.png", tipo="logo")
fs, fmeta = w.font_sheet()
save(fs, "fonte/fonte_5x7.png", tipo="fonte_bitmap", celula=[6, 10], glifos=fmeta,
     obs="só maiúsculas: títulos, botões e números. Textos longos: Pixelify Sans")


# ============================================================ HELPERS DE CENA
def text(img, s, xy, color=(60, 40, 24), outline=None, center=False):
    t = w.small_text(s, color, outline)
    x, y = xy
    if center:
        x -= t.width // 2
    img.alpha_composite(t, (x, y))


def grass_canvas(cols, rows, seed=0):
    r = random.Random(seed)
    im = v.new(cols * 16, rows * 16)
    fl = [v.grass(40, 2), v.grass(41, 2)]
    for y in range(rows):
        for x in range(cols):
            k = r.random()
            im.paste(fl[(x + y) % 2] if k < 0.05 else GR[int(k * 97) % 4], (x * 16, y * 16))
    return im


TABLE = {(1, 0, 1, 0): "nw", (1, 0, 0, 0): "n", (1, 0, 0, 1): "ne", (0, 0, 1, 0): "w", (0, 0, 0, 0): "c",
         (0, 0, 0, 1): "e", (0, 1, 1, 0): "sw", (0, 1, 0, 0): "s", (0, 1, 0, 1): "se", (1, 1, 1, 1): "single",
         (1, 1, 0, 0): "ns", (0, 0, 1, 1): "we"}


def water(im, cells, frame_i=0):
    s = set(cells)
    for (x, y) in cells:
        key = TABLE.get(tuple(int(p not in s) for p in ((x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y))), "c")
        if key == "c":
            for nm, dx, dy in (("inner_nw", -1, -1), ("inner_ne", 1, -1), ("inner_sw", -1, 1), ("inner_se", 1, 1)):
                if (x + dx, y + dy) not in s:
                    key = nm
                    break
        sx, sy = at_names[key]
        im.paste(WATER[frame_i].crop((sx, sy, sx + 16, sy + 16)), (x * 16, y * 16))


def cobble_path(im, cells):
    for i, (x, y) in enumerate(cells):
        im.paste(COB[(x * 3 + y) % 3], (x * 16, y * 16))


def draw_sorted(im, sprites):
    for img, x, yb in sorted(sprites, key=lambda s: s[2]):
        im.alpha_composite(img, (int(x), int(yb - img.height)))


SHADOW = v.char_shadow()


def person(sheet, row, col, x, yb):
    """Retorna sprites (sombra + personagem) com base em yb."""
    return [(SHADOW, x, yb + 2), (frame(sheet, row, col), x, yb + 1)]


def hud(view, coins="1250", items=("maca", "banana", None, None, None), sel=0):
    pw = w.nine_slice(w.panel(), 62, 20)
    view.alpha_composite(pw, (view.width - 66, 4))
    view.alpha_composite(w.coin_frames().crop((0, 0, 16, 16)), (view.width - 63, 6))
    text(view, coins, (view.width - 44, 9))
    x0 = (view.width - (5 * 22 + 8)) // 2
    y0 = view.height - 26
    for i in range(5):
        view.alpha_composite(w.slot(i == sel), (x0 + i * 24, y0))
        if items[i]:
            view.alpha_composite(w.item(items[i]), (x0 + i * 24 + 3, y0 + 3))


def save_mock(img, name, k=3):
    img.save(os.path.join(M, f"{name}_base.png"))
    scale(img, k).save(os.path.join(M, f"{name}_x{k}.png"))


def story_box(im, s):
    im.alpha_composite(w.nine_slice(w.panel(), 300, 40), (10, 136))
    text(im, s, (20, 146))


# ============================================================ 1) TÍTULO
def sky(im, h):
    d = ImageDraw.Draw(im)
    top, bot = (110, 182, 236), (206, 234, 250)
    for y in range(0, h, 6):
        t = y / h
        d.rectangle((0, y, 319, y + 5), fill=rgba(tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))))
    for cx, cy, s in ((40, 20, 1.0), (285, 14, 1.2), (160, 6, 0.7)):
        cl = w.blob(int(48 * s), int(20 * s), [(int(14 * s), int(12 * s), int(9 * s)), (int(26 * s), int(9 * s), int(11 * s)),
                                              (int(36 * s), int(12 * s), int(8 * s))],
                    ((250, 252, 255), (214, 230, 244), (255, 255, 255)), texture=False)
        im.alpha_composite(cl, (cx - cl.width // 2, cy))
    d.ellipse((-60, 92, 180, 210), fill=rgba((80, 148, 70)))
    d.ellipse((120, 86, 400, 220), fill=rgba((70, 136, 62)))


def title_bg(with_sign=False):
    im = v.new(320, 180)
    sky(im, 130)
    im.alpha_composite(grass_canvas(20, 5, 3), (0, 120))
    cobble_path(im, [])
    for y in range(120, 180, 16):
        for x in (144, 160):
            im.paste(COB[(x + y) % 3], (x, y))
    spr = [(v.house(2), 96, 124), (v.tree("laranjeira", 9, True), 50, 126), (v.tree(None, 3), 226, 124),
           (v.mailbox(True), 200, 128), (v.well(), 258, 122)]
    draw_sorted(im, spr)
    fh = v.fence_h()
    for x in range(0, 320, 16):
        if not 28 <= x < 292:
            im.alpha_composite(fh, (x, 122))
    draw_sorted(im, [(v.tree("macieira", 8), -14, 156), (v.tree("mangueira", 9), 286, 158),
                     (v.tall_grass(2), 100, 170), (v.tall_grass(4), 210, 176), (v.bush(3), 60, 176)])
    if with_sign:
        p = sg.portal_with_board(150)
        im.alpha_composite(p, ((320 - p.width) // 2, 140 - p.height + 12))
    return im


save(title_bg(), "telas/titulo_fundo.png", tipo="fundo", obs="sem placa e sem textos")
tm = title_bg(True)
t = w.small_text("APERTE ENTER PARA COMEÇAR", (255, 255, 255), (43, 29, 20))
tm.alpha_composite(t, ((320 - t.width) // 2, 163))
save_mock(tm, "01_tela_titulo")

# ============================================================ 2) HISTÓRIA
kid_a = kid_sheets["menino_azul_short_semchapeu"]
kid_b = kid_sheets["menina_vestido-rosa_semchapeu"]
pai = adult_sheets["pai"]


def story1():
    im = grass_canvas(20, 12, 5)
    spr = [(v.house(1), 14, 96), (v.tree("mangueira", 9), 250, 92), (v.bush(2), 120, 92), (v.tall_grass(3), 180, 70)]
    spr += person(mirror(pai) if False else pai, 2, 0, 150, 122)
    spr += person(kid_a, 2, 1, 196, 126)
    spr += [(w.item("bola"), 222, 128)]
    draw_sorted(im, spr)
    story_box(im, "VOCÊ É UMA CRIANÇA MUITO DIVERTIDA...")
    return im


def story2():
    im = grass_canvas(20, 12, 8)
    spr = [(v.house(1), 14, 96), (v.mailbox(True), 110, 98), (v.tree(None, 4), 262, 90)]
    spr += person(pai, 2, 0, 132, 122) + person(kid_b, 1, 0, 172, 122)
    draw_sorted(im, spr)
    im.alpha_composite(w.item("chave"), (152, 100))
    im.alpha_composite(w.sparkle_sheet().crop((32, 0, 48, 16)), (158, 92))
    story_box(im, "SEU PAI TE DEU DE PRESENTE UMA FAZENDA!")
    return im


def story3():
    im = grass_canvas(20, 12, 11)
    cobble_path(im, [(x, y) for x in range(20) for y in (6, 7)])
    fh = v.fence_h()
    spr = [(fh, x, 92) for x in range(0, 320, 16)]
    spr += [(v.bus(True), 140, 128), (v.tree("macieira", 8), 30, 80), (v.tree(None, 6), 262, 80)]
    spr += person(kid_sheets["menino_verde_jeans_chapeu"], 0, 0, 262, 126)
    draw_sorted(im, spr)
    story_box(im, "E LÁ VAI VOCÊ PARA A FAZENDA DOS FONEMAS!")
    return im


save_mock(story1(), "02a_historia_quadro1")
save_mock(story2(), "02b_historia_quadro2")
save_mock(story3(), "02c_historia_quadro3")


# ============================================================ 3) SELEÇÃO
def selection():
    im = grass_canvas(20, 12, 2)
    im.alpha_composite(w.nine_slice(w.panel(), 308, 168), (6, 6))
    text(im, "ESCOLHA SEU FAZENDEIRO", (160, 14), (120, 60, 30), center=True)
    d = ImageDraw.Draw(im)
    for i, (port, sel) in enumerate(((port_boy, True), (port_girl, False))):
        x = 18 + i * 62
        im.alpha_composite(port, (x, 30))
        if sel:
            d.rectangle((x - 2, 28, x + 57, 87), outline=rgba((255, 220, 80)))
            d.rectangle((x - 1, 29, x + 56, 86), outline=rgba((255, 246, 180)))
    im.alpha_composite(scale(SHADOW, 3), (136, 112))
    im.alpha_composite(scale(frame(kid_sheets["menino_azul_jeans_chapeu"]), 3), (136, 22))
    im.alpha_composite(w.arrow(False), (126, 116))
    im.alpha_composite(w.arrow(True), (182, 116))
    text(im, "CAMISA", (18, 96))
    for i, (nm, c) in enumerate(list(ch.SHIRTS.items())[:3]):
        im.alpha_composite(w.swatch(c, nm == "azul"), (18 + i * 18, 106))
    text(im, "ROUPA", (18, 126))
    for i, o in enumerate(["menino_azul_jeans_semchapeu", "menino_azul_short_semchapeu"]):
        im.alpha_composite(w.slot(i == 0), (18 + i * 26, 135))
        im.alpha_composite(frame(kid_sheets[o]).crop((0, 16, 16, 32)), (21 + i * 26, 138))
    text(im, "CHAPÉU", (80, 126))
    for i, o in enumerate(["menino_azul_jeans_chapeu", "menino_azul_jeans_semchapeu"]):
        im.alpha_composite(w.slot(i == 0), (80 + i * 26, 135))
        im.alpha_composite(frame(kid_sheets[o]).crop((0, 4, 16, 20)), (83 + i * 26, 138))
    for i, lbl in enumerate(("NOME", "IDADE", "ESTADO", "CIDADE")):
        y = 30 + i * 28
        text(im, lbl, (204, y))
        d.rectangle((204, y + 9, 302, y + 21), fill=rgba((255, 248, 226)), outline=rgba((124, 76, 40)))
        if lbl in ("ESTADO", "CIDADE"):
            d.polygon([(292, y + 13), (298, y + 13), (295, y + 17)], fill=rgba((124, 76, 40)))
    for s, y in (("LUCAS", 42), ("7", 70), ("MG", 98), ("BELO HORIZONTE", 126)):
        text(im, s, (207, y))
    im.alpha_composite(w.nine_slice(w.panel(24, 24, (120, 190, 90)), 70, 20), (232, 148))
    text(im, "PRONTO!", (267, 155), (255, 255, 255), (43, 29, 20), center=True)
    return im


save_mock(selection(), "03_selecao_personagem")

# ============================================================ 4) FAZENDA
COLS, ROWS = 30, 20
farm = grass_canvas(COLS, ROWS, 1)
river = [(x, y) for x in (25, 26, 27) for y in range(ROWS)]
pond = [(x, y) for x in range(1, 4) for y in range(12, 15)]
water(farm, river + pond)
for x, y in ((2, 13), (26, 4), (25, 15)):
    farm.alpha_composite(v.lily(), (x * 16, y * 16))
for x in (25, 26, 27):
    farm.paste(v.bridge(), (x * 16, 9 * 16))
path = [(x, y) for x in (5, 6) for y in range(8, 20)] + [(x, 9) for x in range(7, 25)]
cobble_path(farm, path)
plots = [(x, y) for x in range(13, 21) for y in range(11, 16)]
soil = v.tilled()
for x, y in plots:
    farm.paste(soil, (x * 16, y * 16))
spr = []
kinds = ["cenoura", "milho", "alface"]
for x, y in plots:
    if y != 15:
        spr.append((v.crop(kinds[(x - 13) // 3 % 3]), x * 16, y * 16 + 16))
r = random.Random(4)
for _ in range(18):
    x, y = r.randrange(1, 24), r.randrange(1, 19)
    if (x, y) not in path and (x, y) not in plots and (x, y) not in pond:
        spr.append((v.tall_grass(r.randrange(9)), x * 16, y * 16 + 16))
fh, fv = v.fence_h(), v.fence_v()
for x in range(COLS):
    if x not in (5, 6, 25, 26, 27):
        spr.append((fh, x * 16, 20 * 16))
for y in range(1, 20):
    spr.append((fv, 0, y * 16 + 16))
spr.append((v.gate(True), 5 * 16, 20 * 16))
spr += [
    (v.house(2, "vermelho"), 3 * 16 - 8, 8 * 16 + 4), (v.well(), 12 * 16, 7 * 16 + 4),
    (v.mailbox(True), 11 * 16 - 4, 8 * 16 + 12), (v.signpost(), 7 * 16, 18 * 16),
    (v.tree("laranjeira", 9, True), 0, 6 * 16), (v.tree("macieira", 8), 15 * 16, 6 * 16),
    (v.tree(None, 3), 19 * 16, 6 * 16 + 4), (v.tree("mangueira", 9), 22 * 16, 15 * 16),
    (v.tree(None, 5), 28 * 16 - 8, 6 * 16), (v.tree(None, 11), 28 * 16, 18 * 16),
    (v.tree("macieira", 12), 1 * 16, 19 * 16), (v.tree(None, 13), 9 * 16, 18 * 16 + 8),
    (v.bush(3), 8 * 16, 12 * 16), (v.bush(4, (200, 40, 80)), 22 * 16, 11 * 16), (v.bush(5), 11 * 16, 17 * 16),
    (v.rock(3), 23 * 16, 3 * 16), (v.rock(4, True), 3 * 16, 17 * 16),
]
spr += person(adult_sheets["tio_david"], 0, 0, 12 * 16, 11 * 16 + 14)
spr += person(kid_sheets["menina_verde_saia_chapeu"], 2, 0, 7 * 16, 13 * 16 + 14)
sp = w.sparkle_sheet().crop((32, 0, 48, 16))
for n, (x, y) in zip(("maca", "banana", "uva", "cenoura", "milho"), ((8, 10), (20, 17), (23, 5), (3, 16), (17, 8))):
    spr.append((w.item(n), x * 16, y * 16 + 16))
    spr.append((sp, x * 16 + 6, y * 16 + 8))
draw_sorted(farm, spr)
save_mock(farm, "04_mapa_fazenda_completo", 2)

VIEW = (16, 40, 336, 220)
view = farm.crop(VIEW)
hud(view)
save_mock(view, "05_fazenda_com_interface")

tag = w.nine_slice(w.panel(24, 24, (250, 214, 110)), 62, 18)


def dialog_base(items):
    im = farm.crop(VIEW)
    hud(im, items=items)
    im.alpha_composite(w.nine_slice(w.panel(), 300, 62), (10, 92))
    im.alpha_composite(port_david, (16, 95))
    im.alpha_composite(tag, (16, 80))
    text(im, "TIO DAVID", (47, 85), (90, 40, 20), center=True)
    return im


dlg = dialog_base(("maca", "banana", None, None, None))
text(dlg, "OI! QUAL SOM VAMOS TREINAR HOJE?", (78, 102))
for i, ph in enumerate(("/R/", "/L/", "/S/", "/CH/", "/LH/")):
    dlg.alpha_composite(w.nine_slice(w.panel(24, 24, (255, 248, 226) if i else (255, 226, 120)), 36, 18),
                        (78 + i * 40, 118))
    text(dlg, ph, (96 + i * 40, 124), center=True)
save_mock(dlg, "06_dialogo_tio_david")

dt = dialog_base(("maca", "banana", "uva", "cenoura", "milho"))
dt.alpha_composite(scale(w.item("maca"), 2), (78, 100))
text(dt, "FALE: MAÇÃ", (116, 104))
text(dt, "AGORA DE UM JEITO ENGRAÇADO!", (116, 116))
for i in range(10):
    dt.alpha_composite(w.star(i < 6), (116 + i * 11, 130))
dt.alpha_composite(w.funny_icon(), (232, 128))
text(dt, "6/10", (248, 132))
save_mock(dt, "07_treino_dttc")

# ============================================================ 8) CORREDOR
cor = grass_canvas(20, 12, 9)
cobble_path(cor, [(x, y) for x in range(20) for y in (5, 6)])
spr = []
kinds = ["macieira", "laranjeira", "mangueira"]
for i, x in enumerate(range(-14, 330, 38)):
    spr.append((v.tree(kinds[i % 3], seed=i, blossoms=(i % 3 == 1)), x, 80 + (i % 2) * 2))
    spr.append((v.tree(kinds[(i + 1) % 3], seed=i + 20, blossoms=((i + 1) % 3 == 1)), x + 18, 196 - (i % 2) * 3))
for x in range(10, 320, 46):
    spr.append((v.tall_grass(x), x, 120))
spr += person(kid_sheets["menino_vermelha_short_chapeu"], 2, 1, 70, 104)
draw_sorted(cor, spr)
save_mock(cor, "08_corredor_frutiferas")

# ============================================================ 9) MAPA DO BRASIL (layout)
mp = grass_canvas(20, 12, 4)
mp.alpha_composite(w.nine_slice(w.panel(24, 24, (240, 220, 170)), 308, 168), (6, 6))
d = ImageDraw.Draw(mp)
d.rectangle((60, 28, 260, 160), outline=rgba((180, 150, 100)))
text(mp, "MAPA DO BRASIL AQUI", (160, 40), (170, 140, 90), center=True)
for x, y in ((150, 70), (190, 100), (120, 120), (210, 60)):
    mp.alpha_composite(w.map_pin(), (x, y))
mp.alpha_composite(w.map_pin((60, 120, 210)), (170, 120))
mp.alpha_composite(w.city_icon(), (230, 120))
mp.alpha_composite(w.nine_slice(w.panel(), 92, 30), (156, 64))
text(mp, "LUCAS", (162, 70))
text(mp, "TERAPEUTA: ANA", (162, 79), (120, 70, 40))
save_mock(mp, "09_mapa_brasil_layout")

# ============================================================ 10) ROUPAS + 11) CASA
names = list(kid_sheets)
half = len(names) // 2
ref = v.new(half * 20 + 8, 2 * 44 + 8, (98, 168, 70))
for i, n in enumerate(names):
    ref.alpha_composite(frame(kid_sheets[n]), (4 + (i % half) * 20, 4 + (i // half) * 44))
save_mock(ref, "10_todas_as_roupas", 4)

sheet = grass_canvas(32, 36, 6).crop((0, 0, 3 * 166 + 8, 4 * 142 + 8))
for col, lv in enumerate((1, 2, 3)):
    for row, rc in enumerate(v.ROOFS):
        h = v.house(lv, rc, "madeira" if rc == "verde" else "vermelho")
        sheet.alpha_composite(h, (6 + col * 166 + (160 - h.width) // 2, 4 + row * 142 + (136 - h.height)))
save_mock(sheet, "11_casa_niveis_e_telhados", 2)

# catálogo
files = [os.path.join(A, d_, f) for d_ in ["tiles", "plantacoes", "objetos", "itens", "ui", "personagens/npcs"]
         for f in sorted(os.listdir(os.path.join(A, d_))) if f.endswith(".png")]
files += [os.path.join(A, "objetos/casa", f) for f in sorted(os.listdir(os.path.join(A, "objetos/casa")))
          if "porta-vermelho" in f and "vermelho_" not in f][:3]
ims = [Image.open(f).convert("RGBA") for f in files]
Wc, x, y, rh, pos = 560, 4, 4, 0, []
for im in ims:
    if x + im.width > Wc - 4:
        x, y, rh = 4, y + rh + 6, 0
    pos.append((x, y))
    x += im.width + 6
    rh = max(rh, im.height)
cat = Image.new("RGBA", (Wc, y + rh + 4), (70, 76, 92, 255))
for im, p in zip(ims, pos):
    cat.alpha_composite(im, p)
scale(cat, 2).save(os.path.join(M, "00_catalogo_assets_x2.png"))

# ============================================================ LOTE 01 + ÁUDIO
import lote01
import music
sheet01 = lote01.build(ROOT)
scale(sheet01, 2).save(os.path.join(M, "12_biblioteca_lote01_revisao_x2.png"))
for wid, word, syl, cat, sons, fn in lote01.WORDS:
    for kind, size in (("cartao", 64), ("icone", 16)):
        manifest["arquivos"][f"biblioteca/lote01/{wid}_{kind}.png"] = {"tamanho": [size, size], "tipo": f"biblioteca_{kind}",
                                                                       "palavra": word}
dur = music.build(os.path.join(A, "audio"))
manifest["audio"] = {"trilha": {"arquivos": ["audio/trilha_fazenda_loop.ogg", "audio/trilha_fazenda_loop.mp3",
                                             "audio/trilha_fazenda_loop.wav"],
                                "duracao_s": round(dur, 2), "loop": True, "bpm": music.BPM,
                                "obs": "loop perfeito: tocar repetindo, sem pausa; volume sugerido 40-60%"},
                     "efeitos": {n: f"audio/efeitos/{n}.wav" for n in ("moeda", "pegar_item", "acerto",
                                                                        "tentar_de_novo", "texto_letra")}}
os.remove(os.path.join(A, "audio", "previa_2_voltas.mp3"))
import music_title
ti, tl = music_title.build(os.path.join(A, "audio"))
for ext in ("mp3", "ogg"):
    os.remove(os.path.join(A, "audio", f"previa_abertura_completa.{ext}"))
manifest["audio"]["abertura"] = {
    "intro": {"arquivos": ["audio/abertura_intro.ogg", "audio/abertura_intro.mp3", "audio/abertura_intro.wav"],
              "duracao_s": round(ti, 2), "loop": False, "obs": "toca UMA vez, junto com a placa descendo"},
    "loop": {"arquivos": ["audio/abertura_loop.ogg", "audio/abertura_loop.mp3", "audio/abertura_loop.wav"],
             "duracao_s": round(tl, 2), "loop": True, "bpm": music_title.BPM,
             "obs": "começa exatamente quando a intro termina e repete enquanto estiver na tela de título"}}

with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=1)
docs = os.path.join(HERE, "docs")
if os.path.isdir(docs):
    for f in os.listdir(docs):
        shutil.copy(os.path.join(docs, f), ROOT)
gen = os.path.join(ROOT, "fonte_geradora")
os.makedirs(gen)
for f in ("pixlib.py", "characters.py", "world.py", "world2.py", "sign.py", "lote01.py", "music.py", "music_title.py", "pixelize.py",
          "build.py"):
    shutil.copy(os.path.join(HERE, f), gen)
print(len(manifest["arquivos"]), "assets;", len(os.listdir(M)), "mockups")
