---
nome: Rever as cenas do longo
ordem: 7
resumo: Olha cena por cena se a imagem combina com a fala e corrige a direção.
recebe: cenas, acervo, ajustes.json
exemplo: king/ajustes.json
entrega: ajustes.json
confere: produz.py confere e desenha a prancha
tipo: longo
---
Leia todas as cenas do vídeo longo e corrija as que não mostram o que a voz diz. O que o motor escolheu bem fica como está.

## Passo a passo
1. Em cada cena, compare a fala com a imagem.
2. Marque: pessoa errada em destaque, época errada, a mesma imagem perto demais, imagem que não tem a ver.
3. Troca de imagem na cena inteira: `{"13": [planos]}`. Mudança num plano só: `{"13.2": {"trans": "corte"}}`.
4. Sem foto da época, use um quadro do canal: data, número ou placa com o nome.
5. Mantenha tudo o que já está no `ajustes.json` e não precisa mudar.

## Formato
Um único bloco de código JSON com o `ajustes.json` inteiro. Antes dele, uma linha por mudança: cena · o que estava errado · o que entrou no lugar.
