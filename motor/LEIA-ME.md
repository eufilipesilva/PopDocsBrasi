# Motor de vídeos do PopDocsBrasil

Ferramenta que transforma um roteiro aprovado em vídeo pronto para o YouTube: narração, cenas, fotos, transições, música, legendas e thumbnail.

O fluxo completo do canal, da pesquisa à publicação, está no [`LEIA-ME.md`](../LEIA-ME.md) da raiz. Este arquivo é o manual técnico.

- **Estúdio local (no PC):** `python motor/estudio_local/servidor.py`, abre `http://localhost:8765`
- **Estúdio da nuvem (artifact):** https://claude.ai/artifact/3txeBgjugpph9zRvP5Xq2x (sincronizado por `studio.py`)
- **Motor (código):** esta pasta, `motor/`
- **Vídeos:** `videos/<slug>/`

## Arquivos do motor

| Arquivo | O que faz |
|---|---|
| `motor.py` | Comando principal: narração, tempos, desenho das cenas, clipes, transições, mixagem, legendas, thumbnail, prévias, cópia para celular, prévia de uma cena |
| `comum.py` | Peças usadas por todos: hash da narração em cache, leitura e gravação de JSON, chave da ElevenLabs, voz grátis de teste, busca de narração já gerada (no episódio e nos Shorts) |
| `shorts.py` | Shorts verticais a partir de um episódio (chamado por `motor.py ... shorts`) |
| `dinamico.py` | Estilo de Short "dinamico": cortes rápidos, fotos em tela cheia, artes verticais e texto palavra por palavra sincronizado com a fala (faster-whisper) |
| `verificar.py` | `motor.py ... verificar`: confere fotos, créditos, checagem, voz que falta e duração dos Shorts, sem renderizar nem gastar crédito |
| `align.py` | Plano de tempos: duração das cenas, revelação por frase, cortes das legendas |
| `clips.py` | Um clipe por cena (zoom lento nas fotos, vídeos de fundo, luz viva). Roda dentro da pasta de trabalho |
| `trans.py` | Transições entre cenas e legendas gravadas na imagem. Roda dentro da pasta de trabalho |
| `deftrans.py` | Transições padrão, nomes das transições, cores e paletas prontas |
| `templates/` | Páginas HTML que desenham as cenas (`frame.html`), as transições de espionagem (`spy.html`) e a thumbnail (`thumb.html`) |
| `shots.js`, `spyshots.js`, `png.js` | Tiram as fotos dessas páginas com o Chromium (Playwright) |
| `studio.py` | Converte a pasta do vídeo para o banco do Estúdio e de volta (usado pelo Estúdio local e pelo da nuvem) |
| `estudio.html`, `estudio_local/` | O Estúdio: a página, o servidor local, o adaptador e as prévias das transições |
| `baixar_imagens.py` | Baixa as fotos de `fotos-candidatas.json` para `img/` e preenche `fotos.json` |
| `previas_transicoes.py` | Refaz os vídeos curtos de prévia das transições com as cores de um vídeo |

## Fluxo de um vídeo novo

1. **Tema.** Filipe diz o tema no chat do projeto.
2. **Pesquisa e roteiro.** Claude pesquisa e escreve o dossiê num Claude Doc, com todas as fontes. Fatos confirmados ficam separados de alegações, sempre com visão internacional. Filipe aprova.
3. **Montagem.** Claude cria a pasta do vídeo e as cenas, busca fotos públicas e gera a narração, depois envia tudo ao Estúdio.
4. **Ajustes.** Filipe mexe no Estúdio: texto, narração, foto, transição, ordem das cenas, thumbnail.
5. **Renderização.** Filipe toca em "Marcar para renderizar" e escreve "renderiza" no chat. Claude importa o Estúdio e roda o motor. O resultado (vídeo, legendas, thumbnail) vai para `saidas/` e as prévias do Estúdio são atualizadas.
6. **Publicação.** Claude escreve o título, a descrição com capítulos e o comentário fixado com as fontes.

## Pasta de um vídeo

