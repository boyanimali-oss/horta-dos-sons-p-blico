// Carrega o manifest da arte e as imagens de arte/assets/. Medidas sempre vêm do manifest.
const BASE = 'arte/';
let manifest = null;
const imagens = new Map();

export async function carregarManifest() {
  manifest = await (await fetch(BASE + 'manifest.json')).json();
  return manifest;
}

export function info(caminho) {
  const i = manifest.arquivos[caminho];
  if (!i) throw new Error('Arquivo fora do manifest: ' + caminho);
  return i;
}

export async function carregarImagens(caminhos) {
  const faltam = [...new Set(caminhos)].filter(c => !imagens.has(c));
  await Promise.all(faltam.map(c => {
    info(c); // falha cedo se não estiver no manifest
    return new Promise((ok, erro) => {
      const im = new Image();
      im.onload = () => { imagens.set(c, im); ok(); };
      im.onerror = () => erro(new Error('Não carregou ' + c));
      im.src = BASE + 'assets/' + c;
    });
  }));
}

export function img(caminho) {
  const im = imagens.get(caminho);
  if (!(im instanceof HTMLImageElement)) throw new Error('Imagem não carregada: ' + caminho);
  return im;
}

// Ponto dos pés/âncora de uma imagem: "ancora", "ancora_pes" ou, se não houver, o centro da base.
export function ancora(caminho) {
  const i = info(caminho);
  const [w, h] = i.quadro || i.tamanho;
  return i.ancora_pes || i.ancora_base || i.ancora || [w / 2, h];
}

export async function carregarJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error('Não carregou ' + url);
  return r.json();
}
