# Objetos gerados por IA — como funciona

Objetivo: o jogo **sempre ter objetos novos** para cada fonema, sem depender de alguém desenhar tudo à mão, e **sem nunca mostrar a uma criança uma imagem confusa**.

## 1. O fluxo

```
PAINEL DO TERAPEUTA (protegido por PIN, fora do jogo da criança)
  1. Escolhe fonema, posição do som (início / meio / fim) e faixa de idade
  2. IA de texto sugere palavras  ─────►  terapeuta marca as que aceita
  3. IA de imagem desenha cada palavra
  4. pixelize: imagem → estilo do jogo (cartão 64x64 + ícone 16x16)
  5. Terapeuta vê o resultado:  [Aprovar]  [Gerar de novo]  [Rejeitar]
                                    │
                                    ▼
BIBLIOTECA  (dados/biblioteca.json + dados/objetos/)
                                    │
                                    ▼
JOGO: ao escolher o fonema, sorteia 5 objetos aprovados,
      dando preferência aos que a criança ainda não viu
```

**A geração não acontece durante a partida.** Gerar na hora deixaria a criança esperando, custaria mais, exigiria internet e poderia mostrar uma imagem errada sem ninguém revisar. A biblioteca cresce sempre que o terapeuta gera objetos novos, e a criança vê novidades a cada rodada.

As 30 palavras do **lote 01** (`biblioteca_lote01.json`) são a biblioteca inicial. Novos lotes feitos com o Claude (lote02, lote03…) usam o mesmo formato e são somados. A geração automática por IA é opcional e entra depois, se for desejada.

## 2. Duas imagens por palavra
| Imagem | Tamanho | Onde aparece |
|---|---|---|
| **Cartão** | 64×64 | Quando a criança chega perto do objeto, na hora de pegar e no treino DTTC. É o que diz **qual palavra falar** |
| **Ícone** | 16×16 | Espalhado no mapa (com brilho) e na bolsa |

## 3. IA de texto: sugestão de palavras
Pedir resposta em JSON. Prompt-base:

```
Você ajuda fonoaudiólogos. Sugira {quantidade} palavras do português do Brasil que:
- tenham o som {fonema} na posição {posição} da palavra;
- sejam substantivos concretos, fáceis de desenhar como UM objeto sozinho (sem pessoas, sem ações, sem ideias abstratas);
- sejam conhecidas por crianças de {idade} anos;
- não estejam nesta lista: {palavras_ja_existentes}.
Responda só em JSON: [{"palavra": "...", "silabas": "...", "descricao_visual": "como desenhar para não confundir com outra coisa"}]
```
A `descricao_visual` vai para o prompt de imagem (ex.: "rato cinza de perfil, orelhas redondas, rabo comprido").
**O terapeuta sempre confere as palavras** antes de gerar imagens: a escolha é clínica.

## 4. IA de imagem: prompt de estilo fixo
Sempre o mesmo texto, trocando só o objeto:

```
{descricao_visual}. Um único objeto, inteiro, centralizado, ocupando boa parte da imagem.
Formas simples e cores vivas, fácil de reconhecer por uma criança de 4 anos.
Ilustração em pixel art de jogo de fazenda, contorno escuro, luz vindo de cima à esquerda.
Fundo branco liso. Sem texto, sem letras, sem pessoas, sem cenário, sem sombra no chão.
```

## 5. pixelize (pós-processamento)
`ferramenta_pixelize.py` (Python + Pillow) faz o mesmo que o jogo deve fazer com toda imagem gerada:
1. tira o fundo liso (cor dos cantos);
2. recorta no objeto e encaixa em 64×64 (cartão) e 16×16 (ícone), com a base embaixo;
3. prende cada pixel à cor mais próxima de `paleta.json` (as 66 cores do jogo), sem pontilhado;
4. adiciona contorno `#2b1d14`.
Isso deixa tudo com a mesma cara do resto do jogo, venha a imagem de onde vier.

## 6. Checklist de aprovação (no painel)
- Dá para dizer o nome em 2 segundos, sem pensar?
- Mostra **uma coisa só** e não pode ser confundido com outra palavra?
- Sem texto, sem partes estranhas, adequado para criança?
- Continua reconhecível no ícone 16×16?
Na dúvida, gerar de novo ou rejeitar. Quando possível, pedir a outro terapeuta que diga o nome sem ver a palavra.

## 7. Dados
`dados/biblioteca.json`:
```json
[
  {"id": "rato-01", "palavra": "rato", "fonemas": ["/r/"], "posicao": "inicio",
   "cartao": "dados/objetos/rato-01_cartao.png", "icone": "dados/objetos/rato-01_icone.png",
   "origem": "ia", "aprovado_por": "Terapeuta Ana", "aprovado_em": "2026-12-17", "ativo": true}
]
```
O progresso de cada criança guarda os `id` já vistos, para o sorteio priorizar novidades.

## 8. Chaves das IAs e segurança
- As chaves de API (texto e imagem) ficam num **pequeno servidor** ou em variáveis de ambiente, **nunca** no código do jogo, no navegador ou no repositório.
- O provedor de imagem pode ser trocado: o código fala com um "gerador" genérico, e cada serviço é um adaptador.
- Só o painel do terapeuta gera conteúdo; o jogo da criança só lê a biblioteca aprovada.
