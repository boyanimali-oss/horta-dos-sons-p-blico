"""Biblioteca mínima de pixel art: grades de texto -> PNG com sombreamento e contorno."""
from PIL import Image

OUT = (43, 29, 20, 255)  # contorno marrom-escuro (padrão do jogo)


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def check(grid, name="grid"):
    w = len(grid[0])
    for i, r in enumerate(grid):
        if len(r) != w:
            raise ValueError(f"{name}: linha {i} tem {len(r)} colunas, esperado {w}: {r!r}")
    return grid


def render(grid, pal, outline=OUT, shade=True):
    """pal: char -> cor | (base, sombra) | (base, sombra, brilho)."""
    check(grid)
    h, w = len(grid), len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    def empty(x, y):
        return x < 0 or y < 0 or x >= w or y >= h or grid[y][x] == "."

    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c == ".":
                continue
            if c not in pal:
                raise KeyError(f"cor não definida para '{c}'")
            e = pal[c]
            if isinstance(e[0], int):
                col = e
            else:
                col = e[0]
                if shade and len(e) > 1 and e[1] and (empty(x + 1, y) or empty(x, y + 1)):
                    col = e[1]
                elif shade and len(e) > 2 and e[2] and empty(x, y - 1) and x < w / 2:
                    col = e[2]
            px[x, y] = rgba(col)
    if outline:
        add_outline(img, outline)
    return img


def add_outline(img, color=OUT):
    w, h = img.size
    px = img.load()
    src = [[px[x, y][3] > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if src[y][x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[ny][nx]:
                    px[x, y] = color
                    break
    return img


def overlay(base, ov):
    """Aplica grade por cima: '.' mantém, '_' apaga, outro char substitui."""
    out = [list(r) for r in base]
    for y, row in enumerate(ov):
        for x, c in enumerate(row):
            if c == ".":
                continue
            out[y][x] = "." if c == "_" else c
    return ["".join(r) for r in out]


def place(base, rows_dict):
    """Substitui linhas inteiras: {indice: 'linha'}."""
    out = list(base)
    for i, r in rows_dict.items():
        out[i] = r
    return out


def mirror(img):
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def scale(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def pad(grid, w, h, bottom_margin=2):
    gh, gw = len(grid), len(grid[0])
    left = (w - gw) // 2
    top = h - gh - bottom_margin
    top = max(1, top)
    rows = ["." * w for _ in range(top)]
    rows += ["." * left + r + "." * (w - gw - left) for r in grid]
    rows += ["." * w for _ in range(h - len(rows))]
    return rows


def shade_col(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])
