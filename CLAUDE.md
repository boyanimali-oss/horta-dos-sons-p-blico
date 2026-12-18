# A Fazenda dos Fonemas — regras permanentes

Jogo 2D em pixel art, visão de cima, para crianças em terapia de fala (treino de fonemas do português do Brasil).
Antes de mudar qualquer coisa, leia `arte/ASSETS.md`, `arte/GAME_DESIGN.md` e `arte/manifest.json`. As telas de `arte/mockups/` são referência de layout, nunca imagens para colar no jogo.

## Renderização
- Resolução base **320×180**. Tudo é desenhado nessa resolução num canvas e ampliado por um **fator inteiro** (o maior que couber na janela). Nunca usar escala fracionada.
- Filtro **nearest-neighbor** sempre: `ctx.imageSmoothingEnabled = false` e `image-rendering: pixelated`.
- Posições de câmera e sprites arredondadas para pixels inteiros na hora de desenhar.
- **Y-sort pelos pés**: personagens e objetos são desenhados em ordem do y da base (âncora dos pés do manifest). Quem está mais embaixo fica na frente.

## Arte
- Usar **só imagens de `arte/assets/`**. Não usar emoji, imagens externas nem desenhos feitos em código no lugar de um asset. Se faltar uma imagem, avisar e pedir (ou gerar no mesmo estilo em `arte/fonte_geradora/`, contorno `#2b1d14`).
- **Tamanhos, quadros, âncoras, colisões, fps e nomes de autotile vêm sempre de `arte/manifest.json`**. Nada de números mágicos de sprite no código.
- Estilo do gênero fazendinha com arte original. Não copiar arte, nomes ou personagens de jogos existentes.

## Arte versão 2 (dez/2026)
- Casa em `objetos/casa/` com 3 níveis e cores de telhado/porta; o jogo começa no nível 1 (`casa_nivel1_telhado-vermelho_porta-vermelho.png`).
- Árvores 48×80 (âncora da base no manifest), cercas e porteira com 24 de altura, ônibus 112×56; tudo posicionado pela base.
- Caminho de pedras (`caminho_pedras_1..3`, alternados, sem autotile); plantações em `plantacoes/`; sombra embaixo dos personagens.
- Cartões 64×64 da biblioteca (`arte/biblioteca_lote01.json`) aparecem grandes por cima do diálogo quando existem para a palavra.
- Música (`src/motor/som.js`): abertura (intro + loop) no título, trilha da fazenda no mapa; volume baixo e abaixa quando alguém fala. Volumes em `dados/jogo.json` → `musica`.

## Dados
- Textos, fonemas, palavras, itens de cada fonema, falas do Tio David e sugestões do treino ficam em **arquivos JSON em `dados/`**, editáveis sem mexer no código. O código não contém frases para o jogador.
- Mapas também ficam em JSON (`dados/mapas/`).

## Código
- JavaScript puro com módulos ES, sem etapa de build, servido como site estático (GitHub Pages). Testar com `python3 -m http.server` na raiz.
- Organização: `src/motor/` (laço, escala, entrada, câmera, carregador de assets pelo manifest, tilemap/autotile, colisão, y-sort), `src/ui/` (9-slice, fonte bitmap, diálogo, HUD), `src/cenas/` (uma por tela), `src/fala/` (microfone e IA de fonemas).
- Controles: setas e WASD para andar, Espaço/Enter para interagir e avançar. Clique direito para andar até o ponto.

## Fala e terapia
- O jogo **não pergunta** se a criança acertou: ele ouve pelo microfone e só aprova quando a palavra sai certa (pedido do David).
  - No site com `model/`: IA de fonemas no navegador (`phon.js`), exigência em `dados/jogo.json` (rigor e rigor_engracado).
  - No Claude: capacidade `dictation` (texto), compara a palavra inteira; precisa de tecla/clique para começar (Espaço).
  - Código em `src/fala/microfone.js`; frases do microfone em `dados/fala.json`.
- Tecla 1 escondida: o terapeuta aprova se o microfone falhar. Não mostrar botões de "acertou/errou".
- Botão SAIR (canto de cima à direita, ou Esc) durante o exercício de fala: sai sem aprovar; o item fica na bolsa e a ação da horta não acontece (`dados/ui.json` → `botao_sair`).
- Falas dos personagens e narração são ditas pela voz do sistema (`src/fala/voz.js`, speechSynthesis pt-BR).
- Quando aparece a figura do objeto, o nome dele vai escrito bem pequeno no canto do quadro.
- Privacidade: online só apelido e cidade da criança, nunca nome completo ou idade.

## Pastas que não devem ser alteradas à toa
- `model/`, `ort/`, `ipa.json`: modelo de fonemas e onnxruntime-web (arquivos grandes, licenças no README).
- `arte/`: arte original do David. Só mudar a pedido dele.

## Cidade dos NPCs (etapa 12)
- Mapa `dados/mapas/cidade.json`; entra pelo ícone da cidade no mapa do Brasil, sai pela rua de baixo (volta ao mapa).
- Arte gerada por `arte/fonte_geradora/cidade.py` (fachadas em `objetos/cidade/`, porta_x no manifest; retratos dos NPCs).
- NPC com `passeio` [x,y,l,a] anda sozinho na área e para quando o jogador chega perto. Falas em `dados/npcs.json` (conversas em ordem).
- Objeto com `porta` cria área de interação na porta; por enquanto mostra "Em breve!".

