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
const [jogo, ui, dialogos, personagens] = await Promise.all(
  ['jogo', 'ui', 'dialogos', 'personagens'].map(n => carregarJSON(`dados/${n}.json`)));
document.title = jogo.titulo;
const retratos = Object.values(personagens).map(p => p.retrato).filter(Boolean);
await Promise.all([
  carregarImagens([...IMAGENS_PAINEL, ...IMAGENS_FONTE, ...IMAGENS_HUD, ...IMAGENS_DIALOGO, ...retratos]),
  carregarFonteLonga(ui.fonte_longa),
]);

const tela = criarTela(manifest.resolucao_base, document.getElementById('jogo'));
const estado = { ...structuredClone(jogo.estado_inicial), selecionado: 0 };
const cena = await criarFazenda(tela, jogo, manifest, ui);
const hud = criarHud(tela, ui, estado);
const dialogo = criarDialogo(tela, ui);

async function abrirDialogo(id) {
  const d = dialogos[id];
  const p = personagens[d.quem] || {};
  cena.pausado = true;
  const escolhas = await dialogo.abrir({ nome: p.nome, retrato: p.retrato, falas: d.falas });
  cena.pausado = false;
  return escolhas;
}

const INTERAGIR = ['Space', 'Enter', 'KeyE'];
entrada.aoApertar(code => {
  if (dialogo.tecla(code)) return;
  if (INTERAGIR.includes(code)) {
    const o = cena.perto();
    if (o) abrirDialogo(o.dialogo);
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
