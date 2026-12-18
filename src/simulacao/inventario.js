// Inventário com pilhas: slots [{ item, qtd } | null]. Usado pela cesta da colheita.
export function criarInventario(slots, maxPilha, salvo = null) {
  const s = Array.from({ length: slots }, (_, i) => (salvo?.[i] ? { ...salvo[i] } : null));
  return {
    get slots() { return s; },
    // devolve quanto sobrou (0 = coube tudo)
    adicionar(item, qtd = 1) {
      for (const p of s) if (qtd > 0 && p?.item === item && p.qtd < maxPilha) {
        const k = Math.min(qtd, maxPilha - p.qtd); p.qtd += k; qtd -= k;
      }
      for (let i = 0; i < s.length && qtd > 0; i++) if (!s[i]) {
        const k = Math.min(qtd, maxPilha); s[i] = { item, qtd: k }; qtd -= k;
      }
      return qtd;
    },
    cabe(item, qtd = 1) {
      let livre = 0;
      for (const p of s) livre += !p ? maxPilha : p.item === item ? maxPilha - p.qtd : 0;
      return livre >= qtd;
    },
    quantidade(item) { return s.reduce((n, p) => n + (p && (item == null || p.item === item) ? p.qtd : 0), 0); },
    // esvazia e devolve [{ item, qtd }] somando pilhas iguais
    tirarTudo() {
      const soma = new Map();
      for (let i = 0; i < s.length; i++) if (s[i]) { soma.set(s[i].item, (soma.get(s[i].item) || 0) + s[i].qtd); s[i] = null; }
      return [...soma].map(([item, qtd]) => ({ item, qtd }));
    },
    serializar() { return s.map(p => (p ? { ...p } : null)); },
  };
}
