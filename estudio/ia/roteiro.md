---
nome: Escrever o roteiro
ordem: 3
resumo: Transforma a pesquisa no arquivo do dossiê: o vídeo longo, os 7 Shorts, a fonte de cada frase e os textos do YouTube.
recebe: pesquisa.md, roteiro.py
exemplo: timmaia/roteiro.py
entrega: roteiro.py
confere: motor.py roteiro, verificar.py e fontes.py
tipo: longo
---
Escreva o arquivo `roteiro.py` do dossiê, inteiro, no mesmo formato do exemplo aprovado. É o único arquivo escrito à mão: dele saem a narração, as cenas, a planilha de checagem, os Shorts e os textos do YouTube.

## Passo a passo do vídeo longo
1. `F` é a lista de fontes: uma sigla curta, o nome da fonte e o link.
2. Abertura: 2 cenas com o fato mais forte e a virada dele. Depois a cena `name` ("Este é o dossiê de ...") e a cena `title`.
3. De 5 a 6 capítulos com `cap('01', 'Pergunta?', 'imagem')`. O nome do capítulo é sempre uma pergunta que a pessoa faria.
4. Dentro do capítulo, cada cena é um `dict` com o tipo (`photo`, `fact`, `quote`, `timeline`, `cols`, `status`) e a lista de falas.
5. Cada fala é `f('frase', situação, 'SIGLA', 'SIGLA: "trecho da fonte"', acha='pedaço exato da página')`. Situações: `C` confirmado, `A` atribuído à fonte, `I` interpretação, `T` texto do canal (só para ponte e pergunta, nunca para fato).
6. Tamanho: de 1.150 a 1.350 palavras faladas, para dar cerca de 9 minutos.
7. No fim, responda à pergunta do título e feche com a cena `end`.

## Passo a passo dos 7 Shorts (`SEMANA`)
1. Cada Short conta uma história só, que se entende sem o vídeo longo.
2. A primeira frase abre uma pergunta na cabeça de quem ouve. A resposta demora. O melhor fica para o fim.
3. `u('frase', 'começo da frase do longo')` conta com outras palavras o que o longo já diz e herda a fonte. Fato novo usa `f(...)`.
4. De 450 a 520 caracteres por Short, para dar uns 40 segundos.
5. Não copie pedaço do longo: linguagem de conversa, no presente, com curiosidade.
6. `abre` traz os "socos": as palavras que aparecem gigantes nos 3 primeiros segundos.

## Formato
Um único bloco de código Python com o arquivo inteiro. Use só textos, listas, `dict` e as funções `f`, `u` e `cap`: qualquer outro comando é recusado pelo Estúdio.

## A revisora confere
- Cada frase cabe no trecho citado? Alguma diz mais do que a fonte?
- Alguma fala com situação `T` é, na verdade, um fato?
- Datas, idades e contas batem entre si, no longo e nos Shorts?
- A primeira frase é a mais forte? Algum vídeo começa com som de "s"?
- Cada Short se entende sozinho?
