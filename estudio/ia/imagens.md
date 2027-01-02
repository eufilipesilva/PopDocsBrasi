---
nome: Escolher as imagens
ordem: 5
resumo: Lista as fotos livres e diz em que palavra da narração cada uma entra.
recebe: narracao, fotos.json, imagens.json, acervo
exemplo: timmaia/imagens.json
entrega: imagens.json
confere: acervo.py baixa, diretor.py encaixa, produz.py confere
tipo: longo
---
Monte o `imagens.json`: cada imagem livre do dossiê e a palavra da narração que a chama. O motor faz o resto: enquadra, escolhe a passagem e põe o crédito.

## Passo a passo
1. Leia a narração e marque pessoas, lugares, documentos e objetos citados.
2. Procure cada um no Wikimedia Commons e em arquivos públicos. Anote o nome exato do arquivo.
3. Só licença livre ou domínio público. Confira se a pessoa da foto é mesmo quem a página diz.
4. Prefira a época narrada: até 12 anos de diferença.
5. Para cada imagem, escreva: `arquivo` (nome no Commons), `cap` (legenda curta), `date` (ano), `chama` (as palavras da narração que a trazem) e `cenas` (os números das cenas em que ela pode aparecer).
6. Página impressa ou carta: `"jeito": "pagina"` e `grifa` com a frase que o marca-texto destaca.
7. Retrato sem nome conhecido do público: `placa` com o nome e quem é.
8. De 25 a 40 imagens para 9 minutos. Nenhuma aparece mais de 3 vezes.

## Formato
Um único bloco de código JSON, no mesmo formato do exemplo.

## A revisora confere
- Alguma imagem mostra pessoa, lugar ou época diferente do que a frase diz?
- As palavras de `chama` existem na narração, do jeito que estão escritas?
- Alguma frase importante ficou sem imagem própria?