| Arquivo | O que é |
|---|---|
| `video.json` | Título, textos de abertura e encerramento, voz, música, cores, thumbnail |
| `scenes.json` | As cenas em ordem: tipo, texto na tela, narração (`n`), foto (`bg`) |
| `transitions.json` | Uma transição por passagem de cena (`kind`, `dur`, `params`) |
| `fotos.json` + `img/` | Catálogo de fotos e vídeos com legenda, crédito, licença, origem e cor (`modo`) |
| `audio/` | Narração em cache, nomeada pelo texto. Só gera de novo, e gasta crédito, quando o texto muda |
| `musica/` | Trilha (fonte pública ou licença livre, com crédito) |
| `saidas/` | Vídeo final, legendas `.srt`, thumbnail |
| `historico/` | Cópia dos arquivos antes de cada importação do Estúdio |

### Tipos de cena

| Tipo | Campos |
|---|---|
| `headline` | Manchete: `outlet`, `head`, `mark` (trecho grifado), `url` |
| `quote` | Citação: `q`, `who`, `src` |
| `fact` | Fato: `kicker`, `big`, `sub`, `src` |
| `title` | Abertura, sem narração: `dur` |
| `chapter` | Capítulo: `num`, `name` |
| `timeline` | Linha do tempo: `kicker`, `ev` (pares data e texto), `cur` |
| `name` | Personagem: `name`, `role`, `src` |
| `status` | Situação: `rows` (pares assunto e situação), `src` |
| `cols` | Comparação: `cols` (pares título e texto), `src` |
| `photo` | Foto em tela cheia: `bg`, `cap`, `date`, `credit` |
| `end` | Encerramento com créditos |
| `clip` | Trecho de vídeo com o som original (citação): `bg` (vídeo em img/), `vin` (segundo de início), `dur` (duração), `cap` (o que mostra), `credit` ("Reprodução: TV X · data"), `date`, `tag` (padrão CITAÇÃO · TRECHO ORIGINAL), `som` (false desliga o som), `vol` (volume, 1 = normal) |

Qualquer cena (menos `photo`) pode receber `bg` para ganhar uma foto de fundo escurecida, com legenda e crédito no canto.

**Vídeo no lugar da foto.** Um arquivo `img/<chave>.mp4` (ou `.webm`, `.mov`) funciona como uma foto: a cena usa o vídeo como fundo, sem som, e repete se ele for mais curto que a cena. No `fotos.json` a entrada leva `"tipo": "video"`. O campo `vin` da cena diz em que segundo do vídeo começar. Só use vídeos de domínio público, com licença livre ou seus (Wikimedia Commons tem muitos, em `.webm`).

**Citação com som (`clip`).** O vídeo aparece numa janela com moldura, etiqueta, legenda e crédito. O som do próprio vídeo entra na mixagem e a música de fundo vai a zero durante o trecho (com rampa de 0,6 s). A cena não leva narração. Base legal: Lei 9.610/98, art. 46, III (citação para crítica ou análise, trecho curto, com autor e origem). Na prática: 3 a 8 segundos por trecho, poucos por vídeo, sempre comentados pela narração. O YouTube pode reivindicar a monetização pelo Content ID mesmo assim.

**Cor de cada foto.** `fotos.json` → `modo`: `pb` preto e branco, `cor` colorida, `tom` duas cores, ou vazio para seguir a opção do vídeo (`cores.fotos`).

### Transições

| Clássicas | Espionagem | Computador e arquivos |
|---|---|---|
| `zoom` avanço com escurecimento | `redact` tarja preta (censura) | `glitch` falha digital |
| `dissolve` dissolver | `stamp` carimbo CONFIDENCIAL | `terminal` terminal de busca |
| `cut` corte seco | `cctv` câmera de vigilância com mira | `decrypt` descriptografando |
| `scan` linha de scanner | `shred` fragmentadora de papel | `search` busca no banco de dados |
| `paper` folha de papel | `pixel` pixelado (identidade protegida) | `enhance` ampliar e melhorar imagem |
| `flash` flash de câmera | `fingerprint` impressão digital | `static` sinal perdido (chuvisco) |
| `whip` chicote com desfoque |  | `vhs` fita VHS rebobinando |

Padrão: pasta ou terminal na entrada dos capítulos, scanner na saída, papel nas manchetes, flash nas fotos e avanço no resto. Os textos de cada transição (`params`) aparecem como campos no Estúdio; vazio usa o padrão.

Cuidado editorial: transições como impressão digital, escuta e radar sugerem investigação. Use só onde o roteiro sustenta a ideia e escreva textos neutros (por exemplo "PERFIL EM ANÁLISE", nunca "ESPIÃO CONFIRMADO" sem prova).

