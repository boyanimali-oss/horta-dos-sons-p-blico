// Teclado (setas e WASD) e clique direito para andar até um ponto.
const MAPA = {
  ArrowUp: 'cima', KeyW: 'cima', ArrowDown: 'baixo', KeyS: 'baixo',
  ArrowLeft: 'esquerda', KeyA: 'esquerda', ArrowRight: 'direita', KeyD: 'direita',
};
const apertadas = new Set();
let espacoSeguro = false; // Espaço segurado (correr)
let alvoClique = null;
const ouvintes = [];

addEventListener('keydown', e => {
  const d = MAPA[e.code];
  if (d) { apertadas.add(d); alvoClique = null; e.preventDefault(); }
  if (e.code === 'Space') espacoSeguro = true;
  if (!e.repeat) ouvintes.forEach(f => f(e.code));
});
addEventListener('keyup', e => { const d = MAPA[e.code]; if (d) apertadas.delete(d); if (e.code === 'Space') espacoSeguro = false; });
addEventListener('blur', () => { apertadas.clear(); espacoSeguro = false; });

// segurar Espaço enquanto anda = correr
export const correndo = () => espacoSeguro && apertadas.size > 0;
export const andandoPeloTeclado = () => apertadas.size > 0;

export function direcao() {
  let x = 0, y = 0;
  if (apertadas.has('esquerda')) x -= 1;
  if (apertadas.has('direita')) x += 1;
  if (apertadas.has('cima')) y -= 1;
  if (apertadas.has('baixo')) y += 1;
  return { x, y };
}

export function aoApertar(f) { ouvintes.push(f); }

// o último mapa que chamou é o que vale (cada mapa tem sua câmera)
let paraMundoAtual = null, cliqueLigado = false;
export function ligarCliqueDireito(tela, paraMundo) {
  paraMundoAtual = paraMundo;
  if (cliqueLigado) return;
  cliqueLigado = true;
  tela.cv.addEventListener('contextmenu', e => {
    e.preventDefault();
    alvoClique = paraMundoAtual(tela.paraBase(e));
  });
}
export function alvo() { return alvoClique; }
export function limparAlvo() { alvoClique = null; }

// Clique esquerdo e movimento do mouse, em pixels da resolução base.
export function ligarMouse(tela, aoClicar, aoMover) {
  tela.cv.addEventListener('mousedown', e => { if (e.button === 0) aoClicar(tela.paraBase(e)); });
  tela.cv.addEventListener('mousemove', e => aoMover(tela.paraBase(e)));
}
