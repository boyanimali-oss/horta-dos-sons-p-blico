// Ponto de entrada: carrega manifest e dados, cria a tela, a cena, a interface e roda o laço do jogo.
import { carregarManifest, carregarJSON, carregarImagens } from './motor/assets.js';
import { criarTela } from './motor/tela.js';
import * as entrada from './motor/entrada.js';
import { criarFazenda } from './cenas/fazenda.js';
import { criarTitulo } from './cenas/titulo.js';
import { criarHistoria } from './cenas/historia.js';
import { IMAGENS_PAINEL } from './ui/painel.js';
import { IMAGENS_FONTE, carregarFonteLonga } from './ui/fonte.js';
import { criarHud, IMAGENS_HUD } from './ui/hud.js';
import { criarDialogo, IMAGENS_DIALOGO } from './ui/dialogo.js';

const manifest = await carregarManifest();
const [jogo, ui, dialogos, personagens, fonemas, treino, telas, historia] = await Promise.all(
  ['jogo', 'ui', 'dialogos', 'personagens', 'fonemas', 'treino', 'telas', 'historia'].map(n => carregarJSON(`dados/${n}.json`)));
const imagensItens = fonemas.fonemas.flatMap(f => f.palavras.map(p => p.item));
document.title = jogo.titulo;
const retratos = Object.values(personagens).map(p => p.retrato).filter(Boolean);
await Promise.all([
  carregarImagens([...IMAGENS_PAINEL, ...IMAGENS_FONTE, ...IMAGENS_HUD, ...IMAGENS_DIALOGO, ...retratos, ...imagensItens]),
  carregarFonteLonga(ui.fonte_longa),
]);

const tela = criarTela(manifest.resolucao_base, document.getElementById('jogo'));
const estado = { ...structuredClone(jogo.estado_inicial), selecionado: 0, fonema: null, rodada: null };
const cena = await criarFazenda(tela, jogo, manifest, ui);
const hud = criarHud(tela, ui, estado);
const dialogo = criarDialogo(tela, ui);

// Monta as falas de um diálogo do JSON: troca {variáveis}, sorteia uma variante
// e transforma escolhas: "fonemas" nos botões de cada fonema.
const preencher = (t, vars) => (typeof t === 'string' ? t.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : t);
function montarFalas(d, vars) {
  const base = d.variantes ? [{ texto: d.variantes[Math.floor(Math.random() * d.variantes.length)] }] : d.falas;
  return base.map(f => ({
    ...f,
    texto: preencher(f.texto, vars),
    imagem: preencher(f.imagem || d.imagem, vars) || null,
    escolhas: f.escolhas === 'fonemas' ? fonemas.fonemas.map(x => ({ rotulo: x.rotulo, valor: x.id })) : f.escolhas,
  }));
}
async function abrirDialogo(id, vars = {}) {
  const d = dialogos[id];
  const p = personagens[d.quem] || {};
  cena.pausado = true;
  const escolhas = await dialogo.abrir({ nome: p.nome, retrato: p.retrato, falas: montarFalas(d, vars) });
  cena.pausado = false;
  return escolhas;
}

// ---- jogo de fonemas: Tio David, busca dos objetos e confirmação manual ----
async function falarComTioDavid() {
  const r = estado.rodada;
  if (!r) {
    const [id] = await abrirDialogo('tio_david_oi');
    const f = fonemas.fonemas.find(x => x.id === id);
    if (!f) return;
    estado.fonema = f.id;
    estado.rodada = { fonema: f.id };
    cena.espalharItens(f.palavras.map(p => ({ ...p })));
    await abrirDialogo('tio_david_busca', { fonema: f.rotulo });
  } else if (cena.itens.length) {
    await abrirDialogo('tio_david_faltam', { faltam: cena.itens.length });
  } else {
    await entregarETreinar();
  }
}

// ---- entrega e treino DTTC ----
const sortear = l => l[Math.floor(Math.random() * l.length)];
const embaralhar = l => { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [a[i], a[k]] = [a[k], a[i]]; } return a; };
const BOTOES_TERAPEUTA = dialogos.item_pergunta.falas[0].escolhas;

// uma repetição: mostra a palavra, estrelas e espera a tecla 1 ou 2 do terapeuta
async function repeticao(vars, linha2, cheias, engracado) {
  const p = personagens.tio_david;
  cena.pausado = true;
  const [r] = await dialogo.abrir({ nome: p.nome, retrato: p.retrato, falas: [{
    texto: preencher(treino.fale, vars) + '\n' + preencher(linha2, vars), imagem: vars.item, instantaneo: true,
    so_teclas: true, escolhas_no_topo: true, escolhas: BOTOES_TERAPEUTA,
    treino: { cheias, total: treino.repeticoes, engracado },
  }] });
  cena.pausado = false;
  return r;
}

