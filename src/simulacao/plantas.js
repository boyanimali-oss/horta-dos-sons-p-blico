// Plantas: a definição fixa vem de dados/fazendinha.json -> plantas (CropData);
// cada planta na horta é um objeto simples { id, estagio, dias } (CropInstance), fácil de salvar.
export function criarCatalogo(lista) {
  const porId = new Map(lista.map(p => [p.id, p]));
  const def = id => {
    const p = porId.get(id);
    if (!p) throw new Error('planta desconhecida: ' + id);
    return p;
  };
  return {
    def,
    todas: () => [...porId.values()],
    nova: id => (def(id), { id, estagio: 0, dias: 0 }),
    madura: p => p.estagio >= def(p.id).dias_por_estagio.length,
    podePlantar: (id, estacao) => def(id).estacoes.includes(estacao),
    // um dia de crescimento (só é chamado se o solo foi regado)
    crescer(p) {
      const d = def(p.id).dias_por_estagio;
      if (p.estagio >= d.length) return;
      p.dias++;
      if (p.dias >= d[p.estagio]) { p.dias = 0; p.estagio++; }
    },
  };
}
