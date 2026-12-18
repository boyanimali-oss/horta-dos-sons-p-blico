// Simulação da fazendinha: junta relógio, horta, plantas, ferramentas, cesta e caixa de envio.
// Lógica pura: não desenha nada e não conhece a tela. A cena e o HUD só leem o estado daqui.
// Ponto de expansão: energia e pesca entram como novos módulos registrados aqui (a vida dos NPCs já entrou).
import { criarEventos } from './eventos.js';
import { criarTempo } from './tempo.js';
import { criarCatalogo } from './plantas.js';
import { criarHorta } from './horta.js';
import { criarInventario } from './inventario.js';
import { criarCaixaEnvio } from './caixa_envio.js';
import { criarFerramentas, quadradoEmFrente } from './ferramentas.js';
import { criarVidaNpcs } from './vida_npcs.js';

export const VERSAO = 1;

// cfg = dados/fazendinha.json; area = [x0, y0, x1, y1] em tiles (vem do mapa); salvo = serializar() anterior;
// cfgNpcs = dados/npcs.json (vida dos NPCs da cidade, opcional)
export function criarSimulacao(cfg, area, salvo = null, cfgNpcs = null) {
  if (salvo?.versao !== VERSAO) salvo = null;
  const eventos = criarEventos();
  const tempo = criarTempo(cfg.tempo, eventos, salvo?.tempo);
  const catalogo = criarCatalogo(cfg.plantas);
  const horta = criarHorta(area, catalogo, salvo ? salvo.horta : comecoDaHorta(cfg.horta_inicial, area));
  const cesta = criarInventario(cfg.cesta.slots, cfg.cesta.max_pilha, salvo?.cesta);
  const caixa = criarCaixaEnvio(salvo?.caixa);
  // mochila (etapa 15): objetos coletados (palavras do Tio David, rosas, pedrinhas, presentes); mao = espaço na mão
  const mochila = criarInventario(cfg.mochila.espacos, cfg.mochila.max_pilha, salvo?.mochila);
  let mao = salvo?.mao ?? null;
  // coletáveis do mapa (rosas e pedrinhas): o que já foi pego hoje não volta até o dia seguinte
  let pegosHoje = new Set(salvo?.pegosHoje || []);
  const ferramentas = criarFerramentas(cfg.ferramentas, salvo?.ferramentas);
  const vida = cfgNpcs ? criarVidaNpcs(cfgNpcs, salvo?.vida) : null;
  const energia = { atual: salvo?.energia ?? cfg.energia.max, max: cfg.energia.max }; // ainda não gasta (reservado)

  const precoDe = item => cfg.plantas.find(p => p.item === item)?.preco ?? 0;

  // o que a ferramenta atual faria no quadrado (tx, ty): { acao, motivo, planta? }
  function verificar(tx, ty, f = ferramentas.atual) {
    const extra = { planta: f.planta, estacao: tempo.estacao };
    let motivo = horta.motivo(f.acao, tx, ty, extra);
    if (!motivo && f.acao === 'colher') {
      const id = horta.tile(tx, ty).planta.id;
      if (!cesta.cabe(catalogo.def(id).item)) motivo = 'cesta_cheia';
    }
    return { acao: f.acao, motivo, planta: f.acao === 'colher' ? horta.tile(tx, ty)?.planta?.id : f.planta };
  }

  // faz a ação (depois da fala aprovada, quando a ação pede fala). Devolve o resultado ou null.
  function aplicar(tx, ty, f = ferramentas.atual) {
    const v = verificar(tx, ty, f);
    if (v.motivo) return null;
    if (f.acao === 'arar') horta.arar(tx, ty);
    else if (f.acao === 'regar') horta.regar(tx, ty);
    else if (f.acao === 'plantar') horta.plantar(tx, ty, f.planta, tempo.estacao);
    else if (f.acao === 'colher') {
      const id = horta.colher(tx, ty);
      v.item = catalogo.def(id).item;
      cesta.adicionar(v.item, 1);
    }
    eventos.emitir('acao', { ...v, x: tx, y: ty });
    return v;
  }

  // põe toda a cesta na caixa de envio; devolve o que foi ([{ item, qtd }])
  function guardarNaCaixa() {
    const lista = cesta.tirarTudo();
    caixa.guardar(lista);
    return lista;
  }

  // virada do dia (OnNewDay): plantas regadas crescem, solo seca, caixa vende, relógio volta às 06:00
  function dormir({ desmaiou = false } = {}) {
    horta.virarDia();
    vida?.virarDia();
    pegosHoje = new Set();
    const vendas = caixa.vender(precoDe);
    tempo.proximoDia();
    energia.atual = energia.max;
    const resumo = { desmaiou, vendas, dia: tempo.dia, estacao: tempo.estacao, ano: tempo.ano };
    eventos.emitir('novoDia', resumo);
    return resumo;
  }

  return {
    eventos, tempo, catalogo, horta, cesta, caixa, ferramentas, energia, vida, mochila,
    get mao() { return mao != null && mochila.slots[mao] ? mao : null; },
    set mao(i) { mao = i; },
    itemNaMao() { const i = this.mao; return i == null ? null : mochila.slots[i].item; },
    // tira 1 do espaço da mão (presente entregue); a mão fica vazia quando acaba
    tirarDaMao() {
      const i = this.mao;
      if (i == null) return null;
      const s = mochila.slots[i], item = s.item;
      if (--s.qtd <= 0) { mochila.slots[i] = null; mao = null; }
      return item;
    },
    jaPegou: chave => pegosHoje.has(chave),
    // pega do chão para a mochila; false se não coube
    pegar(chave, item) {
      if (pegosHoje.has(chave) || mochila.adicionar(item, 1) > 0) return false;
      pegosHoje.add(chave);
      return true;
    },
    verificar, aplicar, guardarNaCaixa, dormir, precoDe,
    quadradoEmFrente: (x, y, direcao, tile) => quadradoEmFrente(x, y, direcao, tile, cfg.alcance_ferramenta_px, horta.dentro),
    atualizar(dt) { tempo.atualizar(dt); },
    serializar() {
      return {
        versao: VERSAO, tempo: tempo.serializar(), horta: horta.serializar(), cesta: cesta.serializar(),
        caixa: caixa.serializar(), ferramentas: ferramentas.serializar(), energia: energia.atual,
        ...(vida ? { vida: vida.serializar() } : {}),
        mochila: mochila.serializar(), mao, pegosHoje: [...pegosHoje],
      };
    },
  };
}

// horta do primeiro dia (dados/fazendinha.json -> horta_inicial): linhas relativas ao canto da área
function comecoDaHorta(ini, [x0, y0]) {
  const l = [];
  for (const q of ini || []) {
    const [x, y] = [x0 + q.x, y0 + q.y];
    l.push({ x, y, arado: true, regado: false, planta: q.planta ? { id: q.planta, estagio: q.estagio ?? 0, dias: 0 } : null });
  }
  return l;
}
