# A Fazenda dos Fonemas

O jogo novo fica na raiz (`index.html`). A versão anterior, Horta dos Sons, continua em `horta/`.

## Como rodar no computador
```
python3 -m http.server 8000
```
Depois abra http://localhost:8000 no navegador. Andar: setas ou WASD. Clique direito: andar até o ponto.

## Fazendinha (relógio, horta e caixa de envio)
- Relógio: anda de 10 em 10 minutos (para em diálogos, treino e microfone), 28 dias por estação, 4 estações. Dormir na porta da casa vira o dia; às 02:00 a criança dorme sozinha.
- Horta: Q troca a ferramenta (ou clique na coluna da esquerda); Espaço usa no quadrado em frente. Enxada ara, regador molha, sementes plantam, cesta colhe. Só cresce o que foi regado antes de dormir.
- Plantar e colher pedem uma palavra do som escolhido com o Tio David (microfone; tecla 1 escondida para o terapeuta).
- Caixa de envio: guarda a cesta; ao dormir vira moedas.
- Regras em `dados/fazendinha.json`. Lógica em `src/simulacao/` (sem tela). Testes: `node --test testes/simulacao.test.mjs`.

## Cidade dos NPCs com vida
- Porteira da fazenda → mapa do Brasil. No mapa, clique na sua casa (ou Esc) para voltar à fazenda.
- Os moradores da cidade fazem perguntas sobre a vida deles; a resposta escolhida muda a vida deles (humor, roça, loja, padaria...). Regras em `dados/npcs.json`; no artifact do Claude a IA cria perguntas novas (`dados/ia_npcs.json`).

## Conversa falada, mochila e Tio David
- Os moradores ouvem pelo microfone enquanto perguntam: a criança pode falar uma das respostas ou qualquer outra coisa (nome, elogio, pedido de desculpas) e o morador reage, lembra e muda. Ícone do microfone no retrato liga/desliga.
- Mochila com 10 espaços (M ou clique no ícone), rosas e pedrinhas para pegar, presentes para os moradores (20 presentes amados = apaixonado). Segurar Espaço andando faz correr.
- O Tio David passeia pela fazenda e tem menu Atividade / Conversar; na atividade ele inventa desafios novos com IA. Gravações do David em `audio/tio_david/` (`dados/gravacoes.json`).

## Horta dos Sons (versão anterior)

Jogo de fazenda em pixel art para treinar fonemas do português (fonoaudiologia).
A criança colhe plantas falando a palavra no microfone; um modelo de reconhecimento de fonemas roda no próprio navegador e só deixa avançar quando a pronúncia sai certa. O terapeuta pode pular a palavra segurando o botão "Pular palavra".

## Como publicar (GitHub Pages)
Settings → Pages → Source: "Deploy from a branch" → branch `main`, pasta `/ (root)`.

## Créditos e licenças
- Modelo de fonemas: `facebook/wav2vec2-lv-60-espeak-cv-ft` (Meta AI), licença Apache-2.0, convertido para ONNX e quantizado (pasta `model/`).
- Execução no navegador: onnxruntime-web 1.20.1 (Microsoft), licença MIT (pasta `ort/`).
- Transcrições fonéticas geradas com espeak-ng.
