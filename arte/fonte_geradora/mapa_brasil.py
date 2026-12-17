"""Mapa do Brasil em pixel art (Etapa 11), a partir da malha real das UFs do IBGE.

Gera assets/telas/mapa_brasil.png e a entrada no manifest com a projeção usada, para o jogo
colocar os pinos pela latitude/longitude das cidades. Rodar: python3 mapa_brasil.py
Cores da paleta do jogo; contorno do país #2b1d14; divisas entre estados num marrom mais claro.
"""
import json, math, os
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
ARTE = os.path.dirname(AQUI)
ALTURA = 136  # pixels; a largura sai da projeção

# cor de cada região (IBGE: 1 Sul, 2 Sudeste, 3 Norte, 4 Nordeste, 5 Centro-Oeste), clara e escura alternadas
REGIOES = {
    "3": ("#8ecc67", "#60a650"), "4": ("#f4cf68", "#dca45d"), "5": ("#ca8f52", "#a97248"),
    "2": ("#ebb18c", "#d9926e"), "1": ("#7fa7a0", "#64a297"),
}
DIVISA = "#7b4e2c"
CONTORNO = "#2b1d14"
SOMBRA = "#c7a786"


def hexa(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def main():
    ufs = json.load(open(os.path.join(AQUI, "dados", "brasil_ufs.json")))["ufs"]
    pts = [p for u in ufs for poly in u["poligonos"] for ring in poly for p in ring]
    lon0, lon1 = min(p[0] for p in pts), max(p[0] for p in pts)
    lat0, lat1 = min(p[1] for p in pts), max(p[1] for p in pts)
    k = math.cos(math.radians((lat0 + lat1) / 2))  # equirretangular corrigida no meio do país
    largura = round(ALTURA * (lon1 - lon0) * k / (lat1 - lat0))
    W, H = largura + 2, ALTURA + 2  # 1 px de folga para o contorno (e a sombra embaixo)

    def xy(lon, lat):
        return (1 + (lon - lon0) / (lon1 - lon0) * (largura - 1), 1 + (lat1 - lat) / (lat1 - lat0) * (ALTURA - 1))

    # 1) pinta o índice de cada estado (sem suavização)
    idx = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(idx)
    for i, u in enumerate(ufs, 1):
        for poly in u["poligonos"]:
            d.polygon([xy(*p) for p in poly[0]], fill=i)
            for buraco in poly[1:]:
                d.polygon([xy(*p) for p in buraco], fill=0)
    px = idx.load()

    # 2) cores: região (clara/escura alternando), divisas e contorno
    ordem = {}
    for u in ufs:
        ordem.setdefault(u["regiao"], []).append(u["uf"])
    out = Image.new("RGBA", (W, H + 1), (0, 0, 0, 0))
    o = out.load()
    for y in range(H):
        for x in range(W):
            i = px[x, y]
            if not i:
                continue
            u = ufs[i - 1]
            viz = [px[x + dx, y + dy] if 0 <= x + dx < W and 0 <= y + dy < H else 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if 0 in viz:
                cor = CONTORNO
            elif any(v != i for v in viz[:1] + viz[2:3]):  # divisa só à direita e embaixo: linha de 1 px
                cor = DIVISA
            else:
                cor = REGIOES[u["regiao"]][sorted(ordem[u["regiao"]]).index(u["uf"]) % 2]
            o[x, y] = hexa(cor)
    # sombra de 1 px embaixo do país
    for y in range(H, 0, -1):
        for x in range(W):
            if o[x, y][3] == 0 and o[x, y - 1][3] and o[x, y - 1] == hexa(CONTORNO):
                o[x, y] = hexa(SOMBRA)
    destino = os.path.join(ARTE, "assets", "telas", "mapa_brasil.png")
    out.save(destino)

    man_path = os.path.join(ARTE, "manifest.json")
    man = json.load(open(man_path))
    man["arquivos"]["telas/mapa_brasil.png"] = {
        "tamanho": [out.width, out.height], "tipo": "mapa",
        "obs": "gerado por fonte_geradora/mapa_brasil.py a partir da malha de UFs do IBGE",
        "projecao": {"tipo": "equirretangular", "lon_min": lon0, "lon_max": lon1, "lat_min": lat0, "lat_max": lat1,
                     "x0": 1, "y0": 1, "largura": largura - 1, "altura": ALTURA - 1},
    }
    json.dump(man, open(man_path, "w"), ensure_ascii=False, indent=1)
    print(destino, out.size)


if __name__ == "__main__":
    main()
