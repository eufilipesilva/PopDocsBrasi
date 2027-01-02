# Vídeo longo em filme: do roteiro ao vídeo com dois comandos

Neste modo a imagem enche a tela e troca na hora em que a voz fala dela, e a fala fica só na legenda. Serve para qualquer dossiê que já tenha `roteiro.py` e voz gravada. **Este é o motor oficial do canal desde 26/12/2026.** O antigo está guardado em `motor/aposentado/`. Os 7 Shorts da semana saem do `semana.py` (veja abaixo).

## Passo a passo

| | O que é | Quem faz |
|---|---|---|
| 1 | `roteiro.py` com a fonte de cada frase, checagem aprovada e voz gravada | como sempre |
| 2 | `imagens.json`: cada imagem e a palavra da narração que a chama | Claude |
| 3 | `produz.py videos/<slug>`: monta som, tempos, legenda e miniatura, dirige e escreve a prancha | o motor |
| 4 | Abrir `videos/<slug>/previas/prancha.html` e dizer o que mudar | Filipe |
| 5 | `produz.py videos/<slug> --final`: monta o vídeo e os textos do YouTube | o motor |

Os comandos, a partir da pasta do projeto:

```
"F:\Projeto IA\.venv_omni\Scripts\python.exe" motor\produz.py videos\<slug>
"F:\Projeto IA\.venv_omni\Scripts\python.exe" motor\produz.py videos\<slug> --final
```

A preparação leva de 1 a 2 minutos quando as imagens já estão no PC. A montagem leva cerca de 1,5 vez a duração do vídeo. Se algo mudar depois, o motor refaz só os pedaços que mudaram. Nada disso gasta crédito de voz.

## Os 7 Shorts da semana

Um Short por dia, com a voz que já foi gravada: não gasta crédito.

| | O que é | Quem faz |
|---|---|---|
| 1 | `semana.py videos/<slug> --propor`: rascunho com os Shorts do `roteiro.py` e, até completar 7, os melhores capítulos do vídeo longo | o motor |
| 2 | Ajustar `semana.json`: o trecho de voz, a capa e o título de cada um | Claude |
| 3 | `semana.py videos/<slug>`: confere e faz uma folha de quadros por Short (`previas/semana-<nome>.jpg`) | o motor |
| 4 | Olhar as folhas e dizer o que mudar | Filipe |
| 5 | `semana.py videos/<slug> --final`: vídeos, capas e `publicar.txt` em `saidas/semana/` | o motor |

O motor escolhe a imagem de cada frase pelas mesmas palavras do `imagens.json`. Quando nada combina, usa a lista `reserva`: imagens que servem para qualquer frase daquele Short. Quase todo ajuste se resolve nessa lista. Retrato de alguém só entra quando a voz fala da pessoa.

O `publicar.txt` traz, dia a dia, título, descrição, tags e o comentário fixado com as fontes e os créditos das imagens daquele Short. As opções do `semana.json` estão no começo do `semana.py`.

## O que o motor confere sozinho

- **Fontes:** cada trecho citado no `roteiro.py` tem de estar na página da fonte. **A Wikipédia nunca vale como fonte de texto**: serve de pista para chegar ao documento original.
- **Imagens:** só entra licença livre, sempre com crédito na tela. Avisa rosto cortado, foto ampliada demais e foto pequena que alguém esticou.
- **Época:** avisa quando a foto está a mais de 12 anos do ano de que a voz fala. Sem foto da época, use um quadro do canal (linha do tempo, figuras, data) no `ajustes.json`; `videos/casper/ajustes.json` serve de modelo. O que pode ficar vai em `"_epocas"` no `imagens.json`.
- **Tela:** texto por cima de texto, trecho grifado coberto ou fora da tela, plano parado, imagem repetida.
- **Arquivo pronto:** duração, tela preta, imagem parada, erro de leitura e som igual ao do vídeo longo.

Defeito para tudo até ser corrigido. Aviso só pede que alguém olhe.

## Mudar um plano

Cada plano tem um número na prancha: 13.2 é o segundo plano da cena 13.

- Trocar a imagem ou a hora em que ela entra: `imagens.json`.
- Mudar só aquele plano: `ajustes.json`, por exemplo `{"13.2": {"trans": "corte"}}`.
- O Filipe edita as cenas na Ilha de edição do Estúdio. O que ele muda fica no `ajustes.json` (longo), no `ajusta`, `fotos`, `capa` e `abre` do `semana.json` (Shorts) e no `imagens.json` (legenda; foto nova leva `"mao": 1`). **Não apague nem sobrescreva essas mudanças ao gerar de novo.**
- Shorts: `"ajusta": {"palavras da voz": {...}}` muda enquadramento, cartão, GC e troca de tela de um plano. As opções estão no começo do `semana.py`.

