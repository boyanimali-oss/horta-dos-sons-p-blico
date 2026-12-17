// Tela de título: fundo, portal fixo e a placa descendo pelas correntes com um balanço no fim.
import { carregarImagens, info, img } from '../motor/assets.js';
import { escrever } from '../ui/fonte.js';

const FUNDO = 'telas/titulo_fundo.png', PORTAL = 'ui/portal_entrada.png', PLACA = 'ui/placa_titulo.png', CORRENTE = 'ui/corrente.png';

// texto com contorno de 1 px (desenha 8 vezes em volta e depois por cima)
export function escreverContornado(ctx, texto, x, y, cor, contorno, alinhar) {
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1]])
    escrever(ctx, texto, x + dx, y + dy, contorno, alinhar);
  escrever(ctx, texto, x, y, cor, alinhar);
}

export async function criarTitulo(tela, ui, textos, aoComecar) {
  await carregarImagens([FUNDO, PORTAL, PLACA, CORRENTE]);
  const c = ui.titulo;
  const [pw] = info(PORTAL).tamanho, [lw, lh] = info(PLACA).tamanho, [cw, ch] = info(CORRENTE).tamanho;
  const px = Math.round((tela.W - pw) / 2), py = c.portal_y;
  const lx = px + Math.round((pw - lw) / 2), ly = py + c.placa_topo_no_portal, vigaY = py + c.viga_y_no_portal;
  let t = 0, pronto = false;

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
      if (pronto && Math.floor(t / c.pisca_segundos) % 2 === 0)
        escreverContornado(ctx, textos.titulo.aperte, tela.W / 2, c.texto_y, c.cor_texto, c.cor_contorno, 'centro');
    },
    tecla(code) {
      if (code === 'Enter' || code === 'Space') { if (pronto) aoComecar(); else t = c.queda_segundos + c.balanco_segundos; }
      return true;
    },
    clicar() { if (pronto) aoComecar(); else t = c.queda_segundos + c.balanco_segundos; return true; },
    mover() {},
  };
}
