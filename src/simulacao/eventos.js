// Avisos entre sistemas da simulação (novoDia, horaMudou, fimDoDia...).
// Quem desenha a tela só ouve; a simulação nunca chama a tela.
export function criarEventos() {
  const ouvintes = new Map();
  return {
    ouvir(nome, f) {
      if (!ouvintes.has(nome)) ouvintes.set(nome, new Set());
      ouvintes.get(nome).add(f);
      return () => ouvintes.get(nome).delete(f);
    },
    emitir(nome, dados) { for (const f of ouvintes.get(nome) || []) f(dados); },
  };
}
