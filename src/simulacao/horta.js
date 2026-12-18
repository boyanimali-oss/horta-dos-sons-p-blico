// Horta (FarmGrid): só os quadrados dentro da área da horta do mapa.
// Cada quadrado: { arado, regado, planta }. "normal" = nem arado nem regado.
export function criarHorta(area, catalogo, salvo = null) {
  const [x0, y0, x1, y1] = area;
  const tiles = new Map();
  const chave = (x, y) => x + ',' + y;
  const dentro = (x, y) => x >= x0 && x <= x1 && y >= y0 && y <= y1;
  const tile = (x, y) => {
    if (!dentro(x, y)) return null;
    const k = chave(x, y);
    if (!tiles.has(k)) tiles.set(k, { arado: false, regado: false, planta: null });
    return tiles.get(k);
  };
  for (const t of salvo || []) Object.assign(tile(t.x, t.y) || {}, { arado: !!t.arado, regado: !!t.regado, planta: t.planta || null });

  const estadoDe = t => (!t || !t.arado ? 'normal' : t.regado ? 'regado' : 'arado');

  return {
    area, dentro, tile,
    estado: (x, y) => estadoDe(tiles.get(chave(x, y))),
    // o que cada ação faria aqui, sem mudar nada: null = pode; senão o motivo
    motivo(acao, x, y, extra = {}) {
      const t = tile(x, y);
      if (!t) return 'fora';
      if (acao === 'arar') return t.arado ? 'ja_arado' : null;
      if (acao === 'regar') return !t.arado ? 'nao_arado' : t.regado ? 'ja_regado' : null;
      if (acao === 'plantar') {
        if (!t.arado) return 'nao_arado';
        if (t.planta) return 'ocupado';
        if (!catalogo.podePlantar(extra.planta, extra.estacao)) return 'fora_da_estacao';
        return null;
      }
      if (acao === 'colher') return !t.planta ? 'vazio' : !catalogo.madura(t.planta) ? 'verde' : null;
      return 'acao_desconhecida';
    },
    arar(x, y) { const t = tile(x, y); if (t && !t.arado) { t.arado = true; return true; } return false; },
    regar(x, y) { const t = tile(x, y); if (t?.arado && !t.regado) { t.regado = true; return true; } return false; },
    plantar(x, y, planta, estacao) {
      if (this.motivo('plantar', x, y, { planta, estacao })) return false;
      tile(x, y).planta = catalogo.nova(planta);
      return true;
    },
    // devolve o id da planta colhida (o quadrado continua arado, pronto para plantar de novo)
    colher(x, y) {
      if (this.motivo('colher', x, y)) return null;
      const t = tile(x, y), id = t.planta.id;
      t.planta = null;
      return id;
    },
    // virada do dia: só cresce o que foi regado; depois o solo seca.
    // Pensando nas crianças, planta fora da estação não morre (só não pode ser plantada).
    virarDia() {
      for (const t of tiles.values()) {
        if (t.planta && t.regado) catalogo.crescer(t.planta);
        t.regado = false;
      }
    },
    // [{ x, y, estado, planta }] para desenhar
    lista() {
      const l = [];
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const t = tiles.get(chave(x, y));
        l.push({ x, y, estado: estadoDe(t), planta: t?.planta || null });
      }
      return l;
    },
    serializar() {
      return [...tiles.entries()].filter(([, t]) => t.arado || t.planta)
        .map(([k, t]) => { const [x, y] = k.split(',').map(Number); return { x, y, arado: t.arado, regado: t.regado, planta: t.planta && { ...t.planta } }; });
    },
  };
}