// um bloco de 10 repetições = uma tarefa (+moedas)
async function blocoDeRepeticoes(vars, engracado) {
  const jeitos = embaralhar(treino.jeitos);
  const linhaDoJeito = n => preencher(treino.jeito, { jeito: jeitos[n % jeitos.length] });
  let cheias = 0, linha2 = engracado ? linhaDoJeito(0) : treino.inicio_normal;
  while (cheias < treino.repeticoes) {
    const r = await repeticao(vars, linha2, cheias, engracado);
    if (r === 'acertou') {
      cheias++;
      linha2 = engracado ? linhaDoJeito(cheias) : sortear(treino.acerto);
    } else {
      linha2 = sortear(treino.erro);
    }
  }
  // tela cheia de estrelas por um instante, e a moeda voa da figura até o contador
  const fim = repeticao(vars, sortear(treino.acerto), cheias, engracado);
  const c = ui.dialogo;
  await hud.voarMoeda({ x: c.texto[0] + 8, y: c.caixa[1] + c.caixa[3] / 2 - 8 }, treino.moedas_por_tarefa);
  dialogo.fechar();
  await fim;
}

async function entregarETreinar() {
  await abrirDialogo('entrega_inicio');
  for (let i = 0; i < estado.bolsa.length; i++) {
    const item = estado.bolsa[i];
    if (!item) continue;
    estado.selecionado = i;
    const palavra = fonemas.fonemas.flatMap(f => f.palavras).find(p => p.item === item).palavra;
    const vars = { item, palavra };
    // o Tio David pergunta o nome até a criança acertar
    for (;;) {
      const [r] = await abrirDialogo('entrega_pergunta', vars);
      if (r === 'acertou') break;
      await abrirDialogo('entrega_de_novo', vars);
    }
    await abrirDialogo('entrega_acertou', vars);
    await blocoDeRepeticoes(vars, false);
    await dialogo.abrir({ nome: personagens.tio_david.nome, retrato: personagens.tio_david.retrato,
      falas: [{ texto: preencher(treino.inicio_engracado, vars), imagem: item }] });
    await blocoDeRepeticoes(vars, true);
    await abrirDialogo('treino_fim_item', vars);
    estado.bolsa[i] = null; // o item foi entregue ao Tio David
  }
  estado.selecionado = 0;
  cena.comemorar('tio_david');
  await abrirDialogo('rodada_fim');
  estado.rodada = null;
}
async function pegarItem(o) {
  const vars = { item: o.item, palavra: o.palavra };
  const [r] = await abrirDialogo('item_pergunta', vars);
  if (r === 'acertou') {
    const vaga = estado.bolsa.indexOf(null);
    if (vaga >= 0) estado.bolsa[vaga] = o.item;
    cena.removerItem(o);
    await abrirDialogo('item_acertou', vars);
  } else {
    await abrirDialogo('item_de_novo', vars);
  }
}
function usar(o) {
  if (o.acao.tipo === 'dialogo') abrirDialogo(o.acao.id);
  else if (o.acao.tipo === 'npc' && o.acao.id === 'tio_david') falarComTioDavid();
  else if (o.acao.tipo === 'item') pegarItem(o);
}

const INTERAGIR = ['Space', 'Enter', 'KeyE'];

// modo fazenda: mapa + HUD + diálogo
const modoFazenda = {
  atualizar(dt) { cena.atualizar(dt); hud.atualizar(dt); dialogo.atualizar(dt); },
  desenhar(ctx) { cena.desenhar(ctx); hud.desenhar(ctx); dialogo.desenhar(ctx); hud.desenharPorCima(ctx); },
  tecla(code) {
    if (dialogo.tecla(code)) return;
    if (INTERAGIR.includes(code)) { const o = cena.perto(); if (o) usar(o); }
  },
  clicar(p) { dialogo.clicar(p) || hud.clicar(p); },
  mover(p) { dialogo.mover(p); },
};

// troca de tela com escurecimento
let atual = null, proxima = null, escuro = 1, indo = false;
function irPara(modo) { proxima = modo; indo = true; }
async function comecarHistoria() {
  const h = await criarHistoria(tela, ui, historia, manifest.tile, () => irPara(modoFazenda));
  irPara(h);
}
const titulo = await criarTitulo(tela, ui, telas, comecarHistoria);
atual = titulo;

entrada.aoApertar(code => { if (!indo) atual.tecla(code); });
entrada.ligarMouse(tela, p => { if (!indo) atual.clicar(p); }, p => atual.mover(p));
addEventListener('keydown', e => { if (INTERAGIR.includes(e.code)) e.preventDefault(); });
cena.pausado = true;

window.__jogo = { cena, tela, estado, dialogo, abrirDialogo, irPara, modoFazenda, get atual() { return atual; } };

let antes = performance.now();
function laco(agora) {
  const dt = Math.max(0, Math.min(0.05, (agora - antes) / 1000));
  antes = agora;
  const v = dt / ui.transicao_segundos;
  if (indo) { escuro = Math.min(1, escuro + v); if (escuro >= 1) { atual = proxima; indo = false; if (atual === modoFazenda) cena.pausado = dialogo.aberto; } }
  else escuro = Math.max(0, escuro - v);
  atual.atualizar(dt);
  const ctx = tela.ctx;
  ctx.clearRect(0, 0, tela.W, tela.H);
  atual.desenhar(ctx);
  if (escuro > 0) { ctx.fillStyle = `rgba(0,0,0,${escuro})`; ctx.fillRect(0, 0, tela.W, tela.H); }
  requestAnimationFrame(laco);
}
requestAnimationFrame(laco);
