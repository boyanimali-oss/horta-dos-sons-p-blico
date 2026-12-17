// Canvas na resolução base, ampliado por fator inteiro, sempre nearest-neighbor.
export function criarTela(base, alvo = document.body) {
  const [W, H] = base;
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  cv.style.imageRendering = 'pixelated';
  alvo.appendChild(cv);
  const ctx = cv.getContext('2d');
  const tela = { cv, ctx, W, H, escala: 1 };
  function ajustar() {
    const e = Math.max(1, Math.floor(Math.min(innerWidth / W, innerHeight / H)));
    tela.escala = e;
    cv.style.width = W * e + 'px';
    cv.style.height = H * e + 'px';
    ctx.imageSmoothingEnabled = false;
  }
  addEventListener('resize', ajustar);
  ajustar();
  // posição do mouse em pixels da resolução base
  tela.paraBase = (ev) => {
    const r = cv.getBoundingClientRect();
    return { x: Math.floor((ev.clientX - r.left) / tela.escala), y: Math.floor((ev.clientY - r.top) / tela.escala) };
  };
  return tela;
}
