// HUD da fazendinha: relógio (estação, dia e hora) no canto de cima à esquerda
// e a barra de ferramentas na esquerda (a cesta mostra quanto tem dentro).
import { info, img } from '../motor/assets.js';
import { painel } from './painel.js';
import { escrever, medir } from './fonte.js';

const SLOT = 'ui/slot_bolsa.png';
const SLOT_SEL = 'ui/slot_bolsa_selecionado.png';
const dois = n => String(n).padStart(2, '0');

// simAtual(): simulação em uso; cfg = dados/fazendinha.json; textos = dados/fazendinha.json -> nomes
export function criarHudFazendinha(tela, ui, simAtual, cfg) {
  const R = ui.relogio, F = ui.ferramentas;
  const [sw, sh] = info(SLOT).tamanho;
  let nomeAte = 0, tempo = 0;
  const slotY = i => F.y + i * (sh + F.espaco);
  const slotEm = p => {
    if (p.x < F.x || p.x >= F.x + sw) return -1;
    const i = Math.floor((p.y - F.y) / (sh + F.espaco));
    return i >= 0 && i < cfg.ferramentas.length && (p.y - F.y) % (sh + F.espaco) < sh ? i : -1;
  };
  return {
    atualizar(dt) { tempo += dt; },
    mostrarNome() { nomeAte = tempo + F.nome_segundos; },
    clicar(p) {
      const i = slotEm(p);
      if (i < 0) return false;
      simAtual().ferramentas.escolher(i);
      this.mostrarNome();
      return true;
    },
    // atras(r): algo importante (o jogador) está atrás deste retângulo? então fica transparente
    desenhar(ctx, atras) {
      const sim = simAtual(), t = sim.tempo;
      // relógio: [ícone da estação] DIA 3   08:30
      const texto = `${R.dia} ${t.dia}`, hora = `${dois(t.hora % 24)}:${dois(t.minuto)}`;
      const w = R.texto_x + medir(texto) + R.espaco_hora + medir(hora) + R.folga;
      const [x, y, , h] = R.painel;
      painel(ctx, x, y, w, h);
      ctx.drawImage(img(cfg.icones_estacoes[t.estacao]), x + R.icone[0], y + R.icone[1]);
      escrever(ctx, texto, x + R.texto_x, y + R.texto_y, ui.cores.texto);
      escrever(ctx, hora, x + w - R.folga - medir(hora), y + R.texto_y, ui.cores.texto);
      // ferramentas
      ctx.save();
      if (atras?.({ x: F.x, y: F.y, w: sw + F.margem_transparencia, h: slotY(cfg.ferramentas.length) - F.y })) ctx.globalAlpha = F.transparencia;
      cfg.ferramentas.forEach((f, i) => {
        const sy = slotY(i), sel = i === sim.ferramentas.indice;
        ctx.drawImage(img(sel ? SLOT_SEL : SLOT), F.x, sy);
        ctx.drawImage(img(f.icone), F.x + F.icone[0], sy + F.icone[1]);
        if (f.acao === 'colher') {
          const n = sim.cesta.quantidade();
          if (n) {
            const s = String(n), tx = F.x + sw - 2 - medir(s), ty = sy + sh - 9;
            escrever(ctx, s, tx + 1, ty + 1, ui.cores.texto);
            escrever(ctx, s, tx, ty, ui.cores.texto_moedas);
          }
        }
      });
      ctx.restore();
      // nome da ferramenta ao trocar
      if (tempo < nomeAte) {
        const f = sim.ferramentas.atual, nome = f.nome, sy = slotY(sim.ferramentas.indice);
        const pw = medir(nome) + 12;
        painel(ctx, F.x + sw + 2, sy + 1, pw, 20);
        escrever(ctx, nome, F.x + sw + 8, sy + 7, ui.cores.texto);
      }
    },
  };
}
