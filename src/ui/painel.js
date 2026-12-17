// Painel 9-slice (bordas do manifest) com tinta opcional, e utilitário de tingir imagens.
import { info, img } from '../motor/assets.js';

const PAINEL = 'ui/painel_9slice.png';
const tingidas = new Map();

// Multiplica a imagem pela cor, mantendo a transparência (o contorno escuro continua escuro).
export function tingida(caminho, cor) {
  if (!cor) return img(caminho);
  const k = caminho + cor;
  if (!tingidas.has(k)) {
    const base = img(caminho);
    const cv = document.createElement('canvas');
    cv.width = base.width; cv.height = base.height;
    const g = cv.getContext('2d');
    g.drawImage(base, 0, 0);
    g.globalCompositeOperation = 'multiply';
    g.fillStyle = cor; g.fillRect(0, 0, cv.width, cv.height);
    g.globalCompositeOperation = 'destination-in';
    g.drawImage(base, 0, 0);
    tingidas.set(k, cv);
  }
  return tingidas.get(k);
}

// Recolore (troca a cor dos pixels, mantendo a forma). Usado na fonte bitmap.
export function recolorida(caminho, cor) {
  const k = caminho + '|' + cor;
  if (!tingidas.has(k)) {
    const base = img(caminho);
    const cv = document.createElement('canvas');
    cv.width = base.width; cv.height = base.height;
    const g = cv.getContext('2d');
    g.drawImage(base, 0, 0);
    g.globalCompositeOperation = 'source-in';
    g.fillStyle = cor; g.fillRect(0, 0, cv.width, cv.height);
    tingidas.set(k, cv);
  }
  return tingidas.get(k);
}

// Desenha o painel esticando só o miolo. cor = tinta opcional (ex.: etiqueta amarela).
export function painel(ctx, x, y, w, h, cor) {
  const fonte = tingida(PAINEL, cor);
  const b = info(PAINEL).borda;
  const [W, H] = info(PAINEL).tamanho;
  const mw = W - 2 * b, mh = H - 2 * b;
  x = Math.round(x); y = Math.round(y);
  const cols = [[0, b, x, b], [b, mw, x + b, w - 2 * b], [W - b, b, x + w - b, b]];
  const lins = [[0, b, y, b], [b, mh, y + b, h - 2 * b], [H - b, b, y + h - b, b]];
  for (const [sx, sw, dx, dw] of cols) for (const [sy, sh, dy, dh] of lins)
    if (dw > 0 && dh > 0) ctx.drawImage(fonte, sx, sy, sw, sh, dx, dy, dw, dh);
}

export const IMAGENS_PAINEL = [PAINEL];
