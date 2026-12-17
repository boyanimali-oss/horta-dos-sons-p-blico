# Passo a passo: o que colar no Claude Code

**Antes de tudo:** descompacte o zip e coloque a pasta `A_Fazenda_dos_Fonemas_arte` dentro da pasta do seu jogo, renomeada para `arte`.

**Como usar:** cole um prompt por vez. Espere o Claude Code terminar, **teste o jogo** e só então cole o próximo. Se algo der errado, use o prompt de correção (final do arquivo) antes de seguir.

---

## Prompt 0 — Só se você JÁ começou com a arte antiga
Se o Claude Code já usou a primeira versão da arte, troque a pasta `arte` pela nova e cole isto antes de seguir:
```
Troquei a pasta arte/ pela versão 2 da arte (estilo mais detalhado). Leia de novo arte/ASSETS.md e arte/manifest.json.
Mudou: a casa agora fica em arte/assets/objetos/casa/ e tem 3 níveis e cores de telhado/porta (comece com casa_nivel1_telhado-vermelho_porta-vermelho.png); árvores têm 48x80; cercas e porteira têm 24 de altura e são posicionadas pela base; o caminho agora é de pedras (tiles caminho_pedras_1..3, alternados, sem autotile); o ônibus tem 112x56; as plantações estão em arte/assets/plantacoes/; existe uma sombra para os personagens.
Atualize o que já foi feito para usar a arte nova, sem mudar a lógica do jogo, e atualize o CLAUDE.md. Me diga o que trocou.
```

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
Implemente a etapa 1: o mapa da fazenda igual a arte/mockups/04_mapa_fazenda_completo (30x20 tiles), com grama variada, capim alto, rio com ponte, lago com vitórias-régias, caminho de pedras, horta com plantações, casa, poço, caixa de correio, árvores, pedras, cercas e porteira. Use o autotile do ASSETS.md para a água e os tiles caminho_pedras_1..3 para o caminho. A casa começa no nível 1 (objetos/casa/casa_nivel1_telhado-vermelho_porta-vermelho.png). Coloque a sombra embaixo dos personagens.
Coloque o jogador (use personagens/jogador/menino_azul_jeans_chapeu.png) andando com as setas e WASD nas 4 direções, com a animação de caminhada do manifest. Adicione colisão com água, casa, poço, troncos das árvores, arbustos, cercas e pedras, e câmera seguindo o jogador.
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

---

## Prompt 18 — Música e efeitos sonoros (pode ser feito a qualquer momento depois do Prompt 3)
```
Coloque o áudio do jogo conforme arte/ASSETS.md seção 6.1. Na tela de título: abertura_intro.ogg toca uma vez junto com a placa descendo e emenda sem pausa em abertura_loop.ogg, que repete; ao apertar Enter, fade-out de 1 segundo. Na fazenda: a trilha arte/assets/audio/trilha_fazenda_loop.ogg tocando em loop na fazenda e no corredor (volume 50%), e os efeitos de arte/assets/audio/efeitos/ nos momentos indicados. A música deve abaixar enquanto a criança está falando. Adicione um botão de som (ligar/desligar música e efeitos) no canto da tela, e lembre que navegadores só tocam som depois do primeiro clique ou tecla (a tela de título resolve isso com o Enter).
```

# Parte 2 — Objetos novos gerados por IA
Faça depois que o jogo de fonemas (prompts 4 e 5) estiver funcionando. Leia `GERACAO_IA.md` para entender o sistema.

## Prompt 14 — Biblioteca de objetos e cartão grande
```
Leia arte/GERACAO_IA.md e a seção 5.1 do arte/ASSETS.md. Implemente a biblioteca (GERACAO_IA.md seção 7), sem IA ainda:
- use arte/biblioteca_lote01.json (30 palavras com cartão 64x64 e ícone 16x16) como biblioteca inicial; cada novo lote que eu mandar (lote02, lote03...) vem no mesmo formato e deve ser só somado;
- os botões de fonema do Tio David devem vir dos "sons" da biblioteca; a rodada sorteia 5 palavras que tenham o som escolhido, começando pelas monossílabas e liberando dissílabas, trissílabas e polissílabas conforme a criança avança;
- o jogo de fonemas passa a sortear os 5 objetos da biblioteca (ativos e do fonema escolhido), dando preferência aos que a criança ainda não viu;
- mostre o cartão 64x64 quando a criança chegar perto do objeto, na hora de pegar e durante o treino DTTC (no lugar do item pequeno ampliado). No mapa e na bolsa continua o ícone 16x16.
```

## Prompt 15 — Painel do terapeuta e palavras sugeridas pela IA
```
Crie o Painel do Terapeuta (GERACAO_IA.md, seções 1, 3 e 8):
- acesso separado do jogo, protegido por PIN;
- lista da biblioteca por fonema, com opção de ativar/desativar cada objeto;
- botão "Sugerir palavras": o terapeuta escolhe fonema, posição e idade, e uma IA de texto sugere palavras usando o prompt da seção 3 (resposta em JSON). O terapeuta marca quais aceita;
- as chaves de API ficam num pequeno servidor ou em variável de ambiente, nunca no código do jogo nem no navegador. Me pergunte qual serviço de IA de texto eu quero usar e me explique como colocar a chave.
```

## Prompt 16 — Gerar as imagens e aprovar
```
Implemente a geração de imagens (GERACAO_IA.md, seções 4, 5 e 6):
- para cada palavra aceita, gerar a imagem com o prompt de estilo fixo da seção 4;
- passar pelo pixelize, igual a arte/ferramenta_pixelize.py, usando as cores de arte/paleta.json: tirar fundo, recortar, cartão 64x64 e ícone 16x16, prender às cores da paleta, contorno #2b1d14;
- tela de aprovação mostrando o cartão e o ícone lado a lado (e o ícone no meio da grama, como fica no jogo), com o checklist da seção 6 e os botões Aprovar / Gerar de novo / Rejeitar;
- só objetos aprovados entram na biblioteca.
Faça o código de imagem com um "gerador" genérico e um adaptador por serviço, para dar para trocar de serviço depois. Me pergunte qual serviço de imagem eu quero usar e me explique como colocar a chave.
```

## Prompt 17 — Teste completo
```
Teste o caminho inteiro e me mostre o resultado: no painel, sugerir 5 palavras para /r/ no início, gerar as imagens, aprovar 3, e conferir que elas aparecem no jogo ao escolher /r/ com o Tio David. Liste o que ainda falha ou fica lento.
```
