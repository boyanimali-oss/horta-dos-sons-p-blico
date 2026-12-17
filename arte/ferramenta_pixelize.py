"""Transforma uma imagem gerada por IA num objeto no estilo do jogo.

Uso:  python3 ferramenta_pixelize.py entrada.png saida_prefixo [--paleta paleta.json]
Gera: saida_prefixo_cartao.png (64x64) e saida_prefixo_mapa.png (16x16)

Passos: tira o fundo -> recorta no objeto -> reduz -> prende às cores da paleta do jogo -> contorno escuro.
"""
import json
import sys
from PIL import Image

OUT = (43, 29, 20)


def load_palette(path):
    with open(path, encoding="utf-8") as f:
        return [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in json.load(f)["cores"]]


def remove_bg(im, tol=110):
    """Fundo = cor dos cantos (a IA deve gerar com fundo liso)."""
    im = im.convert("RGBA")
    px = im.load()
    w, h = im.size
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if sum(abs(p[i] - bg[i]) for i in range(3)) < tol:
                px[x, y] = (0, 0, 0, 0)
    return im


def fit(im, size, margin):
    box = im.getbbox()
    if box:
        im = im.crop(box)
    inner = size - 2 * margin
    k = inner / max(im.width, im.height)
    nw, nh = max(1, round(im.width * k)), max(1, round(im.height * k))
    small = im.resize((nw, nh), Image.BOX)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(small, ((size - nw) // 2, size - margin - nh))
    return out


def quantize(im, pal):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 128:
                px[x, y] = (0, 0, 0, 0)
                continue
            c = min(pal, key=lambda p: (p[0] - r) ** 2 * 0.3 + (p[1] - g) ** 2 * 0.59 + (p[2] - b) ** 2 * 0.11)
            px[x, y] = (*c, 255)
    return im


def outline(im):
    w, h = im.size
    px = im.load()
    filled = [[px[x, y][3] > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not filled[y][x] and any(
                    0 <= x + dx < w and 0 <= y + dy < h and filled[y + dy][x + dx]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = (*OUT, 255)
    return im


def pixelize(src, pal):
    im = remove_bg(Image.open(src))
    card = outline(quantize(fit(im, 64, 3), pal))
    icon = outline(quantize(fit(im, 16, 1), pal))
    return card, icon


if __name__ == "__main__":
    pal_path = "paleta.json"
    if "--paleta" in sys.argv:
        pal_path = sys.argv[sys.argv.index("--paleta") + 1]
    card, icon = pixelize(sys.argv[1], load_palette(pal_path))
    card.save(sys.argv[2] + "_cartao.png")
    icon.save(sys.argv[2] + "_mapa.png")
