# Pente fino no PopDocsBrasil (22/12/2026)

Três frentes: o motor de criação, a linguagem dos roteiros e o marketing (com captação de público novo). A identidade do canal ficou como está: dossiê sem rosto, voz Leonardo, tom sóbrio, "Este é o dossiê de…", fato separado de alegação, fontes no comentário fixado.

**Como ler:** os números do canal vêm das análises anteriores ([mesa de 03/12](2026-12-03-mesa-de-especialistas.md), [pesquisa de 04/12](2026-12-04-pesquisa-de-demanda.md), [temas de 16/12](2026-12-16-temas-em-alta.md)) e do dado do Short do Ponzi que você colou em 20/12. A amostra continua muito pequena. Tudo que não sai direto de um dado ou de uma fonte está marcado **[Inferência]**.

---

## 1. Motor de criação: o que eu corrigi

Tudo testado no PC, sem gastar crédito. Nada foi commitado ainda.

| # | Problema | O que acontecia | Correção |
|---|---|---|---|
| 1 | **O Estúdio apagava a configuração dos Shorts dinâmicos** | A aba Shorts salva sozinha a cada mudança e antes de renderizar. O servidor só guardava nome, título, nota e texto, e só aceitava os estilos "escrito" e "gancho". Bastava abrir os Shorts do Kellogg no Estúdio e mexer em qualquer coisa (ou clicar em Renderizar) para o "apesar" e o "dinamico" perderem o estilo, as fotos de cada parte, as artes verticais e as palavras em destaque. O Short sairia no formato antigo. | O servidor agora guarda todos os campos. Testei salvando os 5 Shorts do Kellogg pelo Estúdio: o arquivo ficou idêntico. A aba Shorts ganhou um campo **Estilo** (escrito, dinâmico ou gancho). |
| 2 | **Short dinâmico só abria fotos .jpg** | O Diesel tem 7 vídeos (.mp4) no acervo e o Kellogg tem 1 (.webm). Um Short dinâmico do Diesel que usasse uma cena com vídeo de fundo parava com erro. | Agora aceita jpg, png, webp e vídeo (usa um quadro do vídeo). |
| 3 | **Versão de teste do Short dinâmico com o tempo errado** | Depois que o Short final existe, o teste (voz grátis) usava os tempos da voz final para posicionar os cortes. Como as duas vozes têm ritmo diferente, as fotos trocavam fora da hora. | Cada render usa os próprios tempos. |
| 4 | **Shorts estragavam o cache do episódio no disco F:** | Com `POPDOCS_WORK=F:\popdocs-work\<ep>` (como manda o LEIA-ME), o episódio e todos os Shorts dele usavam a mesma pasta de trabalho. Um Short sobrescrevia os quadros do episódio, e o próximo render do episódio refazia tudo (cerca de 30 min). | Cada Short usa a pasta vizinha `F:\popdocs-work\<ep>-<nome>`, que é onde as pastas dos Shorts já estão hoje. O cache atual é aproveitado. |
| 5 | **Comando novo: `verificar`** | Não havia como saber, antes de renderizar ou publicar, se faltava algo. | `python motor\motor.py videos\<ep> verificar` lista: foto usada que não está em img/, foto sem crédito ou licença, frase da narração que não está na checagem (texto mudou depois da checagem), frase marcada "Precisa corrigir", frases sem "Conferido", narração sem voz (em caracteres, que são créditos), Short longo e o número interno do arquivo fora do cabeçalho do texto do YouTube. Não renderiza nada. |
| 6 | Guia de criação do canal desatualizado | `canal/CRIAR-CANAL.md` mandava marcar "Sim" no campo de IA do YouTube, ao contrário do que foi decidido em 20/12. | Corrigido para "Não", com o motivo e o [link da regra do YouTube](https://support.google.com/youtube/answer/14328491). |

Também atualizei o `LEIA-ME.md` e o `motor/LEIA-ME.md` com o comando novo, o estilo dinâmico e a pasta dos Shorts.

### O que o `verificar` encontrou hoje

| Episódio | Resultado |
|---|---|
| Kellogg | tudo certo; o Short "apesar" tem cerca de 71 s (você já aprovou passar de 60 s) |
| Ponzi | as 99 frases da checagem estão sem "Conferido" no arquivo, embora o episódio já tenha sido publicado. [Inferência] A conferência pode ter sido feita fora do Estúdio; vale marcar para o registro ficar certo |
| Habsburgo, SL-1 | checagem inteira sem "Conferido" (123 e 125 frases) |
| Kopenhagen | 88 de 90 frases sem "Conferido"; falta a voz de 42 cenas (5.682 caracteres) e a do Short gancho (407) |
| Eastman | 150 frases sem "Conferido" |
| Diesel, Jensen | sem checagem.json (são de antes da planilha) |

Nenhum episódio tem foto sem crédito ou sem licença.

### Ideias para o motor que deixei para depois

- O texto dos Shorts (cabeçalho, legenda, cartão final) usa fontes baixadas do Google Fonts na hora do render. [Inferência] Se a internet cair durante o render, a fonte troca sem aviso. Guardar as fontes Oswald e IBM Plex Mono dentro do motor resolve.
- O `verificar` ainda não lê a checagem própria de um Short (como `shorts/apesar/checagem.json`).
- O gancho automático fecha com a chamada antiga ("O dossiê completo está no canal. Me conta o que você achou."). Ver a seção 2.4.

---

## 2. Linguagem

Li as aberturas dos 7 episódios com roteiro e os Shorts do Kellogg. Nenhuma mudança foi feita em roteiro: vídeo publicado não pode ser trocado e narração nova custa crédito. O que segue vale para os próximos (Jobim, Xica, Machado e os outros que já têm pesquisa).

### 2.1 Abrir pelo fato do título, não pela data

As aberturas se dividem em dois grupos:

- **Abrem pela data e pelo lugar:** Diesel ("Noite de vinte e nove de setembro de mil novecentos e treze…"), Eastman ("Rochester, Nova York. Segunda-feira…"), SL-1 ("Três de janeiro de 1961, nove e um da noite…") e Habsburgo ("Em primeiro de novembro de 1700…").
- **Abrem pelo fato estranho:** Kellogg ("Existe uma lenda…"), Ponzi ("quinze milhões de dólares em oito meses") e Kopenhagen ("uma família vendeu a empresa que levava o seu sobrenome").

Os dados que temos apontam na mesma direção, com amostra pequena: o longo do Diesel teve 21,84% de duração média ([mesa de 03/12](2026-12-03-mesa-de-especialistas.md)), e o Short do Ponzi, que abre com ano e lugar antes do gancho, teve 21,43% de "continuaram assistindo" (dado de 20/12). [Inferência] A data na primeira frase é a parte que menos prende quem ainda não decidiu ficar.

**Regra proposta:** a primeira frase falada é o fato mais estranho que a fonte confirma, de preferência o mesmo do título. Data e lugar entram na segunda ou terceira frase. Exemplo com o próprio SL-1, só com o que já está no roteiro: começar por "Numa das salas, encontram três marmitas sobre uma mesa" e depois dizer quando e onde.

### 2.2 Uma ideia por frase na abertura

A frase de nome do SL-1 tem 160 caracteres e duas ressalvas: "Os três homens que, ao que tudo indica, trouxeram aquelas marmitas estavam no prédio de um reator nuclear, dois deles sobre o topo do reator ou muito perto." As ressalvas são necessárias (é o que a fonte permite dizer), mas cabem em duas frases curtas. Nos primeiros 30 segundos, cada frase com uma ideia só.

### 2.3 Anos em algarismo nos Shorts

O Short dinâmico pinta de amarelo os anos escritos em algarismo (1920, 1941). Os roteiros antigos escrevem o ano por extenso ("mil novecentos e treze"), e aí o destaque não acontece. Os roteiros recentes já usam algarismo (Ponzi, Habsburgo, SL-1 e o Short "apesar" estão assim, e o Ponzi e o "apesar" já foram publicados com essa voz). Manter algarismo daqui para a frente.

### 2.4 A chamada final dos Shorts

Você aprovou e publicou a chamada do "apesar" em 20/12: "Quer saber o resto da história? O dossiê completo, O médico de branco, está no canal PopDocsBrasil. Se inscreve e ativa o sininho…". O estilo gancho automático ainda usa a frase antiga. Duas opções:

- a) cada Short com a chamada que diz o nome do episódio (cerca de 190 caracteres de voz nova por episódio);
- b) uma versão sem o nome do episódio, gravada uma vez e usada em todos (custo de voz uma vez só).

