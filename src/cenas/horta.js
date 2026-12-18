// Desenho da horta da fazendinha por cima do mapa da fazenda. Só lê a simulação (src/simulacao/).
// Solo: terra (normal), solo arado, solo arado molhado. Plantas: brotos e planta madura, no y-sort pelos pés.
import { img, info } from '../motor/assets.js';

const SOLO = { normal: 'tiles/terra.png', arado: 'tiles/solo_arado.png', regado: 'tiles/solo_arado_molhado.png' };
const ALVO = 'ui/alvo_tile.png';

export function imagensHorta(cfg) {
  return [...Object.values(SOLO), ALVO, ...cfg.plantas.flatMap(p => [...p.estagios, p.madura, p.item]),
    ...cfg.ferramentas.map(f => f.icone), ...Object.values(cfg.icones_estacoes)];
}

// simAtual(): a simulação em uso; alvo(): [tx, ty] em frente ao jogador ou null
export function criarDesenhoHorta(simAtual, cfg, tile, alvo) {
  const imagemDa = p => {
    const d = cfg.plantas.find(x => x.id === p.id);
    return p.estagio >= d.estagios.length ? d.madura : d.estagios[p.estagio];
  };
  return {
    desenharChao(ctx, cx, cy) {
      for (const q of simAtual().horta.lista()) ctx.drawImage(img(SOLO[q.estado]), q.x * tile - cx, q.y * tile - cy);
    },
    // plantas entram no y-sort; a base da imagem fica no fundo do quadrado (ASSETS.md §3)
    objetos() {
      return simAtual().horta.lista().filter(q => q.planta).map(q => {
        const im = imagemDa(q.planta), [, h] = info(im).tamanho, base = (q.y + 1) * tile;
        return { pes: base - 1, desenhar: (ctx, cx, cy) => ctx.drawImage(img(im), q.x * tile - cx, base - h - cy) };
      });
    },
    // marca o quadrado onde a ferramenta vai agir (só quando ela faria alguma coisa)
    desenharPorCima(ctx, cx, cy, { pausado } = {}) {
      const a = !pausado && alvo();
      if (!a) return;
      ctx.drawImage(img(ALVO), a[0] * tile - cx, a[1] * tile - cy);
    },
  };
}
