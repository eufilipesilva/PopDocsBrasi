---
nome: Infográficos dos Shorts
ordem: 6
resumo: Onde a foto não diz nada, põe um gráfico animado simples no lugar.
recebe: semana.json, cenas
exemplo: timmaia/semana.json
entrega: semana.json
confere: semana.py mostra a folha de cada Short
tipo: longo
---
Ajuste o campo `fotos` de cada Short no `semana.json`: a foto certa, ou um infográfico quando não há foto que mostre o que a frase diz.

## Passo a passo
1. Leia a lista de cenas: em cada uma, a fala e a imagem de hoje.
2. Pergunte: esta imagem mostra o que a voz diz agora? Se não, troque.
3. A chave é o começo da frase, copiado da fala: `"Mossoró, 1927": "@mapa Mossoró|1927"`.
4. Escolha o tipo pelo assunto. Lugar: `@mapa`, `@rota`. Tempo: `@ano 1975`, `@periodo 1946-1980`, `@data 8 março 1998`, `@relogio 3:30`. Quantidade: `@conta 240000|PÁGINAS|files`, `@barras Carmen 201|Ginger 292|MIL US$`, `@gente 9/10`, `@pontos 37|DE CADA 100`. Ideia: `@icone bomb`, `@icone a>b`, `@balanca smiley-nervous|money`. Gente: `@pessoa mulher canta|homem toca`. Texto: `@documento lacre`, `@balao “TAÍ”|user`, `@troca MICHAEL>MARTIN`.
5. No máximo metade das cenas com infográfico, e nunca três seguidos.
6. O texto do gráfico não repete a legenda. Rótulo só quando acrescenta algo.
7. Número, data e lugar do gráfico têm de estar na fonte, como qualquer frase.

## Formato
Um único bloco de código JSON com o `semana.json` inteiro. Mude só `fotos`, `papel`, `desce` e `focos`. As falas, as capas e os títulos ficam iguais.

## A revisora confere
- Cada chave de `fotos` existe na fala daquele Short, palavra por palavra?
- Algum gráfico repete a legenda, tem rosto ou cenário?
- Alguma foto ainda mostra outra pessoa, outro lugar ou outra época?
