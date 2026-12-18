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
