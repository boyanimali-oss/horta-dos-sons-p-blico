// Fonte bitmap 5x7 do manifest (só maiúsculas, números e alguns acentos) e a fonte longa (Pixelify Sans).
import { info } from '../motor/assets.js';
import { recolorida } from './painel.js';

const FONTE = 'fonte/fonte_5x7.png';
export const IMAGENS_FONTE = [FONTE];
const ESPACO_LETRAS = 1;

function glifo(c) {
  const g = info(FONTE).glifos;
  return g[c] || g[c.normalize('NFD')[0]] || g[' '];
}

export function medir(texto, espaco = ESPACO_LETRAS) {
  let w = 0;
  for (const c of texto.toUpperCase()) w += glifo(c).w + espaco;
  return Math.max(0, w - espaco);
}

// Escreve em maiúsculas. alinhar: 'esquerda' | 'centro'
export function escrever(ctx, texto, x, y, cor, alinhar = 'esquerda', espaco = ESPACO_LETRAS) {
  const folha = recolorida(FONTE, cor);
  let cx = Math.round(alinhar === 'centro' ? x - medir(texto, espaco) / 2 : x);
  for (const c of texto.toUpperCase()) {
    const g = glifo(c);
    // letras com acento são mais altas: alinha pela base das outras (7 px)
    const alto = info(FONTE).glifos['A'].h;
    ctx.drawImage(folha, g.x, g.y, g.w, g.h, cx, Math.round(y) - (g.h - alto) * (c === 'Ç' ? 0 : 1), g.w, g.h);
    cx += g.w + espaco;
  }
}

// ---- fonte longa ----
let longa = null;
export async function carregarFonteLonga(cfg) {
  const f = new FontFace(cfg.familia, `url(${cfg.arquivo})`);
  await f.load();
  document.fonts.add(f);
  longa = cfg;
}
export function estiloLonga(ctx) { ctx.font = `${longa.tamanho}px "${longa.familia}"`; ctx.textBaseline = 'top'; }
export function alturaLinha() { return longa.altura_linha; }

export function quebrarLinhas(ctx, texto, largura) {
  estiloLonga(ctx);
  const linhas = [];
  for (const par of texto.split('\n')) {
    let atual = '';
    for (const p of par.split(' ')) {
      const teste = atual ? atual + ' ' + p : p;
      if (ctx.measureText(teste).width > largura && atual) { linhas.push(atual); atual = p; }
      else atual = teste;
    }
    linhas.push(atual);
  }
  return linhas;
}