`python motor/previas_transicoes.py videos/<slug>` refaz os vídeos curtos de prévia (em `estudio_local/transicoes/`) com as cores do vídeo.

### Cores

`video.json` → `cores`: `fundo`, `texto`, `destaque` (faixas, linhas, carimbos, etiquetas), `papel` (manchetes e pastas) e `fotos` (`pb` preto e branco, `cor` cores originais, `tom` duas cores do fundo ao destaque). Valem para cenas, fotos, transições, legendas e thumbnail. O Estúdio tem 7 paletas prontas (Dossiê, Alerta vermelho, Arquivo sépia, Noite azul, Terminal verde, Ouro e preto, Cores originais). Mudar as cores refaz todas as cenas na próxima renderização, sem gastar narração.

## Comandos (para o Claude)

Rodar da raiz do repositório (no Windows, `python`; na nuvem, `python3`):

```bash
python motor/motor.py videos/<slug>                 # tudo: tts plan shots clips trans mix srt thumb previas
python motor/motor.py videos/<slug> trans mix       # só alguns passos
python motor/studio.py export videos/<slug> <pasta> [assets.json]   # gera lotes para o Estúdio da nuvem (ArtifactData batch)
python motor/studio.py import videos/<slug> <dump>                  # lê o Estúdio da nuvem (ArtifactData list com out_dir)
```

Cada passo só refaz as cenas que mudaram. Os arquivos pesados ficam na pasta temporária do sistema, em `popdocs-work/<slug>` (ou em `$POPDOCS_WORK`). Na nuvem essa pasta some quando o ambiente é reciclado, e aí a primeira renderização refaz tudo (cerca de 25 minutos para 12 minutos de vídeo).

A versão de teste (`--teste`) grava `saidas/<slug>-TESTE.mp4` e `saidas/<slug>-TESTE-legendas.srt`, sem mexer nos arquivos do vídeo final. Sem a chave da ElevenLabs (caso do PC), o motor para com uma mensagem clara quando falta narração nova.

Requisitos do ambiente: `ffmpeg`, Python com `opencv-python numpy soundfile`, Node com `playwright` (Chromium já instalado). Hosts liberados na rede: `api.elevenlabs.io`, `commons.wikimedia.org`, `upload.wikimedia.org`, `www.flickr.com`, `live.staticflickr.com`, `api.openverse.org` (busca de fotos livres; usar User-Agent honesto e nunca contornar bloqueios). A chave da ElevenLabs fica como segredo de rede do ambiente e nunca vai para o chat.

### Shorts (vídeos verticais de um episódio)

```bash
python motor/motor.py videos/<slug> shorts                  # todos os Shorts do episódio (shorts.json)
python motor/motor.py videos/<slug> shorts escrito --teste  # um Short, com voz grátis
```

