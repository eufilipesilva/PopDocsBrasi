# PopDocsBrasil: como um vídeo é feito, do tema ao YouTube

Este é o mapa do projeto. Ele diz em que ordem as coisas acontecem, que arquivo cada etapa produz e qual ferramenta usar. Os detalhes técnicos de cada ferramenta estão em [`motor/LEIA-ME.md`](motor/LEIA-ME.md), e a instalação no computador em [`motor/INSTALAR.md`](motor/INSTALAR.md).

> **Motor oficial desde 26/12/2026:** `motor/produz.py` (vídeo longo) e `motor/semana.py` (7 Shorts), explicados em [`motor/FILME.md`](motor/FILME.md). Nas etapas 6 a 8 abaixo, os comandos `motor.py`, `tudo`, `shorts` e `capas` são do motor antigo, guardado em [`motor/aposentado/`](motor/aposentado/LEIA-ME.md), e só valem para dossiês sem `roteiro.py`.

## Quem faz o quê

- **Filipe** escolhe o tema, aprova o roteiro, confere a checagem frase a frase, mexe no Estúdio e publica no YouTube.
- **Claude na nuvem** pesquisa, escreve o roteiro e a checagem e gera a narração da ElevenLabs (a chave fica lá, como segredo do ambiente).
- **Claude no PC** (pasta `C:\Users\Filipe Pereira\Claude Pasta`) renderiza os vídeos e Shorts, roda o Estúdio local e faz os testes com Blender. O PC **não tem a chave** da ElevenLabs: quando falta narração nova, ela é gerada na nuvem e chega por `git pull`.
- **GitHub** (este repositório) é o ponto de encontro entre os dois. Antes de trabalhar, `git pull`. Ao terminar, commit e `git push` (no PC, só depois de o Filipe aprovar o envio).

## O fluxo, etapa por etapa

| # | Etapa | O que sai | Onde fica | Ferramenta |
|---|---|---|---|---|
| 1 | Pesquisa | Dossiê com todas as fontes, fatos separados de alegações | `videos/<ep>/pesquisa.md` | Claude (pesquisa na web) |
| 2 | Roteiro | Um arquivo só, com cada frase, a fonte dela, os Shorts, as capas e os textos do YouTube. Dele saem cenas, checagem e planilha | `videos/<ep>/roteiro.py` | `motor.py ... novo` e `motor.py ... roteiro` |
| 3 | Imagens | Fotos e vídeos livres, com crédito e licença | `videos/<ep>/img/`, `fotos.json`, `fotos-candidatas.json` | `motor/baixar_imagens.py` |
| 4 | Checagem | Uma linha por frase da narração: fonte, link no trecho, trecho original, situação, caixa "Conferido" | `videos/<ep>/checagem.json` (o Estúdio mostra na seção Apuração) | Claude escreve, Filipe confere |
| 5 | Voz | Narração da ElevenLabs, voz do Diesel (`UNBIyLbtFB9k7FKW8wJv`), uma vez por texto | `videos/<ep>/audio/<hash>.mp3` | `motor.py ... tts` (na nuvem) |
| 6 | Montagem e ajustes | Ordem, fotos, enquadramento, transições, cores, música, thumbnail | `scenes.json`, `transitions.json`, `video.json` (cópia anterior em `historico/`) | Estúdio local |
| 7 | Render | Vídeo 1080p, legendas `.srt`, thumbnail | `videos/<ep>/saidas/` | `motor.py` (no PC) |
| 8 | Shorts | Verticais 1080x1920 tirados do episódio | `videos/<ep>/shorts.json`, `shorts/<nome>/`, `saidas/shorts/` | `motor.py ... shorts` |
| 9 | Publicação | Pasta com vídeos, capas e textos prontos para colar, página de revisão no celular e textos do YouTube (capítulos, créditos e fontes entram sozinhos) | `Claude Pasta\PUBLICAR - <Nome>\`, `videos/<ep>/youtube-<ep>.txt` e `-shorts.txt` | `motor.py ... entrega`; Filipe publica |
| 10 | TikTok e Instagram | Legenda, capa e lista de conferência de cada Short; perfil do canal nas duas redes | `videos/<ep>/redes.json`, `canal/redes.json`, guia em `canal/REDES-SOCIAIS.md` | Estúdio local, aba Redes; Filipe posta |

### Regras que valem em todas as etapas

- **Só o que a fonte diz.** Nenhum detalhe inventado (lugar, cômodo, gesto, fala, causa). Inferência aparece marcada como inferência.
- **A checagem vem antes da voz.** A voz gasta créditos, então só é gerada depois que o Filipe confere a planilha. O Estúdio avisa em Publicar quando ainda há frase sem conferir. Se a narração de uma cena muda, as frases dela voltam para "sem checagem".
- **Imagens e música** só de domínio público, licença livre ou do próprio canal, com crédito em `fotos.json` e na descrição.
- **Narração custa dinheiro.** Só mude o texto `n` de uma cena quando for preciso. Orçamento do canal: R$200 por mês.
- **O número do arquivo** ("Arquivo Nº 004") é de uso interno e nunca aparece no vídeo, na thumbnail, no título ou na descrição.

## Comandos do dia a dia (no PC)

**Estúdio novo (dossiês com `roteiro.py`):** ícone **Estúdio PopDocs** na área de trabalho (`python estudio\programa.py instala` cria). Se não abrir, dois cliques em `estudio\ABRIR_ESTUDIO.bat`: a mesma coisa no navegador, em `http://localhost:8780`. O guia completo está dentro dele, na aba Desenvolvedor, e em `estudio/guia/`.

