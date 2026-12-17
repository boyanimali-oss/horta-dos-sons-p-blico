// Tela de título: fundo, portal fixo e a placa descendo pelas correntes com um balanço no fim.
import { carregarImagens, info, img } from '../motor/assets.js';
import { escrever, medir } from '../ui/fonte.js';
import { painel } from '../ui/painel.js';

const FUNDO = 'telas/titulo_fundo.png', PORTAL = 'ui/portal_entrada.png', PLACA = 'ui/placa_titulo.png', CORRENTE = 'ui/corrente.png';

// texto com contorno de 1 px (desenha 8 vezes em volta e depois por cima)
export function escreverContornado(ctx, texto, x, y, cor, contorno, alinhar) {
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1]])
    escrever(ctx, texto, x + dx, y + dy, contorno, alinhar);
  escrever(ctx, texto, x, y, cor, alinhar);
}

// opcoes.temJogo: há jogo salvo (Enter continua e aparece o botão NOVO JOGO, que pede confirmação)
export async function criarTitulo(tela, ui, textos, aoComecar, opcoes = {}) {
  await carregarImagens([FUNDO, PORTAL, PLACA, CORRENTE]);
  const c = ui.titulo;
  const [pw] = info(PORTAL).tamanho, [lw, lh] = info(PLACA).tamanho, [cw, ch] = info(CORRENTE).tamanho;
  const px = Math.round((tela.W - pw) / 2), py = c.portal_y;
  const lx = px + Math.round((pw - lw) / 2), ly = py + c.placa_topo_no_portal, vigaY = py + c.viga_y_no_portal;
  let t = 0, pronto = false;
  let temJogo = !!opcoes.temJogo, confirmando = false, escolhaSim = false;
  const N = ui.titulo.novo_jogo, T = textos.titulo;
  const dentro = (p, [x, y, w, h]) => p && p.x >= x && p.x < x + w && p.y >= y && p.y < y + h;
  const botoesConfirmar = () => {
    const [x, y, w, h] = N.confirmar, [bw, bh] = N.botao_confirmar, by = y + h - bh - 8, meio = x + w / 2;
    return { sim: [meio - bw - 6, by, bw, bh], nao: [meio + 6, by, bw, bh] };
  };
  function responder(sim) {
    confirmando = false;
    if (sim) { temJogo = false; opcoes.aoNovoJogo?.(); }
  }
  function botao(ctx, [x, y, w, h], texto, cor) {
    painel(ctx, x, y, w, h, cor);
    escreverContornado(ctx, texto, x + w / 2, y + Math.round((h - 7) / 2), c.cor_texto, c.cor_contorno, 'centro');
  }

  // posição da placa: queda com desaceleração (bate e para), depois balanço que diminui
  function placaY() {
    const k = Math.min(1, t / c.queda_segundos);
    const e = 1 - Math.pow(1 - k, 3);
    return Math.round(c.placa_inicio_y + (ly - c.placa_inicio_y) * e);
  }
  function angulo() {
    const tb = t - c.queda_segundos;
    if (tb < 0 || tb > c.balanco_segundos) return 0;
    const fase = (tb / c.balanco_segundos) * c.balanco_oscilacoes * Math.PI * 2;
    return (c.balanco_graus * Math.PI / 180) * Math.sin(fase) * (1 - tb / c.balanco_segundos);
  }

  return {
    atualizar(dt) { t += dt; pronto = t > c.queda_segundos + c.balanco_segundos; },
    desenhar(ctx) {
      ctx.drawImage(img(FUNDO), 0, 0);
      ctx.drawImage(img(PORTAL), px, py);
      const y = placaY(), a = angulo();
      // placa + correntes giram juntas em volta do ponto da viga
      ctx.save();
      ctx.translate(tela.W / 2, vigaY);
      ctx.rotate(a);
      ctx.translate(-tela.W / 2, -vigaY);
      const topoCorrente = y > vigaY ? vigaY : -ch;
      for (const cx of [lx + c.corrente_da_ponta, lx + lw - c.corrente_da_ponta - cw])
        for (let yy = topoCorrente; yy < y; yy += ch) ctx.drawImage(img(CORRENTE), 0, 0, cw, Math.min(ch, y - yy), cx, yy, cw, Math.min(ch, y - yy));
      ctx.drawImage(img(PLACA), lx, y);
      ctx.restore();
      if (pronto && !confirmando && Math.floor(t / c.pisca_segundos) % 2 === 0)
        escreverContornado(ctx, temJogo ? T.continuar : T.aperte, tela.W / 2, temJogo ? N.texto_continuar_y : c.texto_y, c.cor_texto, c.cor_contorno, 'centro');
      if (pronto && temJogo) botao(ctx, N.botao, T.novo_jogo, N.cor_botao);
      if (confirmando) {
        ctx.fillStyle = N.sombra; ctx.fillRect(0, 0, tela.W, tela.H);
        const [x, y, w] = N.confirmar;
        painel(ctx, ...N.confirmar, N.cor_painel);
        T.confirmar.forEach((l, i) => escrever(ctx, l, x + w / 2, y + 10 + i * 11, ui.cores.texto, 'centro'));
        const b = botoesConfirmar();
        botao(ctx, b.sim, T.sim, escolhaSim ? N.cor_sim : N.cor_desligado);
        botao(ctx, b.nao, T.nao, escolhaSim ? N.cor_desligado : N.cor_nao);
      }
    },
    tecla(code) {
      if (confirmando) {
        if (code === 'KeyS') responder(true);
        else if (code === 'KeyN' || code === 'Escape') responder(false);
        else if (['ArrowLeft', 'ArrowRight', 'KeyA', 'KeyD', 'Tab'].includes(code)) escolhaSim = !escolhaSim;
        else if (code === 'Enter' || code === 'Space') responder(escolhaSim);
        return true;
      }
      if (!pronto) { t = c.queda_segundos + c.balanco_segundos; return true; }
      if (code === 'Enter' || code === 'Space') aoComecar();
      else if (code === 'KeyN' && temJogo) { confirmando = true; escolhaSim = false; }
      return true;
    },
    clicar(p) {
      if (!pronto) { t = c.queda_segundos + c.balanco_segundos; return true; }
      if (confirmando) {
        const b = botoesConfirmar();
        if (dentro(p, b.sim)) responder(true); else if (dentro(p, b.nao)) responder(false);
        return true;
      }
      if (temJogo && dentro(p, N.botao)) { confirmando = true; escolhaSim = false; return true; }
      aoComecar();
      return true;
    },
    mover() {},
  };
}
