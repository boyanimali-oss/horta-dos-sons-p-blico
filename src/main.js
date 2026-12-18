// Ponto de entrada: carrega manifest e dados, cria a tela, a cena, a interface e roda o laço do jogo.
import { carregarManifest, carregarJSON, carregarImagens, info, img } from './motor/assets.js';
import { criarTela } from './motor/tela.js';
import * as entrada from './motor/entrada.js';
import { criarFazenda } from './cenas/fazenda.js';
import { criarTitulo } from './cenas/titulo.js';
import { criarHistoria } from './cenas/historia.js';
import { criarSelecao } from './cenas/selecao.js';
import { criarMapaBrasil } from './cenas/brasil.js';
import * as voz from './fala/voz.js';
import { calar } from './fala/voz.js';
import * as mic from './fala/microfone.js';
import { escrever } from './ui/fonte.js';
import { IMAGENS_PAINEL, painel } from './ui/painel.js';
import { IMAGENS_FONTE, carregarFonteLonga } from './ui/fonte.js';
import { criarHud, IMAGENS_HUD } from './ui/hud.js';
import { criarDialogo, IMAGENS_DIALOGO } from './ui/dialogo.js';
import { abrirArmazem } from './motor/salvar.js';
import { criarMusica } from './motor/som.js';
import { criarSimulacao } from './simulacao/simulacao.js';
import { criarDesenhoHorta, imagensHorta } from './cenas/horta.js';
import { criarHudFazendinha } from './ui/relogio.js';
import { criarIaNpcs } from './ia/npcs.js';

const manifest = await carregarManifest();
const [jogo, ui, dialogos, personagens, fonemas, treino, telas, historia, textosFala, cfgIA] = await Promise.all(
  ['jogo', 'ui', 'dialogos', 'personagens', 'fonemas', 'treino', 'telas', 'historia', 'fala', 'ia'].map(n => carregarJSON(`dados/${n}.json`)));
const imagensItens = fonemas.fonemas.flatMap(f => f.palavras.map(p => p.item));
document.title = jogo.titulo;
const npcsCidade = await carregarJSON('dados/npcs.json');
const cfgFaz = await carregarJSON('dados/fazendinha.json');
const iaNpcs = criarIaNpcs(await carregarJSON('dados/ia_npcs.json'));
const retratos = [...Object.values(personagens), ...Object.values(npcsCidade.npcs)].map(p => p.retrato).filter(Boolean);
await Promise.all([
  carregarImagens([...IMAGENS_PAINEL, ...IMAGENS_FONTE, ...IMAGENS_HUD, ...IMAGENS_DIALOGO, ...retratos, ...imagensItens, ...imagensHorta(cfgFaz),
    'ui/emote_feliz.png', 'ui/emote_triste.png', 'ui/emote_pensando.png']),
  carregarFonteLonga(ui.fonte_longa),
]);

const tela = criarTela(manifest.resolucao_base, document.getElementById('jogo'));
const estado = { ...structuredClone(jogo.estado_inicial), selecionado: 0, fonema: null, rodada: null };
// a fazenda fica sempre carregada (rodada e itens); os outros mapas são carregados na primeira visita
const fazenda = await criarFazenda(tela, jogo, manifest, ui);
const mapas = { [fazenda.nome]: fazenda };
let cena = fazenda;
const hud = criarHud(tela, ui, estado);
hud.atras = r => cena.atras(r);