Depois, rodar o passo 3 de novo. As opções dos dois arquivos estão no começo do `diretor.py`. O `filme.json` é gerado: não se edita à mão.

## Infográficos nos Shorts

No `fotos` do `semana.json`, um pedido que começa com `@` põe um infográfico no lugar da imagem:

```json
"fotos": {"Mossoró, 1927": "@mapa Mossoró|1927", "teve de correr": "@pessoa cangaceiro foge", "Pega 99": "@grades person"}
```

- **Tipos:** mapa, rota, ano, período, data, relógio, linha do tempo, contagem, barras, ranking, placar, medidor, pontos, árvore, ciclo, ícone, documento, balão, pessoa e outros. A lista completa, com um exemplo de cada, está no começo do `graficos.py`.
- **Estilo:** desenho chapado, sem rosto e sem cenário, em creme e dourado sobre o preto. Só os bonecos levam um ou dois elementos coloridos, para dizer quem são (o chapéu de couro do cangaceiro, o quepe do policial). O Filipe testou desenho detalhado e colorido em 30/12/2026 e não quis: descaracteriza o canal.
- **Texto:** a legenda já escreve o que a voz diz. O gráfico mostra a coisa, e rótulo só entra quando acrescenta algo.
- **Foto ou infográfico:** foto só quando mostra o que a frase diz (a pessoa citada, o documento, o lugar). Foto genérica atrapalha: troque por um gráfico. Antes do render, confira fala e imagem lado a lado na folha de `previas/semana-<nome>.jpg`.
- **Rosto coberto:** no `semana.json`, `"papel": ["chave"]` mostra a foto inteira num cartão, `"desce": {"chave": 240}` baixa a foto para a tarja não cobrir o rosto e `"focos": {"chave": [x, y]}` aponta o assunto. No vídeo longo, `ajustes.json` troca o enquadramento (`cam`) ou põe a foto inteira num cartão (`cards`) no plano indicado, por exemplo `"14.4"`.
- **"FOTO DE" na tarja (longo e Shorts):** entra sozinho, `oque()` em `tipografia.py`. Quadro, livro, mapa e cartaz levam "IMAGEM DE". Gravura ou litografia que a legenda não denuncia: `"desenho": 1` na imagem, no `imagens.json`.
- **Olhar todos os planos do longo antes de publicar:** a conferência automática não percebe pessoa errada em destaque nem foto sem as cabeças.
- **Fatos:** número, data e lugar do gráfico têm de estar na fonte, como qualquer frase.

```
python motor/graficos.py folha.jpg "@mapa Mossoró|1927" "@icone gavel"     cada gráfico em 4 momentos
python motor/graficos.py filme amostra.mp4 "@pessoa mulher canta"          em movimento
python motor/graficos.py sugere "Em 1927, ele foi preso em Mossoró."       sugestões para uma frase
python motor/graficos.py desenhos music                                    procura um desenho pelo nome
```

## Onde fica cada coisa

| Arquivo | O que é |
|---|---|
| `videos/<slug>/imagens.json`, `ajustes.json`, `semana.json` | o que se escreve |
| `videos/<slug>/filme.json`, `previas/prancha.html` | o que o motor gera |
| `videos/<slug>/img/acervo/acervo.json` | crédito, licença e endereço de cada imagem baixada |
| `<pasta de trabalho>/<slug>-mesa/` | `filme.mp4`, `filme-leve.mp4`, `youtube-<slug>.txt` e `legendas-<slug>.srt` |

As fotos de `img/acervo/` e a prancha não vão para o Git: o passo 3 baixa e escreve de novo.

| Peça do motor | O que faz |
|---|---|
| `produz.py` | os dois comandos do vídeo longo |
| `semana.py` | os 7 Shorts |
| `fontes.py` | confere as fontes do roteiro |
| `acervo.py` | busca e baixa imagens livres do Wikimedia Commons |
| `tempos.py` | acerta a hora de cada palavra |
| `diretor.py` | escolhe planos, câmera e passagens |
| `olhar.py` | acha rostos, nitidez e texto impresso nas imagens |
| `filme.py`, `mesa.py`, `tipografia.py` | desenham, conferem e montam |
| `graficos.py`, `palco.py` | os infográficos animados e a base em que eles são desenhados |
| `gente.py` | os bonecos articulados do `@pessoa` |

