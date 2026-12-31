# Algo deu errado

Comece por **Saúde do sistema**. Depois, veja o registro do trabalho: na Montagem, clique no trabalho que falhou.

| O que aparece | O que é | O que fazer |
|---|---|---|
| há frase sem fonte segura | um trecho citado não está na página, ou a fonte é a Wikipédia | corrija a fonte no `roteiro.py` |
| página que não abre sozinha | o site bloqueia programas | abra no navegador e confira você; é só aviso |
| há defeitos: corrija e rode de novo | a conferência das cenas achou erro grave | a linha com `!!` diz a cena e o motivo |
| a voz não diz "..." | o texto da chave em `fotos` não existe na fala | copie a palavra como está na fala |
| falta o semana.json | os Shorts ainda não foram criados | `motor.py ... roteiro` |
| planos fora de ordem | uma cena do `ajustes.json` entra antes da anterior | acerte a palavra em `q` |
| o ffmpeg falhou | disco cheio ou driver da placa | veja os discos na Saúde do sistema |
| CUDA out of memory | outro programa está usando a placa de vídeo | feche o jogo ou o outro programa e tente de novo |
| Erro 401 da ElevenLabs | chave errada | confira a chave na nuvem |
| imagem que não baixa | o Commons limita a umas 23 a cada 10 minutos | espere e prepare de novo |
| O Estúdio já está aberto | há uma janela preta do jeito antigo aberta | feche a janela preta e clique no ícone de novo |
| a janela do Estúdio não abre | falta o pywebview ou o WebView2 | use `estudio\ABRIR_ESTUDIO.bat`; o motivo está em `registros\servidor.txt`, na pasta de trabalho |
| música apagada na lista | ela ainda não foi baixada | `python motor\trilhas.py`; o Commons às vezes pede para esperar |
| a página fica vazia | o navegador guardou a versão velha | Ctrl + F5 |

## Refazer do zero sem perder nada
- **Um trecho estranho no longo:** apague `<dossiê>-mesa\pedacos\` e monte de novo.
- **Um Short estranho:** Montagem → Um Short → *Regravar mesmo sem mudança*.
- **Miniaturas erradas na Ilha:** apague `<dossiê>-estudio\`.
- **Arquivo escrito errado:** a versão anterior está em `videos\<dossiê>\historico\` ou no GitHub (`git log` e `git checkout`).

## Pedir ajuda a uma IA
Mande três coisas: o registro do trabalho, o nome do programa e o manual dele (aba Desenvolvedor → Programas). Com isso, qualquer IA de programação consegue consertar.
