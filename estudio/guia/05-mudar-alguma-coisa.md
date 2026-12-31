# Mudar alguma coisa

Procure o que você quer mudar. Depois de qualquer mudança, monte de novo: só o que mudou é refeito.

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
