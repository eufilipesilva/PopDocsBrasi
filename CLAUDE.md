# PopDocsBrasil

Canal de documentários no YouTube, estilo dossiê, sem rosto. Um vídeo por semana. Narração da ElevenLabs com a voz do vídeo do Diesel (`UNBIyLbtFB9k7FKW8wJv`) em todo vídeo e Short novo, por decisão do Filipe em 22/12/2026. Desde 30/12/2026, no modelo Eleven v4, versão expressiva (`motor/regrava.py`). Os episódios Eastman, Kellogg, Ponzi, Habsburgo, SL-1 e Jensen foram gravados com a voz Leonardo (`4XmhZ74tBbUVCXIYNMMo`).

- O fluxo completo (pesquisa → roteiro → checagem → voz → render → Short → publicação) e o mapa das pastas estão em `LEIA-ME.md`.
- **Motor oficial desde 26/12/2026: `produz.py` (vídeo longo) e `semana.py` (7 Shorts), com o manual em `motor/FILME.md`.** O antigo foi aposentado (zip em `motor/aposentado/`): não usar `motor.py ... tudo`, `shorts` nem `capas` em dossiê com `roteiro.py`.
- O motor e o Estúdio estão em `motor/`. O manual das peças comuns está em `motor/LEIA-ME.md`, e a instalação em `motor/INSTALAR.md`.
- Cada vídeo tem uma pasta em `videos/<slug>/` (cenas, fotos, transições, cores, narração em cache, saídas).
- Dossiê novo: `motor.py videos/<slug> novo "Nome" "TÍTULO"`, escrever só `videos/<slug>/roteiro.py`, `... roteiro`, `... verificar`, voz (na nuvem). Depois `imagens.json`, `produz.py videos/<slug>`, a prancha aprovada, `produz.py videos/<slug> --final`, `semana.json` e `semana.py videos/<slug> --final`. O que é gerado nunca se edita à mão. Modelo pronto: `videos/raoni/roteiro.py`.
- Os dossiês antigos sem `roteiro.py` (Diesel, Eastman, Kellogg, Habsburgo, Ponzi, SL-1, Jensen, Kopenhagen) ainda são desenhados pelo `motor.py`. Estúdio deles: `python motor/estudio_local/servidor.py`.
- **Estúdio novo desde 31/12/2026: `estudio/` (ícone "Estúdio PopDocs" na área de trabalho, criado por `estudio/programa.py instala`; plano B: `estudio/ABRIR_ESTUDIO.bat`, página em `http://localhost:8780`).** Serve para todo dossiê com `roteiro.py`: painel, roteiro, ilha de edição (com editor de cenas: imagem, enquadramento, GC, datas, trocas de tela; as mudanças do Filipe ficam em `ajustes.json`, `semana.json` e `imagens.json` e não podem ser sobrescritas), arte (capa, música, cores e letra: ficam no `video.json`), montagem com fila e modo jogo, publicar, IA e desenvolvedor. O passo a passo de cada tarefa de IA está em `estudio/ia/` e o guia técnico em `estudio/guia/`: ao mudar o motor, atualizar o guia correspondente. O que o Filipe marca na tela fica em `videos/<slug>/estudio.json`: ler antes de mexer no dossiê.
- **Só o que mudou é gravado de novo.** O longo reaproveita os pedaços iguais; o `semana.py --final` grava só os Shorts que mudaram (`--tudo` força, `--marca` diz que os vídeos atuais já valem). As pastas PUBLICAR novas vão para o endereço em `~/.popdocs/pasta-de-publicar.txt`.

- **O visual padrão do canal não muda** (preto, creme, dourado, Oswald, as duas músicas de Satie): vídeo novo sempre nasce com ele. Só em vídeo **especial**, a pedido do Filipe, a IA propõe junto com o roteiro um kit de cores (`motor/kits.json`), a letra dos títulos (`motor/letras.json`), as músicas (`motor/trilhas.json`) e a capa. Ele aprova ou muda na tela Arte. Nada é escolhido sem ele.

## Regras

