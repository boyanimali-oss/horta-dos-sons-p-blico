// HUD: contador de moedas (canto superior direito) e mochila (ícone no centro de baixo; clique abre e fecha
// os 10 espaços; clique num espaço põe o item na mão).
import { info, img } from '../motor/assets.js';
import { painel } from './painel.js';
import { escrever, medir } from './fonte.js';

const MOEDA = 'ui/moeda_4quadros.png';
const SLOT = 'ui/slot_bolsa.png';
const SLOT_SEL = 'ui/slot_bolsa_selecionado.png';
const MOCHILA = 'ui/mochila.png';
export const IMAGENS_HUD = [MOEDA, SLOT, SLOT_SEL, MOCHILA];

// simAtual(): simulação em uso (mochila e item na mão)
export function criarHud(tela, ui, estado, simAtual) {
  let tempo = 0;
  let voando = []; // moedas a caminho do contador: { de, t, valor, chegou }
  let textos = []; // "+100" subindo perto do contador
  const cfgM = ui.moedas, cfgB = ui.mochila;
  const [sw, sh] = info(SLOT).tamanho, [mw, mh] = info(MOCHILA).tamanho;
  const xr = v => (v < 0 ? tela.W + v : v); // negativo = a partir da direita
  // ícone da mochila (num espaço da bolsa) e, aberta, a grade de espaços em cima dele
  const ix = Math.floor((tela.W - sw) / 2), iy = tela.H - cfgB.distancia_fundo;
  const total = cfgB.colunas * sw + (cfgB.colunas - 1) * cfgB.espaco;
  const gx = Math.floor((tela.W - total) / 2);
  const linhas = () => Math.ceil(simAtual().mochila.slots.length / cfgB.colunas);
  const gy = () => iy - cfgB.acima - linhas() * (sh + cfgB.espaco);
  const posSlot = i => ({ x: gx + (i % cfgB.colunas) * (sw + cfgB.espaco), y: gy() + Math.floor(i / cfgB.colunas) * (sh + cfgB.espaco) });
  const dentro = (p, x, y, w, h) => p.x >= x && p.x < x + w && p.y >= y && p.y < y + h;
  let aberta = false;
  const slotEm = p => simAtual().mochila.slots.findIndex((_, i) => { const q = posSlot(i); return dentro(p, q.x, q.y, sw, sh); });
  function desenharQtd(ctx, n, x, y) {
    if (n <= 1) return;
    const s = String(n), tx = x + sw - 2 - medir(s), ty = y + sh - 9;
    escrever(ctx, s, tx + 1, ty + 1, ui.cores.texto);
    escrever(ctx, s, tx, ty, ui.cores.texto_moedas);
  }

  return {
    atualizar(dt) {
      tempo += dt;
      const mv = ui.moeda_voando;
      for (const m of voando) {
        m.t += dt / mv.duracao;
        if (m.t >= 1 && !m.chegou) {
          m.chegou = true;
          estado.moedas += m.valor;
          textos.push({ t: 0, texto: mv.texto_mais.replace('{valor}', m.valor) });
          m.fim?.();
        }
      }
      voando = voando.filter(m => !m.chegou);
      for (const t of textos) t.t += dt / mv.tempo_texto;
      textos = textos.filter(t => t.t < 1);
    },
    // moeda sai de "de" (pixels da tela) e voa até o contador; o valor entra quando ela chega
    voarMoeda(de, valor) {
      return new Promise(fim => voando.push({ de, t: 0, valor, chegou: false, fim }));
    },
    get aberta() { return aberta; },
    alternar() { aberta = !aberta; },
    fechar() { aberta = false; },
    // clique no ícone abre/fecha; com a mochila aberta, clique num espaço põe o item na mão (de novo: tira)
    clicar(p) {
      if (dentro(p, ix, iy, sw, sh)) { aberta = !aberta; return true; }
      if (!aberta) return false;
      const i = slotEm(p), sim = simAtual();
      if (i < 0) return false;
      if (sim.mochila.slots[i]) sim.mao = sim.mao === i ? null : i;
      return true;
    },
    desenhar(ctx) {
      // moedas
      const [px, py, pw, ph] = cfgM.painel;
      painel(ctx, xr(px), py, pw, ph);
      const m = info(MOEDA);
      const q = Math.floor(tempo * m.fps) % m.quadros;
      const [qw, qh] = m.quadro;
      ctx.drawImage(img(MOEDA), q * qw, 0, qw, qh, xr(cfgM.icone[0]), cfgM.icone[1], qw, qh);
      escrever(ctx, String(estado.moedas), xr(cfgM.texto[0]), cfgM.texto[1], ui.cores.texto);
      // mochila (fica transparente quando o jogador ou uma porteira estão atrás dela)
      const sim = simAtual();
      ctx.save();
      if (!aberta && this.atras?.({ x: ix, y: iy - cfgB.margem_transparencia, w: sw, h: tela.H - iy + cfgB.margem_transparencia })) ctx.globalAlpha = cfgB.transparencia;
      ctx.drawImage(img(aberta ? SLOT_SEL : SLOT), ix, iy);
      ctx.drawImage(img(MOCHILA), ix + Math.floor((sw - mw) / 2), iy + Math.floor((sh - mh) / 2));
      ctx.restore();
      if (aberta) {
        const n = linhas(), [px, py] = [gx - cfgB.borda, gy() - cfgB.borda];
        painel(ctx, px, py, total + 2 * cfgB.borda, n * (sh + cfgB.espaco) - cfgB.espaco + 2 * cfgB.borda);
        sim.mochila.slots.forEach((s, i) => {
          const q = posSlot(i);
          ctx.drawImage(img(i === sim.mao ? SLOT_SEL : SLOT), q.x, q.y);
          if (s) { ctx.drawImage(img(s.item), q.x + cfgB.item[0], q.y + cfgB.item[1]); desenharQtd(ctx, s.qtd, q.x, q.y); }
        });
      }
    },
    // por cima de tudo (até da caixa de diálogo)
    desenharPorCima(ctx) {
      // moedas voando (arco até o ícone do contador)
      const m = info(MOEDA), [qw2, qh2] = m.quadro, alvo = { x: xr(cfgM.icone[0]), y: cfgM.icone[1] };
      for (const v of voando) {
        const t = Math.min(1, v.t), e = 1 - (1 - t) * (1 - t);
        const x = v.de.x + (alvo.x - v.de.x) * e, y = v.de.y + (alvo.y - v.de.y) * e - Math.sin(Math.PI * t) * ui.moeda_voando.altura_arco;
        ctx.drawImage(img(MOEDA), (Math.floor(tempo * m.fps * 2) % m.quadros) * qw2, 0, qw2, qh2, Math.round(x), Math.round(y), qw2, qh2);
      }
      for (const t of textos) {
        const x = xr(cfgM.texto[0]), y = cfgM.painel[1] + cfgM.painel[3] + 3 - Math.round(t.t * 6);
        escrever(ctx, t.texto, x + 1, y + 1, ui.cores.texto);
        escrever(ctx, t.texto, x, y, ui.cores.texto_moedas);
      }
    },
  };
}
