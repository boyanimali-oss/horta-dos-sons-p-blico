// Ferramentas (dados/fazendinha.json -> ferramentas): cada uma faz uma ação no quadrado em frente ao jogador.
// { id, acao: 'arar' | 'regar' | 'plantar' | 'colher', planta?, icone }
export function criarFerramentas(lista, salvo = null) {
  let atual = Math.min(salvo?.atual ?? 0, lista.length - 1);
  return {
    lista,
    get atual() { return lista[atual]; },
    get indice() { return atual; },
    escolher(i) { if (i >= 0 && i < lista.length) atual = i; },
    proxima() { atual = (atual + 1) % lista.length; },
    serializar() { return { atual }; },
  };
}

// Quadrado (em tiles) em frente aos pés do jogador. Se a frente sair da horta mas o jogador
// estiver em cima dela, usa o quadrado embaixo dele (mais fácil para as crianças).
const PASSO = { cima: [0, -1], baixo: [0, 1], esquerda: [-1, 0], direita: [1, 0] };
export function quadradoEmFrente(x, y, direcao, tile, alcance, dentro) {
  const [dx, dy] = PASSO[direcao] || [0, 1];
  const frente = [Math.floor((x + dx * alcance) / tile), Math.floor((y + dy * alcance) / tile)];
  const embaixo = [Math.floor(x / tile), Math.floor(y / tile)];
  if (dentro(...frente)) return frente;
  if (dentro(...embaixo)) return embaixo;
  return null;
}
