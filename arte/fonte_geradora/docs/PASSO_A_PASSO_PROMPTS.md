# Passo a passo: o que colar no Claude Code

**Antes de tudo:** descompacte o zip e coloque a pasta `A_Fazenda_dos_Fonemas_arte` dentro da pasta do seu jogo, renomeada para `arte`.

**Como usar:** cole um prompt por vez. Espere o Claude Code terminar, **teste o jogo** e só então cole o próximo. Se algo der errado, use o prompt de correção (final do arquivo) antes de seguir.

---

## Prompt 1 — Ler tudo e preparar (ainda sem programar)
```
Coloquei a arte do jogo na pasta arte/. Antes de programar qualquer coisa:
1. Leia arte/ASSETS.md, arte/GAME_DESIGN.md e arte/manifest.json, e olhe as imagens de arte/mockups/.
2. Veja o que já existe no projeto do jogo.
3. Crie um arquivo CLAUDE.md na raiz do projeto com as regras permanentes: resolução base 320x180 com escala inteira, filtro nearest-neighbor, usar só imagens de arte/assets/, tamanhos e animações sempre do manifest.json, textos/fonemas/falas em arquivos JSON, y-sort pelos pés.
4. Me explique em poucas linhas como vai organizar o código e o que do projeto atual vai reaproveitar ou trocar.
Não implemente nada ainda.
```

## Prompt 2 — Fazenda e personagem andando
```
Implemente a etapa 1: o mapa da fazenda igual a arte/mockups/04_mapa_fazenda_completo (30x20 tiles), com grama variada, rio com ponte, lago, caminho de terra, solo arado, casa, caixa de correio, árvores, cercas e porteira. Use as regras de autotile do ASSETS.md para água e caminho.
Coloque o jogador (use personagens/jogador/menino_azul_jeans_chapeu.png) andando com as setas e WASD nas 4 direções, com a animação de caminhada do manifest. Adicione colisão com água, casa, troncos das árvores, cercas e pedras, e câmera seguindo o jogador.
No final, me diga como rodar e testar.
```

## Prompt 3 — Interface (moedas, bolsa e diálogo)
```
Implemente a etapa 2, igual a arte/mockups/05_fazenda_com_interface:
- contador de moedas no canto superior direito, com a moeda animada (ui/moeda_4quadros.png) dentro do painel 9-slice;
- bolsa com 5 slots no centro inferior (ui/slot_bolsa.png);
- uma caixa de diálogo reutilizável igual a arte/mockups/06_dialogo_tio_david: painel 9-slice, retrato à esquerda, etiqueta com o nome, texto aparecendo letra por letra, Espaço para avançar e suporte a botões de escolha.
Use a fonte Pixelify Sans para os textos longos.
```

## Prompt 4 — Tio David e coleta dos objetos
```
Implemente a primeira parte do jogo de fonemas (GAME_DESIGN.md, seção 7, itens 1 a 3):
- Tio David (personagens/npcs/tio_david.png) parado perto da horta. Ao chegar perto e apertar Espaço, ele cumprimenta e mostra botões com os fonemas.
- Crie o arquivo dados/fonemas.json com os fonemas e 5 palavras para cada um, ligadas aos itens de arte/assets/itens/. Por enquanto use os itens que existem; depois eu troco as palavras.
- Ao escolher o fonema, os 5 objetos aparecem espalhados pelo mapa com o brilho (itens/brilho_4quadros.png).
- Perto de um objeto, Espaço abre a pergunta "Como se chama isso?". Por enquanto a confirmação é manual: tecla 1 = acertou (o item vai para a bolsa), tecla 2 = tentar de novo.
```

## Prompt 5 — Entrega e treino DTTC
```
Implemente a entrega e o treino DTTC (GAME_DESIGN.md, seção 7, itens 4 a 6), igual a arte/mockups/07_treino_dttc:
- Com os 5 itens na bolsa, ao falar com o Tio David ele pergunta o nome de cada item.
- Para cada item: 10 repetições da palavra (10 estrelas enchendo) e depois 10 repetições de jeito engraçado, com o Tio David sugerindo cada jeito (robô, sussurrando, bem devagar, cantando, voz grossa...). As sugestões ficam no JSON.
- Cada repetição é confirmada com tecla 1 (acertou) ou 2 (de novo).
- Cada tarefa concluída dá +100 moedas, com a moeda voando até o contador.
- Ao terminar os 5 itens, o Tio David comemora e a rodada recomeça.
```

