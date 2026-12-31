"""Tim Maia: O DISCO QUE ELE QUIS APAGAR. Tudo que se escreve à mão fica aqui (ver motor/dossie.py). Depois de mudar: motor.py videos/timmaia roteiro
Risco jurídico: sem música, letra, capa de disco ou voz imitada. Disputa de herdeiros fica fora."""
from dossie import *

NOME = 'Tim Maia'
LINK = ''
SEMPRE = {}
RECONFERIR = []
F = {
 'MEON': ('Estadão Conteúdo, no Meon, os discos da fase Racional no streaming (31/3/2019)', 'https://www.meon.com.br/noticias/meon/esporte/brasil-mundo/tres-discos-da-fase-racional-de-tim-maia-e-outro-inedito-entram-na-era-streaming'),
 'ROLL': ('Rolling Stone Brasil, a estreia da Jovem Guarda', 'https://rollingstone.com.br/noticia/influenciado-pela-beatlemania-programa-ijovem-guardai-completa-50-anos/'),
 'BBC': ('Tom Cardoso, BBC News Brasil, no Correio Braziliense (3/4/2025)', 'https://www.correiobraziliense.com.br/mundo/2025/04/7100802-tim-maia-racional-por-que-cantor-fez-de-tudo-para-que-disco-sumisse-do-mapa.html'),
 'ESH': ('Lucas Brêda, Folhapress, no ES Hoje, como Tim Maia fez os discos da fase Racional (7/2025)', 'https://eshoje.com.br/entretenimento/2025/07/como-tim-maia-fez-os-discos-da-fase-racional-que-ele-criou-ha-50-anos-e-tentou-enterrar/'),
 'BRJ': ('Brazil Journal, o legado e a lacuna de Tim Maia (2024)', 'https://braziljournal.com/o-legado-e-a-lacuna-de-tim-maia-26-anos-depois'),
 'CRAVO': ('Dicionário Cravo Albin da Música Popular Brasileira: Tim Maia', 'https://dicionariompb.com.br/artista/tim-maia/'),
 'NOVA': ('Novabrasil, o último show de Tim Maia', 'https://novabrasilfm.com.br/notas-musicais/brasilidade/o-ultimo-show-de-tim-maia-o-sindico-do-brasil/'),
 'EBIO': ('eBiografia, Tim Maia', 'https://www.ebiografia.com/tim_maia/'),
}

