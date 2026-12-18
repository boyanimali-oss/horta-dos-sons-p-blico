// Cena de mapa (fazenda, cidade...): mapa, objetos com colisão, NPCs, itens com brilho, jogador andando,
// câmera, porteiras que abrem quando o jogador chega perto e saídas para outros mapas.
import { carregarImagens, carregarJSON, info, img, ancora } from '../motor/assets.js';
import { criarMapa, IMAGENS_CHAO } from '../motor/mapa.js';
import { criarPersonagem, SOMBRA } from '../motor/personagem.js';
import * as entrada from '../motor/entrada.js';
import { escrever, medir } from '../ui/fonte.js';

const DICA = 'ui/tecla_espaco.png';
const BRILHO = 'itens/brilho_4quadros.png';

// opcoes.ajustar(dados): muda o mapa antes de montar (ex.: casa de outra criança na visita)
// opcoes.so_olhar: visita (anda, mas não usa nada e não sai pelas saídas)
export async function criarFazenda(tela, jogo, manifest, ui, nomeMapa = jogo.mapa_inicial, opcoes = {}) {
  const dados = await carregarJSON('dados/mapas/' + nomeMapa + '.json');
  opcoes.ajustar?.(dados);
  dados.npcs ||= []; dados.objetos ||= [];
  const colisoes = await carregarJSON('dados/colisoes.json');
  const T = manifest.tile;
  await carregarImagens([...IMAGENS_CHAO, ...dados.objetos.flatMap(o => [o.img, o.aberta].filter(Boolean)), ...dados.npcs.map(n => n.sprite),
    dados.jogador.sprite, DICA, BRILHO, SOMBRA, ...(dados.chegada ? [dados.chegada.onibus, dados.chegada.onibus_porta_aberta] : [])]);

  const mapa = criarMapa(dados, T);
  const PW = colisoes.personagem.largura, PH = colisoes.personagem.altura;
  const caixaPes = (x, y) => ({ x: x - PW / 2, y: y - PH / 2, w: PW, h: PH });
  const toca = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;

  // objetos fixos: desenhados com a base em "base"; o y de ordenação é o dos pés
  const objetos = dados.objetos.filter(o => !o.coletavel).map(o => {
    const [w, h] = info(o.img).tamanho;
    const topo = o.base - h;
    const i = info(o.img);
    const c = colisoes[o.img];
    const caixa = c ? { x: o.x + c[0], y: topo + c[1], w: c[2], h: c[3] } : null;
    // pés = âncora do manifest; sem âncora, a base da colisão; sem colisão, a base da imagem
    const pes = i.ancora || i.ancora_pes || i.ancora_base ? topo + ancora(o.img)[1] : caixa ? caixa.y + caixa.h : o.base;
    // porteira: troca para a imagem aberta (e deixa passar) quando o jogador chega perto
    if (o.aberta) return {
      x: o.x, w, h, topo, pes, aberta: false, perto_px: o.perto_px,
      get caixa() { return this.aberta ? null : caixa; }, acao: null,
      desenhar(ctx, cx, cy) { ctx.drawImage(img(this.aberta ? o.aberta : o.img), Math.round(o.x - cx), Math.round(topo - cy)); },
    };
    return {
      x: o.x, w, h, topo, pes, caixa, acao: o.dialogo ? { tipo: 'dialogo', id: o.dialogo } : o.acao ? { tipo: o.acao } : null,
      desenhar(ctx, cx, cy) { ctx.drawImage(img(o.img), Math.round(o.x - cx), Math.round(topo - cy)); },
    };
  });

  // portas de loja: área invisível na frente da porta (porta_x do manifest) que dá para usar
  for (const o of dados.objetos) if (o.porta) {
    const px = o.x + info(o.img).porta_x, larg = info(o.img).porta_largura || 16;
    objetos.push({ x: px - larg / 2, w: larg, topo: o.base - 30, h: 26, pes: o.base - 6, caixa: null,
      acao: { tipo: 'porta', id: o.porta }, desenhar() {} });
  }

  // áreas invisíveis que dá para usar (porta da casa para dormir...): { area: [x, y, w, h], acao }
  for (const a of dados.areas_acao || []) {
    const [x, y, w, h] = a.area;
    objetos.push({ x, w, topo: y, h, pes: y + h - 1, caixa: null, acao: { tipo: a.acao }, desenhar() {} });
  }

  // NPCs: colisão nos pés; quem tem "passeio" [x, y, largura, altura] anda sozinho por essa área
  const npcs = dados.npcs.map(n => {
    const p = criarPersonagem(n.sprite, n.x, n.y, n.direcao);
    const [qw, qh] = info(n.sprite).quadro, [ax, ay] = info(n.sprite).ancora_pes;
    return {
      id: n.id, p, passeio: n.passeio, alvo: null, emCasa: false, espera: Math.random() * 2, w: qw, h: qh,
      get x() { return p.x - ax; }, get topo() { return p.y - ay; }, get pes() { return p.y; },
      get caixa() { return caixaPes(p.x, p.y); },
      acao: { tipo: 'npc', id: n.id },
      desenhar: (ctx, cx, cy) => p.desenhar(ctx, cx, cy),
    };
  });

  // NPCs que estão na rua (quem está em casa não aparece, não bate e não conversa)
  const naRua = () => npcs.filter(n => !n.emCasa);

  // itens coletáveis (aparecem e somem durante o jogo), sem colisão
  let itens = [];
  // coisas do chão que vão para a mochila (rosas, pedrinhas): { chave, item, x, y } com y = pés
  let coletaveis = [];
  function definirColetaveis(lista) {
    coletaveis = lista.map(c => {
      const [w, h] = info(c.item).tamanho;
      return { ...c, x: c.x - w / 2, w, h, topo: c.y - h, pes: c.y, caixa: null, acao: { tipo: 'coletar', chave: c.chave, item: c.item },
        desenhar(ctx, cx, cy) { ctx.drawImage(img(c.item), Math.round(this.x - cx), Math.round(this.topo - cy)); } };
    });
  }
  const brilho = info(BRILHO);

  const solidos = () => objetos.filter(o => o.caixa).map(o => o.caixa); // NPCs andam: vistos à parte em livre()
  let fixos = solidos();
  const porteiras = objetos.filter(o => 'aberta' in o);
  function abrirPorteiras() {
    let mudou = false;
    for (const p of porteiras) {
      const d = Math.hypot(jogador.x - (p.x + p.w / 2), jogador.y - p.pes);
      const aberta = d <= p.perto_px;
      if (aberta !== p.aberta) { p.aberta = aberta; mudou = true; }
    }
    if (mudou) fixos = solidos();
  }
  // saídas: retângulos em pixels; ao pisar, avisa quem controla o jogo (uma vez até sair de cima)
  let aoSair = null, sobreSaida = null;
  function verSaidas() {
    const s = (dados.saidas || []).find(({ area: [x, y, w, h] }) => jogador.x >= x && jogador.x < x + w && jogador.y >= y && jogador.y < y + h);
    if (s && s !== sobreSaida && aoSair && !opcoes.so_olhar) { entrada.limparAlvo(); aoSair(s); }
    sobreSaida = s || null;
  }

  const j = dados.jogador;
  let jogador = criarPersonagem(j.sprite, j.x, j.y, j.direcao);

  // quem = NPC que está andando (não bate em si mesmo, mas bate no jogador)
  function livre(x, y, quem = null) {
    const c = caixaPes(x, y);
    const tx0 = Math.floor(c.x / T), tx1 = Math.floor((c.x + c.w - 0.01) / T);
    const ty0 = Math.floor(c.y / T), ty1 = Math.floor((c.y + c.h - 0.01) / T);
    for (let ty = ty0; ty <= ty1; ty++) for (let tx = tx0; tx <= tx1; tx++) if (mapa.bloqueado(tx, ty)) return false;
    if (fixos.some(s => toca(c, s))) return false;
    if (naRua().some(n => n !== quem && toca(c, n.caixa))) return false;
    return !(quem && toca(c, caixaPes(jogador.x, jogador.y)));
  }

  // NPCs passeando: escolhem um ponto da área, andam até lá, esperam um pouco; param e olham quando o jogador chega perto
  function olharParaJogador(n) {
    const ax = jogador.x - n.p.x, ay = jogador.y - n.p.y;
    n.p.direcao = Math.abs(ax) >= Math.abs(ay) ? (ax < 0 ? 'esquerda' : 'direita') : (ay < 0 ? 'cima' : 'baixo');
  }
  function passear(dt) {
    for (const n of naRua()) {
      if (!n.passeio) continue;
      const p = n.p;
      if (Math.hypot(jogador.x - p.x, jogador.y - p.y) < (jogo.npc_para_perto_px || 24)) {
        olharParaJogador(n); n.alvo = null; n.espera = 1; p.atualizar(dt, false); continue;
      }
      if (n.espera > 0) { n.espera -= dt; p.atualizar(dt, false); continue; }
      if (!n.alvo) { const [x, y, w, h] = n.passeio; n.alvo = { x: x + Math.random() * w, y: y + Math.random() * h }; }
      const ax = n.alvo.x - p.x, ay = n.alvo.y - p.y, d = Math.hypot(ax, ay);
      if (d < 1.5) { n.alvo = null; n.espera = 1 + Math.random() * 2.5; p.atualizar(dt, false); continue; }
      const v = Math.min(d, (jogo.npc_velocidade || 22) * dt), nx = p.x + (ax / d) * v, ny = p.y + (ay / d) * v;
      let moveu = false;
      if (livre(nx, p.y, n)) { p.x = nx; moveu = true; }
      if (livre(p.x, ny, n)) { p.y = ny; moveu = true; }
      if (!moveu) { n.alvo = null; n.espera = 0.5 + Math.random(); }
      p.direcao = Math.abs(ax) >= Math.abs(ay) ? (ax < 0 ? 'esquerda' : 'direita') : (ay < 0 ? 'cima' : 'baixo');
      p.atualizar(dt, moveu);
    }
  }

  const cam = { x: 0, y: 0 };
  function seguirCamera() {
    cam.x = Math.round(Math.max(0, Math.min(mapa.largura - tela.W, jogador.x - tela.W / 2)));
    cam.y = Math.round(Math.max(0, Math.min(mapa.altura - tela.H, jogador.y - 16 - tela.H / 2)));
  }
  seguirCamera();
  entrada.ligarCliqueDireito(tela, p => ({ x: p.x + cam.x, y: p.y + cam.y }));

  // coisa mais perto dos pés do jogador que dá para usar (objeto, NPC ou item)
  function perto() {
    if (emCena || opcoes.so_olhar) return null;
    let melhor = null, dist = colisoes.alcance_interacao;
    for (const o of [...objetos, ...naRua(), ...itens, ...coletaveis]) {
      if (!o.acao) continue;
      const c = o.caixa || { x: o.x, y: o.topo, w: o.w, h: o.h };
      const dx = Math.max(c.x - jogador.x, 0, jogador.x - (c.x + c.w));
      const dy = Math.max(c.y - jogador.y, 0, jogador.y - (c.y + c.h));
      const d = Math.hypot(dx, dy);
      if (d <= dist) { dist = d; melhor = o; }
    }
    return melhor;
  }

  // espalha itens em pontos sorteados da lista do mapa (só onde o jogador consegue chegar)
  function espalharItens(lista) {
    const pontos = dados.pontos_itens.map(([tx, ty]) => ({ x: tx * T + T / 2, y: ty * T + T - 2 }))
      .filter(p => livre(p.x, p.y) && Math.hypot(p.x - jogador.x, p.y - jogador.y) > T * 3);
    for (let i = pontos.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [pontos[i], pontos[k]] = [pontos[k], pontos[i]]; }
    itens = lista.map((it, n) => {
      // item salvo volta no mesmo lugar
      const p = it.pos ? { x: it.pos[0], y: it.pos[1] } : pontos[n % pontos.length];
      const [w, h] = info(it.item).tamanho;
      return {
        ...it, pos: [p.x, p.y], x: p.x - w / 2, w, h, topo: p.y - h, pes: p.y, caixa: null, acao: { tipo: 'item' },
        desenhar(ctx, cx, cy, t) {
          ctx.drawImage(img(it.item), Math.round(this.x - cx), Math.round(this.topo - cy));
          const [qw, qh] = brilho.quadro, q = Math.floor(t * ui.brilho_fps + n) % brilho.quadros;
          ctx.drawImage(img(BRILHO), q * qw, 0, qw, qh, Math.round(this.x - cx), Math.round(this.topo - cy - qh / 2), qw, qh);
        },
      };
    });
  }
  function removerItem(o) { itens = itens.filter(i => i !== o); }

  let tempo = 0, pausado = false, festa = null; // festa: { npc, ate }
  // cena animada dentro do mapa (chegada do ônibus): veículos no y-sort, jogador escondido, quadro a quadro
  let emCena = false, jogadorVisivel = true, veiculos = [], esperando = [], dtCena = 0;
  const quadro = () => new Promise(r => esperando.push(r));
  async function durante(seg, f) {
    for (let t = 0; t < seg; t += dtCena) { f(t / seg); await quadro(); }
    f(1);
  }
  function veiculo(imagem, x, base) {
    const v = {
      img: imagem, x, base, espelhado: false, get pes() { return this.base; },
      desenhar(ctx, cx, cy) {
        const i = img(this.img), X = Math.round(this.x - cx), Y = Math.round(this.base - i.height - cy);
        if (!this.espelhado) return ctx.drawImage(i, X, Y);
        ctx.save(); ctx.translate(X + i.width, Y); ctx.scale(-1, 1); ctx.drawImage(i, 0, 0); ctx.restore();
      },
    };
    veiculos.push(v);
    return v;
  }
  // GAME_DESIGN §5: ônibus entra pela esquerda, para, abre a porta, a criança desce, o ônibus vai embora
  async function chegada() {
    const c = dados.chegada;
    emCena = true; jogadorVisivel = false; entrada.limparAlvo();
    const [fx, fy] = c.crianca_desce_ate, [ax, ay] = c.crianca_aparece;
    jogador.x = fx; jogador.y = fy; jogador.direcao = 'baixo'; seguirCamera();
    const bus = veiculo(c.onibus, c.x_inicio, c.base);
    await durante(c.chegar_segundos, k => { bus.x = c.x_inicio + (c.x_parada - c.x_inicio) * (1 - (1 - k) ** 2); });
    await durante(c.espera_antes_porta, () => {});
    bus.img = c.onibus_porta_aberta;
    await durante(c.espera_porta, () => {});
    jogador.x = ax; jogador.y = ay; jogadorVisivel = true;
    await durante((fy - ay) / jogo.velocidade_jogador * 1.5, k => { jogador.y = ay + (fy - ay) * k; jogador.atualizar(dtCena, k < 1); });
    jogador.atualizar(0, false);
    await durante(c.espera_porta, () => {});
    bus.img = c.onibus;
    await durante(c.espera_antes_sair, () => {});
    bus.espelhado = true;
    await durante(c.sair_segundos, k => { bus.x = c.x_parada + (c.x_saida - c.x_parada) * k * k; });
    veiculos = veiculos.filter(v => v !== bus);
    entrada.limparAlvo();
    emCena = false;
  }

  function atualizar(dt) {
    tempo += dt;
    if (emCena) {
      dtCena = dt;
      const w = esperando; esperando = []; w.forEach(r => r());
      return;
    }
    if (pausado) { jogador.atualizar(dt, false); return; }
    passear(dt);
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
      const n = Math.hypot(dx, dy), v = jogo.velocidade_jogador * (entrada.correndo() ? jogo.fator_corrida : 1) * dt;
      const nx = jogador.x + (dx / n) * v, ny = jogador.y + (dy / n) * v;
      let moveu = false;
      if (livre(nx, jogador.y)) { jogador.x = nx; moveu = true; }
      if (livre(jogador.x, ny)) { jogador.y = ny; moveu = true; }
      if (!moveu && alvo) entrada.limparAlvo(); // travou num obstáculo
    }
    jogador.atualizar(dt, !!anda);
    abrirPorteiras();
    verSaidas();
    seguirCamera();
  }

  // extras: camada que outra parte do jogo põe por cima do mapa (a horta da fazendinha)
  // { desenharChao(ctx, cx, cy), objetos(): [{ pes, desenhar(ctx, cx, cy) }], desenharPorCima(ctx, cx, cy) }
  let extras = null;

  function desenhar(ctx) {
    const quadro = Math.floor((tempo * 1000) / jogo.agua_troca_ms);
    ctx.drawImage(mapa.chao(quadro), -cam.x, -cam.y);
    extras?.desenharChao(ctx, cam.x, cam.y);
    // y-sort pelos pés
    const lista = [...objetos, ...naRua(), ...itens, ...coletaveis, ...veiculos, ...(extras?.objetos() || []), ...(jogadorVisivel ? [jogador] : [])].sort((a, b) => a.pes - b.pes);
    for (const s of lista) s.desenhar(ctx, cam.x, cam.y, tempo);
    if (!emCena) extras?.desenharPorCima(ctx, cam.x, cam.y, { pausado, npcs: naRua(), tempo });
    // comemoração: brilhos girando em volta do NPC
    if (festa && tempo < festa.ate) {
      const c = ui.comemoracao, [qw, qh] = brilho.quadro, n = festa.npc;
      for (let i = 0; i < c.brilhos; i++) {
        const a = (i / c.brilhos) * Math.PI * 2 + tempo * 2, q = Math.floor(tempo * ui.brilho_fps + i) % brilho.quadros;
        const x = n.x + n.w / 2 + Math.cos(a) * c.raio - qw / 2, y = n.topo + n.h / 2 + Math.sin(a) * c.raio - qh / 2;
        ctx.drawImage(img(BRILHO), q * qw, 0, qw, qh, Math.round(x - cam.x), Math.round(y - cam.y), qw, qh);
      }
    }
    // dica da tecla Espaço em cima do que dá para usar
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
    atualizar, desenhar, cam,
    get jogador() { return jogador; },
    async trocarJogador(sprite) {
      await carregarImagens([sprite]);
      jogador = criarPersonagem(sprite, jogador.x, jogador.y, jogador.direcao);
    },
    posicionarJogador(x, y, direcao) {
      jogador.x = x; jogador.y = y; if (direcao) jogador.direcao = direcao;
      seguirCamera(); abrirPorteiras();
      sobreSaida = (dados.saidas || []).find(({ area: [sx, sy, w, h] }) => x >= sx && x < sx + w && y >= sy && y < sy + h) || null;
      entrada.ligarCliqueDireito(tela, p => ({ x: p.x + cam.x, y: p.y + cam.y }));
    },
    nome: nomeMapa,
    // algo importante (jogador ou porteira) está neste retângulo da tela?
    atras(r) {
      const toca2 = (x, y, w, h) => x - cam.x < r.x + r.w && x - cam.x + w > r.x && y - cam.y < r.y + r.h && y - cam.y + h > r.y;
      return toca2(jogador.x - 8, jogador.y - 24, 16, 24) || porteiras.some(p => toca2(p.x, p.topo, p.w, p.h));
    },
    set aoSair(f) { aoSair = f; },
    set extras(e) { extras = e; },
    dados,
    reiniciar() { itens = []; festa = null; this.posicionarJogador(j.x, j.y, j.direcao); },
    chegada, get emCena() { return emCena; }, livre, mapa, perto, espalharItens, removerItem,
    comemorar(id) { festa = { npc: npcs.find(n => n.id === id), ate: tempo + ui.comemoracao.duracao }; },
    get itens() { return itens; },
    definirColetaveis, get coletaveis() { return coletaveis; },
    get _npcs() { return npcs; },
    // rotina dos NPCs: area = [x, y, largura, altura] onde passeia agora, ou null = está em casa
    rotinaNpc(id, area) {
      const n = npcs.find(k => k.id === id);
      if (!n) return;
      const emCasa = !area;
      if (!emCasa && (n.emCasa || !n.passeio || n.passeio.join() !== area.join())) {
        // saiu de casa ou mudou de lugar: aparece/anda até a nova área
        if (n.emCasa) { n.p.x = area[0] + area[2] / 2; n.p.y = area[1] + area[3] / 2; }
        n.passeio = area; n.alvo = null;
      }
      n.emCasa = emCasa;
    },
    virarNpc(id) { const n = npcs.find(n => n.id === id); if (n) olharParaJogador(n); },
    set pausado(v) { pausado = v; if (v) entrada.limparAlvo(); },
    get pausado() { return pausado; },
  };
}
