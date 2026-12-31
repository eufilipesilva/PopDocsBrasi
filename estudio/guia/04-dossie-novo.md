# Fazer um dossiê novo

A receita inteira. Onde aparece `<dossiê>`, use um nome curto, sem espaço e sem acento.

## Pelo Estúdio
1. **Painel → Novo dossiê.** Escreva o nome da pessoa e o título. O Estúdio cria a pasta.
2. **IA → Pesquisar.** Copie o pedido, cole na sua IA e cole a resposta de volta. Se houver IA ligada, é só clicar em *Mandar para a IA*.
3. **IA → Escrever o roteiro.** Depois da resposta, clique em *Aplicar*: o Estúdio confere o arquivo e gera as falas.
4. **IA → Checar frase por frase,** com a IA revisora.
5. **Roteiro.** Leia, aprove ou peça mudança.
6. **Voz.** Na tela Roteiro, copie o pedido de gravação e cole no projeto da nuvem. Quando ela terminar, faça o `git pull`.
7. **IA → Escolher as imagens.** Aplique a resposta.
8. **Montagem → Preparar as cenas.** Depois, veja tudo na Ilha de edição.
9. **Montagem → A semana toda.**
10. **Publicar.**

## Pela linha de comando
Abra o terminal na pasta do projeto. `python` é o do ambiente: `"F:\Projeto IA\.venv_omni\Scripts\python.exe" -X utf8`.

```
python motor\motor.py videos\<dossiê> novo "Nome da pessoa" "TÍTULO DO VÍDEO"
   (escreva videos\<dossiê>\roteiro.py)
python motor\motor.py videos\<dossiê> roteiro        gera falas, planilha e Shorts
python motor\motor.py videos\<dossiê> verificar      o que falta, do mais grave ao mais leve
python motor\fontes.py videos\<dossiê>               abre cada link e procura o trecho
   (voz, na nuvem)
python motor\regrava.py videos\<dossiê>              mostra o custo
python motor\regrava.py videos\<dossiê> --gravar     grava o que falta
   (escreva videos\<dossiê>\imagens.json)
python motor\produz.py videos\<dossiê>               prepara e confere
python motor\semana.py videos\<dossiê>               confere os Shorts
python motor\produz.py videos\<dossiê> --final       vídeo longo
python motor\semana.py videos\<dossiê> --final       7 Shorts
python motor\publicar.py videos\<dossiê> "Nome"      pasta pronta
```

## Medidas de um dossiê aprovado
| | |
|---|---|
| Palavras no longo | 1.150 a 1.350, cerca de 9 minutos |
| Capítulos | 5 ou 6, todos em forma de pergunta |
| Caracteres por Short | 450 a 520, cerca de 40 segundos |
| Imagens | 25 a 40, nenhuma mais de 3 vezes |
| Voz | cerca de 11.000 caracteres por dossiê, com os Shorts |
