// Cena animada (história, chegada): chão de tiles, objetos, personagens com spritesheet,
// coisas que se movem (bola, chave, ônibus) e um roteiro de comandos lido do JSON.
// Comandos do roteiro:
//   ["andar", ator, x, y]            anda até o ponto (pés), virando para o lado certo
//   ["olhar", ator, direcao]         baixo | esquerda | direita | cima
//   ["esperar", segundos]
//   ["mover", coisa, x, y, segundos, pulo]   desliza a coisa (canto superior esquerdo), com arco de "pulo" px
//   ["mostrar", nome, true|false]    ator ou coisa aparece/some
//   ["brilho", coisa, true|false]    brilho animado em cima da coisa
//   ["imagem", coisa, caminho]       troca a imagem (ex.: porta do ônibus aberta)
import { carregarImagens, info, img } from '../motor/assets.js';
import { criarMapa, IMAGENS_CHAO } from '../motor/mapa.js';
import { criarPersonagem, SOMBRA } from '../motor/personagem.js';

const BRILHO = 'itens/brilho_4quadros.png';

export function imagensDaCinematica(cfg) {
  return [...IMAGENS_CHAO, BRILHO, SOMBRA,
    ...(cfg.objetos || []).map(o => o.img),
    ...Object.values(cfg.atores || {}).map(a => a.sprite),
    ...Object.values(cfg.coisas || {}).flatMap(c => [c.img, ...(c.outras || [])])];
}

export async function criarCinematica(tela, ui, cfg, T) {
  await carregarImagens(imagensDaCinematica(cfg));
  const chao = cfg.chao ? criarMapa(cfg.chao, T) : null;
  const vel = ui.cinematica.velocidade_andar;
  const atores = {}, coisas = {};
  for (const [id, a] of Object.entries(cfg.atores || {})) {
    atores[id] = Object.assign(criarPersonagem(a.sprite, a.x, a.y, a.direcao), { visivel: a.visivel !== false, alvo: null });
  }
  for (const [id, c] of Object.entries(cfg.coisas || {})) {
    coisas[id] = { img: c.img, x: c.x, y: c.y, visivel: c.visivel !== false, brilho: !!c.brilho, pulo: 0 };
  }
  const objetos = (cfg.objetos || []).map(o => ({ ...o, topo: o.base - info(o.img).tamanho[1] }));

  let tempo = 0, dtAtual = 0, parado = false;
  let esperando = [];
  const quadro = () => new Promise(r => esperando.push(r));

  async function andar(a, x, y) {
    for (;;) {
      a.emMovimento = true;
      const dx = x - a.x, dy = y - a.y, d = Math.hypot(dx, dy);
      if (d < 1 || parado) break;
      a.direcao = Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? 'esquerda' : 'direita') : (dy < 0 ? 'cima' : 'baixo');
      const p = Math.min(d, vel * dtAtual);
      a.x += (dx / d) * p; a.y += (dy / d) * p;
      a.atualizar(dtAtual, true);
      await quadro();
    }
    a.x = x; a.y = y; a.atualizar(0, false);
  }
  async function mover(c, x, y, seg, pulo = 0) {
    const x0 = c.x, y0 = c.y;
    for (let t = 0; t < seg && !parado; t += dtAtual) {
      const k = t / seg;
      c.x = x0 + (x - x0) * k; c.y = y0 + (y - y0) * k;
      c.pulo = Math.sin(Math.PI * k) * pulo;
      await quadro();
    }
    c.x = x; c.y = y; c.pulo = 0;
  }
  async function esperar(seg) { for (let t = 0; t < seg && !parado; t += dtAtual) await quadro(); }

  async function executar([cmd, ...a]) {
    const alvo = atores[a[0]] || coisas[a[0]];
    if (cmd === 'andar') return andar(atores[a[0]], a[1], a[2]);
    if (cmd === 'olhar') { atores[a[0]].direcao = a[1]; return; }
    if (cmd === 'esperar') return esperar(a[0]);
    if (cmd === 'mover') return mover(coisas[a[0]], a[1], a[2], a[3], a[4]);
    if (cmd === 'mostrar') { alvo.visivel = a[1]; return; }
    if (cmd === 'brilho') { coisas[a[0]].brilho = a[1]; return; }
    if (cmd === 'imagem') { coisas[a[0]].img = a[1]; return; }
    throw new Error('Comando desconhecido no roteiro: ' + cmd);
  }
  let terminou = false;
  const fim = (async () => {
    do { for (const c of cfg.roteiro || []) { if (parado) return; await executar(c); } } while (cfg.repetir && !parado);
    terminou = true;
  })();

  const brilho = info(BRILHO);
  return {
    get terminou() { return terminou; },
    fim,
    parar() { parado = true; },
    atualizar(dt) {
      tempo += dt; dtAtual = dt;
      for (const a of Object.values(atores)) if (!a.emMovimento) a.atualizar(dt, false);
      for (const a of Object.values(atores)) a.emMovimento = false;
      const w = esperando; esperando = []; w.forEach(r => r());
    },
    desenhar(ctx) {
      if (chao) ctx.drawImage(chao.chao(Math.floor((tempo * 1000) / ui.cinematica.agua_troca_ms)), 0, 0);
      const lista = [
        ...objetos.map(o => ({ pes: o.base, desenhar: () => ctx.drawImage(img(o.img), o.x, o.topo) })),
        ...Object.values(atores).filter(a => a.visivel).map(a => ({ pes: a.y, desenhar: () => a.desenhar(ctx, 0, 0) })),
        ...Object.values(coisas).filter(c => c.visivel).map(c => ({
          pes: c.y + img(c.img).height,
          desenhar: () => {
            const x = Math.round(c.x), y = Math.round(c.y - c.pulo);
            ctx.drawImage(img(c.img), x, y);
            if (c.brilho) {
              const [qw, qh] = brilho.quadro, q = Math.floor(tempo * ui.brilho_fps) % brilho.quadros;
              ctx.drawImage(img(BRILHO), q * qw, 0, qw, qh, x + img(c.img).width / 2 - qw / 2 + 4, y - qh / 2, qw, qh);
            }
          },
        })),
      ].sort((a, b) => a.pes - b.pes);
      for (const s of lista) s.desenhar();
    },
  };
}
