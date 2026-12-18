// IA dos NPCs: pede ao Claude (capacidade 'sample' do artifact) uma pergunta nova com alternativas,
// a partir da vida do NPC. Fora do Claude (site próprio) não existe: o jogo usa o banco de perguntas.
// O que volta daqui é só sugestão: src/simulacao/vida_npcs.js confere e limita tudo.
export function criarIaNpcs(cfg) {
  let sample; // undefined = ainda não pediu; null = indisponível
  async function conectar() {
    if (sample !== undefined) return sample;
    if (!cfg.ligada || !window.claude?.use) return (sample = null);
    try { sample = (await window.claude.use('sample')) || null; } catch { sample = null; }
    return sample;
  }
  conectar(); // a capacidade chega um pouco depois do carregamento

  async function pedir(instrucoes, contexto) {
    const s = sample ?? null;
    if (!s) return null;
    const parar = new AbortController();
    const prazo = setTimeout(() => parar.abort(), cfg.espera_ms);
    try {
      const texto = instrucoes.join('\n') + '\n\nVIDA DO MORADOR AGORA:\n' + JSON.stringify(contexto);
      return await s.json(texto, { modelTier: cfg.modelo, signal: parar.signal, cache: false });
    } catch (e) {
      if (e?.code === 'not_granted') sample = null; // a pessoa não deixou: não pergunta de novo
      return null;
    } finally { clearTimeout(prazo); }
  }

  return {
    get disponivel() { return !!sample; },
    // contexto = vida do NPC montada pelo jogo; devolve o objeto da IA ou null
    pergunta: contexto => pedir(cfg.instrucoes, contexto),
    // a criança falou alguma coisa (resposta, nome, elogio, pedido de desculpas...): o NPC reage
    resposta: contexto => pedir(cfg.instrucoes_fala, contexto),
    // Tio David inventa um desafio com palavras do som (o jogo confere se as palavras são do banco)
    desafio: contexto => pedir(cfg.instrucoes_desafio, contexto),
  };
}
