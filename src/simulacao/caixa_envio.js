// Caixa de envio (Shipping Bin): guarda a colheita; na virada do dia tudo vira moedas.
export function criarCaixaEnvio(salvo = null) {
  let guardado = (salvo || []).map(l => ({ ...l }));
  return {
    guardar(lista) {
      for (const { item, qtd } of lista) {
        const l = guardado.find(g => g.item === item);
        if (l) l.qtd += qtd; else guardado.push({ item, qtd });
      }
    },
    get quantidade() { return guardado.reduce((n, l) => n + l.qtd, 0); },
    // precoDe(item) -> moedas por unidade; devolve { linhas, total } e esvazia a caixa
    vender(precoDe) {
      const linhas = guardado.map(l => ({ ...l, valor: l.qtd * precoDe(l.item) }));
      guardado = [];
      return { linhas, total: linhas.reduce((n, l) => n + l.valor, 0) };
    },
    serializar() { return guardado.map(l => ({ ...l })); },
  };
}