Estúdio dos dossiês antigos (abre `http://localhost:8765` no navegador):

```powershell
python motor\estudio_local\servidor.py
```

Ou dois cliques em `motor\iniciar-estudio.bat`. Os botões do Estúdio rodam os mesmos comandos abaixo.

| Para | Comando |
|---|---|
| Conferir antes de renderizar ou publicar (fotos sem crédito, frase fora da checagem, voz que falta, Short longo); não gasta nada | `python motor\motor.py videos\<ep> verificar` |
| **Tudo de uma vez, com a voz já gerada: confere, vídeo longo, Shorts, capas e pasta de publicação** | `python motor\motor.py videos\<ep> tudo` |
| Começar um dossiê novo | `python motor\motor.py videos\<ep> novo "Nome" "TÍTULO"` |
| Depois de mudar o `roteiro.py` | `python motor\motor.py videos\<ep> roteiro` |
| Só refazer textos, pasta de publicação e página | `python motor\motor.py videos\<ep> entrega` |
| Só o vídeo longo | `python motor\motor.py videos\<ep>` |
| Versão de teste com voz grátis, sem gastar crédito | `python motor\motor.py videos\<ep> --teste` |
| Prévia rápida de uma cena (número como no Estúdio) | `python motor\motor.py videos\<ep> cena 12` |
| Cópia leve 540p para o celular | `python motor\motor.py videos\<ep> celular` |
| Todos os Shorts do episódio | `python motor\motor.py videos\<ep> shorts` |
| Um Short só (ex.: o do gancho) | `python motor\motor.py videos\<ep> shorts gancho` |
| Capas verticais dos Shorts (campo "capa" no shorts.json) | `python motor\motor.py videos\<ep> capas` |
| Baixar as fotos candidatas | `python motor\baixar_imagens.py <ep>` |

Se o disco C estiver cheio, mande os arquivos pesados para o F: antes de renderizar: `$env:POPDOCS_WORK = "F:\popdocs-work\<ep>"`. Os Shorts desse episódio usam a pasta vizinha (`F:\popdocs-work\<ep>-<nome>`), sem mexer no cache do episódio.

Só as cenas que mudaram são refeitas. Se faltar narração nova e o PC não tiver a chave, o motor para com uma mensagem dizendo para fazer a versão de teste ou pedir a voz na nuvem.

## Mapa das pastas

```
popdocsbrasi/                 (este repositório)
  LEIA-ME.md                  este mapa
  CLAUDE.md                   regras curtas para o Claude
  estudio/                    o Estúdio novo: página, fila de montagem, guia e fichas para a IA
  motor/                      o programa: motor, Shorts, Estúdio local, modelos das cenas
    LEIA-ME.md                manual técnico (tipos de cena, transições, cores, Shorts, banco do Estúdio)
    INSTALAR.md               instalação no Windows e no Mac
  videos/<ep>/                um episódio por pasta 
    video.json scenes.json transitions.json fotos.json checagem.json shorts.json
    pesquisa.md roteiro-com-videos.md narracao-por-capitulo.txt youtube-<ep>.txt
    img/ musica/ audio/       fotos, trilha e narração final (vão para o Git)
    audio-teste/ arquivo-videos/ historico/ previas/ saidas/*.mp4   ficam só no PC
    shorts/<nome>/            cada Short: só textos e narração nova; o resto vem do episódio
  videos/_referencias/        material de estudo (vídeo de referência sobre o Diesel); fica fora do Git
  pesquisa/                   estudos gerais (tendências, referências de ritmo)
  canal/                      criação do canal: passo a passo, banner, foto de perfil
  resumos-ganchos-episodios.md resumo e gancho de cada episódio
```

### Pastas de trabalho fora do repositório (em `Claude Pasta\`)

Estas pastas são rascunhos e testes do PC. Não vão para o GitHub e nenhuma ferramenta do motor depende delas.

| Pasta | O que tem |
|---|---|
| `_blender-teste\` | Teste de cenas especiais no Blender (abertura, linha do tempo) com material do Eastman. O script `cenas_eastman.py` usa este caminho fixo. |
| `_checagem\` | Scripts de checagem dos episódios antigos (os novos usam o `roteiro.py`). `_checagem\kellogg\montar.py` gera o `checagem.json` do episódio e a planilha com links que abrem no trecho |
| `_rascunhos\` | Rascunhos e testes já usados: cópias do banco do Estúdio da nuvem e das miniaturas (`_estudio-dump`, `_estudio-thumbs`), quadros do Eastman (`_eastman`), páginas de entrega no celular (`_paginas`), prévias de paletas e trilhas (`_paletas`, `_trilhas`, `_trilhas2`) e capturas de conferência do Diesel (`*.jpg`) |

As outras pastas (`guerra-fps`, `sobradinho-gta`, `videos_hiper`, `video_mixamo`) são de outros projetos.
