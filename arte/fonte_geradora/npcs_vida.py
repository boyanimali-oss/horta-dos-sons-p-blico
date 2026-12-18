"""Vida dos NPCs: balões de humor que aparecem em cima da cabeça (feliz, triste, pensando).
Contorno #2b1d14, mesmo estilo da interface. Gera direto em ../assets e atualiza ../manifest.json.
Uso: python3 npcs_vida.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixlib import render, scale  # noqa: E402

ARTE = os.path.dirname(HERE)
A = os.path.join(ARTE, "assets")
MAN = os.path.join(ARTE, "manifest.json")
manifest = json.load(open(MAN, encoding="utf-8"))

BALAO = [
    ".wwwwwwwww.",
    "wwwwwwwwwww",
    "wwwwwwwwwww",
    "wwwwwwwwwww",
    "wwwwwwwwwww",
    "wwwwwwwwwww",
    "wwwwwwwwwww",
    ".wwwwwwwww.",
    "...www.....",
    "...ww......",
    "...w.......",
]
SIMBOLOS = {
    "feliz": ["..r.r..", ".rrrrr.", ".rrrrr.", "..rrr..", "...r..."],
    "triste": ["...b...", "..bbb..", ".bbbbb.", ".bbbbb.", "..bbb.."],
    "pensando": [".......", ".......", "k.k.k..", ".......", "......."],
    "apaixonado": ["rr.....", "rrr.rr.", ".r.rrrr", "...rrrr", "....rr."],
    "chateado": ["g.....g", ".g...g.", ".......", "..ggg..", ".g...g."],
}
PAL = {"w": ((252, 248, 236), (214, 206, 190)), "r": (220, 60, 70), "b": (70, 140, 220), "k": (90, 70, 56), "g": (110, 90, 80)}


def balao(nome):
    g = [list(r) for r in BALAO]
    for y, row in enumerate(SIMBOLOS[nome]):
        for x, c in enumerate(row):
            if c != ".":
                g[1 + y][2 + x] = c
    return render(["".join(r) for r in g], PAL)


if __name__ == "__main__":
    from PIL import Image
    prev = Image.new("RGBA", (16 * len(SIMBOLOS), 16), (120, 170, 90, 255))
    for i, n in enumerate(SIMBOLOS):
        im = balao(n)
        rel = f"ui/emote_{n}.png"
        im.save(os.path.join(A, rel))
        manifest["arquivos"][rel] = {"tamanho": list(im.size), "tipo": "ui", "obs": "balão de humor em cima da cabeça do NPC (base do balão = ponta)"}
        prev.paste(im, (i * 16 + 1, 1), im)
    json.dump(manifest, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    scale(prev, 6).save("/tmp/previa_emotes.png")
    print("ok")
