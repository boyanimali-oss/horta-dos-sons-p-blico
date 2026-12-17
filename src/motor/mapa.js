// Mapa de tiles: grama variada, água com autotile, caminho de pedras, solo arado, ponte e enfeites do chão.
// O chão é pré-desenhado em canvases (um por quadro da água).
import { info, img } from './assets.js';

const AGUA = ['tiles/agua_autotile_quadro1.png', 'tiles/agua_autotile_quadro2.png'];
const CAMINHO = ['tiles/caminho_pedras_1.png', 'tiles/caminho_pedras_2.png', 'tiles/caminho_pedras_3.png'];
const GRAMA = ['tiles/grama_1.png', 'tiles/grama_2.png', 'tiles/grama_3.png'];
const FLORES = ['tiles/grama_flores_1.png', 'tiles/grama_flores_2.png'];
const SOLO = 'tiles/solo_arado.png';
const PONTE = 'tiles/ponte.png';

export const IMAGENS_CHAO = [...AGUA, ...CAMINHO, ...GRAMA, ...FLORES, SOLO, PONTE, 'tiles/vitoria_regia.png'];

function celulas(retangulos) {
  const s = new Set();
  for (const [x0, y0, x1, y1] of retangulos || [])
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) s.add(x + ',' + y);
  return s;
}

// Regra do ASSETS.md §3: vizinho que não é do mesmo tipo = grama daquele lado.
const TABELA = {
  '1010': 'nw', '1000': 'n', '1001': 'ne', '0010': 'w', '0000': 'c', '0001': 'e',
  '0110': 'sw', '0100': 's', '0101': 'se', '1111': 'single', '1100': 'ns', '0011': 'we',
};
function nomeAutotile(s, x, y) {
  const fora = (dx, dy) => (s.has((x + dx) + ',' + (y + dy)) ? 0 : 1);
  let nome = TABELA['' + fora(0, -1) + fora(0, 1) + fora(-1, 0) + fora(1, 0)] || 'c';
  if (nome === 'c') {
    for (const [n, dx, dy] of [['inner_nw', -1, -1], ['inner_ne', 1, -1], ['inner_sw', -1, 1], ['inner_se', 1, 1]])
      if (fora(dx, dy)) { nome = n; break; }
  }
  return nome;
}

// gerador pseudoaleatório com semente, para a grama sair sempre igual
function rng(semente) {
  let a = semente >>> 0 || 1;
  return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
}

export function criarMapa(dados, tile) {
  const { colunas: C, linhas: L } = dados;
  const agua = celulas(dados.agua), caminho = celulas(dados.caminho);
  const solo = celulas(dados.solo_arado), ponte = celulas(dados.ponte);
  const r = rng(dados.semente_grama);
  const grama = [];
  for (let i = 0; i < C * L; i++) {
    const k = r();
    grama.push(k < dados.chance_flores ? FLORES[i % FLORES.length] : GRAMA[Math.floor(r() * GRAMA.length)]);
  }

  function desenharChao(quadroAgua) {
    const cv = document.createElement('canvas');
    cv.width = C * tile; cv.height = L * tile;
    const g = cv.getContext('2d');
    g.imageSmoothingEnabled = false;
    const peca = (arquivo, s, x, y) => {
      const [sx, sy] = info(arquivo).nomes[nomeAutotile(s, x, y)];
      g.drawImage(img(arquivo), sx, sy, tile, tile, x * tile, y * tile, tile, tile);
    };
    for (let y = 0; y < L; y++) for (let x = 0; x < C; x++) {
      const k = x + ',' + y;
      g.drawImage(img(grama[y * C + x]), x * tile, y * tile);
      if (ponte.has(k)) g.drawImage(img(PONTE), x * tile, y * tile);
      else if (agua.has(k)) peca(AGUA[quadroAgua], agua, x, y);
      else if (caminho.has(k)) g.drawImage(img(CAMINHO[(x * 3 + y) % CAMINHO.length]), x * tile, y * tile); // 3 versões alternadas (ASSETS §3)
      else if (solo.has(k)) g.drawImage(img(SOLO), x * tile, y * tile);
    }
    // enfeites do chão (vitória-régia na água...): [imagem, coluna, linha]
    for (const [arquivo, x, y] of dados.enfeites_chao || []) g.drawImage(img(arquivo), x * tile, y * tile);
    return cv;
  }

  const quadros = AGUA.map((_, i) => desenharChao(i));
  return {
    largura: C * tile, altura: L * tile, tile,
    chao: (i) => quadros[((i % quadros.length) + quadros.length) % quadros.length],
    // água bloqueia, a não ser onde tem ponte
    bloqueado(tx, ty) {
      if (tx < 0 || ty < 0 || tx >= C || ty >= L) return true;
      const k = tx + ',' + ty;
      return agua.has(k) && !ponte.has(k);
    },
  };
}