// ---- fazendinha: relógio, horta, ferramentas, cesta e caixa de envio (lógica em src/simulacao/) ----
const areaHorta = fazenda.dados.horta.area;
let sim = null;
function novaSimulacao(salvo = null) {
  sim = criarSimulacao(cfgFaz, areaHorta, salvo, npcsCidade);
  sim.eventos.ouvir('fimDoDia', () => irDormir(true));
}
novaSimulacao();
const hudFaz = criarHudFazendinha(tela, ui, () => sim, cfgFaz);
// quadrado da horta em frente ao jogador (só na fazenda, quando não há outra coisa para usar ali)
const MOTIVOS_COM_AVISO = { verde: 'horta_verde', fora_da_estacao: 'horta_fora_da_estacao', cesta_cheia: 'horta_cesta_cheia' };
function alvoHorta() {
  if (cena !== fazenda || cena.pausado || cena.emCena || !estado.perfil || cena.perto()) return null;
  const j = cena.jogador, q = sim.quadradoEmFrente(j.x, j.y, j.direcao, manifest.tile);
  if (!q) return null;
  const { motivo } = sim.verificar(...q);
  return !motivo || MOTIVOS_COM_AVISO[motivo] ? q : null;
}
fazenda.extras = criarDesenhoHorta(() => sim, cfgFaz, manifest.tile, alvoHorta);
// figura grande e nítida (cartão 64x64 da biblioteca de arte) para cada item que tiver
const biblioteca = await carregarJSON('arte/biblioteca_lote01.json');
const semAcento = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const cartaoPorPalavra = new Map(biblioteca.filter(b => b.ativo).map(b => [semAcento(b.palavra), b.cartao.replace(/^arte\/assets\//, '')]));
const palavraDoItem = new Map(fonemas.fonemas.flatMap(f => f.palavras).map(p => [p.item, p.palavra]));
const cartaoDe = item => cartaoPorPalavra.get(semAcento(palavraDoItem.get(item) || '')) || null;
await carregarImagens([...new Set([...palavraDoItem.keys()].map(cartaoDe).filter(Boolean))]);
const dialogo = criarDialogo(tela, ui, fala => voz.falar(fala.falar ?? fala.texto), cartaoDe);
const musica = criarMusica(jogo.musica.faixas, jogo.musica);
let criancaFalando = false;
voz.configurarVoz(ui.voz);
// IA de fonemas: só carrega se o site tiver o modelo
let statusIA = '';
mic.prepararIA(cfgIA, st => {
  if (st.state === 'loading' && st.total) statusIA = preencher(textosFala.preparando, { p: Math.round((st.got / st.total) * 100) });
  else if (st.state === 'ready') { statusIA = textosFala.pronto; setTimeout(() => { statusIA = ''; }, 3000); }
}).catch(() => {});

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

// ---- jogo de fonemas: Tio David e busca dos objetos ----
async function falarComTioDavid() {
  const r = estado.rodada;
  if (!r) {
    const [id] = await abrirDialogo('tio_david_oi');
    const f = fonemas.fonemas.find(x => x.id === id);
    if (!f) return;
    estado.fonema = f.id;
    estado.rodada = { fonema: f.id };
    fazenda.espalharItens(f.palavras.map(p => ({ ...p })));
    await abrirDialogo('tio_david_busca', { fonema: f.rotulo });
  } else if (fazenda.itens.length) {
    await abrirDialogo('tio_david_faltam', { faltam: fazenda.itens.length });
  } else {
    await entregarETreinar();
  }
}

// ---- microfone: o jogo ouve e só aprova quando a palavra sai certa ----
const sortear = l => l[Math.floor(Math.random() * l.length)];
const embaralhar = l => { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [a[i], a[k]] = [a[k], a[i]]; } return a; };
const fonemaAtual = () => fonemas.fonemas.find(f => f.id === estado.fonema) || {};

// ---- botão SAIR: durante um exercício de fala, sai dele (clique no canto de cima ou Esc) ----
// exercicio = { cancelado, fecharAtual } enquanto um exercício está aberto
let exercicio = null;
async function comExercicio(f) {
  if (exercicio) return f();
  exercicio = { cancelado: false, fecharAtual: null };
  try { return await f(); } finally { exercicio = null; }
}
const cancelou = () => !!exercicio?.cancelado;
function sairDoExercicio() {
  if (!exercicio || exercicio.cancelado) return;
  exercicio.cancelado = true;
  calar();
  exercicio.fecharAtual?.();
  dialogo.fechar();
}
const B = ui.botao_sair;
const noBotaoSair = p => exercicio && p.x >= B.area[0] && p.x < B.area[0] + B.area[2] && p.y >= B.area[1] && p.y < B.area[1] + B.area[3];
function desenharBotaoSair(ctx) {
  if (!exercicio || exercicio.cancelado) return;
  const [x, y, w, h] = B.area;
  painel(ctx, x, y, w, h);
  escrever(ctx, B.texto, x + w / 2, y + B.texto_y, ui.cores.texto, 'centro');
}

// Abre a fala travada com a figura, fala a frase e ouve até a criança acertar.
// O terapeuta pode aprovar em segredo com a tecla 1 (não aparece pergunta na tela).
// Devolve true quando acertou e false quando saiu pelo botão SAIR.
function ouvirAteAcertar(vars, { texto, falar, treinoInfo, rigor }) {
  return new Promise(resolver => {
    if (cancelou()) return resolver(false);
    const p = personagens.tio_david;
    let ouvindo = false, acabou = false;
    const com = status => texto + (status ? '\n' + status : '');
    const status = t => dialogo.trocarTexto(com(t));
    criancaFalando = true;
    const terminar = (ok = true) => {
      if (acabou) return;
      acabou = true; criancaFalando = false; calar();
      if (exercicio) exercicio.fecharAtual = null;
      dialogo.fechar(); resolver(ok);
    };
    if (exercicio) exercicio.fecharAtual = () => terminar(false);
    const esperarVez = () => { if (mic.automatico()) tentar(); else status(mic.modo() ? textosFala.aperte : textosFala.sem_mic); };
    // no modo ditado, tentar() roda dentro do evento da tecla (o navegador exige)
    function tentar() {
      if (ouvindo || acabou) return;
      if (!mic.modo()) { status(textosFala.sem_mic); return; }
      ouvindo = true;
      status(mic.automatico() ? textosFala.pode_falar : textosFala.ouvindo);
      mic.ouvir(vars.palavra, {
        pid: fonemaAtual().pid, rigor,
        aoEstado: e => { if (e === 'thinking') status(textosFala.pensando); if (e === 'listening') status(textosFala.ouvindo); },
      }).then(r => {
        ouvindo = false;
        if (acabou) return;
        if (!r) return status(textosFala.sem_mic);
        if (r.ok) return terminar();
        if (r.erro) return status(/not_granted|Permission|NotAllowed/i.test(r.erro) ? textosFala.sem_permissao : textosFala.aperte);
        const m = r.vazio ? sortear(textosFala.nao_ouvi) : (r.dica || sortear(textosFala.quase));
        status(m);
        voz.falar(m + (r.vazio ? '' : ' ' + vars.palavra)).then(() => { if (!acabou) esperarVez(); });
      }).catch(() => { ouvindo = false; if (!acabou) status(textosFala.sem_permissao); });
    }
    cena.pausado = true;
    dialogo.abrir({ nome: p.nome, retrato: p.retrato, falas: [{
      texto: com(''), imagem: vars.item, rotulo: vars.palavra, instantaneo: true, travada: true, mudo: true,
      treino: treinoInfo || null,
      aoTecla: code => {
        if (code === 'Digit1' || code === 'Numpad1') terminar();
        else if (code === 'Escape') sairDoExercicio();
        else if ((code === 'Space' || code === 'Enter' || code === 'Clique') && !mic.automatico()) tentar();
      },
    }] }).then(() => { cena.pausado = false; });
    voz.falar(falar ?? texto).then(() => { if (!acabou) esperarVez(); });
  });
}

// ---- entrega e treino DTTC ----
async function blocoDeRepeticoes(vars, engracado) {
  const jeitos = embaralhar(treino.jeitos);
  const linhaDoJeito = n => preencher(treino.jeito, { jeito: jeitos[n % jeitos.length] });
  let cheias = 0, linha2 = engracado ? linhaDoJeito(0) : treino.inicio_normal;
  while (cheias < treino.repeticoes) {
    const texto = preencher(treino.fale, vars) + '\n' + preencher(linha2, vars);
    const ok = await ouvirAteAcertar(vars, {
      texto, falar: preencher(linha2, vars) + ' ' + vars.palavra,
      treinoInfo: { cheias, total: treino.repeticoes, engracado },
      rigor: engracado ? jogo.rigor_engracado : jogo.rigor,
    });
    if (!ok) return false;
    cheias++;
    linha2 = engracado ? linhaDoJeito(cheias) : sortear(treino.acerto);
  }
  // estrelas cheias por um instante, e a moeda voa da figura até o contador
  const p = personagens.tio_david;
  const fim = dialogo.abrir({ nome: p.nome, retrato: p.retrato, falas: [{
    texto: preencher(treino.fale, vars) + '\n' + sortear(treino.acerto), imagem: vars.item, rotulo: vars.palavra,
    instantaneo: true, travada: true, treino: { cheias, total: treino.repeticoes, engracado } }] });
  const c = ui.dialogo;
  await hud.voarMoeda({ x: c.texto[0] + 8, y: c.caixa[1] + c.caixa[3] / 2 - 8 }, treino.moedas_por_tarefa);
  dialogo.fechar();
  await fim;
  return true;
}

// saiu no meio: o item continua na bolsa e dá para recomeçar falando com o Tio David
const entregarETreinar = () => comExercicio(async () => {
  await abrirDialogo('entrega_inicio');
  if (cancelou()) return;
  for (let i = 0; i < estado.bolsa.length; i++) {
    const item = estado.bolsa[i];
    if (!item) continue;
    estado.selecionado = i;
    const palavra = fonemas.fonemas.flatMap(f => f.palavras).find(p => p.item === item).palavra;
    const vars = { item, palavra };
    if (!await ouvirAteAcertar(vars, { texto: dialogos.entrega_pergunta.falas[0].texto, rigor: jogo.rigor })) return;
    await abrirDialogo('entrega_acertou', vars);
    if (cancelou() || !await blocoDeRepeticoes(vars, false)) return;
    cena.pausado = true;
    await dialogo.abrir({ nome: personagens.tio_david.nome, retrato: personagens.tio_david.retrato,
      falas: [{ texto: preencher(treino.inicio_engracado, vars), imagem: item, rotulo: palavra }] });
    if (cancelou() || !await blocoDeRepeticoes(vars, true)) return;
    await abrirDialogo('treino_fim_item', vars);
    estado.bolsa[i] = null; // o item foi entregue ao Tio David
    if (cancelou()) return;
  }
  estado.selecionado = 0;
  fazenda.comemorar('tio_david');
  await abrirDialogo('rodada_fim');
  estado.rodada = null;
});
const pegarItem = o => comExercicio(async () => {
  const vars = { item: o.item, palavra: o.palavra };
  if (!await ouvirAteAcertar(vars, { texto: dialogos.item_pergunta.falas[0].texto, rigor: jogo.rigor })) return;
  const vaga = estado.bolsa.indexOf(null);
  if (vaga >= 0) estado.bolsa[vaga] = o.item;
  fazenda.removerItem(o);
  await abrirDialogo('item_acertou', vars);
});
function usar(o) {
  if (o.acao.tipo === 'dialogo') abrirDialogo(o.acao.id);
  else if (o.acao.tipo === 'npc' && o.acao.id === 'tio_david') falarComTioDavid();
  else if (o.acao.tipo === 'npc' && npcsCidade.npcs[o.acao.id]) falarComNpc(o.acao.id);
  else if (o.acao.tipo === 'porta') portaFechada(o.acao.id);
  else if (o.acao.tipo === 'item') pegarItem(o);
  else if (o.acao.tipo === 'dormir') irDormir(false);
  else if (o.acao.tipo === 'caixa_envio') guardarNaCaixa();
}

// ---- horta: a ferramenta age no quadrado em frente; plantar e colher pedem uma palavra do som escolhido ----
let ocupado = false, filaPalavras = [];
function proximaPalavra() {
  if (!filaPalavras.length || filaPalavras.fonema !== estado.fonema) {
    // só palavras que têm o som (as de contraste ficam para a busca com o Tio David)
    const todas = fonemaAtual().palavras || [], comSom = todas.filter(p => p.tem_o_som);
    filaPalavras = embaralhar(comSom.length ? comSom : todas);
    filaPalavras.fonema = estado.fonema;
  }
  return filaPalavras.pop();
}
const nomeDoItem = (item, qtd) => {
  const p = cfgFaz.plantas.find(x => x.item === item);
  return `${qtd} ${qtd === 1 ? p.nome : p.plural}`;
};
const emLista = l => (l.length > 1 ? l.slice(0, -1).join(', ') + ' e ' + l[l.length - 1] : l[0] || '');
async function usarFerramenta() {
  const q = alvoHorta();
  if (!q || ocupado) return;
  const v = sim.verificar(...q);
  if (v.motivo) {
    const estacoes = emLista((sim.catalogo.def(v.planta)?.estacoes || []).map(e => cfgFaz.nomes_estacoes[e].nome));
    await abrirDialogo(MOTIVOS_COM_AVISO[v.motivo], { estacoes });
    return;
  }
  ocupado = true;
  try {
    if (cfgFaz.fala_nas_acoes.includes(v.acao)) {
      if (!estado.fonema) { await abrirDialogo('horta_sem_som'); return; }
      const p = proximaPalavra();
      const ok = await comExercicio(() => ouvirAteAcertar({ item: p.item, palavra: p.palavra }, { texto: dialogos['horta_fale_' + v.acao].falas[0].texto, rigor: jogo.rigor }));
      if (!ok) return;
    }
    sim.aplicar(...q);
  } finally { ocupado = false; }
}
async function guardarNaCaixa() {
  const lista = sim.guardarNaCaixa();
  if (!lista.length) return abrirDialogo('caixa_envio_vazia');
  await abrirDialogo('caixa_envio_guardou', { lista: emLista(lista.map(l => nomeDoItem(l.item, l.qtd))) });
}

// ---- dormir: a porta da casa (ou 02:00) vira o dia; de manhã, resumo e moedas da caixa de envio ----
let dormindo = false;
async function irDormir(desmaiou) {
  if (dormindo) return;
  dormindo = true;
  try {
    if (!desmaiou) {
      const [r] = await abrirDialogo('casa_dormir');
      if (r !== 'sim') return;
    } else await abrirDialogo('desmaiou');
    cena.pausado = true;
    const resumo = await new Promise(ok => irPara(modoFazenda, () => {
      const r = sim.dormir({ desmaiou });
      cena = fazenda;
      const [x, y, d] = fazenda.dados.porta_casa_acordar;
      fazenda.posicionarJogador(x, y, d);
      ok(r);
    }));
    salvarAgora();
    await bomDia(resumo);
    salvarAgora();
  } finally { dormindo = false; }
}
async function bomDia(r) {
  const est = cfgFaz.nomes_estacoes[r.estacao];
  await abrirDialogo(r.dia === 1 ? 'bom_dia_estacao' : 'bom_dia', { dia: r.dia, estacao: est.nome, artigo_estacao: est.artigo });
  if (!r.vendas.total) return abrirDialogo('vendas_nada');
  const d = dialogos.vendas, p = personagens[d.quem] || {}, c = ui.dialogo;
  cena.pausado = true;
  await Promise.all([
    dialogo.abrir({ nome: p.nome, retrato: p.retrato, falas: montarFalas(d, { lista: emLista(r.vendas.linhas.map(l => nomeDoItem(l.item, l.qtd))), total: r.vendas.total }) }),
    hud.voarMoeda({ x: c.texto[0] + 8, y: c.caixa[1] + c.caixa[3] / 2 - 8 }, r.vendas.total),
  ]);
  cena.pausado = false;
}
// céu da noite: escurece aos poucos depois das 18:00
function desenharNoite(ctx) {
  const n = cfgFaz.noite, t = sim.tempo, h = t.hora + t.minuto / 60;
  if (h <= n.comeca_hora) return;
  ctx.save();
  ctx.globalAlpha = Math.min(1, (h - n.comeca_hora) / (cfgFaz.tempo.hora_limite - n.comeca_hora)) * n.opacidade_max;
  ctx.fillStyle = n.cor;
  ctx.fillRect(0, 0, tela.W, tela.H);
  ctx.restore();
}
// o relógio só anda com a criança andando pela fazenda (para em diálogo, treino, microfone e cenas)
const relogioAndando = () => estado.perfil && !cena.pausado && !cena.emCena && !dialogo.aberto && !ocupado && !dormindo && !indo;

// ---- cidade dos NPCs com vida (etapas 12 e 14): eles fazem perguntas, a criança escolhe uma alternativa
// e a resposta muda a vida deles (src/simulacao/vida_npcs.js). No Claude, a IA cria perguntas novas. ----
const sortearDe = l => l[Math.floor(Math.random() * l.length)];
const apelidoDaCrianca = () => (estado.perfil?.nome || '').trim().split(/\s+/)[0] || '';
const limpar = t => t.replace(/, !/g, '!').replace(/ ,/g, ',').replace(/\s+([!?.])/g, '$1');
const emotes = {}; // id -> { tipo, ate } (balão por cima da cabeça por um tempo)
const EMOTES = { feliz: 'ui/emote_feliz.png', triste: 'ui/emote_triste.png', pensando: 'ui/emote_pensando.png' };
function contextoParaIA(id) {
  const n = npcsCidade.npcs[id], v = sim.vida, st = v.estado(id), t = sim.tempo;
  return {
    morador: { nome: n.nome, ...n.persona },
    medidores: Object.entries(n.medidores).map(([m, d]) => ({ id: m, nome: d.nome, valor: st.medidores[m] })),
    humor: v.estadoHumor(id), amizade_com_a_crianca: st.amizade,
    memorias: st.memorias, plano_de_ontem: st.planoOntem, perguntas_recentes: st.ultimasPerguntas,
    vizinhos: v.ids.filter(k => k !== id).map(k => ({ nome: npcsCidade.npcs[k].nome, humor: v.estadoHumor(k), lembranca_recente: v.estado(k).memorias.at(-1) || null })),
    momento: { dia: t.dia, estacao: cfgFaz.nomes_estacoes[t.estacao].nome, hora: t.hora % 24 },
    crianca: { apelido: apelidoDaCrianca() },
  };
}
async function falarComNpc(id) {
  const n = npcsCidade.npcs[id], v = sim.vida, apelido = apelidoDaCrianca();
  const tx = t => limpar(preencher(t, { apelido, nome: n.nome }));
  const quem = { nome: n.nome, retrato: n.retrato };
  cena.virarNpc?.(id);
  cena.pausado = true;
  ocupado = true;
  try {
    v.conversou(id);
    const comeco = [];
    const plano = v.planoParaContar(id);
    if (plano) comeco.push(tx(preencher(npcsCidade.textos.plano_de_ontem, { plano })));
    for (const [loja, l] of Object.entries(npcsCidade.lojas_que_abrem || {}))
      if (l.npc === id && v.lojaAberta(loja) && !v.marcado(id, 'aberta_' + loja)) { v.marcar(id, 'aberta_' + loja); comeco.push(tx(npcsCidade.textos.loja_aberta)); }
    if (!v.podePerguntar(id)) {
      await dialogo.abrir({ ...quem, falas: [...comeco, tx(sortearDe(n.falas_humor[v.estadoHumor(id)]))].map(texto => ({ texto })) });
      return;
    }
    // pergunta: primeiro a IA (com o balão "pensando"); se não vier a tempo, o banco do JSON
    let p = null;
    if (iaNpcs.disponivel) {
      emotes[id] = { tipo: 'pensando', ate: Infinity };
      const espera = dialogo.abrir({ ...quem, falas: [{ texto: tx(npcsCidade.textos.pensando), travada: true, instantaneo: true }] });
      p = v.validarPergunta(id, await iaNpcs.pergunta(contextoParaIA(id)));
      dialogo.fechar(); await espera;
      delete emotes[id];
    }
    p ||= v.perguntaDoBanco(id);
    if (!p) { await dialogo.abrir({ ...quem, falas: [{ texto: tx(sortearDe(n.falas_humor[v.estadoHumor(id)])) }] }); return; }
    const antes = p.falas?.length ? p.falas.map(tx) : [tx(sortearDe(n.falas_humor[v.estadoHumor(id)]))];
    const rotulos = p.alternativas.map(a => a.rotulo);
    const escolhas = await dialogo.abrir({ ...quem, falas: [
      ...[...comeco, ...antes].map(texto => ({ texto })),
      { texto: tx(p.texto), falar: tx(p.texto) + ' ' + emLista(rotulos.map(r => r.toLowerCase())).replace(/ e ([^ ]+)$/, ' ou $1') + '?',
        escolhas: p.alternativas.map((a, i) => ({ rotulo: a.rotulo, valor: i })) },
    ] });
    const alt = p.alternativas[escolhas.at(-1)];
    if (!alt) return; // saiu antes de escolher
    const r = v.responder(id, p, alt, apelido);
    emotes[id] = { tipo: r.emote, ate: performance.now() / 1000 + npcsCidade.vida.emote_segundos };
    await dialogo.abrir({ ...quem, falas: [{ texto: tx(alt.reacao) }] });
    salvarAgora();
  } finally {
    ocupado = false;
    cena.pausado = false;
  }
}
// balões de humor em cima da cabeça dos NPCs da cidade
const desenhoCidade = {
  desenharChao() {}, objetos: () => [],
  desenharPorCima(ctx, cx, cy, { npcs }) {
    const agora = performance.now() / 1000;
    for (const n of npcs) {
      const e = emotes[n.id]?.ate > agora ? emotes[n.id].tipo : sim.vida.estadoHumor(n.id);
      const arq = EMOTES[e];
      if (!arq) continue;
      const [w, h] = info(arq).tamanho;
      ctx.drawImage(img(arq), Math.round(n.x + n.w / 2 - w / 2 - cx), Math.round(n.topo - h - cy + 2));
    }
  },
};
// rotina: cada NPC está na rua ou em casa conforme a hora do relógio
function aplicarRotina() {
  if (!cena.rotinaNpc || !sim.vida) return;
  for (const id of sim.vida.ids) cena.rotinaNpc(id, sim.vida.ondeEsta(id, sim.tempo.hora));
}
async function portaFechada(id) {
  cena.pausado = true;
  const aberta = sim.vida.lojaAberta(id);
  await dialogo.abrir({ nome: npcsCidade.lojas[id] || '', retrato: null, falas: [{ texto: aberta ? npcsCidade.porta_aberta : npcsCidade.porta_fechada }] });
  cena.pausado = false;
}

const INTERAGIR = ['Space', 'Enter', 'KeyE'];

// modo fazenda: mapa + HUD + diálogo
const modoFazenda = {
  atualizar(dt) {
    aplicarRotina();
    cena.atualizar(dt); hud.atualizar(dt); hudFaz.atualizar(dt); dialogo.atualizar(dt);
    if (relogioAndando()) sim.atualizar(dt);
  },
  desenhar(ctx) {
    cena.desenhar(ctx); desenharNoite(ctx);
    hud.desenhar(ctx); hudFaz.desenhar(ctx, r => cena.atras(r));
    dialogo.desenhar(ctx); hud.desenharPorCima(ctx); desenharBotaoSair(ctx);
    if (statusIA) escrever(ctx, statusIA, ui.status_ia[0], ui.status_ia[1], ui.cores.texto_moedas);
  },
  tecla(code) {
    if (code === 'Escape' && exercicio) { sairDoExercicio(); return; }
    if (dialogo.tecla(code)) return;
    if (code === 'KeyQ' && !cena.pausado) { sim.ferramentas.proxima(); hudFaz.mostrarNome(); return; }
    if (INTERAGIR.includes(code)) { const o = cena.perto(); if (o) usar(o); else if (cena === fazenda) usarFerramenta(); }
  },
  clicar(p) {
    if (noBotaoSair(p)) { sairDoExercicio(); return; }
    dialogo.clicar(p) || hud.clicar(p) || (!cena.pausado && hudFaz.clicar(p));
  },
  mover(p) { dialogo.mover(p); },
};

// troca de tela com escurecimento
let atual = null, proxima = null, escuro = 1, indo = false;
let aoEscurecer = null;
function irPara(modo, quandoEscuro = null) { proxima = modo; indo = true; aoEscurecer = quandoEscuro; }
async function comecarHistoria() {
  const h = await criarHistoria(tela, ui, historia, manifest.tile, () => { calar(); comecarSelecao(); }, t => voz.falar(t));
  irPara(h);
}
async function comecarSelecao() {
  const sel = await criarSelecao(tela, ui, manifest, telas, async perfil => {
    estado.perfil = perfil;
    await fazenda.trocarJogador(perfil.sprite);
    cena = fazenda;
    cena.chegada(); // o ônibus traz a criança; o controle volta quando ele vai embora
    irPara(modoFazenda);
  });
  irPara(sel);
}
// ---- salvamento automático: perfil, moedas, bolsa, rodada (itens no mapa) e posição ----
const armazem = await abrirArmazem(jogo.chave_salvamento);
let jogoSalvo = await armazem.ler();
if (jogoSalvo?.versao !== 1 || !jogoSalvo.perfil) jogoSalvo = null;
function fotografia() {
  const j = cena.jogador;
  return {
    versao: 1, perfil: estado.perfil, moedas: estado.moedas, bolsa: [...estado.bolsa],
    fonema: estado.fonema, rodada: estado.rodada,
    itens: fazenda.itens.map(i => ({ item: i.item, pos: i.pos })), mapa: cena.nome,
    jogador: { x: Math.round(j.x), y: Math.round(j.y), direcao: j.direcao },
    fazendinha: sim.serializar(),
  };
}
function salvarAgora() {
  if (estado.perfil && !cena.emCena && atual === modoFazenda) armazem.gravar(fotografia());
}
setInterval(salvarAgora, jogo.salvar_a_cada_segundos * 1000);
addEventListener('pagehide', salvarAgora);
addEventListener('visibilitychange', () => { if (document.hidden) salvarAgora(); });

async function continuarJogo() {
  const s = jogoSalvo;
  Object.assign(estado, { perfil: s.perfil, moedas: s.moedas, bolsa: s.bolsa, fonema: s.fonema, rodada: s.rodada, selecionado: 0 });
  novaSimulacao(s.fazendinha || null); // jogo salvo antes da fazendinha começa no dia 1
  const palavras = fonemas.fonemas.flatMap(f => f.palavras);
  fazenda.espalharItens((s.itens || []).map(i => ({ ...palavras.find(p => p.item === i.item), pos: i.pos })).filter(i => i.item));
  // o corredor das frutíferas saiu do jogo: quem salvou lá volta na porteira da fazenda
  if (s.mapa === 'corredor') {
    const [x, y, direcao] = (await carregarJSON('dados/brasil.json')).volta_fazenda;
    Object.assign(s, { mapa: fazenda.nome, jogador: { x, y, direcao } });
  }
  const m = await carregarMapa(s.mapa || fazenda.nome);
  irPara(modoFazenda, () => { cena = m; m.posicionarJogador(s.jogador.x, s.jogador.y, s.jogador.direcao); });
}
async function novoJogo() {
  await armazem.apagar();
  jogoSalvo = null;
  Object.assign(estado, structuredClone(jogo.estado_inicial), { selecionado: 0, fonema: null, rodada: null, perfil: null });
  fazenda.reiniciar();
  novaSimulacao();
  cena = fazenda;
}

// ---- troca de mapa pelas saídas (porteira da fazenda -> mapa do Brasil) ----
async function carregarMapa(nome) {
  const m = mapas[nome] ||= await criarFazenda(tela, jogo, manifest, ui, nome);
  if (nome === 'cidade') m.extras = desenhoCidade;
  m.aoSair = saiu;
  if (estado.perfil) await m.trocarJogador(estado.perfil.sprite);
  return m;
}
fazenda.aoSair = saiu;
async function irAoMapa(nome, [x, y, direcao]) {
  const m = await carregarMapa(nome);
  irPara(modoFazenda, () => { cena = m; m.posicionarJogador(x, y, direcao); });
}
function saiu(saida) {
  if (dialogo.aberto || indo) return;
  cena.pausado = true;
  if (saida.destino === 'brasil') abrirMapaBrasil();
  else irAoMapa(saida.destino, saida.chegada);
}
// ---- mapa do Brasil (Etapa 11): pinos das crianças, visita só para olhar e a cidade dos NPCs ----
let mapaBrasil = null;
async function abrirMapaBrasil() {
  const [cfgBrasil, exemplo] = await Promise.all([carregarJSON('dados/brasil.json'), carregarJSON('dados/jogadores_exemplo.json')]);
  mapaBrasil = await criarMapaBrasil(tela, ui, telas, cfgBrasil, {
    perfil: estado.perfil, jogadores: exemplo.jogadores,
    aoVoltar: () => irAoMapa(fazenda.nome, cfgBrasil.volta_fazenda),
    aoVisitar: visitar,
    aoCidade: () => irAoMapa('cidade', cfgBrasil.cidade_npcs.chegada),
  });
  irPara(mapaBrasil);
}
// visita: a fazenda da outra criança (casa dela, ela na porta), só para olhar
async function visitar(j) {
  const visita = await criarFazenda(tela, jogo, manifest, ui, fazenda.nome, {
    so_olhar: true,
    ajustar(d) {
      const casa = d.objetos.find(o => o.id === 'casa');
      casa.img = j.casa;
      casa.x = d.casa_porta.x_mundo - d.casa_porta.porta_na_imagem[j.nivel_casa];
      d.npcs.push({ id: 'dono', sprite: j.sprite, x: d.casa_porta.x_mundo, y: casa.base + 12, direcao: 'baixo' });
      delete d.chegada;
    },
  });
  if (estado.perfil) await visita.trocarJogador(estado.perfil.sprite);
  visita.posicionarJogador(visita.mapa.tile * 6, visita.mapa.tile * 12, 'cima');
  const T = telas.visita, V = ui.visita, titulo = T.titulo.replace('{apelido}', j.apelido.toUpperCase());
  const modo = {
    trilhaFazenda: true,
    atualizar(dt) { visita.atualizar(dt); },
    desenhar(ctx) {
      visita.desenhar(ctx);
      const [x, y, w, h] = V.faixa;
      painel(ctx, x, y, w, h);
      escrever(ctx, titulo, x + w / 2, y + V.texto_y[0], ui.cores.texto, 'centro');
      escrever(ctx, T.voltar, x + w / 2, y + V.texto_y[1], ui.cores.rotulo, 'centro');
    },
    tecla(code) { if (code === 'Escape' || code === 'Backspace') { visita.pausado = true; irPara(mapaBrasil); } },
    clicar() {},
    mover() {},
  };
  irPara(modo);
}
// tela provisória (painel com linhas de texto; Enter, Esc ou clique voltam)
function telaTemporaria(linhas, voltar) {
  const L = ui.brasil_temporario;
  return {
    trilhaFazenda: true,
    atualizar() {},
    desenhar(ctx) {
      ctx.fillStyle = L.fundo; ctx.fillRect(0, 0, tela.W, tela.H);
      const [x, y, w, h] = L.painel;
      painel(ctx, x, y, w, h, L.cor_painel);
      linhas.forEach((l, i) => escrever(ctx, l, tela.W / 2, y + L.primeira_linha + i * L.passo_linha, ui.cores.texto, 'centro'));
    },
    tecla(code) { if (['Enter', 'Space', 'Escape'].includes(code)) voltar(); return true; },
    clicar() { voltar(); return true; },
    mover() {},
  };
}
const titulo = await criarTitulo(tela, ui, telas, () => (jogoSalvo ? continuarJogo() : comecarHistoria()),
  { temJogo: !!jogoSalvo, aoNovoJogo: novoJogo });
atual = titulo;

entrada.aoApertar(code => { if (!indo) atual.tecla(code); });
entrada.ligarMouse(tela, p => { if (!indo) atual.clicar(p); }, p => atual.mover(p));
addEventListener('keydown', e => { if (INTERAGIR.includes(e.code)) e.preventDefault(); });
cena.pausado = true;

window.__jogo = { get sim() { return sim; }, irDormir, get mapaBrasil() { return mapaBrasil; }, abrirMapaBrasil, armazem, fotografia, get cena() { return cena; }, fazenda, irAoMapa, tela, estado, dialogo, abrirDialogo, irPara, modoFazenda, comecarSelecao, get atual() { return atual; } };

let antes = performance.now();
function laco(agora) {
  const dt = Math.max(0, Math.min(0.05, (agora - antes) / 1000));
  antes = agora;
  const v = dt / ui.transicao_segundos;
  if (indo) { escuro = Math.min(1, escuro + v); if (escuro >= 1) { aoEscurecer?.(); aoEscurecer = null; atual = proxima; indo = false; if (atual === modoFazenda) cena.pausado = dialogo.aberto; } }
  else escuro = Math.max(0, escuro - v);
  atual.atualizar(dt);
  // música: abertura no título (some em 1 s ao apertar Enter), trilha na fazenda e na cidade, silêncio na história e seleção
  const tela_ = indo ? proxima : atual;
  musica.tocar(tela_ === titulo ? 'abertura' : tela_ === modoFazenda || tela_?.trilhaFazenda ? 'fazenda' : null);
  musica.atualizar(criancaFalando || ('speechSynthesis' in window && speechSynthesis.speaking));
  const ctx = tela.ctx;
  ctx.clearRect(0, 0, tela.W, tela.H);
  atual.desenhar(ctx);
  if (escuro > 0) { ctx.fillStyle = `rgba(0,0,0,${escuro})`; ctx.fillRect(0, 0, tela.W, tela.H); }
  requestAnimationFrame(laco);
}
requestAnimationFrame(laco);
