// História de abertura: várias cenas animadas, com a narração letra por letra numa caixa embaixo.
// Enter/Espaço: completa o texto; com o texto completo, vai para a próxima cena.
import { info, img } from '../motor/assets.js';
import { painel } from '../ui/painel.js';
import { estiloLonga, quebrarLinhas, alturaLinha } from '../ui/fonte.js';
import { criarCinematica } from './cinematica.js';

const SETA = 'ui/seta_direita.png';

export async function criarHistoria(tela, ui, historia, T, aoFim, falar = () => {}) {
  const n = ui.narracao;
  let i = -1, cena = null, letras = 0, linhas = [], tempo = 0, trocando = false;

  async function proxima() {
    if (trocando) return;
    trocando = true;
    cena?.parar();
    i++;
    if (i >= historia.cenas.length) { aoFim(); return; }
    const cfg = historia.cenas[i];
    cena = await criarCinematica(tela, ui, cfg, T);
    linhas = quebrarLinhas(tela.ctx, cfg.texto, n.largura_texto);
    letras = 0;
    trocando = false;
    falar(cfg.texto);
  }
  await proxima();
  const total = () => linhas.join('\n').length;

  function avancar() {
    if (letras < total()) letras = total();
    else proxima();
  }
  return {
    atualizar(dt) {
      tempo += dt;
      cena?.atualizar(dt);
      letras = Math.min(total(), letras + dt * ui.dialogo.letras_por_segundo);
    },
    desenhar(ctx) {
      cena?.desenhar(ctx);
      const [x, y, w, h] = n.caixa;
      painel(ctx, x, y, w, h);
      estiloLonga(ctx);
      ctx.fillStyle = ui.cores.texto;
      linhas.join('\n').slice(0, Math.floor(letras)).split('\n')
        .forEach((l, k) => ctx.fillText(l, n.texto[0], n.texto[1] + k * alturaLinha()));
      if (letras >= total() && Math.floor(tempo * 2) % 2 === 0) {
        const [sw, sh] = info(SETA).tamanho;
        ctx.drawImage(img(SETA), x + w - sw - 6, y + h - sh - 5);
      }
    },
    tecla(code) { if (code === 'Enter' || code === 'Space') avancar(); },
    clicar() { avancar(); },
    mover() {},
  };
}