É escolha sua; não mexi no motor para isso.

### 2.5 O que não muda

"Este é o dossiê de…" no fim da abertura, a voz sóbria, o fato separado da alegação ("Segundo o jornalista Gary Taubes…"), a ressalva quando a fonte não confirma, e nenhum detalhe que a fonte não traga.

---

## 3. Marketing e captação

### 3.1 Títulos

A melhor hipótese da mesa de 03/12 continua valendo: título com **o nome da pessoa e um fato concreto e enigmático**, sem "Dossiê" no começo ([mesa de 03/12](2026-12-03-mesa-de-especialistas.md)). Nos títulos já escritos para os episódios que faltam publicar:

- **SL-1:** a opção 1 ("Três marmitas na mesa: o acidente do reator SL-1") não diz "nuclear". Na pesquisa de 04/12, o vídeo "O acidente nuclear mais macabro da história dos Estados Unidos" fez 320 mil views num canal de 3,89 mil inscritos ([pesquisa de 04/12](2026-12-04-pesquisa-de-demanda.md), seção 6). [Inferência] Pôr "acidente nuclear" no título ajuda quem procura o tema a achar o vídeo. Exemplo, só com fatos do roteiro: "Três marmitas na mesa: o primeiro acidente nuclear fatal num reator dos EUA".
- **Habsburgo:** a opção 1 ("645 anos de coroa: como os Habsburgo perderam o trono") segue o padrão "como perdeu tudo", que a pesquisa de 04/12 viu dar certo em "Como a dinastia MAIS PODEROSA da Europa perdeu tudo" (196 mil views).
- **Kopenhagen:** a opção 2 ("Vendida em 1996, comprada pela Nestlé em 2023…") é a mais concreta. Na pesquisa de 04/12, um vídeo sobre a família ("A FAMÍLIA KOPENHAGEN VENDEU A MARCA... E VOLTOU COM OUTRO CHOCOLATE") fez 256 mil views.