## Fazendinha (etapa 13)
- Lógica pura em `src/simulacao/` (tempo, horta, plantas, ferramentas, inventário, caixa de envio, simulacao.js). Não importa nada de tela/DOM; testes em `testes/` (`node --test testes/simulacao.test.mjs`).
- Desenho só lê a simulação: `src/cenas/horta.js` (camada `extras` da cena da fazenda) e `src/ui/relogio.js` (relógio + ferramentas).
- Regras e números em `dados/fazendinha.json`; área da horta, caixa de envio e porta de dormir em `dados/mapas/fazenda.json`; falas em `dados/dialogos.json`.
- Plantar e colher só depois da fala certa de uma palavra do fonema (com o som). O relógio para em diálogo, treino e microfone. Planta fora da estação não morre.
- Arte da fazendinha gerada por `arte/fonte_geradora/fazendinha.py` (ferramentas/, itens/alface, objetos/caixa_envio, ui/estacao_*, ui/alvo_tile).
- Treino DTTC: 5 repetições por bloco (`dados/treino.json`).

## Mapa sem corredor e NPCs com vida (etapa 14)
- O corredor das frutíferas saiu: a porteira da fazenda leva direto ao mapa do Brasil; no mapa, clicar no seu pino (sua casa) ou Esc volta para a fazenda (`dados/brasil.json` → `volta_fazenda`).
- Vida dos NPCs em `src/simulacao/vida_npcs.js` (lógica pura, salva junto da fazendinha): medidores da vida de cada um, amizade, humor, memórias, plano de amanhã, rotina por hora (em casa = some da rua). Tudo em `dados/npcs.json`.
- Conversa: o NPC faz uma pergunta da vida dele com 2–3 alternativas (rótulo de até 10 letras); a escolha aplica efeitos (no máximo ±20), vira memória e às vezes plano. Até `perguntas_por_dia` perguntas por NPC por dia.
- IA: no artifact do Claude, `src/ia/npcs.js` usa a capacidade `sample` com as regras de `dados/ia_npcs.json` (linguagem de criança, sem assuntos pesados, nunca pedir dados da criança; só o primeiro nome vai no pedido). O jogo confere e limita o que a IA devolve; sem IA usa o banco de perguntas do JSON.
- Impactos visíveis: balão de humor em cima da cabeça (`ui/emote_*`, gerado por `arte/fonte_geradora/npcs_vida.py`), NPC conta o plano de ontem, loja da Dona Rosa abre quando `loja` chega a 100.

## Conversa falada, mochila e presentes (etapa 15)
- Quando um NPC da cidade mostra alternativas, o microfone também fica aberto (`mic.escutarLivre`, só com o ditado do Claude; a IA de fonemas não transcreve frases). O ditado abre dentro da tecla/clique que chega à página da pergunta (por isso sempre há uma fala antes). O que chega enquanto a voz do jogo fala é ignorado.
- Falou uma alternativa → escolhe. Falou outra coisa → a IA (`instrucoes_fala` em `dados/ia_npcs.json`) responde e devolve efeitos, nome, elogio, mágoa, perdão, ação; o jogo confere (`validarRespostaLivre`) e aplica (`aplicarFala`). Sem IA: `fala_sem_ia` em `dados/npcs.json` (nome, elogio, desculpa, grosseria).
- Ícone do microfone no canto de baixo do retrato (`ui.json` → `dialogo.microfone`): clique liga/desliga; desligado, o NPC só entende cliques.
- Mágoa: amizade baixa ou grosseria deixa o NPC chateado (balão `emote_chateado`); ele só conversa de novo se a criança pedir desculpas e ele perdoar (`perdao` de cada NPC). Conversas ficam guardadas (`conversas_max`).
- O NPC vai mesmo: `acao {ir_para, quando}` em alternativas e respostas da IA → `vida.combinar`; lugares em `npcs.json` → `lugares`.
- Mochila (10 espaços, `fazendinha.json` → `mochila`) no lugar dos espaços da bolsa: ícone embaixo, clique ou M/I abre e fecha; clicar num item põe na mão; Espaço perto de um NPC entrega. Gostos e presentes em cada NPC (`gostos`, `presenteia`); 20 presentes amados + amizade 70 = apaixonado (dá um presente por dia).
- Rosas aparecem em lugares sorteados por mapa e por dia; pedrinhas com `"coletavel": true` no mapa. Espaço perto ou clique pega.
- Segurar Espaço andando = correr (`jogo.json` → `fator_corrida`).

## Tio David com vida e IA (etapa 16)
- O Tio David está em `dados/npcs.json` (`fica_na_fazenda: true`): tem vida, memórias, presentes e conversa falada como os moradores, mas passeia só na fazenda (rotina com área do mapa da fazenda) e não vai para lugares da cidade.
- Clicar/Espaço nele: menu ATIVIDADE / CONVERSAR (também dá para falar). Atividade → "Vamos treinar!" → BUSCA (a rodada de sempre) ou DESAFIO.
- Desafio: a IA (`instrucoes_desafio` em `dados/ia_npcs.json`) inventa uma historinha com 3 palavras do som; o jogo só aceita palavras do banco (as do fonema com `tem_o_som` + as da biblioteca cujos `sons` batem com `sons_biblioteca` em `dados/fonemas.json`). Sem IA: `desafios_sem_ia` em `dados/dialogos.json`. Dá `treino.moedas_por_tarefa`.
- Gravações do David em `audio/tio_david/` (mp3 mono) listadas em `dados/gravacoes.json`: quando uma fala começa com a frase gravada, toca a gravação e a voz do sistema fala o resto (`src/fala/voz.js`). `nomes`: gravação do nome da criança. Não dá para clonar a voz: o que a IA inventa sai na voz do sistema.
- Música de fundo bem baixa (`jogo.json` → `musica.volume` 0.06).
