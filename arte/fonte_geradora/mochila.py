"""Mochila e presentes (etapa 15): rosa (item coletável), ícone da mochila, microfone ligado/desligado.
Mesmo estilo dos itens (render2) e da interface (contorno #2b1d14). Gera em ../assets e atualiza ../manifest.json.
Uso: python3 mochila.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixlib import render2, render, pad, scale  # noqa: E402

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


ROSA = [
    "...rrr....",
    "..rRrrr...",
    ".rrrRrrr..",
    ".rRrrrRr..",
    "..rrrrr...",
    "...rrr.l..",
    "....g.ll..",
    "..l.g.l...",
    "..llg.....",
    "....g.....",
    "....g.....",
]
MOCHILA = [
    "....hhhhhh....",
    "...h......h...",
    "..bbbbbbbbbb..",
    ".bBbbbbbbbbbb.",
    ".bbbbbbbbbbbb.",
    ".bbffffffffbb.",
    ".bbfFfffffffb.",
    ".bbffffffffbb.",
    ".bbffffkfffbb.",
    ".bbffffffffbb.",
    ".bbbbbbbbbbbb.",
    "..bbbbbbbbbb..",
]
MIC = [
    "..mmm..",
    ".mMmmm.",
    ".mmmmm.",
    ".mmmmm.",
    "..mmm..",
    "...a...",
    "...a...",
    "...a...",
    "..aaa..",
]
MIC_OFF = [
    "x.mmm..",
    ".xMmmm.",
    ".mxmmm.",
    ".mmxmm.",
    "..mmx..",
    "...ax..",
    "...a.x.",
    "...a..x",
    "..aaa..",
]

if __name__ == "__main__":
    save(render2(pad(ROSA, 16, 16, 2), {"r": ((214, 46, 70), (160, 30, 50)), "R": (250, 120, 140), "g": (70, 140, 60), "l": ((90, 170, 70), (60, 120, 50))}),
         "itens/rosa.png", tipo="item_coletavel", palavra="rosa")
    save(render2(pad(MOCHILA, 18, 18, 2), {"h": (120, 76, 44), "b": ((176, 106, 60), (132, 78, 42)), "B": (214, 150, 96),
                                            "f": ((200, 132, 76), (160, 100, 56)), "F": (226, 170, 110), "k": (250, 210, 80)}),
         "ui/mochila.png", tipo="ui", obs="ícone da mochila (clique abre/fecha)")
    pal = {"m": ((196, 202, 214), (150, 156, 170)), "M": (240, 244, 250), "a": (120, 84, 50), "x": (220, 50, 50)}
    save(render(MIC, pal), "ui/microfone.png", tipo="ui", obs="NPC ouvindo o microfone (canto de baixo à direita do retrato)")
    save(render(MIC_OFF, pal), "ui/microfone_desligado.png", tipo="ui", obs="microfone desligado pela criança")
    json.dump(manifest, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from PIL import Image
    prev = Image.new("RGBA", (80, 20), (120, 170, 90, 255))
    for i, n in enumerate(["itens/rosa.png", "ui/mochila.png", "ui/microfone.png", "ui/microfone_desligado.png"]):
        im = Image.open(os.path.join(A, n)); prev.paste(im, (i * 20 + 1, 1), im)
    scale(prev, 6).save("/tmp/previa_mochila.png")
    print("ok")
