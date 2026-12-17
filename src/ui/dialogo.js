// Caixa de diálogo reutilizável: painel 9-slice, retrato, etiqueta com o nome,
// texto letra por letra, Espaço/Enter/clique para avançar e botões de escolha.
import { img, info } from '../motor/assets.js';
import { painel } from './painel.js';
import { escrever, medir, estiloLonga, quebrarLinhas, alturaLinha } from './fonte.js';

const SETA = 'ui/seta_direita.png';
export const IMAGENS_DIALOGO = [SETA];

export function criarDialogo(tela, ui) {
  const c = ui.dialogo, cores = ui.cores;
  let atual = null; // { quem, paginas, pagina, letras, escolhas, sel, resolver, tempo }

  function montarPagina(d) {
    const fala = d.falas[d.indice];
    const linhas = quebrarLinhas(tela.ctx, fala.texto, c.largura_texto);
    const max = fala.escolhas ? Math.min(2, c.linhas_max) : c.linhas_max;
    d.paginas = [];
    for (let i = 0; i < linhas.length; i += max) d.paginas.push(linhas.slice(i, i + max));
    d.pagina = 0; d.letras = 0; d.sel = 0;
    d.escolhas = fala.escolhas || null;
  }
  const textoPagina = d => d.paginas[d.pagina].join('\n');
  const paginaCompleta = d => d.letras >= textoPagina(d).length;
  const ultimaPagina = d => d.pagina === d.paginas.length - 1;

  function botoes(d) {
    if (!d.escolhas || !ultimaPagina(d) || !paginaCompleta(d)) return [];
    const y = c.texto[1] + d.paginas[d.pagina].length * alturaLinha() + 4;
    let x = c.texto[0];
    return d.escolhas.map((e, i) => {
      const w = Math.max(c.botao_largura_min, medir(e.rotulo) + c.botao_folga);
      const b = { x, y: Math.max(y, c.caixa[1] + 26), w, h: c.botao_altura, i };
      x += w + c.botao_espaco;
      return b;
    });
  }

  function avancar() {
    const d = atual;
    if (!paginaCompleta(d)) { d.letras = textoPagina(d).length; return; }
    if (!ultimaPagina(d)) { d.pagina++; d.letras = 0; return; }
    if (d.escolhas) { escolher(d.sel); return; }
    proxima();
  }
  function escolher(i) {
    const d = atual;
    d.resultado.push(d.escolhas[i].valor);
    d.ultimaEscolha = d.escolhas[i].rotulo;
    proxima();
  }
  function proxima() {
    const d = atual;
    d.indice++;
    if (d.indice >= d.falas.length) { atual = null; d.resolver(d.resultado); return; }
    const f = d.falas[d.indice];
    if (d.ultimaEscolha) f.texto = f.texto.replaceAll('{escolha}', d.ultimaEscolha);
    montarPagina(d);
  }

  return {
    get aberto() { return !!atual; },
    // falas: [{texto, escolhas?:[{rotulo, valor}]}]. Devolve a lista de valores escolhidos.
    abrir({ nome = '', retrato = null, falas }) {
      return new Promise(resolver => {
        atual = { nome, retrato, falas: falas.map(f => ({ ...f })), indice: 0, resultado: [], resolver, tempo: 0 };
        montarPagina(atual);
      });
    },
    tecla(code) {
      if (!atual) return false;
      const d = atual;
      if (code === 'Space' || code === 'Enter' || code === 'KeyE') avancar();
      else if (d.escolhas && paginaCompleta(d) && ultimaPagina(d)) {
        if (code === 'ArrowRight' || code === 'KeyD') d.sel = (d.sel + 1) % d.escolhas.length;
        if (code === 'ArrowLeft' || code === 'KeyA') d.sel = (d.sel + d.escolhas.length - 1) % d.escolhas.length;
      }
      return true;
    },
    clicar(p) {
      if (!atual) return false;
      const b = botoes(atual).find(b => p.x >= b.x && p.x < b.x + b.w && p.y >= b.y && p.y < b.y + b.h);
      if (b) { atual.sel = b.i; escolher(b.i); }
      else if (!(atual.escolhas && ultimaPagina(atual) && paginaCompleta(atual))) avancar();
      return true;
    },
    mover(p) { // mouse em cima de um botão destaca ele
      if (!atual) return;
      const b = botoes(atual).find(b => p.x >= b.x && p.x < b.x + b.w && p.y >= b.y && p.y < b.y + b.h);
      if (b) atual.sel = b.i;
    },
    atualizar(dt) {
      if (!atual) return;
      atual.tempo += dt;
      if (!paginaCompleta(atual)) atual.letras = Math.min(textoPagina(atual).length, atual.letras + dt * c.letras_por_segundo);
    },
    desenhar(ctx) {
      const d = atual;
      if (!d) return;
      const [bx, by, bw, bh] = c.caixa;
      painel(ctx, bx, by, bw, bh);
      if (d.retrato) ctx.drawImage(img(d.retrato), c.retrato[0], c.retrato[1]);
      if (d.nome) {
        const [ex, ey, ew, eh] = c.etiqueta;
        const w = Math.max(ew, medir(d.nome) + 16);
        painel(ctx, ex, ey, w, eh, cores.etiqueta);
        escrever(ctx, d.nome, ex + w / 2, ey + 5, cores.nome, 'centro');
      }
      // texto letra por letra (sem retrato, o texto começa mais à esquerda)
      const tx = d.retrato ? c.texto[0] : bx + 10;
      estiloLonga(ctx);
      ctx.fillStyle = cores.texto;
      const visivel = textoPagina(d).slice(0, Math.floor(d.letras)).split('\n');
      visivel.forEach((l, i) => ctx.fillText(l, tx, c.texto[1] + i * alturaLinha()));
      // botões de escolha
      for (const b of botoes(d)) {
        painel(ctx, b.x, b.y, b.w, b.h, b.i === d.sel ? cores.botao_selecionado : cores.botao);
        escrever(ctx, d.escolhas[b.i].rotulo, b.x + b.w / 2, b.y + 6, cores.texto, 'centro');
      }
      // seta piscando quando dá para avançar
      if (paginaCompleta(d) && !(d.escolhas && ultimaPagina(d)) && Math.floor(d.tempo * 2) % 2 === 0) {
        const [sw] = info(SETA).tamanho;
        ctx.drawImage(img(SETA), bx + bw - sw - 6, by + bh - sw - 5);
      }
    },
  };
}
