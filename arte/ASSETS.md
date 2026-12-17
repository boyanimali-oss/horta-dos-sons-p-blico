# A Fazenda dos Fonemas — Guia de arte para implementação

Este pacote tem toda a arte inicial do jogo. Leia este arquivo inteiro antes de usar as imagens.
Os detalhes técnicos de cada arquivo (tamanho, quadros, âncoras) estão em `manifest.json`.

## 1. Regras de renderização (obrigatórias)

- **Unidade:** 1 tile = 16×16 px. Resolução base do jogo = **320×180** (20 × 11,25 tiles).
- **Escala:** desenhar tudo na resolução base e ampliar por um **fator inteiro** (×4 → 1280×720; ×3 → 960×540). Nunca usar escala fracionada.
- **Filtro:** sempre *nearest-neighbor*, sem suavização.
  - Canvas/HTML: `ctx.imageSmoothingEnabled = false` e `image-rendering: pixelated`.
  - Phaser: `pixelArt: true`. Godot: filtro `Nearest`. Unity: Filter Mode = Point, compressão desligada.
- **Câmera:** arredondar a posição da câmera e dos sprites para pixels inteiros (evita tremido).
- **Profundidade (y-sort):** objetos e personagens são desenhados em ordem do **y da base** (pés). Quem está mais embaixo na tela fica na frente.
- **Contorno:** toda a arte usa contorno marrom-escuro `#2b1d14`. Arte nova deve seguir isso.

## 2. Personagens — `assets/personagens/`

Todas as spritesheets têm o mesmo formato:

| | |
|---|---|
| Quadro | 16×32 px |
| Folha | 64×128 px (4 colunas × 4 linhas) |
| Linhas (de cima p/ baixo) | 0 = baixo (de frente), 1 = esquerda, 2 = direita, 3 = cima (de costas) |
| Colunas | 0 = parado, 1 = passo A, 2 = parado, 3 = passo B |
| Caminhada | ciclo 0→1→2→3, ~8 quadros/s. Parado = coluna 0 |
| Âncora (pés) | x = 8, y = 30 dentro do quadro |
| Colisão sugerida | retângulo 10×6 px centrado nos pés |

### Jogador — `personagens/jogador/`
Uma folha pronta para cada combinação da tela de seleção. Nome do arquivo:
`{menino|menina}_{camisa}_{roupa}_{chapeu|semchapeu}.png`

- **Menino:** camisa `vermelha | azul | verde` × roupa `jeans | short` × chapéu sim/não (12 folhas).
- **Menina:** camisa `vermelha | azul | verde | rosa` × roupa `jeans | saia` × chapéu sim/não, mais `menina_vestido-rosa_{chapeu|semchapeu}` (18 folhas).
- Na tela de seleção, monte o nome do arquivo a partir das escolhas e carregue a folha correspondente. Se a menina escolher vestido, esconda a escolha de camisa.
- Interpretação adotada (pode ajustar): a menina tem as mesmas 3 camisas + camisa rosa; roupa = calça jeans, saia ou vestido rosa.

### NPCs — `personagens/npcs/`
- `tio_david.png` — NPC principal: moreno claro, alto, forte, cabelo curto preto, **óculos escuros pretos**, camiseta branca com um **foguetinho** na frente, macacão vermelho e chapéu de palha. Fica na fazenda e abre o jogo de fonemas.
- `pai.png` — usado na história de abertura.
- `seu_ze.png`, `dona_rosa.png`, `padeiro.png` — moradores da cidade dos NPCs (Dona Rosa pode ser a dona da loja de roupas).

## 3. Tiles — `assets/tiles/`
- `grama_1..3.png` (variar aleatoriamente), `grama_flores_1..2.png` (usar em ~5% dos tiles).
- `terra.png`, `solo_arado.png` (área de plantar), `solo_arado_molhado.png`, `ponte.png`.
- `broto_estagio1..3.png` — plantas crescendo sobre o solo arado.
- **Autotiles 4×4** (`agua_autotile_quadro1/2.png`, `caminho_autotile.png`): cada tile de 16×16 tem um nome em `manifest.json` → `nomes`. O nome diz **de que lado fica a grama**:
  - `n, s, e, w` = grama em cima, embaixo, direita, esquerda; `nw, ne, sw, se` = cantos externos.
  - `inner_nw...inner_se` = cantos internos (só a diagonal é grama). `c` = centro. `single`, `ns`, `we` = peças isoladas/estreitas.
  - Regra: para cada célula de água/caminho, veja os 4 vizinhos; vizinho que não é água/caminho = grama naquele lado. Se nenhum lado for grama, olhe as diagonais para os cantos internos.
- Água: alternar quadro 1 e 2 a cada ~500 ms.