- Roteiro: checar tudo. Cada fato precisa de fonte confiável, e alegações sem prova aparecem como alegações.
- Roteiro: só escrever o que a fonte diz. Nada de detalhe inventado ou inferido (cômodo, gesto, diálogo, causa) sem fonte; se for inferência, marcar como tal. Entregar com planilha de checagem frase a frase (fonte e link por frase).
- **Confronto (pedido do Filipe em 31/12/2026, depois do erro da escola no Machado):** a planilha prova que a frase tem fonte; não prova que a fonte está completa nem que a frase não exagerou. Por isso, antes da voz, toda frase, capa, título e descrição é comparada com outra fonte por quem não escreveu o roteiro. Frase forte ("nunca", "sem", "não teve", "primeiro", "único"), capa e título pedem duas fontes que não copiem uma da outra; sem isso, usar as palavras da fonte ou atribuir ("segundo a biógrafa"). Quando as fontes discordam, contar que discordam. Registrar com `motor/confronto.py videos/<slug> --ok "quem e com quê"`. Sem isso, a gravação da voz e a pasta de publicar param. `--mesmo-assim` só com ordem do Filipe. Frase mudada volta a precisar de confronto, inclusive Short reescrito depois.
- A planilha de checagem vem antes de gerar a voz e tem, por frase: o link da fonte (abrindo no trecho, quando der), o trecho original que sustenta a frase, a situação (Confirmado, Atribuído à fonte, Hipótese, Interpretação, Texto autoral, Precisa corrigir) e uma caixa "Conferido" para o Filipe. Modelo: Eastman, https://claude.ai/artifact/VpxHMjydddSVpVm21k6YGQ
- A checagem é sempre entregue num documento online que o Filipe possa alterar (Claude Sheet, com "Conferido" e "Sua correção"), nunca só como arquivo. Antes da voz, ler a planilha e passar as correções dele para o roteiro. Modelo: Raoni, https://claude.ai/artifact/BkX6HQKT9t9oBQjgLZAQYq
- Em relatórios e resumos para o Filipe, toda afirmação leva o link da fonte, conferido antes de enviar.
- Imagens e vídeos só de domínio público, licença livre ou do próprio canal, sempre com crédito e licença em `fotos.json`.
- A chave da ElevenLabs fica só em `~/.popdocs/elevenlabs.txt`. Nunca pedir, mostrar ou copiar a chave.
- Narração gasta créditos: só mudar o texto `n` de uma cena quando for preciso.
- Orçamento do canal: R$200 por mês.
- Nenhum efeito nos capítulos do vídeo longo. Todo Short abre com a capa. Toda foto de época diferente da narrada leva o ano na tela, sempre como "FOTO DE 1964": o ano sozinho parece a data do fato narrado. Nos Shorts, nunca cortar a pausa pela hora aproximada da palavra: o fim dos anos falados ("1967") sumia; o corte é no maior silêncio entre as duas palavras, `inteira()` em `motor/semana.py`.
- Infográficos (`motor/graficos.py`, pedidos com `@` no `semana.json`): simples e chapados, creme e dourado, sem rosto nem cenário; só os bonecos levam um ou dois elementos coloridos. O que está escrito na tela nunca repete a legenda.
- Entrega sempre completa: vídeo, capa, título, descrição, tags e comentário com as fontes, para o longo e para cada Short.
- Nunca começar um vídeo ou Short com som de "s": a voz sai com chiado.
- A narração é sempre com sotaque do Brasil. Dossiê novo já nasce pedindo esse sotaque (`voice_tag` e `voice_lang` no `video.json`, versão B, escolhida pelo Filipe em 31/12/2026). Fala que sair com sotaque de Portugal se regrava sozinha, sem mexer nas outras: `motor/sotaque.py videos/<slug> <cenas> --gravar` (na nuvem, três versões), o Filipe escolhe, e `--usa` põe no vídeo. Nunca mudar a voz do dossiê inteiro no `video.json` para isso: obrigaria a pagar todas as falas de novo.
- Nome que não pode aparecer sozinho (ex.: "cacique Raoni") vai em `SEMPRE` no roteiro.py; fato que pode mudar até a publicação vai em `RECONFERIR`.
- O número do arquivo (ex.: "Arquivo Nº 004") é só de uso interno: nunca aparece no vídeo, na thumbnail, no título ou na descrição.

## Sincronização

- Este repositório no GitHub é a fonte comum entre o Claude na nuvem e o Claude Code no computador. Antes de trabalhar, `git pull`; ao terminar, commit e `git push`.
- Os vídeos finais (`saidas/*.mp4`), o histórico e a chave não vão para o Git (ver `.gitignore`).
