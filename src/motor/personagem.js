// Personagem com spritesheet: linhas, colunas, quadro, âncora e fps vêm do manifest.
import { info, img } from './assets.js';

// sombra embaixo de todo personagem, centralizada nos pés (ASSETS §1)
export const SOMBRA = 'personagens/sombra_personagem.png';

export function criarPersonagem(folha, x, y, direcao = 'baixo') {
  const i = info(folha);
  const [qw, qh] = i.quadro;
  const [ax, ay] = i.ancora_pes;
  const parado = i.colunas_ordem.indexOf('parado');
  return {
    folha, x, y, direcao, andando: false, tempo: 0,
    atualizar(dt, andando) {
      this.andando = andando;
      this.tempo = andando ? this.tempo + dt : 0;
    },
    get pes() { return this.y; },
    desenhar(ctx, cx, cy) {
      const linha = i.linhas_ordem.indexOf(this.direcao);
      const col = this.andando ? Math.floor(this.tempo * i.fps_caminhada) % i.colunas : parado;
      const [sw, sh] = info(SOMBRA).tamanho;
      ctx.drawImage(img(SOMBRA), Math.round(this.x - sw / 2 - cx), Math.round(this.y - sh / 2 - cy));
      ctx.drawImage(img(folha), col * qw, linha * qh, qw, qh,
        Math.round(this.x - ax - cx), Math.round(this.y - ay - cy), qw, qh);
    },
  };
}