## 4. Objetos — `assets/objetos/`
| Arquivo | Tamanho | Observação |
|---|---|---|
| `casa_fazenda.png` | 80×80 | Porta em (40, 74). Colisão: base da casa |
| `arvore*.png` | 32×48 | Normal, `macieira`, `laranjeira`, `mangueira` (corredor). Colisão só no tronco |
| `caixa_correio*.png` | 16×32 | Com e sem bandeira levantada (tem carta) |
| `cerca_horizontal/vertical/poste.png` | 16×16 | |
| `porteira_fechada/aberta.png` | 32×16 | Saída da fazenda para o corredor |
| `onibus*.png` | 96×48 | Virado para a direita; espelhar para ir à esquerda. Porta aberta para a criança descer |
| `arbusto*.png`, `pedra.png`, `placa.png` | 16×16 | Decoração com colisão |

## 5. Itens coletáveis — `assets/itens/`
16×16 cada: `maca, banana, uva, cenoura, milho, ovo, peixe, chave, balde, pa, sino, bola` (a palavra em português está no manifest).
- Quando espalhados no mapa, desenhar `brilho_4quadros.png` por cima (animação em loop) para a criança achar.
- Ao coletar, o item vai para o primeiro slot livre da bolsa.
- Cada fonema vai precisar do seu conjunto de objetos. Mais itens podem ser desenhados no mesmo estilo (16×16, contorno escuro, luz vindo de cima-esquerda).

## 6. Interface — `assets/ui/`
- **Título — placa de madeira antiga na entrada da fazenda:**
  - `logo_placa_completa.png` (248×150): portal + correntes + placa, já montados.
  - Peças separadas para animar: `portal_entrada.png` (postes + viga, 248×150), `placa_titulo.png` (184×60, centralizada no portal, topo em y = 26) e `corrente.png` (repetir na vertical, presa na viga em y ≈ 14, a 16 px de cada ponta da placa).
  - `logo_texto_simples.png`: só o texto, para usos pequenos.
- `painel_9slice.png` (24×24, bordas de 8 px): base de **todas** as caixas (diálogo, moedas, botões, tooltip). Esticar só o miolo.
- `slot_bolsa.png` / `slot_bolsa_selecionado.png` (22×22): **5 slots no centro inferior** da tela.
- `moeda_4quadros.png` (64×16, 4 quadros de 16×16, ~8 fps): ícone do **contador de moedas no canto superior direito**.
- `retrato_*.png` (56×56): retratos para a caixa de diálogo e para os cards de menino/menina na seleção.
- `estrela_cheia/vazia.png`: contador das 10 repetições do treino DTTC. `icone_modo_engracado.png`: indica as repetições "de forma engraçada".
- `tecla_espaco.png`, `tecla_enter.png`, `seta_*.png`, `cor_*.png` (+ `_selecionada`).
- `pino_mapa_jogador.png` (vermelho = outras crianças), `pino_mapa_voce.png` (azul = o próprio jogador), `icone_cidade_npcs.png`.

## 7. Fontes
- `fonte/fonte_5x7.png` + `manifest.json → glifos`: fonte bitmap só com MAIÚSCULAS, números e os acentos usados (É Ê Ã Á Ç). Usar em títulos, botões, números de moedas e etiquetas.
- Para textos longos (narração, diálogos) usar uma fonte pixel com acentos, por exemplo **Pixelify Sans** (Google Fonts, gratuita), em tamanho que fique nítido na escala inteira.

## 8. Telas de referência — `mockups/`
Cada tela existe em `_base.png` (320×180, tamanho real) e ampliada (`_x3`). **São referência de layout, não imagens para colar no jogo** — o jogo monta a tela com os assets.

| Arquivo | Tela |
|---|---|
| `01_tela_titulo` | Abertura: portal de madeira na entrada da fazenda, placa pendurada, "APERTE ENTER PARA COMEÇAR" piscando. O fundo sem placa e sem texto está em `assets/telas/titulo_fundo.png` |
| `02a/b/c_historia` | História: criança brinca, pai entrega a fazenda, ônibus chega. Caixa de narração embaixo, texto aparecendo letra por letra |
| `03_selecao_personagem` | Cards menino/menina (clicáveis, sem texto), prévia grande, camisa, roupa, chapéu, nome, idade, estado, cidade |
| `04_mapa_fazenda_completo` | Fazenda inteira (30×20 tiles): casa, caixa de correio, rio com ponte, lago, solo para plantar, árvores, porteira embaixo |
| `05_fazenda_com_interface` | Jogo rodando: moedas no topo direito, bolsa com 5 slots no centro inferior |
| `06_dialogo_tio_david` | Caixa de diálogo com retrato, etiqueta com o nome e botões de fonema |
| `07_treino_dttc` | Entrega do item: palavra, 10 estrelas de repetição e o modo engraçado |
| `08_corredor_frutiferas` | Segundo mapa: caminho com árvores frutíferas dos dois lados |
| `09_mapa_brasil_layout` | Layout da seleção de mapas: pinos, ícone da cidade e tooltip (apelido + terapeuta). O desenho do Brasil deve vir de dados reais (ver GAME_DESIGN.md) |
| `10_todas_as_roupas` | Todas as 30 combinações do jogador lado a lado |

## 9. Gerar de novo / mudar cores
A pasta `fonte_geradora/` tem o código Python (Pillow) que gerou tudo. Para mudar uma cor (ex.: camisa, macacão do Tio David), edite as paletas em `characters.py`, `world.py` ou `sign.py` e rode `python3 build.py`.
