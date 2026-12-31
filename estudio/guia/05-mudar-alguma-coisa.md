# Mudar alguma coisa

Quase tudo o que aparece na tela se muda na **Ilha de edição**, com o mouse. Depois é só montar de novo: apenas o que mudou é refeito.

## Editar uma cena na Ilha
1. Clique na cena, na linha do tempo, e em **✎ Editar a cena** (ou aperte a tecla **E**).
2. **Arraste** as peças na tela: foto, GC, data, citação, desenho. A bolinha do canto muda o tamanho.
3. Na coluna da direita, abra a peça para mudar o texto, a foto, a legenda e a palavra da voz em que ela entra ou sai.
4. **▶ Ver em movimento** mostra a cena com som. **Guardar** grava. Trocar de cena também grava.
5. Quando terminar, feche a edição e clique em **Montar de novo**. A bolinha azul marca as cenas que mudaram e ainda não foram montadas.

| Você pode | Como |
|---|---|
| Trocar a imagem de fundo | *Imagem de fundo → Trocar* |
| Pôr uma foto sua ou uma do Wikimedia Commons | *Trocar → + Foto nova*. A licença é obrigatória |
| Mudar o enquadramento e o movimento | arraste a própria imagem ou os quadros *começo* e *fim*. A roda do mouse aproxima |
| Mudar a troca de tela | *Troca de tela*: corte seco, fusão, pelo preto, página vira. Nos Shorts: lado, cima, mergulho, faixa dourada |
| Dividir uma cena em duas, ou juntar | *Tempo da cena* |
| Pôr GC, foto, data, citação, seta ou círculo | *Pôr na tela*, no fim da coluna |
| Trocar foto por infográfico (Shorts) | *Imagem → Infográfico*: escolha na galeria |
| Voltar atrás | **Ctrl+Z**. Funciona também depois de guardar, até 40 vezes |

Atalhos: **setas** movem a peça escolhida (com Shift, mais longe), **Delete** tira, **Ctrl+S** guarda, **Esc** sai.

Editar uma cena não muda as outras. Ficam fora da Ilha: o texto falado (*Roteiro*, porque precisa gravar voz), a música e a capa do vídeo longo. Estão nas tabelas abaixo, junto com o arquivo de cada coisa, para quem prefere mexer direto.

## No vídeo longo
| Quero mudar | Onde |
|---|---|
| Uma frase | `roteiro.py`, depois `motor.py ... roteiro` e gravar a voz da frase |
| A imagem de uma frase | `imagens.json`, na palavra de `chama` |
| Um plano só | `ajustes.json`: `{"13.2": {"trans": "corte"}}` (cena 13, segundo plano) |
| O nome de alguém na faixa | `placa` no `imagens.json` |
| O ano da foto | `date` no `imagens.json` |
| A capa | `thumb` no `video.json`, depois `motor.py ... thumb` |
| A música | `trilhas` e `music_volume` no `video.json` |

## Nos Shorts
| Quero mudar | Onde |
|---|---|
| A imagem de uma cena | Ilha de edição → *Trocar imagem* |
| Foto por infográfico | `fotos` no `semana.json`: `"Em 1975": "@ano 1975"` |
| Foto que perde a cabeça na tela em pé | `papel` no `semana.json`: ela aparece inteira num cartão |
| Rosto atrás da tarja | `desce` no `semana.json`: `{"chave": 240}` |
| As palavras gigantes da abertura | `abre.socos` no `semana.json` |
| Título, descrição e tags | `yt`, `desc` e `tags` no `roteiro.py` |

## No jeito do canal
| Quero mudar | Onde |
|---|---|
| Cores | começo do `tipografia.py` (`PRETO`, `CREME`, `OURO`) |
| Letras | `motor\fontes\` e `TIPOS` no `tipografia.py` |
| Legenda dos Shorts | `legenda` no `semana.json` e `texto_img` no `semana.py` |
| Peso dos arquivos do longo | `GRAVA` no começo do `filme.py`: `-cq` maior deixa mais leve |
| Quantos trechos grava ao mesmo tempo | `JUNTOS` no `filme.py` (3 é o melhor nesta placa) |
| Acabamento da voz | `ACABAMENTO` e `FREIO_S` no `comum.py` |

**Atenção:** mudar `filme.py`, `mesa.py` ou `tipografia.py` faz o longo inteiro ser gravado de novo na próxima montagem. Os Shorts só são regravados quando o conteúdo deles muda; para forçar, use *Regravar todos*.
