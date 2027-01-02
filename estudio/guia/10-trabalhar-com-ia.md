# Trabalhar com IA

O Estúdio não depende de uma IA específica. Tudo o que ela precisa saber está nas **fichas**: a tarefa, o passo a passo, as regras do canal, um exemplo aprovado e o formato da resposta.

## Sem ligar nada
1. Aba IA, escolha a ficha e o dossiê.
2. *Copiar o pedido* e cole no site da sua IA.
3. Cole a resposta de volta e clique em *Guardar*.
4. Se a ficha gera um arquivo, *Aplicar* confere e escreve no dossiê. O arquivo anterior fica guardado em `historico\`.

## Com uma IA ligada
Na aba IA, em *Ligações*, escolha o tipo e escreva o modelo e a chave.

| Tipo | Serve para |
|---|---|
| Copiar e colar | qualquer IA com site |
| Endereço compatível | OpenAI, Gemini, DeepSeek, Mistral e as que rodam neste computador (Ollama em `http://localhost:11434/v1`, LM Studio em `http://localhost:1234/v1`) |
| Claude | a API da Anthropic |

A chave fica em `.popdocs\ia-executora.txt` e `ia-revisora.txt`, na sua pasta de usuário. Ela não aparece na tela nem vai para o GitHub.

## A equipe de duas IAs
- **Executora:** faz a tarefa.
- **Revisora:** recebe a tarefa e a entrega da outra, e só procura erro.

Quando a revisora responde *CORRIGIR*, o próximo pedido da executora já leva a crítica junto. Funciona melhor com duas marcas diferentes, porque uma costuma ver o erro que a outra não vê.

## O que a IA não faz
Ela não publica, não gasta crédito de voz e não apaga nada. Um roteiro só é aplicado se tiver apenas textos e listas: qualquer comando que mexa no computador é recusado.

## Trocar de IA sem susto
Antes de confiar numa IA nova, dê a ela a ficha *Escrever o roteiro* de um dossiê já aprovado e compare. Olhe primeiro se ela inventou fonte: abra três links ao acaso.

## Mudar as fichas
São arquivos de texto em `estudio\ia\`. As regras do canal, que entram em todos os pedidos, estão em `_regras.md`.
