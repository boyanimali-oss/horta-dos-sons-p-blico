// Cena da fazenda: mapa, objetos com colisão, jogador andando e câmera.
import { carregarImagens, carregarJSON, info, img, ancora } from '../motor/assets.js';
import { criarMapa, IMAGENS_CHAO } from '../motor/mapa.js';
import { criarPersonagem } from '../motor/personagem.js';
import * as entrada from '../motor/entrada.js';
import { escrever, medir } from '../ui/fonte.js';

const DICA = 'ui/tecla_espaco.png';

export async function criarFazenda(tela, jogo, manifest, ui) {
  const dados = await carregarJSON('dados/mapas/' + jogo.mapa_inicial + '.json');
  const colisoes = await carregarJSON('dados/colisoes.json');
  const T = manifest.tile;
  await carregarImagens([...IMAGENS_CHAO, ...dados.objetos.map(o => o.img), dados.jogador.sprite, DICA]);

  const mapa = criarMapa(dados, T);

  // objetos: desenhados com a base em "base"; o y de ordenação é o dos pés (âncora)
  const objetos = dados.objetos.map(o => {
    const [w, h] = info(o.img).tamanho;
    const topo = o.base - h;
    const i = info(o.img);
    const c = colisoes[o.img];
    const caixa = c ? { x: o.x + c[0], y: topo + c[1], w: c[2], h: c[3] } : null;
    // pés = âncora do manifest; sem âncora, a base da colisão; sem colisão, a base da imagem
    const pes = i.ancora || i.ancora_pes ? topo + ancora(o.img)[1] : caixa ? caixa.y + caixa.h : o.base;
    return {
      ...o, w, h, topo, pes, caixa,
      desenhar(ctx, cx, cy) { ctx.drawImage(img(o.img), Math.round(o.x - cx), Math.round(topo - cy)); },
    };
  });
  const solidos = objetos.filter(o => o.caixa).map(o => o.caixa);

  const j = dados.jogador;
  const jogador = criarPersonagem(j.sprite, j.x, j.y, j.direcao);
  const PW = colisoes.personagem.largura, PH = colisoes.personagem.altura;
  const caixaPes = (x, y) => ({ x: x - PW / 2, y: y - PH / 2, w: PW, h: PH });
  const toca = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;

  function livre(x, y) {
    const c = caixaPes(x, y);
    const tx0 = Math.floor(c.x / T), tx1 = Math.floor((c.x + c.w - 0.01) / T);
    const ty0 = Math.floor(c.y / T), ty1 = Math.floor((c.y + c.h - 0.01) / T);
    for (let ty = ty0; ty <= ty1; ty++) for (let tx = tx0; tx <= tx1; tx++) if (mapa.bloqueado(tx, ty)) return false;
    return !solidos.some(s => toca(c, s));
  }

  const cam = { x: 0, y: 0 };
  function seguirCamera() {
    cam.x = Math.round(Math.max(0, Math.min(mapa.largura - tela.W, jogador.x - tela.W / 2)));
    cam.y = Math.round(Math.max(0, Math.min(mapa.altura - tela.H, jogador.y - 16 - tela.H / 2)));
  }
  seguirCamera();
  entrada.ligarCliqueDireito(tela, p => ({ x: p.x + cam.x, y: p.y + cam.y }));

  // objeto com diálogo mais perto dos pés do jogador, se estiver ao alcance
  const interagiveis = objetos.filter(o => o.dialogo);
  function perto() {
    let melhor = null, dist = colisoes.alcance_interacao;
    for (const o of interagiveis) {
      const c = o.caixa || { x: o.x, y: o.topo, w: o.w, h: o.h };
      const dx = Math.max(c.x - jogador.x, 0, jogador.x - (c.x + c.w));
      const dy = Math.max(c.y - jogador.y, 0, jogador.y - (c.y + c.h));
      const d = Math.hypot(dx, dy);
      if (d <= dist) { dist = d; melhor = o; }
    }
    return melhor;
  }

  let tempo = 0, pausado = false;
  function atualizar(dt) {
    tempo += dt;
    if (pausado) { jogador.atualizar(dt, false); return; }
    let { x: dx, y: dy } = entrada.direcao();
    const alvo = entrada.alvo();
    if (!dx && !dy && alvo) {
      const ax = alvo.x - jogador.x, ay = alvo.y - jogador.y;
      if (Math.hypot(ax, ay) < 2) entrada.limparAlvo();
      else { dx = Math.abs(ax) > 1 ? Math.sign(ax) : 0; dy = Math.abs(ay) > 1 ? Math.sign(ay) : 0; }
    }
    const anda = dx || dy;
    if (anda) {
      if (Math.abs(dx) >= Math.abs(dy) && dx) jogador.direcao = dx < 0 ? 'esquerda' : 'direita';
      else jogador.direcao = dy < 0 ? 'cima' : 'baixo';
      const n = Math.hypot(dx, dy), v = jogo.velocidade_jogador * dt;
      const nx = jogador.x + (dx / n) * v, ny = jogador.y + (dy / n) * v;
      let moveu = false;
      if (livre(nx, jogador.y)) { jogador.x = nx; moveu = true; }
      if (livre(jogador.x, ny)) { jogador.y = ny; moveu = true; }
      if (!moveu && alvo) entrada.limparAlvo(); // travou num obstáculo
    }
    jogador.atualizar(dt, !!anda);
    seguirCamera();
  }

  function desenhar(ctx) {
    const quadro = Math.floor((tempo * 1000) / jogo.agua_troca_ms);
    ctx.drawImage(mapa.chao(quadro), -cam.x, -cam.y);
    // y-sort pelos pés
    const lista = [...objetos, jogador].sort((a, b) => a.pes - b.pes);
    for (const s of lista) s.desenhar(ctx, cam.x, cam.y);
    // dica da tecla Espaço em cima do objeto que dá para usar
    const o = !pausado && perto();
    if (o) {
      // a tecla é esticada no meio (as pontas ficam iguais) para caber a palavra
      const d = ui.dica_interagir, t = img(DICA), [kw, kh] = info(DICA).tamanho, p = d.ponta_tecla;
      const w = Math.max(kw, medir(d.texto) + 2 * p + 2);
      const x = Math.round(o.x + o.w / 2 - w / 2 - cam.x), y = Math.round(o.topo - kh - d.acima_do_objeto - cam.y);
      ctx.drawImage(t, 0, 0, p, kh, x, y, p, kh);
      ctx.drawImage(t, p, 0, kw - 2 * p, kh, x + p, y, w - 2 * p, kh);
      ctx.drawImage(t, kw - p, 0, p, kh, x + w - p, y, p, kh);
      escrever(ctx, d.texto, x + w / 2, y + d.texto_y, ui.cores.texto, 'centro');
    }
  }

  return {
    atualizar, desenhar, jogador, cam, livre, mapa, perto,
    set pausado(v) { pausado = v; if (v) entrada.limparAlvo(); },
    get pausado() { return pausado; },
  };
}