**Teste A/B de título e capa:** o YouTube Studio deixa testar até três títulos, três capas ou três pares no mesmo vídeo, e escolhe o que der mais tempo de exibição ([ajuda do YouTube](https://support.google.com/youtube/answer/16391400)). Não funciona em Shorts ([ajuda do YouTube](https://support.google.com/youtube/answer/13861714)). Como cada texto do YouTube já traz 3 opções de título, dá para usar o teste em todo longo novo, em vez de escolher no chute.

### 3.2 Shorts

- **Duração:** o YouTube aceita Shorts de até 3 minutos, em vídeo vertical ou quadrado ([ajuda do YouTube](https://support.google.com/youtube/answer/15424877)). O limite de 60 s do motor é escolha nossa, não regra. O "apesar" tem 71 s e você já aprovou. A mesma página diz que Short com mais de 1 minuto e reclamação de direito autoral ativa é bloqueado; as nossas músicas são de domínio público, então isso não nos atinge.
- **Ligar cada Short ao longo:** o recurso "Vídeo relacionado" põe um link clicável no Short ([ajuda do YouTube](https://support.google.com/youtube/answer/14075157)). Já está na lista "Na hora de postar" de cada texto de Short. Vale conferir nos Shorts antigos (Diesel, Kodak, Kellogg, Ponzi).
- **Gancho primeiro:** os Shorts "gancho" de Habsburgo e SL-1 herdam a abertura do episódio, que começa pela data (seção 2.1). [Inferência] Pelo dado do Ponzi, eles devem ter o mesmo problema de entrada. Uma saída barata: uma frase nova de gancho no começo (cerca de 120 caracteres de voz) e o resto com a narração que já existe.
- **Estilo dinâmico como padrão:** ele já tem as artes verticais próprias e não reaproveita quadros do longo, como você pediu em 19/12. O Estúdio agora deixa escolher esse estilo.

### 3.3 Temas e calendário

A lista final de 16/12 é Xica da Silva, Machado de Assis e Tom Jobim ([temas de 16/12](2026-12-16-temas-em-alta.md)). Datas que já estão nessa análise:

| Tema | Data | Quando publicar [Inferência] |
|---|---|---|
| Tom Jobim | centenário em 25/01/2027 | alguns dias antes, por volta de 20/01 |
| Xica da Silva | desfile do Salgueiro em 08/02/2027 | por volta de 01/02 |
| Machado de Assis | sem data | quando der |

Hoje é 22/12. Para o Jobim sair por volta de 20/01, o roteiro precisa ficar pronto no começo de janeiro, para dar tempo de você conferir a checagem antes da voz. As pastas de Jobim, Xica, Machado, Darcy, Pixinguinha e Sócrates já têm `pesquisa.md`, mas ainda não têm roteiro.

Dois ângulos que a pesquisa de 04/12 encontrou e ainda não usamos muito: **estrangeiro com ligação com o Brasil** (o Ponzi usou) e **família que perdeu tudo** (o Habsburgo e o Kopenhagen usam).

### 3.4 Medição

O que ainda falta, e que todas as análises pediram: **fontes de tráfego e curva de retenção** de cada vídeo (Studio > Análises > vídeo > Alcance e Engajamento). Com isso dá para saber se os Shorts levam gente ao longo. A regra de ler cada vídeo aos 7 e aos 28 dias, usando views intencionais vindas de impressões, continua de pé ([mesa de 03/12](2026-12-03-mesa-de-especialistas.md), seção 4E).

---

## 4. Decisões que são suas

1. Chamada final do gancho: com o nome do episódio, ou uma só para todos (seção 2.4).
2. Pôr uma frase de gancho nova nos Shorts de Habsburgo e SL-1, que custa voz (seção 3.2).
3. Usar o teste A/B de título no próximo longo (seção 3.1).
4. Commitar e enviar as correções do motor para o GitHub.
