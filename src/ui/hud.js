// HUD: contador de moedas (canto superior direito) e bolsa com 5 slots (centro inferior).
import { info, img } from '../motor/assets.js';
import { painel } from './painel.js';
import { escrever } from './fonte.js';

const MOEDA = 'ui/moeda_4quadros.png';
const SLOT = 'ui/slot_bolsa.png';
const SLOT_SEL = 'ui/slot_bolsa_selecionado.png';
export const IMAGENS_HUD = [MOEDA, SLOT, SLOT_SEL];

export function criarHud(tela, ui, estado) {
  let tempo = 0;
  let voando = []; // moedas a caminho do contador: { de, t, valor, chegou }
  let textos = []; // "+100" subindo perto do contador
  const cfgM = ui.moedas, cfgB = ui.bolsa;
  const [sw, sh] = info(SLOT).tamanho;
  const total = cfgB.slots * sw + (cfgB.slots - 1) * cfgB.espaco;
  const x0 = Math.floor((tela.W - total) / 2);
  const y0 = tela.H - cfgB.distancia_fundo;
  const xr = v => (v < 0 ? tela.W + v : v); // negativo = a partir da direita

  const slotEm = (p) => {
    if (p.y < y0 || p.y >= y0 + sh) return -1;
    const i = Math.floor((p.x - x0) / (sw + cfgB.espaco));
    return i >= 0 && i < cfgB.slots && (p.x - x0) % (sw + cfgB.espaco) < sw ? i : -1;
  };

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
    // clique na bolsa seleciona o slot; devolve true se usou o clique
    clicar(p) {
      const i = slotEm(p);
      if (i < 0) return false;
      estado.selecionado = i;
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
      // bolsa (fica transparente quando o jogador ou uma porteira estão atrás dela)
      ctx.save();
      if (this.atras?.({ x: x0, y: y0 - cfgB.margem_transparencia, w: total, h: tela.H - y0 + cfgB.margem_transparencia })) ctx.globalAlpha = cfgB.transparencia;
      for (let i = 0; i < cfgB.slots; i++) {
        const x = x0 + i * (sw + cfgB.espaco);
        ctx.drawImage(img(i === estado.selecionado ? SLOT_SEL : SLOT), x, y0);
        const item = estado.bolsa[i];
        if (item) ctx.drawImage(img(item), x + cfgB.item[0], y0 + cfgB.item[1]);
      }
      ctx.restore();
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