- Os Shorts de cada episódio ficam em `videos/<slug>/shorts.json`: `[{nome, titulo, nota, cenas: [{cena, n}]}]`. `cena` é o número da cena do episódio como no Estúdio (o Short usa o desenho e a foto dela); `n` é a narração nova daquela parte (vazio = narração original da cena, sem custo). No Estúdio local, a aba **Shorts** edita esse arquivo e tem os botões de renderizar.
- Estilo **dinamico** (`"estilo": "dinamico"` no shorts.json; no Estúdio, campo Estilo): campos extras `fotos` por parte (ids do fotos.json, "card" ou artes `{tipo: fato|data|citacao, ...}`), `destaques`, `gigantes` e `corte`. Em `fotos`, `{"foto": id, "recorte": [x0,y0,x1,y1], "foco": [x,y], "negativo": true}` preenche a tela com uma foto deitada (só `foto` é obrigatório). Cada parte aceita `pre` e `post`, a pausa em segundos antes e depois da fala. Esses campos são escritos no shorts.json à mão ou pelo Claude; o Estúdio os preserva ao salvar (antes de 22/12/2026 ele os apagava). As fotos podem ser jpg, png, webp ou vídeo (usa um quadro).
- Estilo **gancho** (`shorts gancho`, ou "+ Short do gancho" no Estúdio): as cenas antes da cena de título, com a narração original palavra por palavra, fechando na cena de título com a frase falada "O dossiê completo está no canal. Me conta o que você achou." (`CHAMADA` em shorts.py) e o cartão final. Só a chamada precisa de voz nova, e é a mesma em todo episódio. CVV na nota quando a abertura fala de suicídio.
- Estilo **escrito**, formato aprovado pelo Filipe (26/11/2026): resumo escrito novo, cerca de 600 caracteres, só fatos do roteiro checado, final que chama para o dossiê completo e pede comentário. Morte por suicídio fica fora; se a hipótese aparecer, CVV na nota do cartão final.
- Estilo **dinamico** (19/12/2026, `motor/dinamico.py`): mesmos campos do escrito, com `"estilo": "dinamico"`. Cortes de ~1,8 s (`corte`), fotos em tela cheia com zoom e "soco" de entrada, clarão na troca de parte, texto palavra por palavra no instante em que é dito (a palavra falada cresce um pouco), `destaques` em amarelo e `gigantes` (palavra sozinha, enorme, com tremor e clarão). Em cada cena, `fotos` lista as imagens na ordem (ids do fotos.json ou `"card"` para o quadro da cena). O tempo das palavras vem do faster-whisper (no PC, grátis, `pip install faster-whisper`) casado com o texto; sem ele, é estimado. Exemplo: Short `dinamico` do Kellogg.
- Cada Short vira `videos/<slug>/shorts/<nome>/` só com textos e narração nova (`"base": "../.."` no video.json: fotos, música e narração já gerada vêm do episódio; `"legendas": false`: sem legenda pequena). A narração nova é gerada na nuvem (o PC não tem a chave) e chega por git.
- Saída: `videos/<slug>/saidas/shorts/<slug>-<nome>[-TESTE]-vertical.mp4` (1080x1920, cabeçalho, legenda grande, cartão final do dossiê completo). Se passar de 60 s, o cartão entra sobre os últimos 4 s (`FIM=<segundos>` força outro valor).

### Estúdio: banco de dados

- `videos/<slug>`: configurações do vídeo, `cores`, `render.requested`, `thumbUrl`
- `videos/<slug>/scenes/<id>`: `order`, `t`, `n`, `bg`, `f` (campos da tela), `trans` (para a próxima cena), `thumb`, `start`, `len`, `dirty`, `deleted`
- `videos/<slug>/fotos/<chave>`: `cap`, `credit`, `license`, `source`, `thumb`, `modo`, `tipo` (`foto` ou `video`); arquivos enviados pelo Filipe têm `origin: upload` e `asset` (baixar com Artifact read + `path` = asset id e salvar em `img/<chave>.jpg`, ou `img/<chave>.mp4` quando `tipo` é `video`; `studio.py import` lista o caminho certo)
- `config/studio`: `previews` (URL do vídeo curto de cada transição)

## Regras do canal

- Roteiro: checar tudo. Toda afirmação tem fonte, alegação é marcada como alegação e a visão é internacional.
- Imagens: só domínio público, licenças livres (CC0, CC BY, CC BY-SA) ou fotos do Filipe, sempre com crédito na tela e na descrição.
- Música: fonte pública ou licença livre, com crédito no encerramento e na descrição.
- Voz dos vídeos novos: ElevenLabs, a do Diesel (`UNBIyLbtFB9k7FKW8wJv`; até 22/12/2026 era a Leonardo, `4XmhZ74tBbUVCXIYNMMo`), definida em `voice_id` no video.json. Trocar a voz de um episódio já gravado gasta a narração inteira de novo. Modelo `eleven_multilingual_v2`.
- Estilo visual: preto e branco, Oswald + IBM Plex Mono, ar de dossiê.


## Estúdio 2 (novembro de 2026)

O Estúdio foi refeito a partir das lições do Diesel e do vídeo da NVIDIA. As seções ficam na barra lateral:

- **Cenas.** Linha do tempo clicável com capítulos e trechos de música, busca e filtros (alteradas, sem foto, sem voz), player do áudio de cada cena e setas do teclado para andar entre cenas. O enquadramento da foto é feito na tela: clique no ponto que deve ficar visível e escolha "Preencher a tela" ou "Foto inteira". Marque "Só nesta cena" para não mudar as outras cenas que usam a mesma foto.
- **Mídia.** Galeria com filtros (em cena, sem uso, vídeos, sem crédito) e edição de legenda, crédito, licença, cor e enquadramento.
- **Música.** Trechos de música por cena (`musicas` no `video.json`), com a lista dos arquivos da pasta `musica/` e o volume.
- **Estilo.** Paletas lado a lado, modelos de transição aplicados a todas as cenas ("Documentário", "Sóbrio", "Dossiê tecnológico"), textos fixos e thumbnail.
- **Publicar.** Lista de pendências (checagem frase a frase, narração ainda sem áudio e quantos créditos vai gastar, fotos sem crédito, vídeo desatualizado), texto do YouTube, capítulos com os tempos e os três modos de renderização.

Modos de renderização (também pela linha de comando):

- `python motor/motor.py videos/<slug> --teste`: versão de teste com voz sintética grátis (pacote `edge-tts`), sem gastar créditos. Sai como `saidas/<slug>-TESTE.mp4` e usa pasta de trabalho e cache de voz próprios (`audio-teste/`, fora do Git). A voz de teste é `pt-BR-AntonioNeural`; troque com `"voz_teste"` no `video.json`.
- `python motor/motor.py videos/<slug>`: vídeo final, com a voz da ElevenLabs.
- `python motor/motor.py videos/<slug> celular`: cópia leve em 540p do vídeo final, `saidas/<slug>-celular.mp4`.

Mudar os créditos finais ou o título agora refaz só a cena de encerramento ou de abertura, e não o vídeo inteiro. Na primeira renderização depois desta atualização, todas as cenas são refeitas uma vez, porque a chave do cache mudou.

A checagem do roteiro fica em `"checagem": {"url": "...", "ok": true}` no `video.json`. O Estúdio avisa antes de gerar a voz se ela não estiver marcada como conferida.


## Ritmo (lições do vídeo de referência sobre o Diesel)

O estudo está em `pesquisa/referencias/fatos-mecanicos-diesel.md`. O que virou recurso:

- **Várias fotos na mesma cena.** No Estúdio, em Cenas → Fundo → "Mais fotos nesta cena". No `scenes.json` é o campo `"bgs": ["chave2", "chave3"]`. As fotos se revezam em partes iguais, com passagem suave, e cada uma mostra a própria legenda e o próprio crédito (da galeria).
- **Aviso de ritmo.** O topo mostra de quanto em quanto tempo a imagem troca. Cenas em que a mesma imagem passa de 9 segundos ganham o selo "parada", aparecem no filtro "Paradas", na linha do tempo e nas pendências de Publicar. A referência troca a cada 5,6 s.
- **Zoom no detalhe.** Em Fundo, marque "Zoom no detalhe" e clique no ponto. No `scenes.json`: `"zoom": "detalhe", "zp": [x, y]` (0 a 1, na tela).
- **Ambiente.** Em Estilo: luz viva (a luz oscila como num projetor antigo) sobre fotos e vídeos de fundo, ou nenhum. No `video.json`: `"ambiente": "luz"`. Grão de filme e poeira foram retirados (o grão dobrava o arquivo; a poeira ficava artificial).
- **Prévia de uma cena.** Em Cenas, "Ver prévia desta cena" monta só aquela cena em menos de um minuto, em 540p, com a voz que já existir (final em cache, senão a de teste, senão muda). Sem transições, legendas nem música, e sem gastar créditos. Linha de comando: `python motor/motor.py videos/<slug> cena 12`.
- **Circuito.** A primeira tela mostra as cinco etapas do vídeo (pesquisa, apuração, imagens e vídeos, edição, publicação), o que falta em cada uma e em qual o vídeo está.
- **Apuração.** Lista cada frase da narração com fonte, links, trecho original, situação e a caixa "Conferido". Fica em `videos/<slug>/checagem.json`. A frase é casada pelo texto: se a narração de uma cena muda, a frase volta para "sem checagem". Enquanto houver frase por conferir, Publicar avisa antes de gerar a voz.
- A velocidade da narração (acelerar o áudio gravado) foi retirada: deixava a voz robótica.
- **Gancho.** Lista de conferência dos dois primeiros minutos em Publicar (`"gancho"` no `video.json`).
- **Volume.** A narração agora sai em -14 LUFS, o padrão do YouTube (`"lufs"` no `video.json` muda isso).

Não entrou: imagem gerada por IA. O canal usa só material real com fonte, que é o que a referência não tem.
