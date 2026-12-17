// Seleção de personagem: cards menino/menina, camisa, roupa, chapéu, prévia grande,
// nome, idade, estado e cidade (lista do IBGE com busca) e botão PRONTO.
// As combinações vêm do manifest (campo "opcoes" de cada folha do jogador).
import { carregarImagens, carregarJSON, info, img } from '../motor/assets.js';
import { painel } from '../ui/painel.js';
import { escrever } from '../ui/fonte.js';
import { escreverContornado } from './titulo.js';

const PASTA = 'personagens/jogador/';
const RETRATO = { false: 'ui/retrato_menino.png', true: 'ui/retrato_menina.png' };
const SETAS = ['ui/seta_esquerda.png', 'ui/seta_direita.png'];
const SLOT = 'ui/slot_bolsa.png', SLOT_SEL = 'ui/slot_bolsa_selecionado.png';
const DIRECOES = ['baixo', 'esquerda', 'cima', 'direita'];

export async function criarSelecao(tela, ui, manifest, textos, aoPronto) {
  const L = ui.selecao, C = L.cores, T = textos.selecao;
  const municipios = await carregarJSON('dados/municipios.json');
  const folhas = Object.entries(manifest.arquivos).filter(([k]) => k.startsWith(PASTA)).map(([k, v]) => ({ arquivo: k, ...v.opcoes }));
  const cores = Object.keys(manifest.arquivos).filter(k => /^ui\/cor_[a-z]+\.png$/.test(k));
  await carregarImagens([...folhas.map(f => f.arquivo), ...Object.values(RETRATO), ...SETAS, SLOT, SLOT_SEL,
    ...cores, ...cores.map(c => c.replace('.png', '_selecionada.png'))]);

  const esc = { girl: false, shirt: 'azul', bottom: 'jeans', hat: true, dir: 0 };
  const opcoes = (campo, filtro = {}) => [...new Set(folhas.filter(f => f.girl === esc.girl && Object.entries(filtro).every(([k, v]) => f[k] === v)).map(f => f[campo]))];
  const camisas = () => opcoes('shirt', { bottom: opcoes('bottom').find(b => b !== 'vestido') });
  const roupas = () => opcoes('bottom');
  const acha = (o) => folhas.find(f => f.girl === o.girl && f.bottom === o.bottom && f.hat === o.hat && (o.bottom === 'vestido' || f.shirt === o.shirt));
  const folhaAtual = () => acha(esc).arquivo;
  function ajustar() { // mantém a escolha válida ao trocar de menino/menina
    if (!roupas().includes(esc.bottom)) esc.bottom = roupas()[0];
    if (esc.bottom !== 'vestido' && !camisas().includes(esc.shirt)) esc.shirt = camisas()[0];
  }

  // ---- campos de texto (elementos da página por cima do canvas, para digitar no computador e no celular) ----
  const caixa = document.createElement('div');
  caixa.style.cssText = 'position:fixed;left:0;top:0;pointer-events:none;visibility:hidden;';
  document.body.appendChild(caixa);
  const estilo = 'position:absolute;pointer-events:auto;box-sizing:border-box;border:0;background:transparent;outline:none;' +
    `color:${ui.cores.texto};font-family:"${ui.fonte_longa.familia}";padding:0 3px;`;
  const nome = Object.assign(document.createElement('input'), { maxLength: 16, placeholder: T.nome_exemplo, autocomplete: 'off' });
  const idade = Object.assign(document.createElement('input'), { type: 'number', min: 1, max: 99 });
  const uf = document.createElement('select');
  uf.append(new Option(T.escolha_estado, ''), ...municipios.estados.map(e => new Option(`${e.uf} - ${e.nome}`, e.uf)));
  const cidade = Object.assign(document.createElement('input'), { placeholder: T.busque_cidade, autocomplete: 'off', disabled: true });
  const lista = document.createElement('datalist'); lista.id = 'lista-cidades';
  cidade.setAttribute('list', lista.id);
  const campos = [nome, idade, uf, cidade];
  campos.forEach(c => { c.style.cssText = estilo; caixa.appendChild(c); c.addEventListener('keydown', e => e.stopPropagation()); });
  caixa.appendChild(lista);
  uf.addEventListener('change', () => {
    lista.replaceChildren(...(municipios.municipios[uf.value] || []).map(m => new Option(m[0])));
    cidade.value = ''; cidade.disabled = !uf.value;
  });
  const cidadeValida = () => (municipios.municipios[uf.value] || []).find(m => m[0].toLowerCase() === cidade.value.trim().toLowerCase());
  const completo = () => nome.value.trim() && +idade.value >= 1 && +idade.value <= 99 && uf.value && cidadeValida();

  function posicionar() {
    const r = tela.cv.getBoundingClientRect(), e = tela.escala;
    caixa.style.left = r.left + 'px'; caixa.style.top = r.top + 'px';
    const [w, h] = L.campo_tamanho;
    campos.forEach((c, i) => {
      const x = L.campos[0], y = L.campos[1] + i * L.campo_passo + 9;
      Object.assign(c.style, { left: x * e + 'px', top: y * e + 'px', width: w * e + 'px', height: h * e + 'px', fontSize: Math.floor(8 * e) + 'px' });
    });
  }
  addEventListener('resize', posicionar);
  posicionar();

  // ---- áreas clicáveis do canvas ----
  const areas = [];
  const area = (x, y, w, h, f) => areas.push({ x, y, w, h, f });
  let terminou = false;
  function pronto() {
    if (!completo() || terminou) return;
    terminou = true;
    const m = cidadeValida();
    caixa.remove(); removeEventListener('resize', posicionar);
    aoPronto({
      nome: nome.value.trim(), idade: +idade.value, uf: uf.value, cidade: m[0], cidade_ibge: m[3], lat: m[1], lon: m[2],
      aparencia: { menina: esc.girl, camisa: esc.shirt, roupa: esc.bottom, chapeu: esc.hat }, sprite: folhaAtual(),
    });
  }

  let tempo = 0;
  return {
    atualizar(dt) { tempo += dt; },
    desenhar(ctx) {
      if (caixa.style.visibility === 'hidden') { caixa.style.visibility = 'visible'; posicionar(); }
      areas.length = 0;
      const [px, py, pw, ph] = L.painel;
      painel(ctx, px, py, pw, ph);
      escrever(ctx, T.titulo, tela.W / 2, L.titulo_y, C.titulo, 'centro');
      // cards menino/menina (sem texto)
      [false, true].forEach((g, i) => {
        const x = L.cards[0] + i * L.card_passo, y = L.cards[1], r = RETRATO[g];
        const [w, h] = info(r).tamanho;
        if (esc.girl === g) {
          ctx.fillStyle = C.destaque; ctx.fillRect(x - 2, y - 2, w + 4, h + 4);
          ctx.fillStyle = C.destaque2; ctx.fillRect(x - 1, y - 1, w + 2, h + 2);
        }
        ctx.drawImage(img(r), x, y);
        area(x, y, w, h, () => { esc.girl = g; ajustar(); });
      });
      // prévia grande (escala inteira) e setas para girar
      const f = folhaAtual(), fi = info(f), [qw, qh] = fi.quadro, k = L.previa_escala;
      const linha = fi.linhas_ordem.indexOf(DIRECOES[esc.dir]);
      ctx.drawImage(img(f), 0, linha * qh, qw, qh, L.previa[0], L.previa[1], qw * k, qh * k);
      SETAS.forEach((s, i) => {
        const [sx, sy] = L.setas[i], [sw, sh] = info(s).tamanho;
        ctx.drawImage(img(s), sx, sy);
        area(sx - 2, sy - 2, sw + 4, sh + 4, () => { esc.dir = (esc.dir + (i ? 1 : 3)) % 4; });
      });
      // camisa (some com o vestido)
      if (esc.bottom !== 'vestido') {
        escrever(ctx, T.camisa, L.camisa[0], L.camisa[1], ui.cores.texto);
        camisas().forEach((c, i) => {
          const arq = `ui/cor_${c}${c === esc.shirt ? '_selecionada' : ''}.png`, x = L.camisa[0] + i * L.cor_passo, y = L.camisa[1] + 10;
          ctx.drawImage(img(arq), x, y);
          area(x, y, ...info(arq).tamanho, () => { esc.shirt = c; });
        });
      }
      // roupa e chapéu: slots com um pedaço do próprio personagem
      const [sw] = info(SLOT).tamanho;
      const slot = (x, y, sel, folha, recorte, f2) => {
        ctx.drawImage(img(sel ? SLOT_SEL : SLOT), x, y);
        ctx.drawImage(img(folha), recorte[0], recorte[1], qw, qw, x + 3, y + 3, qw, qw);
        area(x, y, sw, sw, f2);
      };
      escrever(ctx, T.roupa, L.roupa[0], L.roupa[1], ui.cores.texto);
      roupas().forEach((b, i) => slot(L.roupa[0] + i * L.slot_passo, L.roupa[1] + 9, b === esc.bottom,
        acha({ ...esc, bottom: b }).arquivo, [0, qh - qw], () => { esc.bottom = b; ajustar(); }));
      // chapéu logo depois dos slots de roupa (menina tem 3 roupas)
      const cx = Math.max(L.chapeu[0], L.roupa[0] + roupas().length * L.slot_passo + L.slot_passo / 2);
      escrever(ctx, T.chapeu, cx, L.chapeu[1], ui.cores.texto);
      [true, false].forEach((h, i) => slot(cx + i * L.slot_passo, L.chapeu[1] + 9, h === esc.hat,
        acha({ ...esc, hat: h }).arquivo, [0, 4], () => { esc.hat = h; }));
      // campos
      [T.nome, T.idade, T.estado, T.cidade].forEach((rot, i) => {
        const x = L.campos[0], y = L.campos[1] + i * L.campo_passo, [w, h] = L.campo_tamanho;
        escrever(ctx, rot, x, y, ui.cores.texto);
        ctx.fillStyle = C.borda; ctx.fillRect(x, y + 9, w, h);
        ctx.fillStyle = C.campo; ctx.fillRect(x + 1, y + 10, w - 2, h - 2);
      });
      // PRONTO (verde só com tudo preenchido)
      const [bx, by, bw, bh] = L.pronto, ok = completo();
      painel(ctx, bx, by, bw, bh, ok ? C.pronto : C.pronto_off);
      escreverContornado(ctx, T.pronto, bx + bw / 2, by + 7, C.branco, ui.titulo.cor_contorno, 'centro');
      area(bx, by, bw, bh, pronto);
    },
    tecla(code) {
      if (code === 'ArrowLeft') esc.dir = (esc.dir + 3) % 4;
      if (code === 'ArrowRight') esc.dir = (esc.dir + 1) % 4;
      if (code === 'Enter') pronto();
    },
    clicar(p) {
      const a = [...areas].reverse().find(a => p.x >= a.x && p.x < a.x + a.w && p.y >= a.y && p.y < a.y + a.h);
      a?.f();
    },
    mover() {},
    _campos: { nome, idade, uf, cidade },
  };
}
