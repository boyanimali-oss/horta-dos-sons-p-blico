# A Fazenda dos Fonemas — Documento de design (para o Claude Code)

Jogo 2D em pixel art, visão de cima (estilo fazendinha), para crianças em terapia de fala.
A arte está em `assets/` e as regras de uso em `ASSETS.md`. **Implementar por etapas (seção 9), testando cada uma antes de seguir.**

## 1. Fluxo de telas

```
Título → História → Seleção de personagem → Chegada de ônibus → Fazenda
Fazenda ⇄ (porteira) Corredor ⇄ Mapa do Brasil → Fazenda de outra criança (visita) | Cidade dos NPCs
```

## 2. Tela de título
- Fundo: `assets/telas/titulo_fundo.png` (a fazenda vista da entrada).
- O portal de madeira (`ui/portal_entrada.png`) fica fixo na frente da fazenda.
- A placa antiga (`ui/placa_titulo.png`) **desce pelas correntes** (`ui/corrente.png`) do alto da tela até ficar pendurada na viga (≈1 s), dá um pequeno **balanço** (2–3 oscilações cada vez menores) e para.
- Música: `audio/abertura_intro.ogg` toca junto com a placa descendo e emenda em `audio/abertura_loop.ogg`, que repete. Ao apertar Enter, a música some em ~1 s.
- Depois aparece "APERTE ENTER PARA COMEÇAR" piscando (0,5 s ligado / 0,5 s desligado).
- **Enter** inicia. Referência: `mockups/01_tela_titulo`.

## 3. História de abertura
Cenas com os personagens se movendo (sprites andando, não imagens paradas) e narração em caixa embaixo, letra por letra. Enter/Espaço avança.
1. A criança brinca de bola no quintal; o pai observa. *"Você é uma criança muito divertida, que adora fazer coisas novas."*
2. O pai caminha até a criança e entrega a chave (com brilho). *"Seu pai, que é muito legal, te deu de presente uma fazenda: a Fazenda dos Fonemas!"*
3. Transição para a seleção de personagem.

Nas cenas 1 e 2, use uma criança padrão, pois a seleção vem depois.
Referência: `mockups/02a`, `02b`, `02c`.

## 4. Seleção de personagem
Campos:
- **Nome de fazendeiro** (texto), **idade** (número).
- **Estado** (lista com os 27 estados) → ao escolher, aparece **Cidade** com busca, filtrada pelo estado.
  - Dados: API de localidades do IBGE (`servicodados.ibge.gov.br/api/v1/localidades/estados` e `.../estados/{UF}/municipios`). Melhor salvar um JSON local para funcionar sem internet.
- **Menino ou menina**: dois cards com retrato, clicáveis, **sem texto**.
- **Camisa**: 3 cores (menino) / 3 cores + rosa (menina). **Roupa**: jeans ou short (menino); jeans, saia ou vestido rosa (menina). **Chapéu**: com ou sem.
- A prévia grande no centro troca na hora conforme as escolhas.
Referência: `mockups/03_selecao_personagem`. A folha de sprite a carregar segue o nome descrito em `ASSETS.md §2`.

## 5. Chegada
A tela escurece (fade) → ônibus entra pela esquerda na estrada dentro da fazenda → para → porta abre (`onibus_porta_aberta.png`) → a criança desce → ônibus vai embora → o controle passa ao jogador.

## 6. Mapas
- **Fazenda** (30×20 tiles, `mockups/04`): casa (começa no nível 1), poço, caixa de correio, árvores frutíferas, rio com ponte, lago, caminho de pedras, horta com solo arado e plantações, Tio David perto da horta, porteira embaixo.
- **Corredor** (`mockups/08`): caminho cercado de árvores frutíferas. Sai da porteira da fazenda e leva ao mapa do Brasil.
- **Mapa do Brasil** (`mockups/09`): mapa com os estados (desenhar a partir de dados reais, por exemplo a malha de UFs do IBGE em GeoJSON, rasterizada em estilo pixel com a paleta do jogo).
  - Pino vermelho em cada cidade com criança cadastrada; pino azul na cidade do jogador; ícone da cidade dos NPCs.
  - Passar o mouse num pino mostra tooltip com **apelido da criança** e **nome do terapeuta**; clicar leva para visitar a fazenda dela (só olhar).
- **Cidade dos NPCs**: comércios e NPCs para conversar (interiores ficam para depois).

## 7. Jogo de fonemas (fazenda)
1. Jogador fala com o **Tio David** (chegar perto + Espaço). Ele mostra os fonemas disponíveis em botões (`mockups/06`).
2. Escolhido o fonema-alvo, **5 objetos** com aquele som aparecem espalhados pelo mapa, com brilho.
3. O jogador anda até um objeto e aperta **Espaço**. Para pegar, precisa **dizer o nome do objeto corretamente**. Ao pegar, o item vai para a bolsa (5 slots no centro inferior).
4. Com os 5 itens, volta ao Tio David e aperta Espaço. Ele pergunta o nome de cada item.
5. **Treino DTTC** para cada item (`mockups/07`):
   - 10 repetições da palavra dita corretamente (10 estrelas enchendo);
   - depois 10 repetições "de forma engraçada" (voz de robô, sussurrando, bem devagar, cantando… o Tio David sugere cada jeito).
   - O Tio David conduz a sequência com falas curtas de incentivo.
6. Cada tarefa concluída = **+100 moedas** (animação da moeda subindo até o contador no topo direito).

**Validação da fala:** reconhecimento de voz automático (ex.: Web Speech API em pt-BR) costuma errar com fala infantil e com as trocas de som que estão sendo treinadas. Incluir sempre uma **confirmação manual** pelo terapeuta ou responsável (ex.: tecla/botão "acertou" e "tentar de novo"), e deixar o reconhecimento automático como opção.

Os fonemas, as palavras de cada fonema e as falas do Tio David devem ficar num arquivo de dados (JSON), fácil de editar sem mexer no código.

## 8. Moedas e progresso
- Contador no canto superior (`ui/moeda_4quadros.png` + painel).
- Salvar: nome, idade, estado, cidade, aparência, moedas, itens e progresso.
- Futuro: loja de roupas na cidade e **melhorias da casa** usando as moedas: subir de nível (cabana → casa → casarão) e trocar a cor do telhado e da porta (ASSETS.md §4.1).

**Dados de crianças:** a parte online (ver outras crianças no mapa) precisa de um servidor. Mostrar só o apelido e a cidade (nunca nome completo ou idade) e pensar no consentimento dos responsáveis.

## 9. Ordem de implementação
Siga a ordem dos prompts em `PASSO_A_PASSO_PROMPTS.md`:
1. Base: mapa da fazenda, jogador andando, colisões, câmera.
2. Interface: moedas, bolsa, caixa de diálogo.
3. Tio David + coleta de itens. 4. Entrega + treino DTTC + moedas.
5. Tela de título. 6. História. 7. Seleção de personagem. 8. Chegada de ônibus.
9. Salvamento. 10. Corredor. 11. Mapa do Brasil. 12. Cidade dos NPCs.
13. Parte online (só depois de decidir servidor e privacidade).