# ---------------------------------------------------------------- roteiro do longo
R = [
 # abertura
 (dict(t='photo', bg='tim_1972', cap='Tim Maia', date='1972'),
  [f('Tim Maia lançou dois discos e passou o resto da vida tentando sumir com eles.', C, 'BBC MEON', 'MEON: "Um terceiro projeto, chamado Racional 3, gravado também em 1976, só seria lançado 35 anos depois". BBC: "fez com que Tim Maia fizesse de tudo para que os dois álbuns caíssem no esquecimento"; "Já Tim passou a renegar, até o fim da vida".', acha='caíssem no esquecimento'),
   f('Na época, ele largou a bebida, jogou fora a geladeira e ficou à espera de um disco voador.', C, 'BBC', 'BBC: "o cantor parou de beber, fumar"; "Jogou fora fogão, geladeira"; "O Tim vivia olhando para o céu procurando discos voadores".', acha='olhando para o céu procurando discos voadores')]),
 (dict(t='photo', bg='vinil', cap='', date=''),
  [f('O disco voador não veio. E os discos que ele quis apagar viraram um tesouro.', C, 'BBC', 'BBC: "o cantor percebeu que os discos voadores jamais pousariam em Nova Iguaçu"; "os LPs chegaram a ser vendidos por fortunas em sebos".', acha='vendidos por fortunas em sebos')]),
 (dict(t='name', name='TIM MAIA', role='Cantor e compositor · 1942-1998', src='Brazil Journal', bg='tim_1970'),
  [f('Este é o dossiê de Tim Maia.', T)]),
 (dict(t='title', dur=6, bg='tijuca'), []),

 # 1
 cap('01', 'Quem foi Tim Maia?', 'tijuca'),
 (dict(t='photo', bg='tijuca', cap='Tijuca, no Rio de Janeiro', date=''),
  [f('Tim Maia era Sebastião Rodrigues Maia, nascido na Tijuca, no Rio, em 28 de setembro de 1942.', C, 'BRJ', 'BRJ: "Sebastião Rodrigues Maia nasceu no dia 28 de setembro de 1942 na Tijuca, zona norte do Rio".', acha='nasceu no dia 28 de setembro de 1942'),
   f('Veio de uma família enorme. Quando criança, ajudava em casa entregando marmita.', C, 'EBIO', 'EBIO: "quando criança, ajudava a família entregando marmitas".', 'O número de irmãos varia de 12 a 19 conforme a fonte.', acha='ajudava a família entregando marmitas')]),
 (dict(t='fact', kicker='UM GRUPO DE BAIRRO', big='THE SPUTNIKS', sub='1957, com Roberto Carlos', src='Brazil Journal; Dicionário Cravo Albin', bg='roberto_1960'),
  [f('Em 1957, montou um grupo vocal com o nome do satélite russo: os Sputniks.', C, 'BRJ', 'BRJ: "formou, em 1957, o grupo vocal The Sputniks".', 'O Sputnik foi lançado em outubro de 1957.', acha='o grupo vocal The Sputniks'),
   f('Um dos integrantes era um rapaz chamado Roberto Carlos.', C, 'BRJ', 'BRJ: "que tinha em seus integrantes um certo Roberto Carlos".', acha='um certo Roberto Carlos')]),

 (dict(t='photo', bg='bateria', cap='', date=''),
  [f('Cantou no coral da igreja aos oito anos. Aos 14, já tocava bateria num conjunto do bairro, os Tijucanos do Ritmo.', C, 'EBIO CRAVO', 'EBIO: "Com oito anos cantava no coral da Igreja". CRAVO: "aos 14 anos de idade, integrando, como baterista, o grupo Os Tijucanos do Ritmo".', acha='Com oito anos cantava no coral da Igreja')]),

 # 2
 cap('02', 'O que ele foi buscar nos Estados Unidos?', 'tarrytown'),
 (dict(t='photo', bg='tarrytown', cap='Tarrytown, perto de Nova York', date=''),
  [f('Em 1959, foi tentar a sorte nos Estados Unidos. Parou em Tarrytown, uma cidadezinha perto de Nova York, e viveu de bicos.', C, 'BRJ EBIO', 'BRJ: "Foi morar em Tarrytown, uma cidadezinha nos arredores de Nova York. Ali viveu de pequenos bicos". EBIO: "Em 1959, foi tentar a sorte nos Estados Unidos".', acha='uma cidadezinha nos arredores de Nova York'),
   f('Ninguém conseguia falar o nome dele. Virou Jim.', C, 'BRJ', 'BRJ: "conhecido na cidade como "Jim" porque ninguém sabia pronunciar Sebastião".', acha='porque ninguém sabia pronunciar Sebastião')]),
 (dict(t='photo', bg='igreja_eua', cap='', date=''),
  [f('Um colega contou que, aos sábados, ele ia a uma igreja da cidade. Foi lá que aprendeu o jeito de cantar dos negros americanos.', A, 'BRJ', 'BRJ: "Jim costumava passar os sábados numa igreja da cidade, onde aprendeu o canto dos negros americanos".', 'Quem conta é Roger Bruno, colega dele no grupo The Ideals.', acha='costumava passar os sábados numa igreja da cidade'),
   f('Entrou num grupo, os Ideals, e gravou a primeira música.', C, 'BRJ', 'BRJ: "vocalista do grupo The Ideals"; "gravou seu primeiro single".', acha='gravou seu primeiro single'),
   f('Mas também se meteu em confusão. Foi preso e, em 1964, deportado.', C, 'EBIO BRJ', 'EBIO: "Passou seis meses na prisão e em 1964 foi deportado do país". BRJ: "acabou deportado por se envolver num roubo".', acha='em 1964 foi deportado do país')]),
 (dict(t='fact', kicker='NA BAGAGEM', big='SOUL MUSIC', sub='a música negra americana', src='Brazil Journal, 2024', bg='tim_1970'),
  [f('Voltou sem fama, mas com um som na cabeça: a soul music, a música negra americana.', I, 'BRJ', 'BRJ: "Tim, contudo, foi o sujeito que trouxe o know-how"; "foi Tim quem formatou a soul music para o público brasileiro".', acha='quem formatou a soul music para o público brasileiro')]),

 # 3
 cap('03', 'Como ele virou o rei da soul music brasileira?', 'tim_1970'),
 (dict(t='photo', bg='jovem_guarda', cap='', date=''),
  [f('No Brasil, os velhos amigos da Tijuca logo viraram astros da televisão. Tim dizia que foi esnobado por Roberto e Erasmo Carlos. Muita gente contesta.', A, 'BRJ ROLL', 'ROLL: "estreou no dia 22 de agosto de 1965". BRJ: "Tim Maia disse ter sido esnobado – versão que muitos contestam – por Roberto e Erasmo Carlos, parceiros dos tempos da Tijuca".', acha='versão que muitos contestam'),
   f('Aos poucos, as portas abriram. Roberto gravou uma música dele. E ele foi convidado para um dueto com Elis Regina.', C, 'BRJ CRAVO', 'BRJ: "colaborou em discos de Roberto (a canção Não Vou Ficar )". CRAVO: "foi convidado para gravar, em dueto com Elis Regina".', acha='colaborou em discos de Roberto')]),
 (dict(t='fact', kicker='O PRIMEIRO LP', big='24 SEMANAS', sub='nas paradas do Rio, em 1970', src='Dicionário Cravo Albin', bg='tim_1970'),
  [f('Em 1970 saiu o primeiro LP. Ficou 24 semanas nas paradas do Rio.', C, 'CRAVO', 'CRAVO: "O disco esteve durante 24 semanas nas paradas de sucesso cariocas".', acha='durante 24 semanas nas paradas de sucesso cariocas'),
   f('Ele misturava soul com samba, forró e baião.', C, 'BRJ', 'BRJ: "havia elementos de samba, forró, baião e bossa nova".', acha='havia elementos de samba, forró, baião e bossa nova')]),
 (dict(t='photo', bg='tim_1972', cap='Tim Maia', date='1972'),
  [f('Até 1974, foi um sucesso atrás do outro. Também era o auge dos excessos: muita bebida e muita droga.', C, 'BBC', 'BBC: "Em 1974, Tim estava no auge da carreira musical"; "Tim também estava bebendo e cheirando cocaína como nunca".', 'Uma frase só, sem nome de substância na voz.', acha='estava no auge da carreira musical')]),

 (dict(t='fact', kicker='ANTES DO PRÓPRIO DISCO', big='O DISCO DE OUTRO', sub='considerado o primeiro disco de soul do Brasil', src='Brazil Journal, 2024', bg='estudio'),
  [f('Antes de lançar o próprio LP, ele tinha produzido o disco de outro cantor, Eduardo Araújo. Há quem o considere o primeiro disco de soul brasileiro.', A, 'BRJ', 'BRJ: "que o cantor lançou em 1968 com produção do próprio Tim, é o primeiro disco de soul music brasileira".', 'A Rolling Stone data o disco de junho de 1969; o ano fica fora da voz.', acha='é o primeiro disco de soul music brasileira')]),

 # 4
 cap('04', 'Por que Tim Maia largou tudo?', 'disco_voador'),
 (dict(t='photo', bg='livro', cap='', date=''),
  [f('No segundo semestre de 1974, segundo uma das versões, Tim foi à casa de um amigo, o compositor Tibério Gaspar. O amigo foi tomar banho. Em cima da mesa, havia um livro.', C, 'ESH', 'ESH: "No segundo semestre de 1974, o compositor Tibério Gaspar recebeu Tim Maia na sua casa"; "pediu que ele o esperasse no quarto enquanto tomava banho"; "em cima da mesa".', acha='pediu que ele o esperasse no quarto'),
   f('Era "Universo em Desencanto", o livro da Cultura Racional, um grupo que dizia que os seres humanos vieram de outro planeta.', C, 'ESH', 'ESH: "avistou o livro “Universo em Desencanto”"; "criou o culto baseado na ideia de que os humanos não são deste planeta".', acha='os humanos não são deste planeta')]),
 (dict(t='status', kicker='O QUE MUDOU NA VIDA DELE', rows=[['Bebida e cigarro', 'Largou'], ['Roupa', 'Só branca'], ['Fogão e geladeira', 'Jogou fora']], src='BBC News Brasil, 2025', bg='disco_voador'),
  [f('Tim se converteu. Parou de beber, de fumar e de usar drogas. Só se vestia de branco.', C, 'ESH', 'ESH: "parou de beber, fumar, usar drogas e comer carne vermelha"; "passou a usar somente roupas brancas".', acha='passou a usar somente roupas brancas'),
   f('Desfez-se do fogão, da geladeira e até do carpete da sala.', A, 'BBC', 'BBC: "Jogou fora fogão, geladeira e até o carpete da sala".', 'Relato do músico Serginho Trombone.', acha='Jogou fora fogão, geladeira e até o carpete da sala'),
   f('Só a cama enorme escapou. Dormir no chão já era demais.', C, 'BBC', 'BBC: "Tim só não jogou fora a cama king size . Dormir no chão já seria demais".', acha='Dormir no chão já seria demais')]),
 (dict(t='quote', q='A gente comprava o livro, botava debaixo do braço, mas era só para mostrar a ele.', who='Paulinho Trompete, músico da banda', src='Folhapress, no ES Hoje, 2025', bg='banda'),
  [f('A banda foi junto. Ou fingiu que foi.', C, 'ESH', 'ESH: "Uma parte da trupe aderiu à cultura Racional".', acha='Uma parte da trupe aderiu à cultura Racional'),
   f('Um dos músicos contou que carregava o livro debaixo do braço só para Tim ver. Na saída, guardava o livro e tirava o branco.', C, 'ESH', 'ESH: "mas era só para mostrar a ele. Saía de lá e tirava o branco, botava o livro de lado".', acha='Saía de lá e tirava o branco')]),

 (dict(t='photo', bg='disco_voador', cap='', date=''),
  [f('Salvação? O guitarrista Paulinho Guitarra diz que não. Para ele, foi por causa dos extraterrestres. Os dois adoravam o assunto.', A, 'ESH', 'ESH: "eles se conectaram à seita por causa dos extraterrestres"; "Adorava esses assuntos de Ovni".', acha='por causa dos extraterrestres'),
   f('Foram conhecer o líder do grupo, Manoel Jacintho Coelho, e saíram quase às seis da manhã, carregados de livros, camisetas e adesivos.', A, 'ESH', 'ESH: "Ficamos conversando com Manoel, saímos quase 6h da manhã carregando um monte de livros, camisetas, adesivos".', acha='saímos quase 6h da manhã')]),

 # 5
 cap('05', 'O que tinha no disco Racional?', 'estudio'),
 (dict(t='photo', bg='estudio', cap='', date=''),
  [f('Tim estava gravando um disco novo. O instrumental já estava pronto. Ele apagou as letras e cantou outras, sobre o livro.', C, 'ESH', 'ESH: "toda a parte instrumental dos álbuns dessa fase foi gravada meses antes de Tim Maia aderir à seita, com outras letras"; "As letras originais foram todas apagadas".', acha='foi gravada meses antes de Tim Maia aderir à seita'),
   f('Sem cigarro e sem noitada, a voz nunca tinha soado tão limpa.', C, 'ESH', 'ESH: "a voz de Tim Maia nesta fase soam límpidas como nunca".', acha='soam límpidas como nunca'),
   f('A gravadora ouviu aquilo e dispensou o cantor.', C, 'ESH', 'ESH: "os executivos dispensaram o cantor, que pagou pelas fitas".', acha='os executivos dispensaram o cantor')]),
 (dict(t='fact', kicker='A GRAVADORA DELE', big='SEROMA', sub='SEbastião ROdrigues MAia', src='BBC News Brasil, 2025', bg='vinil'),
  [f('Tim comprou as fitas e abriu a própria gravadora: Seroma. É o começo de cada nome dele. Sebastião, Rodrigues, Maia.', C, 'BBC ESH', 'BBC: "Tim não desistiu e fundou a própria gravadora, a Seroma — abreviação de seu nome, Sebastião Rodrigues Maia". ESH: "que pagou pelas fitas e fundou seu selo próprio".', acha='abreviação de seu nome'),
   f('Ele e os músicos levavam os discos às lojas com as próprias mãos.', C, 'BBC', 'BBC: "com a ajuda dos músicos de sua banda, passou a entregar pessoalmente os discos nas grandes lojas".', acha='passou a entregar pessoalmente os discos'),
   f('Quase ninguém comprou. As rádios quase não tocavam, e os shows sumiram.', C, 'ESH', 'ESH: "a falta de shows, dado o fracasso de vendas dos discos"; "As rádios não tocavam".', acha='dado o fracasso de vendas dos discos')]),

 (dict(t='photo', bg='estudio', cap='', date=''),
  [f('Teve até truque. Só uma música quase não falava do grupo. Era essa que ele mostrava aos chefes, para continuar usando o estúdio caro.', A, 'ESH', 'ESH: "ele mostrava essa canção como exemplo do que estaria gravando. Assim, poderia continuar usando os estúdios caros sem ter que pagar".', acha='continuar usando os estúdios caros')]),

 # 6
 cap('06', 'O que ele fez quando o disco voador não veio?', 'janela'),
 (dict(t='photo', bg='janela', cap='', date=''),
  [f('O tempo passou, e o disco voador não pousou. A paciência acabou.', C, 'BBC', 'BBC: "o cantor percebeu que os discos voadores jamais pousariam".', 'A data varia: fim de 1976 (BBC) ou 25/9/1975 (biografia de Nelson Motta, citada pelo Observador). Fica fora da voz.', acha='os discos voadores jamais pousariam'),
   f('Segundo o músico Serginho Trombone, Tim foi até a sede do grupo e gritou da janela: cadê o disco voador?', A, 'BBC', 'BBC: "Ele gritava: \'Cadê o disco voador? Cadê o disco voador?\'", recordou Serginho Trombone".', acha='Cadê o disco voador?')]),
 (dict(t='cols', kicker='DUAS VERSÕES DA JANELA', cols=[['Na biografia', 'Ele estava nu'], ['Quem estava lá', 'Estava vestido']], src='Folhapress, no ES Hoje, 2025', bg='janela'),
  [f('Existe outra janela famosa. O livro de Nelson Motta conta que Tim apareceu nu, gritando que tudo era uma farsa.', A, 'ESH', 'ESH: "Nelson Motta afirma na biografia sobre Tim Maia, “Vale Tudo”, que o cantor surgiu pelado na janela".', acha='que o cantor surgiu pelado na janela'),
   f('O guitarrista Paulinho Guitarra estava no apartamento e desmente. Tim gritou, sim. Mas estava vestido. Tinha gente da família dele lá.', A, 'ESH', 'ESH: "Mas ele estava vestido. Não estava nu. Até porque tinha gente da família dele lá".', acha='tinha gente da família dele lá')]),
 (dict(t='cols', kicker='E OS INSTRUMENTOS BRANCOS?', cols=[['Serginho Trombone', 'Pintamos todos'], ['Paulinho Guitarra', 'Só alguns amplificadores']], src='BBC News Brasil e Folhapress, 2025', bg='banda'),
  [f('Outra lenda: a banda teria pintado todos os instrumentos de branco. Serginho Trombone jurava que sim.', A, 'BBC', 'BBC: "Pintamos todos os instrumentos de branco, até a bateria".', acha='Pintamos todos os instrumentos de branco'),
   f('Paulinho diz que não: ninguém vai pintar um trombone, porque estraga. Foram só uns amplificadores e um órgão.', A, 'ESH', 'ESH: "Ninguém vai pintar um trombone, porque vai estragar o instrumento"; "Só pintamos alguns amplificadores antigos e um órgão Hammond".', acha='Ninguém vai pintar um trombone')]),

 (dict(t='photo', bg='jackson_pandeiro', cap='Jackson do Pandeiro', date=''),
  [f('Tim tentou tirar outro famoso de lá: Jackson do Pandeiro, um gigante da música nordestina.', C, 'BBC', 'BBC: "O cantor tentou convencer outro famoso fiel a também pular fora"; "o paraibano Jackson do Pandeiro".', acha='outro famoso fiel a também pular fora'),
   f('Jackson não quis. Para ele, aquilo fazia sentido. Ao todo, gravou quatro músicas sobre o grupo.', C, 'BBC', 'BBC: "não quis saber dos apelos de Tim"; "Jackson gravaria quatro músicas em homenagem".', acha='não quis saber dos apelos de Tim')]),

 # 7
 cap('07', 'Por que ele quis apagar o disco?', 'vinil'),
 (dict(t='quote', q='Deixa isso para lá, Marisa Monte!', who='Tim Maia, segundo a cantora', src='BBC News Brasil, 2025', bg='tim_1987'),
  [f('Tim não quis mais ouvir falar daqueles discos. Desfez-se de tudo que lembrasse a fase.', C, 'ESH', 'ESH: "fez questão de se desfazer de todos os vestígios desse período, incluindo os discos".', acha='desfazer de todos os vestígios desse período'),
   f('Vinte anos depois, Marisa Monte pediu para gravar uma das músicas. Ele insistiu tanto para ela esquecer que ela desistiu.', A, 'BBC', 'BBC: "faixa que Marisa Monte queria incluir no álbum Barulhinho Bom, de 1996. Mas Tim Maia insistiu tanto que a cantora desistiu da ideia".', acha='insistiu tanto que a cantora desistiu da ideia')]),
 (dict(t='photo', bg='vinil', cap='', date=''),
  [f('Quanto mais ele escondia, mais o disco valia. Colecionadores pagavam fortunas pelos poucos que sobraram.', C, 'BBC', 'BBC: "cultuados por colecionadores e fãs de música, no Brasil e no exterior, os LPs chegaram a ser vendidos por fortunas em sebos"; "pagaram caro pelos raríssimos LPs".', acha='pagaram caro pelos raríssimos LPs'),
   f('O disco inspirou até o nome do maior grupo de rap do país: os Racionais.', C, 'ESH', 'ESH: "Inspirou o nome do maior grupo de rap do país, os Racionais MCs".', acha='Inspirou o nome do maior grupo de rap do país')]),
 (dict(t='fact', kicker='O DISCO VOLTA ÀS LOJAS', big='2006', sub='o volume 1, refeito a partir de uma cópia', src='Dicionário Cravo Albin', bg='estudio'),
  [f('Em 2006, o primeiro dos dois voltou às lojas, em CD. Tiveram de restaurar o som a partir de uma cópia: as fitas originais estavam perdidas.', C, 'CRAVO', 'CRAVO: "recebeu edição oficial em CD pela Trama, com tratamentos de restauração em estúdio a partir de uma cópia, uma vez que as fitas máster foram perdidas".', acha='uma vez que as fitas máster foram perdidas')]),

 # 8
 cap('08', 'Como foi o último show de Tim Maia?', 'teatro_niteroi'),
 (dict(t='photo', bg='tim_1987', cap='Tim Maia', date='1987'),
  [f('Depois da fase Racional, ele voltou às pistas e às paradas. E também às confusões: faltava a shows e brigava pelo som.', C, 'BRJ EBIO', 'BRJ: "seus cancelamentos em cima da hora viraram folclore"; "Em 1983, se reinventou como intérprete romântico". EBIO: "Tim faltava aos shows e entrevistas e se queixava do sistema de som".', acha='viraram folclore'),
   f('Jorge Ben Jor o chamou de síndico do Brasil numa música. E ele já tinha sido síndico mesmo, num prédio da Barra da Tijuca.', C, 'NOVA', 'NOVA: "O apelido surgiu graças à canção W/Brasil , de Jorge Ben Jor"; "o cantor já foi síndico em um prédio onde morou na Barra da Tijuca".', acha='já foi síndico em um prédio')]),
 (dict(t='fact', kicker='TEATRO MUNICIPAL DE NITERÓI', big='8 DE MARÇO DE 1998', sub='o último show', src='Novabrasil', bg='teatro_niteroi'),
  [f('Em 8 de março de 1998, Tim Maia subiu ao palco do Teatro Municipal de Niterói. As câmeras de TV gravavam.', C, 'NOVA', 'NOVA: "aconteceu no dia 08 de março de 1998, no Teatro Municipal de Niterói"; "uma gravação para a televisão".', acha='no dia 08 de março de 1998'),
   f('Não conseguiu terminar os primeiros versos. Fez um sinal com as mãos, pedindo para esperar, e saiu.', C, 'NOVA', 'NOVA: "não conseguiu completar os primeiros versos da canção, fez sinal de espera com as mãos e se retirou".', acha='fez sinal de espera com as mãos'),
   f('Não voltou. Morreu uma semana depois, em 15 de março, aos 55 anos.', C, 'NOVA', 'NOVA: "uma semana após o show, no dia 15 de março"; "nos deixou de forma precoce aos 55 anos".', acha='uma semana após o show, no dia 15 de março')]),
 (dict(t='photo', bg='tim_1972', cap='Tim Maia', date='1972'),
  [f('Hoje, qualquer pessoa pode ouvir o que ele tentou esconder.', C, 'BBC', 'BBC: "Em 2024, após um longo período em que a obra do cantor estava fora de catálogo"; "entre eles os dois volumes da fase Racional".', 'As fontes divergem sobre o ano em que chegaram ao streaming (2018, 2019 ou 2024): por isso "hoje".', acha='entre eles os dois volumes da fase Racional'),
   f('Tim Maia procurou no céu uma coisa de outro mundo. Ela estava no disco.', T)]),
 (dict(t='end'), [f('Este dossiê foi feito só com fontes públicas, listadas no comentário fixado.', T)]),
 (dict(t='end', credits=True, bg='tim_1970'), [f('Se essa história te fez pensar, inscreva-se no canal e compartilhe com os amigos.', T), f('Toda semana, um novo vídeo. Até mais!', T)]),
]

