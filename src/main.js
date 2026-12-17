// Ponto de entrada: carrega manifest e dados, cria a tela e roda o laço do jogo.
import { carregarManifest, carregarJSON } from './motor/assets.js';
import { criarTela } from './motor/tela.js';
import { criarFazenda } from './cenas/fazenda.js';

const manifest = await carregarManifest();
const jogo = await carregarJSON('dados/jogo.json');
document.title = jogo.titulo;
const tela = criarTela(manifest.resolucao_base, document.getElementById('jogo'));
const cena = await criarFazenda(tela, jogo, manifest);
window.__jogo = { cena, tela };

let antes = performance.now();
function laco(agora) {
  const dt = Math.max(0, Math.min(0.05, (agora - antes) / 1000));
  antes = agora;
  cena.atualizar(dt);
  tela.ctx.clearRect(0, 0, tela.W, tela.H);
  cena.desenhar(tela.ctx);
  requestAnimationFrame(laco);
}
requestAnimationFrame(laco);
