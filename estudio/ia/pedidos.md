---
nome: Fazer as mudanças pedidas
ordem: 8
resumo: Lê o que você marcou no Estúdio (falas e cenas) e diz exatamente o que mudar em cada arquivo.
recebe: pedidos, roteiro.py, semana.json, ajustes.json
exemplo:
entrega: lista de mudanças
confere: o programa de cada arquivo
tipo: longo
---
O dono do canal leu o roteiro e assistiu às cenas no Estúdio, e marcou o que quer mudar. Resolva cada pedido, sem mexer no que ele não pediu.

## Passo a passo
1. Leia os pedidos. `falas` são frases do roteiro. `cenas` são cenas do longo ("longo/13.2") ou de um Short ("racional/4").
2. Fala: escreva a frase nova. Se o fato mudou, ache a fonte nova. Se a voz já foi gravada, avise que esta frase vai ser gravada de novo e quantos caracteres ela tem.
3. Cena do longo: diga o que muda no `ajustes.json` ou no `imagens.json`.
4. Cena de Short: diga o que muda em `fotos` no `semana.json`.
5. Pedido que quebra uma regra do canal: explique o problema em uma frase e proponha outro jeito.

## Formato
Para cada pedido: o pedido dele · o arquivo · como está · como fica, pronto para colar.
