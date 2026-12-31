# Mapa das pastas

## O projeto
| Pasta | O que tem |
|---|---|
| `motor\` | Os programas que fazem os vídeos |
| `motor\fontes\` | Letras, desenhos dos infográficos, mapas e o detector de rostos |
| `estudio\` | Este Estúdio, o guia e as fichas de IA |
| `videos\<dossiê>\` | Uma pasta por dossiê |
| `canal\` | Banner, foto do canal e passo a passo da criação |

## Dentro de um dossiê
| Arquivo | O que é | Quem escreve |
|---|---|---|
| `roteiro.py` | falas, fontes, Shorts e textos | IA |
| `imagens.json` | cada imagem e a palavra que a chama | IA |
| `ajustes.json` | cenas do longo diferentes do que o motor escolheu | IA |
| `semana.json` | os 7 Shorts | `dossie.py`, com ajustes da IA e do Estúdio |
| `video.json` | voz, música, capa | na criação |
| `estudio.json` | o que você aprovou e pediu para mudar | o Estúdio |
| `ia\` | respostas das IAs | o Estúdio |
| `audio\` | a voz já gravada (cada fala é paga uma vez) | nuvem |
| `img\` | fotos com crédito e licença | `acervo.py` |
| `previas\` | a prancha e as folhas de conferência | o motor |

## Os arquivos pesados
Ficam fora do projeto, no disco escrito em `.popdocs\pasta-de-trabalho.txt` (na sua pasta de usuário):

| Pasta | O que tem | Pode apagar? |
|---|---|---|
| `<dossiê>-mesa\` | `filme.mp4`, a cópia leve e os textos | só depois de publicado |
| `<dossiê>-mesa\pedacos\` | trechos prontos, para refazer rápido | sim, eles são gravados de novo |
| `<dossiê>-semana\` | tempo das palavras dos Shorts | sim |
| `<dossiê>-estudio\` | miniaturas da Ilha de edição | sim |
| `estudio\` | fila, registros e imagens pequenas | sim |

As pastas `PUBLICAR - Nome` novas vão para o endereço em `.popdocs\pasta-de-publicar.txt`.

## O que vai para o GitHub
Programas, roteiros, imagens escolhidas, voz e textos. Os vídeos e as chaves não vão.
**Regra:** antes de trabalhar, `git pull`. Ao terminar, `git commit` e `git push`. A nuvem e este computador usam o mesmo repositório.

## Os dossiês
| Dossiê | Pasta | Data | Situação |
|---|---|---|---|
{{dossies}}
