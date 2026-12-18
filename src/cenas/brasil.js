// Mapa do Brasil (GAME_DESIGN §6, mockup 09): estados desenhados da malha do IBGE (imagem gerada em
// arte/fonte_geradora/mapa_brasil.py), pino azul na cidade do jogador, pinos vermelhos nas cidades das
// outras crianças e o ícone da cidade dos NPCs. Mouse em cima mostra apelido e terapeuta; clique visita.
// Clique no seu pino (sua casa) ou Esc: volta para a fazenda.
// Teclado: setas trocam o pino escolhido, Enter abre, Esc volta.
import { carregarImagens, info, img } from '../motor/assets.js';
import { IMAGENS_CHAO } from '../motor/mapa.js';
import { painel } from '../ui/painel.js';
import { escrever, medir } from '../ui/fonte.js';

const MAPA = 'telas/mapa_brasil.png', PINO = 'ui/pino_mapa_jogador.png', VOCE = 'ui/pino_mapa_voce.png', CIDADE = 'ui/icone_cidade_npcs.png';
const GRAMA = IMAGENS_CHAO.filter(c => /grama_\d/.test(c));

export async function criarMapaBrasil(tela, ui, textos, cfg, { perfil, jogadores, aoVoltar, aoVisitar, aoCidade }) {
  await carregarImagens([MAPA, PINO, VOCE, CIDADE, ...GRAMA]);
  const L = ui.brasil, T = textos.brasil, C = ui.cores;
  const [mw, mh] = info(MAPA).tamanho, pr = info(MAPA).projecao;
  const mx = Math.round((tela.W - mw) / 2), my = L.mapa_y;
  // latitude/longitude -> pixel da tela, pela projeção gravada no manifest
  const ponto = (lat, lon) => ({
    x: Math.round(mx + pr.x0 + (lon - pr.lon_min) / (pr.lon_max - pr.lon_min) * pr.largura),
    y: Math.round(my + pr.y0 + (pr.lat_max - lat) / (pr.lat_max - pr.lat_min) * pr.altura),
  });
  const caixa = (arq, p, ancora) => {
    const [w, h] = info(arq).tamanho;
    return { x: p.x - (ancora === 'centro' ? w / 2 : Math.floor(w / 2)), y: p.y - (ancora === 'centro' ? h / 2 : h), w, h };
  };
  // alvos clicáveis: crianças, você e a cidade dos NPCs (desenhados de cima para baixo pelo y)
  const alvos = [
    ...jogadores.map(j => ({ tipo: 'crianca', j, img: PINO, ...caixa(PINO, ponto(j.lat, j.lon)), linhas: [j.apelido.toUpperCase(), T.terapeuta.replace('{nome}', j.terapeuta.toUpperCase())] })),
    ...(perfil?.lat != null ? [{ tipo: 'voce', img: VOCE, ...caixa(VOCE, ponto(perfil.lat, perfil.lon)), linhas: [T.voce, perfil.cidade.toUpperCase()] }] : []),
    { tipo: 'cidade', img: CIDADE, ...caixa(CIDADE, ponto(cfg.cidade_npcs.lat, cfg.cidade_npcs.lon), 'centro'), linhas: [T.cidade_npcs] },
  ].sort((a, b) => a.y + a.h - (b.y + b.h))
    .sort((a, b) => (a.tipo === 'voce') - (b.tipo === 'voce')); // o seu pino fica por cima de todos
  let sel = -1, tempo = 0;
  const dentro = (p, a) => p.x >= a.x && p.x < a.x + a.w && p.y >= a.y && p.y < a.y + a.h;
  function abrir(a) {
    if (!a) return;
    if (a.tipo === 'crianca') aoVisitar(a.j);
    else if (a.tipo === 'cidade') aoCidade();
    else if (a.tipo === 'voce') aoVoltar(); // a sua casa: volta para a fazenda
  }

  return {
    trilhaFazenda: true,
    atualizar(dt) { tempo += dt; },
    desenhar(ctx) {
      // grama de fundo, painel de madeira e o mapa
      const [gw, gh] = info(GRAMA[0]).tamanho;
      for (let y = 0; y < tela.H; y += gh) for (let x = 0; x < tela.W; x += gw) ctx.drawImage(img(GRAMA[(x / gw * 7 + y / gh * 3) % GRAMA.length]), x, y);
      painel(ctx, ...L.painel);
      escrever(ctx, T.titulo, tela.W / 2, L.titulo_y, C.texto, 'centro');
      ctx.drawImage(img(MAPA), mx, my);
      const pulo = Math.round(Math.sin(tempo * L.pulo_velocidade) * L.pulo_px);
      alvos.forEach((a, i) => ctx.drawImage(img(a.img), a.x, a.y - (i === sel ? Math.abs(pulo) : 0)));
      // legenda e dica
      escrever(ctx, T.dica, tela.W / 2, L.dica_y, ui.cores.rotulo, 'centro');
      // balão com apelido e terapeuta
      const a = alvos[sel];
      if (a) {
        const w = Math.max(...a.linhas.map(l => medir(l))) + 2 * L.balao_folga, h = a.linhas.length * L.balao_linha + 2 * L.balao_folga - 2;
        const bx = Math.max(L.painel[0] + 2, Math.min(a.x + a.w + 2, L.painel[0] + L.painel[2] - w - 2));
        const by = Math.max(L.balao_y_min, a.y - h);
        painel(ctx, bx, by, w, h);
        a.linhas.forEach((l, i) => escrever(ctx, l, bx + L.balao_folga, by + L.balao_folga + i * L.balao_linha, C.texto));
      }
    },
    tecla(code) {
      if (code === 'Escape' || code === 'Backspace') aoVoltar();
      else if (['ArrowRight', 'ArrowDown', 'KeyD', 'KeyS', 'Tab'].includes(code)) sel = (sel + 1) % alvos.length;
      else if (['ArrowLeft', 'ArrowUp', 'KeyA', 'KeyW'].includes(code)) sel = (sel - 1 + alvos.length) % alvos.length;
      else if (code === 'Enter' || code === 'Space') abrir(alvos[sel]);
      return true;
    },
    clicar(p) { abrir(alvos.filter(a => dentro(p, a)).pop()); return true; }, // o de cima (desenhado por último)
    mover(p) {
      const i = alvos.map((a, k) => (dentro(p, a) ? k : -1)).filter(k => k >= 0).pop();
      if (i !== undefined) sel = i; else if (p) sel = -1;
    },
    _alvos: alvos,
  };
}