## Prompt 6 — Tela de título com a placa de madeira
```
Implemente a tela de título (GAME_DESIGN.md, seção 2), igual a arte/mockups/01_tela_titulo:
fundo telas/titulo_fundo.png, portal de madeira fixo (ui/portal_entrada.png), e a placa (ui/placa_titulo.png) descendo do alto da tela pendurada nas correntes (ui/corrente.png), com um balanço curto no final. Depois aparece "APERTE ENTER PARA COMEÇAR" piscando. Enter vai para a próxima tela (por enquanto, a fazenda).
```

## Prompt 7 — História de abertura
```
Implemente a história de abertura (GAME_DESIGN.md, seção 3), igual a arte/mockups/02a, 02b e 02c, entre a tela de título e a fazenda.
Os personagens devem se mover de verdade com as spritesheets (a criança chuta a bola, o pai anda até ela e entrega a chave com brilho). A narração aparece letra por letra numa caixa embaixo; Enter ou Espaço avança. Coloque os textos da história em dados/historia.json.
```

## Prompt 8 — Seleção de personagem
```
Implemente a seleção de personagem (GAME_DESIGN.md, seção 4), igual a arte/mockups/03_selecao_personagem, logo depois da história:
- nome de fazendeiro e idade;
- estado (27 estados) e cidade com busca filtrada pelo estado, usando um JSON local feito a partir da API de localidades do IBGE (dados/municipios.json);
- cards de menino e menina clicáveis, sem texto;
- camisa, roupa e chapéu conforme ASSETS.md seção 2, com a prévia grande trocando na hora;
- botão PRONTO, que só funciona com todos os campos preenchidos.
O personagem escolhido passa a ser usado no jogo.
```

## Prompt 9 — Chegada de ônibus
```
Implemente a chegada (GAME_DESIGN.md, seção 5): depois da seleção, a tela escurece, o ônibus (objetos/onibus.png) entra pela estrada da fazenda, para, abre a porta (onibus_porta_aberta.png), a criança escolhida desce, o ônibus vai embora e o jogador ganha o controle.
```

## Prompt 10 — Salvar o progresso
```
Implemente o salvamento automático: nome, idade, estado, cidade, aparência, moedas, itens da bolsa e progresso. Ao abrir o jogo de novo, depois do título vá direto para a fazenda (sem repetir história e seleção). Coloque uma opção "Novo jogo" na tela de título que pede confirmação antes de apagar o salvamento.
```

## Prompt 11 — Corredor das frutíferas
```
Implemente o corredor (GAME_DESIGN.md, seção 6), igual a arte/mockups/08_corredor_frutiferas: ao passar pela porteira da fazenda (ela abre quando o jogador chega perto), vai para um caminho cercado de macieiras, laranjeiras e mangueiras. Voltar pelo lado esquerdo leva de volta à porteira da fazenda. A saída do outro lado vai para o mapa do Brasil (por enquanto, uma tela temporária).
```

## Prompt 12 — Mapa do Brasil
```
Implemente o mapa do Brasil (GAME_DESIGN.md, seção 6), com o layout de arte/mockups/09_mapa_brasil_layout:
- desenhe os estados a partir de um GeoJSON real das UFs (malha do IBGE), em estilo pixel com a paleta do jogo;
- pino azul na cidade do jogador, pinos vermelhos nas cidades de outras crianças (por enquanto, dados de exemplo em dados/jogadores_exemplo.json), ícone da cidade dos NPCs;
- passar o mouse num pino mostra o apelido da criança e o nome do terapeuta;
- clicar no ícone da cidade leva à cidade dos NPCs, e clicar num pino abre uma visita só para olhar a fazenda daquela criança.
```

## Prompt 13 — Cidade dos NPCs
```
Crie a cidade dos NPCs: um mapa com ruas, praça e fachadas de comércio (loja de roupas, padaria e mercado), no mesmo estilo e com os mesmos tiles. Coloque Seu Zé, Dona Rosa (dona da loja de roupas) e o Padeiro andando e conversando com o jogador pela caixa de diálogo. As falas ficam em dados/npcs.json. As portas das lojas ainda não abrem: mostre "Em breve!".
```

---

## Prompt de correção (use quando algo der errado)
```
Tem um problema: [descreva o que aconteceu e, se puder, mande um print].
O certo é ficar igual a arte/mockups/[nome do mockup].
Corrija só isso, sem mexer no resto, e me diga o que mudou.
```

## Prompt para revisar no fim de cada etapa (opcional)
```
Revise o que você fez nesta etapa comparando com arte/ASSETS.md e com o mockup correspondente. Liste o que ficou diferente e corrija.
```
