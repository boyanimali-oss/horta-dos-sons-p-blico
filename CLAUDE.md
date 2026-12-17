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

## Dados
- Textos, fonemas, palavras, itens de cada fonema, falas do Tio David e sugestões do treino ficam em **arquivos JSON em `dados/`**, editáveis sem mexer no código. O código não contém frases para o jogador.
- Mapas também ficam em JSON (`dados/mapas/`).

## Código
- JavaScript puro com módulos ES, sem etapa de build, servido como site estático (GitHub Pages). Testar com `python3 -m http.server` na raiz.
- Organização: `src/motor/` (laço, escala, entrada, câmera, carregador de assets pelo manifest, tilemap/autotile, colisão, y-sort), `src/ui/` (9-slice, fonte bitmap, diálogo, HUD), `src/cenas/` (uma por tela), `src/fala/` (microfone e IA de fonemas).
- Controles: setas e WASD para andar, Espaço/Enter para interagir e avançar. Clique direito para andar até o ponto.

## Fala e terapia
- A validação da pronúncia usa a IA de fonemas no navegador (`phon.js`, modelo em `model/`, `ipa.json`), com exigência Leve/Médio/Rígido escolhida pelo terapeuta.
- O terapeuta sempre tem controle manual: tecla 1 = acertou, tecla 2 = tentar de novo, e "Pular palavra" segurando o botão.
- Privacidade: online só apelido e cidade da criança, nunca nome completo ou idade.

## Pastas que não devem ser alteradas à toa
- `model/`, `ort/`, `ipa.json`: modelo de fonemas e onnxruntime-web (arquivos grandes, licenças no README).
- `arte/`: arte original do David. Só mudar a pedido dele.
