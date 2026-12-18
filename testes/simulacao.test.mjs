// Testes da simulação da fazendinha (lógica pura). Rodar: node --test testes/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { criarSimulacao } from '../src/simulacao/simulacao.js';
import { criarInventario } from '../src/simulacao/inventario.js';

const cfg = JSON.parse(readFileSync(new URL('../dados/fazendinha.json', import.meta.url)));
const AREA = [13, 11, 20, 15];
const nova = (salvo = null) => criarSimulacao(cfg, AREA, salvo);
const usar = (sim, id, x, y) => { sim.ferramentas.escolher(cfg.ferramentas.findIndex(f => f.id === id)); return sim.aplicar(x, y); };

test('relógio anda de 10 em 10 minutos e acaba o dia às 02:00', () => {
  const sim = nova();
  assert.equal(sim.tempo.hora, 6);
  sim.atualizar(cfg.tempo.segundos_por_passo);
  assert.equal(sim.tempo.minuto, 10);
  let fim = 0;
  sim.eventos.ouvir('fimDoDia', () => fim++);
  sim.atualizar(cfg.tempo.segundos_por_passo * (20 * 6 - 1));
  assert.equal(sim.tempo.hora, 26);
  assert.equal(fim, 1);
});

test('28 dias por estação e 4 estações', () => {
  const sim = nova();
  for (let i = 0; i < 28; i++) sim.dormir();
  assert.equal(sim.tempo.dia, 1);
  assert.equal(sim.tempo.estacao, 'verao');
  for (let i = 0; i < 28 * 3; i++) sim.dormir();
  assert.equal(sim.tempo.estacao, 'primavera');
  assert.equal(sim.tempo.ano, 2);
});

test('arar, regar, plantar: só cresce se regou antes da virada', () => {
  const sim = nova();
  const [x, y] = [13, 14];
  assert.equal(usar(sim, 'regador', x, y), null); // não arado
  assert.ok(usar(sim, 'enxada', x, y));
  assert.ok(usar(sim, 'sementes_cenoura', x, y));
  sim.dormir(); // não regou
  assert.equal(sim.horta.tile(x, y).planta.estagio, 0);
  for (let i = 0; i < 3; i++) { assert.ok(usar(sim, 'regador', x, y)); sim.dormir(); }
  assert.ok(sim.catalogo.madura(sim.horta.tile(x, y).planta));
  assert.equal(sim.horta.estado(x, y), 'arado'); // o solo secou
});

test('semente fora da estação não pode ser plantada', () => {
  const sim = nova();
  for (let i = 0; i < 28 * 2; i++) sim.dormir(); // outono
  usar(sim, 'enxada', 13, 15);
  sim.ferramentas.escolher(cfg.ferramentas.findIndex(f => f.id === 'sementes_milho'));
  assert.equal(sim.verificar(13, 15).motivo, 'fora_da_estacao');
});

test('colher vai para a cesta, a caixa vende ao dormir', () => {
  const sim = nova();
  const c = usar(sim, 'cesta', 13, 11); // horta inicial: cenoura madura
  assert.equal(c.item, 'itens/cenoura.png');
  assert.equal(sim.cesta.quantidade('itens/cenoura.png'), 1);
  assert.equal(usar(sim, 'cesta', 13, 12), null); // vazio
  assert.deepEqual(sim.guardarNaCaixa(), [{ item: 'itens/cenoura.png', qtd: 1 }]);
  const r = sim.dormir();
  assert.equal(r.vendas.total, cfg.plantas.find(p => p.id === 'cenoura').preco);
  assert.equal(sim.caixa.quantidade, 0);
});