# ---------------------------------------------------------------- os 7 Shorts: abertura nova + voz do longo
ANO = dict(tim_1970=1970, tim_1972=1972, tim_1987=1987)
SEMANA = dict(comeca='2027-02-23', shorts=[
 dict(nome='racional', fala=[
        u('Tim Maia não queria que você ouvisse este disco.', 'Tim Maia lançou dois'),
        u('As músicas falavam de um livro. E o livro dizia que os seres humanos vieram de outro planeta.', 'Tim estava gravando', 'Era "Universo'),
        u('Tim acreditou. E ficou esperando um disco voador, que nunca veio.', 'Tim se converteu', 'O tempo passou', 'Na época'),
        u('Aí ele quis apagar tudo.', 'Tim não quis mais'),
        u('Vinte anos depois, Marisa Monte pediu para gravar uma das músicas. Ele insistiu tanto para ela esquecer que ela desistiu.', 'Vinte anos depois'),
        u('Só que o plano deu errado. Quanto mais ele escondia, mais o disco valia.', 'Quanto mais'),
        u('Sabe o maior grupo de rap do país, os Racionais? O nome vem daí.', 'O disco inspirou')], pergunta='Você ouviria um disco que o artista renegou?',
      capa=dict(foto='vinil', titulo='O DISCO|RENEGADO', faixa='por Tim Maia'),
      yt=['O disco que Tim Maia quis apagar', 'Tim Maia pediu para Marisa Monte esquecer esta música'],
      desc='Tim Maia renegou os discos da fase Racional. Eles viraram peça de colecionador.', tags='Tim Maia Racional, Marisa Monte, Racionais, vinil raro, música brasileira'),
 dict(nome='discovoador', fala=[
        u('Tim Maia jogou fora a geladeira e ficou esperando um disco voador.', 'Na época'),
        u('Tudo começou com um banho. Não o dele: o de um amigo.', 'No segundo semestre'),
        u('É uma das versões. O amigo entra no chuveiro. Em cima da mesa, tem um livro.', 'No segundo semestre'),
        u('O livro diz que os seres humanos vieram de outro planeta. E Tim acredita.', 'Era "Universo', 'Tim se converteu'),
        u('Para de beber, de fumar, de usar drogas. Só se veste de branco.', 'Tim se converteu'),
        u('Lá se vão o fogão, a geladeira, até o carpete da sala.', 'Desfez-se'),
        u('Só uma coisa ele não teve coragem de largar: a cama enorme. Dormir no chão já era demais.', 'Só a cama')], pergunta='O que você largaria por uma ideia?',
      capa=dict(foto='disco_voador', titulo='À ESPERA DO|DISCO VOADOR', faixa='Tim Maia, 1974'),
      yt=['Tim Maia largou tudo e esperou um disco voador', 'O livro que mudou a vida de Tim Maia'],
      desc='Em 1974, Tim Maia leu "Universo em Desencanto", largou a bebida e jogou fora até a geladeira.', tags='Universo em Desencanto, Cultura Racional, Tibério Gaspar, 1974, disco voador'),
 dict(nome='janela', fala=[
        u('Tim Maia apareceu nu na janela, gritando. Será?', 'Existe outra janela'),
        u('Ele tinha largado tudo para esperar um disco voador. O tempo passou, e nada.', 'Na época', 'O tempo passou'),
        u('Um músico dele conta que Tim foi até a sede do grupo e gritou: cadê o disco voador?', 'Segundo o músico Serginho'),
        u('E um livro conta a cena mais famosa: ele na janela, nu, gritando que era tudo uma farsa.', 'Existe outra janela'),
        u('Só que tinha uma testemunha. O guitarrista dele estava no apartamento.', 'O guitarrista Paulinho Guitarra estava'),
        u('Tim gritou? Gritou. Mas estava vestido. Tinha gente da família dele lá.', 'O guitarrista Paulinho Guitarra estava'),
        f('Em quem você acredita: no livro ou no guitarrista?', T)], pergunta='Em qual versão você acredita?',
      capa=dict(foto='janela', titulo='LENDA OU|VERDADE?', faixa='as histórias de Tim Maia'),
      yt=['Tim Maia nu na janela: lenda ou verdade?', 'O guitarrista que desmente as lendas de Tim Maia'],
      desc='O guitarrista Paulinho Guitarra estava lá e conta outra versão das lendas de Tim Maia.', tags='Paulinho Guitarra, Nelson Motta, Vale Tudo, Serginho Trombone, lendas da música'),
 dict(nome='seroma', fala=[        # pergunta + 3 segundos para pensar + resposta; formato em teste (modelo: F:/popdocs-work/x/teste-seroma/faz.py)
        u('Tim Maia escondeu o próprio nome numa palavra: Seroma. Tente achar.', 'Tim comprou as fitas'),
        u('Achou? Sebastião Rodrigues Maia. Junte o começo de cada nome.', 'Tim comprou as fitas')], pergunta='Que nome teria a sua gravadora?',
      capa=dict(foto='estudio', titulo='SE + RO + MA', faixa='o código de Tim Maia'),
      yt=['O nome escondido na gravadora de Tim Maia', 'Dispensado, Tim Maia abriu a própria gravadora'],
      desc='A gravadora dispensou Tim Maia. Ele comprou as fitas e abriu a Seroma.', tags='Seroma, gravadora independente, Tim Maia Racional, 1975'),
 dict(nome='jim', fala=[
        u('Tim Maia já foi expulso dos Estados Unidos. E lá ele nem se chamava Tim.', 'Mas também se meteu', 'Ninguém conseguia'),
        u('1959. O rapaz da Tijuca vai tentar a sorte perto de Nova York e vive de bicos.', 'Em 1959', 'Tim Maia era'),
        u('Ninguém consegue falar o nome dele. Vira Jim.', 'Ninguém conseguia'),
        u('Um colega contou que, aos sábados, ele ia a uma igreja. E que foi ali que aprendeu a cantar como os negros americanos.', 'Um colega contou'),
        u('Entrou num grupo, gravou a primeira música. E se meteu em confusão. Preso. Deportado.', 'Entrou num grupo', 'Mas também se meteu'),
        u('Voltou sem fama. Mas trouxe uma coisa que ninguém pôde tomar.', 'Voltou sem fama'),
        u('O som na cabeça: a soul music.', 'Voltou sem fama')], pergunta='E se ele tivesse ficado por lá?',
      capa=dict(foto='tarrytown', titulo='ELE ERA|O JIM', faixa='Tim Maia nos Estados Unidos'),
      yt=['Tim Maia foi deportado e voltou com um som novo', 'Quando Tim Maia se chamava Jim'],
      desc='Tim Maia viveu perto de Nova York, aprendeu numa igreja o canto dos negros americanos e foi deportado em 1964.', tags='Tarrytown, Nova York, soul music, The Ideals, deportado, 1964'),
 dict(nome='amigos', fala=[
        u('Tim Maia e Roberto Carlos já cantaram no mesmo grupo. Aí a fama chegou só para um.', 'Em 1957', 'Um dos integrantes', 'No Brasil, os velhos'),
        u('Rio, 1957. Os dois cantam nos Sputniks. O nome é de um satélite russo.', 'Em 1957', 'Um dos integrantes'),
        u('Tim vai tentar a sorte nos Estados Unidos. Ele volta, e logo os velhos amigos viram astros da televisão.', 'Em 1959', 'No Brasil, os velhos'),
        u('E ele? Dizia que foi esnobado, por Roberto e por Erasmo. Muita gente contesta.', 'No Brasil, os velhos'),
        u('Aos poucos, a porta abriu. E quem gravou uma música dele? O próprio Roberto.', 'Aos poucos'),
        u('Em 1970, saiu o primeiro LP de Tim. Ficou 24 semanas nas paradas do Rio.', 'Em 1970'),
        u('Agora eram dois astros da mesma turma.', 'Em 1970', 'No Brasil, os velhos', sit=I)], pergunta='Quem está certo nessa história?',
      capa=dict(foto='roberto_1960', titulo='ANTES|DA FAMA', faixa='Tim Maia e Roberto Carlos'),
      yt=['Tim Maia e Roberto Carlos tiveram um grupo juntos', 'Tim Maia disse que Roberto Carlos o esnobou'],
      desc='Em 1957, os Sputniks reuniam Tim Maia e Roberto Carlos na Tijuca.', tags='Roberto Carlos, Erasmo Carlos, Sputniks, Tijuca, Jovem Guarda'),
 dict(nome='ultimo', fala=[
        u('Tim Maia subiu ao palco, fez um sinal com as mãos e saiu. Para sempre.', 'Em 8 de março', 'Não conseguiu', 'Não voltou'),
        u('Niterói, 1998. As câmeras de TV estão gravando.', 'Em 8 de março'),
        u('Tim era famoso por faltar aos próprios shows. Naquela noite, ele foi.', 'Depois da fase', 'Em 8 de março'),
        u('Começa a cantar. E não consegue terminar os primeiros versos.', 'Não conseguiu'),
        u('Pede com as mãos: esperem. E sai.', 'Não conseguiu'),
        u('Quem conhecia a fama dele podia achar que era só mais uma confusão.', 'Depois da fase', sit=I),
        u('Ele não voltou. Uma semana depois, Tim Maia morreu. Tinha 55 anos.', 'Não voltou')], pergunta='Qual música de Tim Maia não sai da sua cabeça?',
      capa=dict(foto='teatro_niteroi', titulo='O ÚLTIMO|SHOW', faixa='Tim Maia, 8 de março de 1998'),
      yt=['O último show de Tim Maia durou poucos versos', 'O sinal que Tim Maia fez antes de sair do palco'],
      desc='Em 8 de março de 1998, em Niterói, Tim Maia não terminou os primeiros versos e saiu do palco.', tags='Niterói, Teatro Municipal, 1998, síndico do Brasil, Jorge Ben Jor'),
])

YT = dict(titulo='Tim Maia: o disco que ele tentou apagar até o fim da vida',
 descricao='''Ele largou a bebida, jogou fora a geladeira e esperou um disco voador. Lançou dois discos sobre isso e depois tentou sumir com eles. Este dossiê conta o grupo com Roberto Carlos, a deportação dos Estados Unidos, a fase Racional, as lendas que dividem os próprios músicos e o último show, em 1998. As fontes estão no comentário fixado. Vídeo jornalístico e biográfico, sem uso de músicas do artista.''',
 hashtags='#PopDocsBrasil #TimMaia #MúsicaBrasileira', hashtags_shorts='#shorts #timmaia #musicabrasileira',
 tags='Tim Maia, Tim Maia Racional, PopDocsBrasil, soul music, música brasileira, Universo em Desencanto',
 tags_longo='documentário, biografia, Seroma, Roberto Carlos, Marisa Monte, Racionais, Jorge Ben Jor, Nelson Motta, último show')
