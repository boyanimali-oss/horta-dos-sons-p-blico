// Vida dos NPCs (lógica pura): cada um tem medidores da própria vida (ex.: saúde da roça, loja pronta),
// amizade com a criança, memórias do que ela respondeu, plano para amanhã e rotina por hora.
// As respostas da criança mudam os medidores; os medidores mudam o humor, as falas e a cidade.
// Regras e textos em dados/npcs.json. A IA (src/ia/) só sugere perguntas; quem aplica e limita os efeitos é aqui.
const limitar = (v, a = 0, b = 100) => Math.max(a, Math.min(b, Math.round(v)));
const LIMITE_EFEITO = 20;

export function criarVidaNpcs(cfg, salvo = null, sortear = Math.random) {
  const V = cfg.vida;
  const vidas = {};
  for (const [id, n] of Object.entries(cfg.npcs)) {
    const s = salvo?.[id];
    vidas[id] = {
      medidores: Object.fromEntries(Object.entries(n.medidores).map(([m, d]) => [m, s?.medidores?.[m] ?? d.inicial])),
      amizade: s?.amizade ?? V.amizade_inicial,
      memorias: [...(s?.memorias || [])],
      plano: s?.plano ?? null,
      planoOntem: s?.planoOntem ?? null,
      perguntasHoje: s?.perguntasHoje ?? 0,
      feitas: [...(s?.feitas || [])],
      ultimasPerguntas: [...(s?.ultimasPerguntas || [])],
      marcas: { ...(s?.marcas || {}) },
      dias: s?.dias ?? 0,
    };
  }
  const v = id => vidas[id];
  const def = id => cfg.npcs[id];

  function humor(id) {
    const m = Object.values(v(id).medidores);
    const media = m.reduce((a, b) => a + b, 0) / (m.length || 1);
    return limitar(media + v(id).amizade * V.peso_amizade_no_humor); // amizade com a criança sempre ajuda
  }
  const estadoHumor = id => (humor(id) >= V.humor_feliz ? 'feliz' : humor(id) <= V.humor_triste ? 'triste' : 'normal');
  const lembrar = (id, texto) => {
    const l = v(id).memorias;
    l.push(texto);
    while (l.length > V.memorias_max) l.shift();
  };
  const cabe = (cond, id) => !cond || Object.entries(cond).every(([m, [a, b]]) => {
    const x = m === 'amizade' ? v(id).amizade : v(id).medidores[m];
    return x >= a && x <= b;
  });

  // aplica efeitos com limite: só medidores que existem (e amizade), no máximo ±20 por resposta
  function aplicarEfeitos(id, efeitos) {
    let soma = 0;
    for (const [m, d] of Object.entries(efeitos || {})) {
      const delta = limitar(Number(d) || 0, -LIMITE_EFEITO, LIMITE_EFEITO);
      if (m === 'amizade') { v(id).amizade = limitar(v(id).amizade + Math.max(0, delta)); soma += Math.max(0, delta); }
      else if (m in v(id).medidores) { v(id).medidores[m] = limitar(v(id).medidores[m] + delta); soma += delta; }
    }
    return soma;
  }

  return {
    ids: Object.keys(cfg.npcs),
    estado: id => v(id),
    humor, estadoHumor,
    // onde o NPC está agora: área de passeio ou null (em casa)
    ondeEsta(id, hora) {
      const h = hora % 24;
      return def(id).rotina.find(r => h >= r.das && h < r.ate)?.area || null;
    },
    podePerguntar: id => v(id).perguntasHoje < V.perguntas_por_dia,
    // pergunta do banco que combina com a vida dele agora e que não foi feita há pouco
    perguntaDoBanco(id) {
      const todas = def(id).perguntas.filter(p => cabe(p.condicao, id));
      const novas = todas.filter(p => !v(id).feitas.includes(p.id));
      const l = novas.length ? novas : todas;
      return l.length ? l[Math.floor(sortear() * l.length)] : null;
    },
    // a criança conversou (sempre aproxima um pouquinho)
    conversou(id) { v(id).amizade = limitar(v(id).amizade + V.amizade_por_conversa); },
    // resposta escolhida: efeitos reais na vida do NPC; devolve { emote: 'feliz' | 'triste' }
    responder(id, pergunta, alt, apelido) {
      const s = v(id);
      const soma = aplicarEfeitos(id, alt.efeitos);
      if (alt.memoria) lembrar(id, alt.memoria.replace(/\{apelido\}/g, apelido));
      if (alt.plano) s.plano = alt.plano;
      s.perguntasHoje++;
      s.feitas = [...s.feitas.filter(f => f !== pergunta.id), pergunta.id].slice(-3);
      s.ultimasPerguntas = [...s.ultimasPerguntas, pergunta.texto].slice(-6);
      return { emote: soma >= 0 ? 'feliz' : 'triste' };
    },
    // virada do dia: a vida anda sozinha (roça seca, loja fica mais pronta...) e o plano vira lembrança
    virarDia() {
      for (const id of Object.keys(cfg.npcs)) {
        const s = v(id);
        for (const [m, d] of Object.entries(def(id).medidores)) s.medidores[m] = limitar(s.medidores[m] + d.por_dia);
        if (s.plano) lembrar(id, s.plano);
        s.planoOntem = s.plano; s.plano = null;
        s.perguntasHoje = 0; s.dias++;
      }
    },
    // conta o plano de ontem uma vez só
    planoParaContar(id) { const p = v(id).planoOntem; v(id).planoOntem = null; return p; },
    // marcas de coisas que só acontecem uma vez (ex.: a festa da loja aberta)
    marcado: (id, chave) => !!v(id).marcas[chave],
    marcar(id, chave) { v(id).marcas[chave] = true; },
    lojaAberta(loja) {
      const l = cfg.lojas_que_abrem?.[loja];
      return !!l && v(l.npc).medidores[l.medidor] >= l.minimo;
    },
    // pergunta que veio da IA: confere formato e tamanhos; null se não servir
    validarPergunta(id, r) {
      if (!r || typeof r.pergunta !== 'string' || !Array.isArray(r.alternativas)) return null;
      const txt = (t, max) => (typeof t === 'string' && t.trim() && t.length <= max ? t.trim() : null);
      const pergunta = txt(r.pergunta, 160);
      const alts = r.alternativas.slice(0, 3).map(a => ({
        rotulo: txt(a?.rotulo, 10)?.toUpperCase(),
        reacao: txt(a?.reacao, 160),
        memoria: txt(a?.memoria, 140),
        plano: txt(a?.plano, 100) || undefined,
        efeitos: Object.fromEntries(Object.entries(a?.efeitos || {}).filter(([m]) => m === 'amizade' || m in v(id).medidores)
          .map(([m, d]) => [m, limitar(Number(d) || 0, -LIMITE_EFEITO, LIMITE_EFEITO)])),
      }));
      if (!pergunta || alts.length < 2 || alts.some(a => !a.rotulo || !a.reacao || !a.memoria)) return null;
      const falas = (Array.isArray(r.falas) ? r.falas : []).map(f => txt(f, 160)).filter(Boolean).slice(0, 2);
      return { id: 'ia_' + v(id).dias + '_' + v(id).perguntasHoje, texto: pergunta, falas, alternativas: alts };
    },
    serializar() { return JSON.parse(JSON.stringify(vidas)); },
  };
}