## Limites de hoje

- Ainda não aceita trechos de vídeo de arquivo, só imagens.
- O Commons deixa baixar umas 23 imagens a cada 10 minutos.
- Precisa da placa de vídeo NVIDIA e do Windows (o leitor de texto das páginas é o dele).
- Um vídeo por vez: a montagem já usa a placa inteira.

As letras que vêm em `motor/fontes/` são livres (SIL OFL) e o detector de rostos é o YuNet, da OpenCV (MIT).

## Abertura dos Shorts (`abre`)

Todo Short da semana abre com o fato mais forte nos 3 primeiros segundos: corte seco e palavra gigante.

- No `semana.json`: `"abre": {"diz": "frase nova"}` ou `{"voz": [...]}` (trecho já gravado), com `"socos": [{"em": "palavras na voz", "texto": "LINHA|LINHA", "foto": "chave"}]`.
- `python motor/voz_semana.py videos/<slug>` mostra as frases sem voz e o custo; com `--gravar`, grava. Roda na nuvem, onde está a chave.
- **Voz do canal desde 30/12/2026:** a mesma voz no Eleven v4, com `"voice_tag": "[serious] "` e estabilidade 0,35 no `video.json` (escolha do Filipe). `python motor/regrava.py videos/<slug> ... --gravar` grava na nuvem tudo o que falta, longo e Shorts, conferindo saldo e teto antes. O som passa por `le_voz()` (`comum.py`) no longo e nos Shorts: todas as falas no mesmo volume, o acabamento aprovado e, no v4, um freio no "s" (`FREIO_S`), calibrado para ficar no nível da amostra que o Filipe aprovou. `"respiro": 0.2` no `video.json` dá 0,2 s a mais de silêncio depois de cada cena, porque o v4 fala mais rápido. Os Shorts usam `"ritmo": 1.0`.
- `motor/sotaque.py videos/<slug> 5 33`: regrava só as falas que saíram com sotaque de Portugal, em três versões; `5=B 33=A --usa` põe a escolhida no vídeo (fica em `voz_refaz`, no `video.json`).
- `python motor/semana.py videos/<slug> --final --teste` monta no PC com voz grátis, sem tocar nos arquivos finais.

## Tempo e tamanho

- O longo é desenhado em pedaços, três por vez, e gravado pela placa de vídeo. O do Martin Luther King (8 min 56 s) leva 4 min 22 s no PC do Filipe e fica com 549 MB; antes levava 10 minutos e ficava com 885 MB.
- Se só uma parte do filme muda, só os pedaços dela são desenhados de novo.
- `semana.py --final` guarda em `gravados.json` (pasta de trabalho) de que direção saiu cada Short e grava só os que mudaram. `--tudo` grava todos. `--marca` só anota que os vídeos atuais já valem.
- Se faltar memória na placa: `POPDOCS_JUNTOS=2`.

## Pasta para publicar

`python motor/publicar.py videos/<slug> "Nome" [link do vídeo longo]` junta o longo e os 7 Shorts, com capas e textos, em `PUBLICAR - <Nome>`, na pasta escrita em `~/.popdocs/pasta-de-publicar.txt` (as que já existem ao lado do repositório continuam lá). No mesmo disco os vídeos não ocupam espaço de novo. Com o link, rode de novo: só os textos mudam.

## Shorts escritos no próprio roteiro (`SEMANA`)
Nos dossiês novos, `S` fica vazio e os 7 Shorts vêm da lista `SEMANA` do `roteiro.py`.
O Short tem fala própria: `fala=[u('frase', 'começo da frase do longo'), ...]`. A primeira frase é o gancho. `u` conta com outras palavras o que o longo já diz e herda a fonte dele; fato novo usa `f(...)`; pergunta ou ponte, `f('...', T)`. Toda a fala é voz nova (cerca de 500 caracteres por Short).
O jeito antigo ainda funciona: `abre=f(...)` com pedaços da voz do longo (`voz=[('capítulo', primeira, última)]`).
Escrita: a primeira frase abre uma pergunta na cabeça de quem ouve, a resposta demora, e o melhor fica para o fim. Frase curta, no presente, em tom de conversa. Sem pedaço de aula, sem data que não ajude e sem começar com som de "s".
`motor.py videos/<slug> roteiro` gera o `semana.json` e avisa se um Short passar de 58 s ou ficar abaixo de 24 s.
As aberturas entram na checagem e no `fontes.py` como as outras frases. Modelo: `videos/jobim/roteiro.py`.
