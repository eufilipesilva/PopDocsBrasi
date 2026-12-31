# O caminho de um vídeo

Dez etapas, do tema até o YouTube. Em cada uma: quem faz, o que entra, o que sai e o programa.

| | Etapa | Quem | Entra | Sai | Programa |
|---|---|---|---|---|---|
| 1 | Tema | Você e a IA | ideias | a pergunta do dossiê | ficha *Escolher o tema* |
| 2 | Pesquisa | IA | a pergunta | `pesquisa.md` | ficha *Pesquisar* |
| 3 | Roteiro | IA | `pesquisa.md` | `roteiro.py` | `dossie.py` |
| 4 | Checagem | Você e a IA revisora | `roteiro.py` | falas aprovadas | `fontes.py`, `verificar.py`, aba Roteiro |
| 5 | Voz | Nuvem | `scenes.json`, `semana.json` | `audio\*.mp3` | `regrava.py` |
| 6 | Imagens | IA | narração | `imagens.json` | `acervo.py` |
| 7 | Direção | Motor | imagens e voz | `filme.json` | `produz.py` (preparar), `diretor.py` |
| 8 | Montagem | Motor | `filme.json`, `semana.json` | `filme.mp4` e 7 Shorts | `produz.py --final`, `semana.py --final` |
| 9 | Entrega | Motor | vídeos e textos | pasta `PUBLICAR - Nome` | `publicar.py` |
| 10 | No ar | Você | a pasta | o link | aba Publicar |

## Os pontos de parada
Três momentos pedem o seu sim antes de seguir:
1. **Depois da checagem,** porque a voz gasta crédito.
2. **Depois da direção,** quando as cenas aparecem na Ilha de edição.
3. **Antes de publicar.**

## O que nunca se edita à mão
`scenes.json`, `shorts.json`, `checagem.json`, `filme.json`, a prancha e os textos do YouTube são gerados. Mudou à mão, a próxima montagem apaga. O que se escreve é: `roteiro.py`, `imagens.json`, `ajustes.json`, `semana.json` e `video.json`.

## Quanto demora neste computador
| Trabalho | Tempo |
|---|---|
| Preparar as cenas | cerca de 2 min |
| Vídeo longo de 9 min | cerca de 5 min |
| 7 Shorts | cerca de 8 min |
| Refazer um Short | cerca de 1 min |

O motor só refaz o que mudou: trocar uma cena do longo regrava um trecho de um minuto, e trocar a imagem de um Short regrava só aquele Short.
