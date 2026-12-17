// Músicas (Web Audio, loops sem pausa) bem baixinhas, que abaixam mais ainda enquanto um
// personagem fala ou a criança está falando. O navegador só toca som depois do primeiro toque
// ou tecla; até lá o jogo só lembra qual música queria.
// faixas: { nome: { intro?: arquivo, loop: arquivo } } com caminhos dentro de arte/assets/.
const BASE = 'arte/assets/';

export function criarMusica(faixas, cfg) {
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if (!Ctx) return { tocar() {}, atualizar() {} };
  let ctx = null;
  const ligada = cfg.ligada !== false;
  let desejada = null, atual = null; // atual: { nome, ganho, fontes }
  const bytes = new Map(), buffers = new Map();
  const baixar = arq => { if (!bytes.has(arq)) bytes.set(arq, fetch(BASE + arq).then(r => r.arrayBuffer()).catch(() => null)); return bytes.get(arq); };
  async function buffer(arq) {
    if (!buffers.has(arq)) buffers.set(arq, baixar(arq).then(b => (b ? ctx.decodeAudioData(b.slice(0)) : null)).catch(() => null));
    return buffers.get(arq);
  }
  Object.values(faixas).forEach(f => { if (f.intro) baixar(f.intro); baixar(f.loop); });

  function parar(t, segundos) {
    t.ganho.gain.cancelScheduledValues(ctx.currentTime);
    t.ganho.gain.setValueAtTime(t.ganho.gain.value, ctx.currentTime);
    t.ganho.gain.linearRampToValueAtTime(0, ctx.currentTime + segundos);
    t.fontes.forEach(f => { try { f.stop(ctx.currentTime + segundos + 0.05); } catch (e) {} });
  }
  let carregando = null;
  async function comecar(nome) {
    if (carregando === nome) return;
    carregando = nome;
    const f = faixas[nome];
    const [intro, loop] = await Promise.all([f.intro ? buffer(f.intro) : null, buffer(f.loop)]);
    carregando = null;
    if (desejada !== nome || atual || !loop) return;
    const ganho = ctx.createGain();
    ganho.gain.value = 0;
    ganho.connect(ctx.destination);
    const t0 = ctx.currentTime + 0.05, fontes = [];
    if (intro) { const s = ctx.createBufferSource(); s.buffer = intro; s.connect(ganho); s.start(t0); fontes.push(s); }
    const s = ctx.createBufferSource(); s.buffer = loop; s.loop = true; s.connect(ganho);
    s.start(t0 + (intro ? intro.duration : 0)); // emenda sem pausa depois da introdução
    fontes.push(s);
    atual = { nome, ganho, fontes };
  }
  function aplicar(fade) {
    if (!ctx || ctx.state !== 'running') return;
    if (atual && atual.nome !== desejada) { parar(atual, fade); atual = null; }
    if (desejada && ligada && !atual) comecar(desejada);
  }
  async function destravar() {
    try { ctx ||= new Ctx(); if (ctx.state === 'suspended') await ctx.resume(); aplicar(cfg.troca_segundos); } catch (e) {}
  }
  for (const ev of ['keydown', 'mousedown', 'touchstart']) addEventListener(ev, destravar, { passive: true });

  return {
    // troca a música (null = silêncio); a que sai some aos poucos
    tocar(nome, fade = cfg.troca_segundos) { if (nome === desejada) return; desejada = nome; aplicar(fade); },
    // falando: alguém (personagem ou criança) está falando agora
    atualizar(falando) {
      if (!atual || !ctx) return;
      const alvo = falando ? cfg.volume_falando : cfg.volume;
      atual.ganho.gain.setTargetAtTime(alvo, ctx.currentTime, cfg.transicao_segundos);
    },
  };
}
