# Marca na tela

A pessoa bate o olho e sabe que é o PopDocs. Um visual só, para todos os dossiês. É o padrão, e vídeo novo já nasce com ele.

## Cores
| Nome | Código | Uso |
|---|---|---|
| Preto | `#15110C` | fundo |
| Creme | `#F1E6D0` | texto e desenhos |
| Dourado | `#D2A85A` | faixa, destaque e palavra dita |

## Letras
| Letra | Uso |
|---|---|
| Oswald | títulos, capas, legendas dos Shorts |
| Plex Mono | créditos, fontes e datas |
| Old Standard | citações |

Todas são livres (licença SIL OFL) e estão em `motor\fontes\`.

## Elementos fixos
- **Faixa dourada inclinada:** nome de pessoa, corte entre partes.
- **Selo PD:** canto de cima, à direita.
- **Tarja da foto:** legenda, ano ("FOTO DE 1964") e crédito.
- **Legenda:** no longo, discreta. Nos Shorts, a palavra dita fica na faixa dourada.
- **Infográfico:** desenho chapado, creme e dourado, sem rosto e sem cenário.

## Vídeo especial
Em ocasiões especiais (um vídeo da Apollo 11, por exemplo), o Filipe pode mudar as cores e a letra dos títulos, na tela *Arte*. Vale só para aquele vídeo.

- **Continuam iguais:** o selo PD, a faixa inclinada, as tarjas com crédito, a legenda e o jeito dos infográficos.
- **Mudam:** fundo, texto e destaque, em todas as peças ao mesmo tempo, e a letra dos títulos.
- Os kits estão em `motor\kits.json` e as letras em `motor\letras.json`. Quem troca é o `motor\cores.py`, na hora de desenhar: o código continua escrito nas cores do canal.
- O Estúdio não aceita combinação que não dê para ler.

## O que já foi testado e recusado
- Texto que se escreve letra a letra.
- Som de lápis, de pintura e de placa batendo.
- Desenho detalhado e colorido.
- Efeito nos cartões de capítulo.
- Cor ou abertura diferente para cada personagem. Só o vídeo *especial* muda, e quem decide é o Filipe.
- Texto da tela repetindo a legenda.
