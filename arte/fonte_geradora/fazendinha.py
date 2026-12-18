"""Sistemas de fazendinha (relógio, horta, caixa de envio): ferramentas, sementes, cesta, alface,
caixa de envio e ícones das estações. Mesmo estilo dos itens (render2: 3 tons, contorno colorido)
e do cenário (contorno #2b1d14). Gera direto em ../assets e atualiza ../manifest.json.
Uso: python3 fazendinha.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixlib import render2, render, pad, add_outline, scale  # noqa: E402
from world import WOOD, WOOD_D, WOOD_L  # noqa: E402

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


def grade(g):
    w = max(len(r) for r in g)
    return [r.ljust(w, ".") for r in g]


def icone(g, pal, w=16, h=16, margem=1):
    return render2(pad(grade(g), w, h, margem), pal)


METAL = ((176, 184, 198), (124, 132, 148), (226, 232, 242))
CABO = (WOOD, WOOD_D, WOOD_L)
SACO = ((222, 196, 146), (180, 150, 100), (244, 226, 186))
CORDA = (140, 96, 52)

ENXADA = [
    "..mmmmm.....",
    ".mmmmmmw....",
    "..mmm..w....",
    ".......w....",
    "........w...",
    "........w...",
    ".........w..",
    ".........w..",
    "..........w.",
    "..........w.",
    "...........w",
    "...........w",
]

REGADOR = [
    "......aaa.......",
    ".....a...a......",
    ".....a...a......",
    "...ggggggggg..b.",
    "...gWggggggg.bb.",
    "...ggggggggggb..",
    "...gggggggggb...",
    "...gggggggg.....",
    "....ggggggg.....",
]

SACO_G = [
    "....rrrr....",
    ".....rr.....",
    "....ssss....",
    "...ssssss...",
    "..ssssssss..",
    "..sWsssss s.",
    ".ssssssssss.",
    ".ssssssssss.",
    ".ssssssssss.",
    ".ssssssssss.",
    "..ssssssss..",
]

CESTA = [
    "...hhhhhhhh...",
    "..h........h..",
    ".h..........h.",
    "cccccccccccccc",
    "bbbbbbbbbbbbbb",
    ".bBbBbBbBbBbb.",
    ".bbbbbbbbbbbb.",
    ".bBbBbBbBbBbb.",
    "..bbbbbbbbbb..",
]

ALFACE = [
    "....l..l....",
    "..llLllLll..",
    ".lLlllllLll.",
    "llllWlllllLl",
    "lLlllLllllll",
    "llllllllLlll",
    ".lllLlllllL.",
    "..llllllll..",
    "....dddd....",
]

# selo da semente na frente do saco: miniatura da planta
SELO = {
    "cenoura": (["l.l", ".l.", "ooo", ".o."], {"l": (90, 170, 70), "o": (246, 140, 40)}),
    "milho": ([".y.", "yyy", "LyL", ".L."], {"y": (250, 216, 70), "L": (110, 180, 80)}),
    "alface": ([".l.", "lLl", "lll", ".l."], {"l": (120, 190, 80), "L": (70, 140, 60)}),
}


def saco(planta):
    g = [r.replace(" ", "s") for r in SACO_G]
    sel, pal = SELO[planta]
    g = [list(r) for r in g]
    for y, row in enumerate(sel):
        for x, c in enumerate(row):
            if c != ".":
                g[6 + y][5 + x] = c
    g = ["".join(r) for r in g]
    return icone(g, {"r": CORDA, "s": SACO, "W": (252, 240, 210), **{k: v for k, v in pal.items()}})


def caixa_envio():
    """Caixa de envio 32x24: caixote de madeira com tampa aberta (posicionado pela base)."""
    from PIL import Image
    from world2 import Px, new, PLANK, BEAM
    im = new(32, 24)
    px = Px(im)
    # tampa levantada (atrás)
    for y in range(2, 8):
        for x in range(4, 28):
            px.set(x, y, PLANK[1] if y in (2, 7) else PLANK[2])
    for x in range(4, 28, 6):
        px.set(x, 4, PLANK[0])
    # corpo
    for y in range(8, 23):
        for x in range(2, 30):
            c = PLANK[2] if (y - 8) % 5 else PLANK[1]
            if x in (2, 29):
                c = BEAM[1]
            px.set(x, y, c)
    for y in range(9, 23):
        px.set(3, y, PLANK[3])
    # boca escura e reforços
    for x in range(3, 29):
        px.set(x, 8, BEAM[0])
        px.set(x, 9, BEAM[1])
    for y in range(10, 23):
        for x in (8, 23):
            px.set(x, y, BEAM[2])
    # moedinha pintada na frente
    for (x, y) in ((15, 14), (16, 14), (14, 15), (17, 15), (14, 16), (17, 16), (15, 17), (16, 17)):
        px.set(x, y, (250, 200, 50))
    px.set(15, 15, (255, 240, 170))
    px.set(16, 15, (250, 200, 50))
    px.set(15, 16, (250, 200, 50))
    px.set(16, 16, (214, 150, 30))
    add_outline(im)
    return im


ESTACOES = {
    "primavera": ([".p.p.", "ppypp", ".pyp.", "..g..", ".ggg."], {"p": (240, 130, 170), "y": (255, 220, 90), "g": (90, 170, 70)}),
    "verao": (["y.y.y", ".yyy.", "yyWyy", ".yyy.", "y.y.y"], {"y": (250, 200, 50), "W": (255, 246, 190)}),
    "outono": (["...o.", "..ooo", ".oooo", "oooo.", "b...."], {"o": (214, 110, 40), "b": (120, 76, 44)}),
    "inverno": (["b.b.b", ".bbb.", "bbWbb", ".bbb.", "b.b.b"], {"b": (150, 196, 236), "W": (240, 250, 255)}),
}


def estacao(nome):
    g, pal = ESTACOES[nome]
    return render(pad(g, 9, 9, 2), pal, shade=False)


def alvo():
    """Cantoneiras 16x16 que marcam o quadrado da horta onde a ferramenta vai agir."""
    from world2 import Px, new
    im = new(16, 16)
    px = Px(im)
    c, s = (255, 246, 200), (43, 29, 20)
    for (x0, y0, dx, dy) in ((0, 0, 1, 1), (15, 0, -1, 1), (0, 15, 1, -1), (15, 15, -1, -1)):
        for k in range(4):
            px.set(x0 + dx * k, y0, s)
            px.set(x0, y0 + dy * k, s)
        for k in range(1, 4):
            px.set(x0 + dx * k, y0 + dy, c)
            px.set(x0 + dx, y0 + dy * k, c)
    return im


if __name__ == "__main__":
    save(alvo(), "ui/alvo_tile.png", tipo="ui", obs="marca o tile da horta em frente ao jogador")
    save(icone(ENXADA, {"m": METAL, "w": CABO}), "ferramentas/enxada.png", tipo="ferramenta", palavra="enxada")
    save(icone(REGADOR, {"a": ((90, 150, 200), (60, 110, 160)), "g": ((90, 150, 200), (60, 110, 160)),
                         "b": ((90, 150, 200), (60, 110, 160)), "W": (200, 230, 250)}), "ferramentas/regador.png",
         tipo="ferramenta", palavra="regador")
    for p in ("cenoura", "milho", "alface"):
        save(saco(p), f"ferramentas/sementes_{p}.png", tipo="ferramenta", palavra="semente")
    save(icone(CESTA, {"h": CORDA, "c": ((196, 140, 80), (150, 100, 56)), "b": ((200, 146, 84), (156, 106, 60)),
                       "B": (150, 100, 56)}), "ferramentas/cesta.png", tipo="ferramenta", palavra="cesta")
    save(icone(ALFACE, {"l": ((120, 190, 80), (80, 150, 60), (170, 220, 110)), "L": (70, 140, 60),
                        "W": (210, 240, 150), "d": (230, 236, 200)}), "itens/alface.png", tipo="item_coletavel", palavra="alface")
    save(caixa_envio(), "objetos/caixa_envio.png", tipo="objeto",
         obs="caixa de envio: a colheita guardada aqui vira moedas quando o dia vira")
    for n in ESTACOES:
        save(estacao(n), f"ui/estacao_{n}.png", tipo="ui")
    json.dump(manifest, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # prévia ampliada para conferir
    from PIL import Image
    nomes = ["ferramentas/enxada.png", "ferramentas/regador.png", "ferramentas/sementes_cenoura.png",
             "ferramentas/sementes_milho.png", "ferramentas/sementes_alface.png", "ferramentas/cesta.png",
             "itens/alface.png", "objetos/caixa_envio.png"] + [f"ui/estacao_{n}.png" for n in ESTACOES]
    prev = Image.new("RGBA", (len(nomes) * 36, 28), (120, 170, 90, 255))
    for i, n in enumerate(nomes):
        im = Image.open(os.path.join(A, n))
        prev.paste(im, (i * 36 + 2, 2), im)
    scale(prev, 4).save("/tmp/previa_fazendinha.png")
    print("ok", len(nomes))
