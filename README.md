# A Fazenda dos Fonemas

O jogo novo fica na raiz (`index.html`). A versão anterior, Horta dos Sons, continua em `horta/`.

## Como rodar no computador
```
python3 -m http.server 8000
```
Depois abra http://localhost:8000 no navegador. Andar: setas ou WASD. Clique direito: andar até o ponto.

## Horta dos Sons (versão anterior)

Jogo de fazenda em pixel art para treinar fonemas do português (fonoaudiologia).
A criança colhe plantas falando a palavra no microfone; um modelo de reconhecimento de fonemas roda no próprio navegador e só deixa avançar quando a pronúncia sai certa. O terapeuta pode pular a palavra segurando o botão "Pular palavra".

## Como publicar (GitHub Pages)
Settings → Pages → Source: "Deploy from a branch" → branch `main`, pasta `/ (root)`.

## Créditos e licenças
- Modelo de fonemas: `facebook/wav2vec2-lv-60-espeak-cv-ft` (Meta AI), licença Apache-2.0, convertido para ONNX e quantizado (pasta `model/`).
- Execução no navegador: onnxruntime-web 1.20.1 (Microsoft), licença MIT (pasta `ort/`).
- Transcrições fonéticas geradas com espeak-ng.
