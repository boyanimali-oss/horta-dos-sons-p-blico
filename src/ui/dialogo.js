// Caixa de diálogo reutilizável: painel 9-slice, retrato, etiqueta com o nome,
// texto letra por letra, Espaço/Enter/clique para avançar e botões de escolha.
import { img, info } from '../motor/assets.js';
import { painel } from './painel.js';
import { escrever, medir, estiloLonga, quebrarLinhas, alturaLinha } from './fonte.js';

const SETA = 'ui/seta_direita.png';
const CHEIA = 'ui/estrela_cheia.png', VAZIA = 'ui/estrela_vazia.png', ENGRACADO = 'ui/icone_modo_engracado.png';
export const IMAGENS_DIALOGO = [SETA, CHEIA, VAZIA, ENGRACADO];

// cartaoDe(imagem): figura grande e nítida (cartão 64x64 da biblioteca) para o item, se houver
export function criarDialogo(tela, ui, aoMostrar = () => {}, cartaoDe = () => null) {
  const c = ui.dialogo, cores = ui.cores;
  let atual = null; // { quem, paginas, pagina, letras, escolhas, sel, resolver, tempo }

  function montarPagina(d) {
    const fala = d.falas[d.indice];
    const cartao = fala.imagem ? cartaoDe(fala.imagem) : null;
    const pequena = fala.imagem && !cartao;
    const linhas = quebrarLinhas(tela.ctx, fala.texto, c.largura_texto - (pequena ? larguraImagem(fala.imagem) : 0));
    const max = fala.escolhas ? Math.min(2, c.linhas_max) : c.linhas_max;
    d.paginas = [];
    for (let i = 0; i < linhas.length; i += max) d.paginas.push(linhas.slice(i, i + max));
    d.pagina = 0; d.letras = fala.instantaneo ? Infinity : 0;
    d.treino = fala.treino || null;     // { cheias, total, engracado }
    d.escolhasTopo = !!fala.escolhas_no_topo;
    d.escolhas = fala.escolhas || null;
    d.soTeclas = !!fala.so_teclas;   // escolha só pelas teclas/clique (o terapeuta decide)
    d.sel = d.soTeclas ? -1 : 0;
    d.imagem = pequena ? fala.imagem : null;
    d.cartao = cartao;
    d.rotulo = fala.rotulo || null;        // nome do objeto, bem pequeno no canto
    d.travada = !!fala.travada;           // Espaço não avança (o jogo fecha quando a fala é aprovada)
    d.aoTecla = fala.aoTecla || null;
    if (!d.mudo && !fala.mudo) aoMostrar(fala);
    if (!d.mudo) fala.aoEntrar?.(); // ex.: abrir o microfone (precisa estar dentro da tecla/clique)
  }
  const larguraImagem = (im) => info(im).tamanho[0] * c.imagem_escala + c.imagem_espaco;
  const xTexto = d => (d.retrato ? c.texto[0] : c.caixa[0] + 10) + (d.imagem ? larguraImagem(d.imagem) : 0);
  const textoPagina = d => d.paginas[d.pagina].join('\n');
  const paginaCompleta = d => d.letras >= textoPagina(d).length;
  const prontas = d => d.escolhas && ultimaPagina(d) && paginaCompleta(d);
  const ultimaPagina = d => d.pagina === d.paginas.length - 1;

  function botoes(d) {
    if (!prontas(d)) return [];
    if (d.escolhasTopo) { // abas em cima da caixa, à direita (o treino ocupa a caixa toda)
      const ws = d.escolhas.map(e => Math.max(c.botao_largura_min, medir(e.rotulo) + c.botao_folga));
      let x = c.caixa[0] + c.caixa[2] - ws.reduce((a, b) => a + b + c.botao_espaco, -c.botao_espaco) - 6;
      return ws.map((w, i) => { const b = { x, y: c.etiqueta[1], w, h: c.botao_altura, i }; x += w + c.botao_espaco; return b; });
    }
    const y = c.texto[1] + d.paginas[d.pagina].length * alturaLinha() + 4;
    let x = xTexto(d);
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
    if (d.escolhas) { if (d.sel >= 0) escolher(d.sel); return; }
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
    // troca o texto da fala atual na hora (sem letra por letra e sem falar de novo)
    trocarTexto(texto) {
      if (!atual) return;
      const d = atual, f = d.falas[d.indice];
      f.texto = texto; d.mudo = true; montarPagina(d); d.mudo = false;
      d.letras = Infinity;
    },
    // escolha feita de fora (ex.: a criança falou uma das alternativas)
    escolherFora(i) { if (atual?.escolhas?.[i]) { atual.sel = i; escolher(i); return true; } return false; },
    get falaAtual() { return atual ? atual.falas[atual.indice] : null; },
        fechar() { if (atual) { const d = atual; atual = null; d.resolver(d.resultado); } },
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
      if (d.travada) { d.aoTecla?.(code); return true; }
      const prontas = d.escolhas && paginaCompleta(d) && ultimaPagina(d);
      const atalho = prontas && d.escolhas.findIndex(e => e.tecla === code);
      if (prontas && atalho >= 0) { d.sel = atalho; escolher(atalho); }
      else if (code === 'Space' || code === 'Enter' || code === 'KeyE') { if (!(prontas && d.soTeclas)) avancar(); }
      else if (prontas) {
        if (code === 'ArrowRight' || code === 'KeyD') d.sel = (d.sel + 1) % d.escolhas.length;
        if (code === 'ArrowLeft' || code === 'KeyA') d.sel = (d.sel + d.escolhas.length - 1) % d.escolhas.length;
      }
      return true;
    },
    clicar(p) {
      if (!atual) return false;
      const b = botoes(atual).find(b => p.x >= b.x && p.x < b.x + b.w && p.y >= b.y && p.y < b.y + b.h);
      if (atual.travada) { atual.aoTecla?.('Clique'); return true; }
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
      // imagem do item (ampliada por fator inteiro) ao lado do retrato
      const tx = xTexto(d);
      if (d.imagem) {
        const [iw, ih] = info(d.imagem).tamanho, k = c.imagem_escala;
        ctx.drawImage(img(d.imagem), tx - larguraImagem(d.imagem), Math.round(by + (bh - ih * k) / 2), iw * k, ih * k);
      }
      // cartão grande por cima da caixa, com o nome pequeno no canto (como o rótulo)
      if (d.cartao) {
        const [px, py, pw, ph] = c.cartao_painel, [cw, chh] = info(d.cartao).tamanho;
        painel(ctx, px, py, pw, ph);
        ctx.drawImage(img(d.cartao), px + Math.round((pw - cw) / 2), py + Math.round((ph - chh) / 2));
      }
      // texto letra por letra
      estiloLonga(ctx);
      ctx.fillStyle = cores.texto;
      const visivel = textoPagina(d).slice(0, Math.floor(Math.min(d.letras, 1e6))).split('\n');
      visivel.forEach((l, i) => ctx.fillText(l, tx, c.texto[1] + i * alturaLinha()));
      // treino: estrelas, ícone do modo engraçado e contador
      if (d.treino) {
        const t = c.treino, y = c.texto[1] + d.paginas[d.pagina].length * alturaLinha() + t.estrelas_dy;
        let x = tx;
        for (let i = 0; i < d.treino.total; i++, x += t.estrela_passo) ctx.drawImage(img(i < d.treino.cheias ? CHEIA : VAZIA), x, y);
        x += t.icone_dx;
        if (d.treino.engracado) ctx.drawImage(img(ENGRACADO), x, y - 1);
        escrever(ctx, `${d.treino.cheias}/${d.treino.total}`, x + info(ENGRACADO).tamanho[0] + 4, y + 2, cores.texto);
      }
      // botões de escolha
      for (const b of botoes(d)) {
        painel(ctx, b.x, b.y, b.w, b.h, b.i === d.sel ? cores.botao_selecionado : cores.botao);
        escrever(ctx, d.escolhas[b.i].rotulo, b.x + b.w / 2, b.y + 6, cores.texto, 'centro');
      }
      // nome do objeto no canto de baixo, à direita
      if (d.rotulo) escrever(ctx, d.rotulo, bx + bw - 7 - medir(d.rotulo), by + bh - 12, cores.rotulo);
      // seta piscando quando dá para avançar
      if (!d.travada && paginaCompleta(d) && !(d.escolhas && ultimaPagina(d)) && Math.floor(d.tempo * 2) % 2 === 0) {
        const [sw] = info(SETA).tamanho;
        ctx.drawImage(img(SETA), bx + bw - sw - 6, by + bh - sw - 5);
      }
    },
  };
}