test('salvar e carregar em JSON devolve o mesmo estado', () => {
  const sim = nova();
  usar(sim, 'enxada', 15, 14); usar(sim, 'regador', 15, 14); usar(sim, 'cesta', 14, 11);
  sim.atualizar(cfg.tempo.segundos_por_passo * 3);
  const json = JSON.stringify(sim.serializar());
  const outra = nova(JSON.parse(json));
  assert.deepEqual(outra.serializar(), JSON.parse(json));
  assert.equal(outra.horta.estado(15, 14), 'regado');
});

test('inventário empilha e respeita o máximo', () => {
  const inv = criarInventario(2, 5);
  assert.equal(inv.adicionar('a', 7), 0);
  assert.equal(inv.adicionar('b', 1), 1);
  assert.deepEqual(inv.tirarTudo(), [{ item: 'a', qtd: 7 }]);
});

// ---- vida dos NPCs ----
const cfgNpcs = JSON.parse(readFileSync(new URL('../dados/npcs.json', import.meta.url)));
const comNpcs = (salvo = null) => criarSimulacao(cfg, AREA, salvo, cfgNpcs);

test('resposta da criança muda a vida do NPC, vira memória e plano', () => {
  const sim = comNpcs(), v = sim.vida;
  const p = cfgNpcs.npcs.seu_ze.perguntas.find(q => q.id === 'regar');
  const antes = v.estado('seu_ze').medidores.roca;
  const r = v.responder('seu_ze', p, p.alternativas[0], 'Lua');
  assert.equal(r.emote, 'feliz');
  assert.equal(v.estado('seu_ze').medidores.roca, antes + 12);
  assert.match(v.estado('seu_ze').memorias.at(-1), /Lua/);
  sim.dormir();
  assert.equal(v.estado('seu_ze').planoOntem, p.alternativas[0].plano);
  assert.equal(v.estado('seu_ze').medidores.roca, antes + 12 + cfgNpcs.npcs.seu_ze.medidores.roca.por_dia);
});

test('limite de perguntas por dia e loja que abre', () => {
  const v = comNpcs().vida;
  const p = cfgNpcs.npcs.dona_rosa.perguntas[0];
  for (let i = 0; i < cfgNpcs.vida.perguntas_por_dia; i++) v.responder('dona_rosa', p, p.alternativas[0], 'Lua');
  assert.equal(v.podePerguntar('dona_rosa'), false);
  assert.equal(v.lojaAberta('roupas'), false);
  for (let i = 0; i < 10; i++) v.responder('dona_rosa', p, { efeitos: { loja: 50 } }, 'Lua'); // passa do limite de 20
  assert.equal(v.estado('dona_rosa').medidores.loja, 100);
  assert.equal(v.lojaAberta('roupas'), true);
});

test('pergunta da IA é conferida: medidor inventado some, efeito é limitado, rótulo longo recusa', () => {
  const v = comNpcs().vida;
  const ok = v.validarPergunta('padeiro', { pergunta: 'Qual pão?', alternativas: [
    { rotulo: 'sonho', reacao: 'Oba!', memoria: 'x', efeitos: { fornada: 99, foguete: 5 } },
    { rotulo: 'broa', reacao: 'Boa!', memoria: 'y', efeitos: {} }] });
  assert.deepEqual(ok.alternativas[0].efeitos, { fornada: 20 });
  assert.equal(ok.alternativas[0].rotulo, 'SONHO');
  assert.equal(v.validarPergunta('padeiro', { pergunta: 'Qual?', alternativas: [{ rotulo: 'UM RÓTULO GIGANTE', reacao: 'a', memoria: 'b' }, { rotulo: 'B', reacao: 'a', memoria: 'b' }] }), null);
});

test('rotina: em casa de noite, na rua de dia; vida salva e volta igual', () => {
  const sim = comNpcs();
  assert.equal(sim.vida.ondeEsta('seu_ze', 23), null);
  assert.ok(sim.vida.ondeEsta('seu_ze', 10));
  const json = JSON.parse(JSON.stringify(sim.serializar()));
  assert.deepEqual(comNpcs(json).serializar(), json);
});
