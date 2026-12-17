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
    atualizar(dt) { tempo += dt; },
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
      // bolsa
      for (let i = 0; i < cfgB.slots; i++) {
        const x = x0 + i * (sw + cfgB.espaco);
        ctx.drawImage(img(i === estado.selecionado ? SLOT_SEL : SLOT), x, y0);
        const item = estado.bolsa[i];
        if (item) ctx.drawImage(img(item), x + cfgB.item[0], y0 + cfgB.item[1]);
      }
    },
  };
}
