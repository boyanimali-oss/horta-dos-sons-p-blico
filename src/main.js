// Ponto de entrada: carrega manifest e dados, cria a tela, a cena, a interface e roda o laço do jogo.
import { carregarManifest, carregarJSON, carregarImagens } from './motor/assets.js';
import { criarTela } from './motor/tela.js';
import * as entrada from './motor/entrada.js';
import { criarFazenda } from './cenas/fazenda.js';
import { IMAGENS_PAINEL } from './ui/painel.js';
import { IMAGENS_FONTE, carregarFonteLonga } from './ui/fonte.js';
import { criarHud, IMAGENS_HUD } from './ui/hud.js';
import { criarDialogo, IMAGENS_DIALOGO } from './ui/dialogo.js';

const manifest = await carregarManifest();
const [jogo, ui, dialogos, personagens, fonemas] = await Promise.all(
  ['jogo', 'ui', 'dialogos', 'personagens', 'fonemas'].map(n => carregarJSON(`dados/${n}.json`)));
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
    await abrirDialogo('tio_david_completo');
    // a entrega e o treino entram na próxima etapa; por enquanto a rodada recomeça
    estado.bolsa = estado.bolsa.map(() => null);
    estado.rodada = null;
  }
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
entrada.aoApertar(code => {
  if (dialogo.tecla(code)) return;
  if (INTERAGIR.includes(code)) {
    const o = cena.perto();
    if (o) usar(o);
  }
});
entrada.ligarMouse(tela, p => { dialogo.clicar(p) || hud.clicar(p); }, p => dialogo.mover(p));
addEventListener('keydown', e => { if (INTERAGIR.includes(e.code)) e.preventDefault(); });

window.__jogo = { cena, tela, estado, dialogo, abrirDialogo };

let antes = performance.now();
function laco(agora) {
  const dt = Math.max(0, Math.min(0.05, (agora - antes) / 1000));
  antes = agora;
  cena.atualizar(dt);
  hud.atualizar(dt);
  dialogo.atualizar(dt);
  const ctx = tela.ctx;
  ctx.clearRect(0, 0, tela.W, tela.H);
  cena.desenhar(ctx);
  hud.desenhar(ctx);
  dialogo.desenhar(ctx);
  requestAnimationFrame(laco);
}
requestAnimationFrame(laco);
