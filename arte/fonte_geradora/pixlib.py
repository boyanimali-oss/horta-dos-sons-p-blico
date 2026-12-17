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


def _lighten(c, f=1.14, add=10):
    return tuple(min(255, int(v * f) + add) for v in c[:3])


def selout(img, dark=(43, 29, 20)):
    """Contorno colorido: cada pixel de borda usa um tom escuro da cor vizinha (base e pés ficam no escuro puro)."""
    w, h = img.size
    px = img.load()
    filled = [[px[x, y][3] > 0 for x in range(w)] for y in range(h)]
    out = {}
    for y in range(h):
        for x in range(w):
            if filled[y][x]:
                continue
            cols = []
            below = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and filled[ny][nx]:
                    cols.append(px[nx, ny])
                    if dy == -1:
                        below = True
            if not cols:
                continue
            if below and len(cols) == 1:
                out[(x, y)] = dark
                continue
            c = tuple(sum(cc[i] for cc in cols) // len(cols) for i in range(3))
            out[(x, y)] = tuple(int(c[i] * 0.36 + dark[i] * 0.5) for i in range(3))
    for (x, y), c in out.items():
        px[x, y] = (c[0], c[1], c[2], 255)
    return img


def render2(grid, pal, shade=True):
    """Como render(), mas com 3 tons (luz automática à esquerda/topo) e contorno colorido."""
    check(grid)
    h, w = len(grid), len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    def empty(x, y):
        return x < 0 or y < 0 or x >= w or y >= h or grid[y][x] == "."

    def other(x, y, c):
        return empty(x, y) or grid[y][x] != c

    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c == ".":
                continue
            e = pal[c]
            if isinstance(e[0], int):
                col = e
            else:
                base = e[0]
                sh = e[1] if len(e) > 1 and e[1] else None
                hi = e[2] if len(e) > 2 and e[2] else _lighten(base)
                col = base
                if shade and sh and (empty(x + 1, y) or empty(x, y + 1)):
                    col = sh
                elif shade and sh and other(x, y + 1, c) and not empty(x, y + 1) and len(e) > 1:
                    col = base
                elif shade and (empty(x - 1, y) or other(x, y - 1, c)):
                    col = hi
            px[x, y] = rgba(col)
    selout(img)
    return img
