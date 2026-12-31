"""Lampião: O DONO DA PRÓPRIA LENDA. Tudo que se escreve à mão fica aqui (ver motor/dossie.py). Depois de mudar: motor.py videos/lampiao roteiro"""
from dossie import *

NOME = 'Lampião'
LINK = ''
SEMPRE = {}
RECONFERIR = ['Onde estão os crânios hoje? A CNN (8/2025) diz Museu de Arte Sacra de São Paulo; o roteiro só fala da reconstrução na USP.']
F = {
 'CORR': ('Correio Braziliense, "Lampião não morreu!" (14/5/2010)', 'https://www.correiobraziliense.com.br/app/noticia/diversao-e-arte/2010/05/14/interna_diversao_arte,192306/lampiao-nao-morreu.shtml'),
 'AVEN': ('Aventuras na História, o processo de 1922 contra Lampião', 'https://aventurasnahistoria.com.br/noticias/desventuras/vinganca-de-virgulino-lampiao-matou-delator-de-seu-pai.phtml'),
 'POVO20': ('O POVO+, Lampião: como o assassino brutal construiu a imagem de herói (2020), com base em Billy Jaynes Chandler', 'https://mais.opovo.com.br/reportagens-especiais/lampiao-e-a-violencia-no-cangaco/2020/07/27/lampiao--como-o-assassino-brutal-construiu-a-imagem-de-heroi.html'),
 'POVO38': ('O Povo, notícias de julho e agosto de 1938, reproduzidas em 2025', 'https://mais.opovo.com.br/colunistas/opovo-e-historia/2025/07/27/decapitados-lampeao-sua-mulher-e-nove-comparsas.html'),
 'FENIX': ('Fênix, Revista de História e Estudos Culturais, as fotografias do cangaço (2007)', 'https://revistafenix.emnuvens.com.br/revistafenix/article/download/654/624/1274'),
 'TN': ('Tribuna do Norte, o bilhete de Lampião a Mossoró', 'https://tribunadonorte.com.br/?p=230003'),
 'TS': ('Tribuna do Sertão, a saga de Lampião e Maria Bonita (2021)', 'https://tribunadosertao.com.br/noticias/2021/07/28/243275-a-saga-de-lampiao-e-maria-bonita-83-anos-apos-a-chacina-de-angicos'),
 'POVOCE': ('O POVO+, Lampião e o Ceará (2020)', 'https://mais.opovo.com.br/reportagens-especiais/lampiao-e-a-violencia-no-cangaco/2020/07/27/lampiao-e-o-ceara--o-estado-que-ele-poupava-da-violencia.html'),
 'CNN': ('CNN Brasil, os crânios de Lampião e Maria Bonita (20/8/2025)', 'https://www.cnnbrasil.com.br/tecnologia/cranios-de-lampiao-e-maria-bonita-seguem-conservados-em-museu-entenda-como/'),
 'POVO25': ('Moyses Suzart, Correio (Bahia), no O Povo, a certidão de batismo de Maria Bonita (17/11/2025)', 'https://www.opovo.com.br/noticias/brasil/2025/11/17/descoberta-no-interior-da-bahia-muda-a-historia-de-maria-bonita.html'),
}

# ---------------------------------------------------------------- roteiro do longo
R = [
 # abertura
 (dict(t='photo', bg='lampiao_abrahao_1936', cap='Lampião e Benjamin Abrahão', date='1936'),
  [f('Lampião deu exclusividade a um cineasta. Por escrito, e com assinatura.', C, 'FENIX', 'FENIX: "Lampião escreveu um bilhete autenticado garantindo direitos exclusivos a Benjamin".', acha='bilhete autenticado garantindo direitos exclusivos'),
   f('O criminoso mais procurado do sertão tinha uma câmera apontada para ele, e gostava.', C, 'POVO20 FENIX', 'POVO20: "foi o criminoso mais temido, procurado e também admirado dos sertões"; "Virgolino era vaidoso quanto à reputação". FENIX: "filmou Lampião e seu bando".', acha='foi o criminoso mais temido, procurado')]),
 (dict(t='photo', bg='lampiao_1927', cap='Lampião', date='1927'),
  [f('Durante 16 anos, ele matou, roubou e cuidou da própria imagem.', C, 'POVO20', 'POVO20: "Durante 16 anos, foi o criminoso mais temido"; "tentava induzir a imagem que tinham dele".', acha='tentava induzir a imagem que tinham dele'),
   f('A imagem venceu. O que ela esconde está neste dossiê.', T)]),
 (dict(t='name', name='LAMPIÃO', role='Virgolino Ferreira da Silva · morto em 1938', src='O POVO+', bg='lampiao_1936'),
  [f('Este é o dossiê de Lampião.', T)]),
 (dict(t='title', dur=6, bg='sertao'), []),

 # 1
 cap('01', 'Quem foi Lampião?', 'sertao'),
 (dict(t='photo', bg='serra_talhada', cap='Sertão de Pernambuco', date=''),
  [f('Virgolino Ferreira da Silva nasceu em Vila Bela, no sertão de Pernambuco. Hoje a cidade se chama Serra Talhada.', C, 'TS', 'TS: "em Vila Bela, (hoje Serra Talhada), Estado de Pernambuco".', acha='em Vila Bela, (hoje Serra Talhada)'),
   f('Aprendeu a ler e a escrever e foi trabalhar com o pai, levando mercadorias em lombo de burro.', C, 'TS', 'TS: "aprendeu a ler e a escrever, mas logo foi ajudar o pai"; "transportava mercadorias a longa distância no lombo de burros".', acha='aprendeu a ler e a escrever')]),
 (dict(t='quote', q='Tal qual um lampião.', who='Virgolino, sobre o clarão da própria espingarda', src='Tribuna do Sertão, 2021', bg='lampiao_1927'),
  [f('O apelido, conta-se, nasceu de uma bravata: na briga, a espingarda dele nunca ficava sem clarão, tal qual um lampião.', A, 'TS', 'TS: "sua espingarda não deixava de ter clarão “tal qual um lampião”"; "gabando-se".', acha='não deixava de ter clarão')]),
 (dict(t='timeline', kicker='A ENTRADA NO CANGAÇO', ev=[['1918', 'Já anda armado'], ['1920', 'Entra num bando'], ['1922', 'Vira chefe']], cur=2, bg='bando_1922'),
  [f('Em 1918, ele e os irmãos já só andavam armados. Por volta de 1920, entrou de vez no cangaço, os bandos armados do sertão.', C, 'POVO20', 'POVO20: "Desde 1918 os irmãos Ferreira só andavam armados"; "entrou em definitivo para o cangaço, ao se unir ao bando do cangaceiro Antônio Matilde, por volta de 1920".', acha='entrou em definitivo para o cangaço'),
   f('Dois anos depois, o chefe Sinhô Pereira largou aquela vida e passou o comando para ele.', C, 'TS', 'TS: "Em 1922, Sinhô Pereira decidiu deixar o cangaço e passou o comando para Virgulino (Lampião)".', acha='passou o comando para Virgulino')]),

 (dict(t='photo', bg='lampiao_1936', cap='Lampião', date='1936'),
  [f('Um galho feriu o olho direito dele, que foi ficando quase cego. Daí os óculos de lente colorida.', C, 'POVO20', 'POVO20: "Lampião feriu gravemente o olho direito, em um galho ou espinho de árvore"; "levando-o quase à cegueira total daquele olho"; "Usava frequentemente óculos com lentes coloridas".', acha='feriu gravemente o olho direito'),
   f('Banho era raro, então o bando se encharcava de perfume. Às vezes, derramava até nos animais.', C, 'POVO20', 'POVO20: "Os banhos eram escassos, sobretudo em épocas de seca. Por isso, usavam perfumes de forma abundante"; "derramavam até nos animais os perfumes que roubavam".', acha='usavam perfumes de forma abundante')]),

 # 2
 cap('02', 'Ele entrou no crime para vingar o pai?', 'bando_1922'),
 (dict(t='photo', bg='bando_1922', cap='Cangaceiros', date='1922'),
  [f('Era o que ele dizia: o pai, um inocente, foi morto pela polícia, e ele virou cangaceiro por vingança.', A, 'POVO20', 'POVO20: "Dizia que o assassinato do pai, um inocente morto pela polícia, teria sido a motivação de sua entrada no cangaço".', acha='Dizia que o assassinato do pai'),
   f('O pai foi mesmo morto. Mas a ordem da história é outra.', C, 'POVO20', 'POVO20: "as fontes mais confiáveis mostram que ele e os irmãos mais velhos já estavam envolvidos em crimes".', acha='já estavam envolvidos em crimes')]),
 (dict(t='cols', kicker='A LENDA E O REGISTRO', cols=[['O que ele contava', 'Vingança pelo pai'], ['O que as fontes mostram', 'Os crimes vieram antes']], src='O POVO+, com base em Billy Jaynes Chandler', bg='sertao'),
  [f('Antes da morte do pai já havia briga com vizinhos, acusação de roubo de gado e tiroteio.', C, 'POVO20', 'POVO20: "decorrência de conflitos com vizinhos e acusações mútuas de invasão de propriedade e roubo de gado"; "A divergência logo degenerou em conflito armado".', acha='acusações mútuas de invasão de propriedade'),
   f('E a tal vingança ficou pela metade. Um processo de 1922 acusa Lampião de matar o homem que teria entregado o pai.', C, 'AVEN', 'AVEN: "com o intuito de executar Manoel Cipriano de Souza, que teria dedurado o pai do cangaceiro"; "acabaram indiciados pela promotoria pública de Alagoas em 9 de outubro de 1922".', 'O caso nunca foi julgado e foi extinto em 1939.', acha='que teria dedurado o pai do cangaceiro'),
   f('Mas os apontados como principais culpados viveram décadas a mais que os irmãos cangaceiros.', C, 'POVO20', 'POVO20: "a vingança nunca foi alcançada"; "sobreviveram em décadas aos irmãos cangaceiros".', acha='a vingança nunca foi alcançada')]),

 # 3
 cap('03', 'Por que o bandido ganhou farda?', 'padre_cicero_1924'),
 (dict(t='photo', bg='padre_cicero_1924', cap='Padre Cícero', date='1924'),
  [f('Em março de 1926, Lampião entrou em Juazeiro do Norte, no Ceará, a cidade do Padre Cícero. Ninguém o prendeu.', C, 'TS FENIX', 'TS: "no de 4 de Março recebeu uma intimação do Padre Cícero em Juazeiro do Norte (CE)". FENIX: "penetrou no Juazeiro, às dez horas da noite".', acha='intimação do Padre Cícero em Juazeiro do Norte'),
   f('Quatro mil pessoas foram ver o bandido de perto. Muitas queriam esmola.', A, 'FENIX', 'FENIX: "Quatro mil pessoas acorreram ao seu encontro. Para conhecê-lo, admirá-lo de perto. E muitos para receber esmolas de suas mãos".', 'Número do escritor Nertan Macedo, citado no artigo.', acha='Quatro mil pessoas acorreram ao seu encontro')]),
 (dict(t='photo', bg='coluna_prestes', cap='A Coluna Prestes', date=''),
  [f('O governo combatia a Coluna Prestes, uma marcha de rebeldes que cruzava o país. E recrutava homens para combatê-la.', C, 'TS', 'TS: "a proposta de combater a Coluna Prestes que, naquela época, se encontrava pelo Nordeste"; "tropas recrutadas para combater os revolucionários".', acha='a proposta de combater a Coluna Prestes'),
   f('O convite partiu de um deputado, Floro Bartolomeu, e passou pelo Padre Cícero. A oferta: perdão pelos crimes e patente de capitão.', C, 'POVOCE TS', 'POVOCE: "convite do deputado federal cearense Floro Bartolomeu"; "Foi recebido pelo Padre Cícero". TS: "por intermédio do Padre Cícero"; "receberia anistia e a patente de capitão dos Batalhões Patrióticos".', acha='convite do deputado federal cearense Floro Bartolomeu')]),
 (dict(t='fact', kicker='A PATENTE DE CAPITÃO', big='SEM VALOR', sub='nem a anistia, nem o posto', src='Tribuna do Sertão, 2021', bg='lampiao_1927'),
  [f('Bastou chegar a Pernambuco para a polícia ir atrás dele. O perdão e a patente não valiam nada.', C, 'TS', 'TS: "ao chegar a Pernambuco, foi perseguido pela polícia e descobriu que nem a anistia nem a patente tinham valor oficial".', acha='nem a anistia nem a patente tinham valor oficial'),
   f('Lampião voltou ao crime. Mas guardou o título: dez anos depois, ainda assinava capitão.', C, 'TS FENIX', 'TS: "Voltou, então, ao banditismo". FENIX: "Capm. Virgulino Ferreira da".', acha='Voltou, então, ao banditismo')]),

 (dict(t='fact', kicker='LAMPIÃO EM 1926', big='6 ANÉIS', sub='e uma entrevista', src='O POVO+, 2020', bg='lampiao_1927'),
  [f('Naquela visita, um repórter contou seis anéis nos dedos dele: rubi, topázio, esmeralda e três brilhantes.', C, 'POVO20', 'POVO20: "Nos dedos, seis anéis de pedras preciosas - rubi, topázio, esmeralda e três brilhantes".', acha='seis anéis de pedras preciosas'),
   f('Lampião deu entrevista. Perguntaram se não o incomodava tirar dinheiro de fazendeiro à força.', C, 'POVO20', 'POVO20: "Questionado pelo jornalista se não o incomodava extorquir dinheiro de fazendeiros".', acha='se não o incomodava extorquir dinheiro'),
   f('Ele respondeu que nunca fez isso. Apenas pedia dinheiro aos amigos.', C, 'POVO20', 'POVO20: "ele respondeu que jamais fez tal coisa. Conforme sua versão, tão somente pedia dinheiro a seus amigos".', acha='tão somente pedia dinheiro a seus amigos')]),

 # 4
 cap('04', 'Quem botou Lampião para correr?', 'mossoro'),
 (dict(t='photo', bg='mossoro', cap='Mossoró, no Rio Grande do Norte', date=''),
  [f('Junho de 1927. Lampião cerca Mossoró, uma das cidades ricas do Nordeste, e manda a conta: 400 contos de réis, ou ele ataca.', C, 'TS TN', 'TS: "resolveu atacar Mossoró, naquela época considerada uma das cidades ricas do Nordeste"; "a quantia de 400 contos de Réis estipulada por Lampião". TN: "não atacar mediante a soma de 400 contos de reis".', acha='uma das cidades ricas do Nordeste'),
   f('Um refém, o coronel Antônio Gurgel, escreveu ao prefeito Rodolfo Fernandes: penso que, para evitar o pânico, o sacrifício compensa.', C, 'TN', 'TN: "Penso que para evitar o pânico, o sacrifício compensa"; "Manda, porém, um acordo para não atacar".', acha='o sacrifício compensa'),
   f('O prefeito não pagou. Aí Lampião escreveu ele mesmo.', C, 'TN', 'TN: "O prefeito Rodolfo não atendeu ao pedido do coronel Gurgel".', acha='não atendeu ao pedido do coronel Gurgel')]),
 (dict(t='quote', q='Não vindo esta importância, eu entrarei até aí.', who='Bilhete de Lampião ao prefeito de Mossoró', src='Tribuna do Norte (grafia atualizada)', bg='lampiao_1927'),
  [f('Se o dinheiro não viesse, ele entraria, e ia haver muito estrago.', C, 'TN', 'TN: "não vindo esta importança eu entrarei"; "vai aver muito estrago".', 'Grafia original mantida só na fonte.', acha='vai aver muito estrago'),
   f('Em vez de dinheiro, a cidade juntou homens e armas. Pôs atirador na torre das igrejas, no mercado, na cadeia e na casa do prefeito.', C, 'TS', 'TS: "preparando homens munidos com armas e munição"; "em pontos estratégicos como as torres das igrejas, casa do prefeito, mercado, cadeia".', acha='em pontos estratégicos como as torres das igrejas')]),
 (dict(t='fact', kicker='MOSSORÓ', big='13 DE JUNHO DE 1927', sub='a cidade que disse não', src='Tribuna do Sertão, 2021', bg='mossoro'),
  [f('No dia 13 de junho, Lampião atacou. Foi rechaçado pelos moradores e bateu em retirada.', C, 'TS', 'TS: "o bando de cangaceiros foi derrotado, batendo em retirada"; "sendo rechaçado pela população armada".', acha='foi derrotado, batendo em retirada'),
   f('Perseguido pela polícia de três estados, cruzou o rio São Francisco no ano seguinte, com poucos homens.', C, 'TS POVOCE', 'TS: "perseguido pela polícia de três estados"; "com apenas 5 cabras". POVOCE: "Em 21 de agosto de 1928, numa canoa, ele cruzou o São Francisco".', 'A travessia não fez parte da fuga de Mossoró. O número de homens varia entre as fontes.', acha='perseguido pela polícia de três estados')]),

 # 5
 cap('05', 'Lampião roubava dos ricos para dar aos pobres?', 'lampiao_1936'),
 (dict(t='photo', bg='jornal_1931', cap='', date=''),
  [f('Em 1931, até o New York Times comparou Lampião a Robin Hood.', C, 'POVO20', 'POVO20: "Em 28 de fevereiro de 1931, o New York Times (mais uma vez) chegou a divulgar que Lampião era espécie de Robin Hood".', acha='Lampião era espécie de Robin Hood'),
   f('Ele dava mesmo esmola. Dava com plateia, e as boas ações corriam o sertão, aumentadas.', C, 'POVO20', 'POVO20: "dava esmolas a pobres e retirantes com quem simpatizasse - e fazia isso com grande ostentação"; "As boas ações também costumavam ser exageradas".', acha='fazia isso com grande ostentação')]),
 (dict(t='status', kicker='O QUE A LENDA ESCONDE', rows=[['1925', 'Mortos sem briga com o bando'], ['Outubro de 1929', '9 trabalhadores mortos'], ['Dezembro de 1929', '7 policiais rendidos, mortos']], src='O POVO+, 2020', bg='sertao'),
  [f('Agora, o outro lado. Em 1925, o bando atacou povoados e matou pelo menos sete pessoas. Entre elas, uma criança e um idoso.', C, 'POVO20', 'POVO20: "Pelo menos sete pessoas morreram"; "pelo menos uma criança e um idoso, ambos desarmados".', acha='pelo menos uma criança e um idoso'),
   f('Em outubro de 1929, na Bahia, matou nove trabalhadores que abriam uma estrada. Em dezembro, sete policiais que já tinham se rendido.', C, 'POVO20', 'POVO20: "atacou canteiro de estrada que saia de Juazeiro, na Bahia, e matou nove trabalhadores"; "matou a sangue frio sete policiais que estavam rendidos".', acha='matou a sangue frio sete policiais'),
   f('Há relatos de estupros cometidos pelo bando, com a participação dele.', A, 'POVO20', 'POVO20: "testemunhos de estupros cometidos pelo bando, alguns dos quais o próprio chefe tomava parte".', 'Uma frase só, sem descrição. Fica fora dos Shorts.', acha='testemunhos de estupros cometidos pelo bando')]),
 (dict(t='photo', bg='estrada_sertao', cap='', date=''),
  [f('Por que atacar uma estrada? Porque o isolamento era o esconderijo dele.', C, 'POVO20', 'POVO20: "Grande parte de seu sucesso dependia do isolamento dos sertões".', acha='dependia do isolamento dos sertões'),
   f('Lampião queimava estação de trem, cortava fio de telégrafo e ameaçava quem abria caminho.', C, 'POVO20', 'POVO20: "incendiava estações de trem, cortavas fios telegráficos e ameaçava trabalhadores de obras de rodovias".', acha='incendiava estações de trem'),
   f('Cada quilômetro de estrada deixava a polícia mais perto.', I, 'POVO20', 'POVO20: "das dificuldades de deslocamento e comunicação".', acha='das dificuldades de deslocamento')]),

 # 6
 cap('06', 'Quem foi Maria Bonita?', 'maria_bonita_1936'),
 (dict(t='photo', bg='maria_bonita_1936', cap='Maria Bonita', date='1936'),
  [f('Maria Gomes de Oliveira, a Maria Bonita, era baiana. Por volta de 1930, largou o marido e entrou no bando.', C, 'TS POVO38', 'TS: "Em 1930, Lampião conheceu Maria Bonita, que abandonou o marido para acompanhar o cangaceiro". POVO38: "Nasceu na Bahia"; "em 1929, por sua livre e espontanea vontade".', 'As fontes variam entre 1929 e 1930.', acha='que abandonou o marido'),
   f('Em 1932, os dois tiveram uma filha, Expedita. A menina foi entregue a um aliado, em segredo.', C, 'POVO20', 'POVO20: "Em 1932, nasceu Expedita, filha de Lampião e Maria Bonita. A menina foi entregue a um aliado de confiança de Lampião, em Sergipe"; "segredo de Estado".', acha='Em 1932, nasceu Expedita')]),
 (dict(t='cols', kicker='O ANIVERSÁRIO DE MARIA BONITA', cols=[['Na lenda', '8 de março de 1911'], ['No registro de batismo', '17 de janeiro de 1910']], src='Correio (Bahia), no O Povo, 2025', bg='maria_bonita_1936'),
  [f('Durante anos, o aniversário dela foi festejado em 8 de março, o Dia da Mulher. Bonito demais para ser verdade.', C, 'POVO25', 'POVO25: "8 de março, em pleno dia da mulher"; "resolveram dar uma data, sem nenhuma comprovação".', acha='em pleno dia da mulher'),
   f('Um registro de batismo achado no interior da Bahia, que pesquisadores dizem ser o dela, mostra outra data: 17 de janeiro de 1910.', C, 'POVO25', 'POVO25: "no dia 17 de janeiro de 1910 - e não em 1911"; "o registro batismal original de Maria Bonita".', acha='no dia 17 de janeiro de 1910')]),

 (dict(t='photo', bg='maria_bonita_1936', cap='Maria Bonita', date='1936'),
  [f('No bando, ela não era Maria Bonita. Era dona Maria, ou a mulher do capitão.', C, 'POVO38', 'POVO38: "sendo tratada pelos companheiros por “dona Maria” ou “a mulher do capitão”".', 'Informação de Benjamin Abrahão a O Povo, em 1937.', acha='ou “a mulher do capitão”'),
   f('O respeito tinha limite. Segundo relatos, Lampião batia em mulher de cabelo curto ou de saia curta.', A, 'POVO20', 'POVO20: "Mulheres que usavam cabelo cortado ou saias curtas eram surradas por ele"; "há relatos de que o cangaceiro passou a impor um bizarro código de conduta".', acha='saias curtas eram surradas por ele')]),

 # 7
 cap('07', 'Quem filmou o cangaço?', 'lampiao_abrahao_1936'),
 (dict(t='photo', bg='abrahao', cap='Benjamin Abrahão', date=''),
  [f('Benjamin Abrahão era um mascate libanês que tinha sido secretário do Padre Cícero.', C, 'FENIX', 'FENIX: "o mascate Benjamim Abrahão Botto"; "o libanês Benjamin Abrahão Botto"; "secretário particular do Padre Cícero".', acha='secretário particular do Padre Cícero'),
   f('Em maio de 1936, ele achou o que a polícia de vários estados procurava. E levava uma câmera.', C, 'FENIX', 'FENIX: "Quando, finalmente, Benjamin Abrahão conseguiu entrar em contato com Lampião, em maio de 1936, portava equipamento e material fotográficos cedidos pela Carl Zeiss".', acha='conseguiu entrar em contato com Lampião'),
   f('Também levava presentes: óculos alemães e cartões com a foto de Lampião.', C, 'FENIX', 'FENIX: "foi-lhe oferecido um par de óculos de fabricação alemã, cartes-de-visite e cartões postais com sua foto no verso".', acha='um par de óculos de fabricação alemã')]),
 (dict(t='quote', q='Foi a primeira pessoa que conseguiu filmar eu com todo o meu pessoal.', who='Bilhete de Lampião a Benjamin Abrahão', src='Revista Fênix, 2007 (grafia atualizada)', bg='lampiao_abrahao_1936'),
  [f('Deu certo. O bando rezou, leu e posou com armas para a câmera.', C, 'FENIX', 'FENIX: "As fotografias mostram os cangaceiros em cenas da vida cotidiana, em poses de guerra, rezando, lendo".', acha='em poses de guerra, rezando, lendo'),
   f('E Lampião assinou o bilhete: outra pessoa não conseguiu, nem conseguirá, nem mesmo eu consentirei mais.', C, 'FENIX', 'FENIX: "Outra peçoa não consiguiu nem consiguirá nem mesmo eu consintirei mais".', 'Grafia atualizada na fala.', acha='nem mesmo eu consintirei mais')]),
 (dict(t='fact', kicker='O FILME', big='PROIBIDO', sub='a exibição foi barrada pela censura', src='O Povo, 1938', bg='lampiao_1936'),
  [f('O filme foi proibido pela censura. E Benjamin Abrahão foi assassinado em 1938, meses antes de Lampião.', C, 'POVO38', 'POVO38: "cuja exibição foi proibida depois pela censura"; "assassinado que foi ha poucos mêses no Estado de Pernambuco".', acha='cuja exibição foi proibida depois pela censura'),
   f('Apenas uma parte das imagens sobreviveu.', C, 'FENIX', 'FENIX: "a maior parte do material foi destruído pela ação do tempo".', acha='foi destruído pela ação do tempo')]),

 # 8
 cap('08', 'Como acabou o rei do cangaço?', 'angico'),
 (dict(t='fact', kicker='NOTÍCIAS FALSAS', big='MORTO 8 VEZES', sub='pelo menos, antes da morte de verdade', src='O POVO+, 2020', bg='jornal_1931'),
  [f('A morte de Lampião já tinha sido anunciada pelo menos oito vezes. Em janeiro de 1938, a notícia era de que a tuberculose o tinha matado.', C, 'POVO20', 'POVO20: "Em pelo menos oito ocasiões, houve informações falsas sobre a morte do "rei do Cangaço""; "divulgada em 12 de janeiro no O POVO"; "teria sido vitimado por tuberculose".', acha='Em pelo menos oito ocasiões')]),
 (dict(t='photo', bg='angico', cap='Grota do Angico, em Sergipe', date=''),
  [f('A verdadeira veio em 28 de julho de 1938. Ao amanhecer, a polícia de Alagoas cercou o bando na Grota do Angico, em Sergipe.', C, 'TS', 'TS: "Madrugada de 28 de julho de 1938"; "na Grota do Angico, na margem do Rio São Francisco"; "soldados da polícia de Alagoas avançaram".', acha='Madrugada de 28 de julho de 1938'),
   f('Morreram Lampião, Maria Bonita e mais nove. E um soldado.', C, 'POVO38', 'POVO38: "terem sido mortos Lampeão, sua companheira Maria bonita e mais 9 bandidos"; "estavam mortos onze bandidos e um soldado".', acha='estavam mortos onze bandidos e um soldado')]),
 (dict(t='fact', kicker='SEM ENTERRO', big='MAIS DE 30 ANOS', sub='de 1938 a 1969', src='CNN Brasil, 2025', bg='salvador'),
  [f('Os soldados cortaram as cabeças dos mortos. As de Lampião e Maria Bonita viraram peça de museu, em Salvador.', C, 'POVO38 CNN', 'POVO38: "As cabeças dos bandidos foram cortadas pelos soldados". CNN: "no Museu do IML Nina Rodrigues até 1969".', 'Nunca mostrar a foto.', acha='As cabeças dos bandidos foram cortadas'),
   f('A família só conseguiu enterrar os restos em 1969, mais de trinta anos depois. Mais tarde, os crânios saíram do cemitério e ficaram com a família.', C, 'CNN', 'CNN: "Ali a ossada foi mantida até 2000"; "os crânios ficaram sob os cuidados de Expedita e Vera Ferreira"; "até 1969, ano em que a família finalmente obteve o direito de sepultar os restos mortais no Cemitério Quinta dos Lázaros".', acha='obteve o direito de sepultar os restos mortais')]),
 (dict(t='quote', q='Não desaparece a malária pelo fato de morrerem alguns mosquitos.', who='Lourenço Filho, educador, em agosto de 1938', src='O Povo, 1938', bg='sertao'),
  [f('Dias depois da morte, o educador Lourenço Filho avisou que o cangaço não tinha acabado ali.', C, 'POVO38', 'POVO38: "A morte de Lampeão não representa a morte do cangaço".', acha='não representa a morte do cangaço'),
   f('A malária não some quando morrem alguns mosquitos, ele disse. Faltavam escola, trabalho e justiça.', C, 'POVO38', 'POVO38: "Não desaparece a malaria pelo fato de morrerem alguns mosquitos"; "sertanejos carecidos de escola e de justiça, sem trabalho certo".', acha='Não desaparece a malaria')]),
 (dict(t='photo', bg='lampiao_1936', cap='Lampião', date='1936'),
  [f('Lampião lia o que saía sobre ele nos jornais, e ficava zangado quando achava injusto.', C, 'POVO20', 'POVO20: "Virgolino lia matérias de jornais e revistas a seu respeito, quando os encontrava. Chegava a ficar muito zangado quando considerava algo injusto".', acha='Chegava a ficar muito zangado'),
   f('Quase um século depois, muita gente ainda conta a história do jeito que ele queria.', T)]),
 (dict(t='end'), [f('Este dossiê foi feito só com fontes públicas, listadas no comentário fixado.', T)]),
 (dict(t='end', credits=True, bg='sertao'), [f('Se essa história te fez pensar, inscreva-se no canal e compartilhe com os amigos.', T), f('Toda semana, um novo vídeo. Até mais!', T)]),
]

# ---------------------------------------------------------------- os 7 Shorts: abertura nova + voz do longo
ANO = dict(lampiao_1927=1927, lampiao_1936=1936, lampiao_abrahao_1936=1936, maria_bonita_1936=1936, bando_1922=1922, padre_cicero_1924=1924)
SEMANA = dict(comeca='2027-02-02', shorts=[
 dict(nome='exclusividade', fala=[
        u('O homem mais procurado do sertão deu exclusividade a um cineasta. Por escrito.', 'Lampião deu exclusividade', 'O criminoso mais'),
        u('A polícia de vários estados atrás de Lampião. E quem acha? Um mascate com uma câmera na mão.', 'Em maio de 1936', 'Benjamin Abrahão era'),
        u('Benjamin Abrahão não foi de mãos vazias. Levou óculos alemães e cartões com a foto do próprio Lampião.', 'Também levava'),
        u('Vaidade funciona. O bando rezou, leu e posou com as armas.', 'Deu certo'),
        u('E Lampião assinou o bilhete: ninguém mais ia filmar. Nem ele ia deixar.', 'E Lampião assinou'),
        u('O filme foi proibido. E o cineasta acabou assassinado, meses antes de Lampião.', 'O filme foi proibido'),
        u('Do que ele filmou, só uma parte sobreviveu.', 'Apenas uma parte')], pergunta='Vaidade ou propaganda?',
      capa=dict(foto='lampiao_abrahao_1936', titulo='FILME|EXCLUSIVO', faixa='assinado por Lampião'),
      yt=['Lampião deu exclusividade a um cineasta', 'O homem que filmou Lampião'],
      desc='Em 1936, o mascate Benjamin Abrahão filmou o bando de Lampião e ganhou um bilhete de exclusividade.', tags='Benjamin Abrahão, cangaço, Maria Bonita, Aba Film, 1936'),
 dict(nome='mossoro', fala=[
        u('Lampião mandou a conta para uma cidade inteira: 400 contos, ou eu ataco.', 'Junho de 1927'),
        u('Mossoró, 1927. Um refém escreve ao prefeito e aconselha a pagar. O prefeito não paga.', 'Um refém', 'O prefeito não pagou'),
        u('Aí o próprio Lampião escreve: se o dinheiro não vier, ele entra, e vai haver muito estrago.', 'Se o dinheiro', 'O prefeito não pagou'),
        f('Sabe qual foi a resposta?', T),
        u('Atirador na torre das igrejas. No mercado. Na cadeia. Na casa do prefeito.', 'Em vez de dinheiro'),
        u('No dia 13 de junho, ele atacou. E deu de cara com os moradores armados.', 'No dia 13', 'Em vez de dinheiro'),
        u('O homem que fazia o sertão correr teve de correr.', 'No dia 13', sit=I)], pergunta='Você pagaria?',
      capa=dict(foto='mossoro', titulo='A CIDADE|QUE DISSE NÃO', faixa='Mossoró, 1927'),
      yt=['A cidade que botou Lampião para correr', 'O bilhete de Lampião a Mossoró'],
      desc='Em junho de 1927, Lampião cobrou 400 contos de Mossoró. A cidade se armou e o derrotou.', tags='Mossoró, Rio Grande do Norte, Rodolfo Fernandes, cangaço, 1927'),
 dict(nome='capitao', fala=[
        u('Ofereceram a Lampião o posto de capitão. Do lado da lei.', 'O convite partiu'),
        u('Ceará, 1926. Ele entra na cidade do Padre Cícero, e ninguém prende. Quatro mil pessoas vão ver de perto.', 'Em março de 1926', 'Quatro mil'),
        u('Por que tanta gentileza? O governo precisava de homens para enfrentar uma marcha de rebeldes.', 'O governo combatia'),
        u('A oferta: perdão pelos crimes e patente de capitão.', 'O convite partiu'),
        u('Parecia bom demais. E era. Foi pisar em Pernambuco, e a polícia veio atrás dele.', 'Bastou chegar'),
        u('O papel não valia nada.', 'Bastou chegar'),
        u('Ele voltou para o crime. Mas gostou do título: dez anos depois, ainda assinava capitão.', 'Lampião voltou ao crime')], pergunta='Quem enganou quem?',
      capa=dict(foto='padre_cicero_1924', titulo='LAMPIÃO,|CAPITÃO', faixa='Juazeiro do Norte, 1926'),
      yt=['A patente de capitão de Lampião não valia nada', 'O dia em que chamaram Lampião para lutar pelo governo'],
      desc='Em 1926, Lampião foi chamado a combater a Coluna Prestes em troca de perdão e de uma patente que não valia nada.', tags='Padre Cícero, Juazeiro do Norte, Coluna Prestes, cangaço, 1926'),
 dict(nome='robinhood', fala=[
        u('Um jornal de Nova York comparou Lampião a Robin Hood. Vamos ver se combina.', 'Em 1931'),
        u('Ele dava esmola? Dava. Com plateia. E a fama corria o sertão, cada vez maior.', 'Ele dava mesmo'),
        u('Agora, a parte que a fama não conta. Em 1925, o bando matou pelo menos sete pessoas. Uma era criança.', 'Agora, o outro lado'),
        u('Quatro anos depois, matou nove trabalhadores. O que eles faziam? Abriam uma estrada.', 'Em outubro de 1929'),
        f('Por que uma estrada incomodava tanto?', T),
        u('Porque ela levava a polícia até ele. O isolamento do sertão era o esconderijo.', 'Cada quilômetro', 'Por que atacar'),
        u('Robin Hood não queimava estação de trem. Lampião queimava.', 'Lampião queimava', sit=I)], pergunta='Por que a lenda venceu?',
      capa=dict(foto='lampiao_1936', titulo='ROBIN HOOD?|NÃO', faixa='a lenda de Lampião'),
      yt=['Lampião era o Robin Hood do sertão?', 'Lampião e o medo das estradas'],
      desc='O New York Times comparou Lampião a Robin Hood. Os registros contam outra história.', tags='Robin Hood, New York Times, cangaço, sertão, história do Brasil'),
 dict(nome='vinganca', fala=[
        u('Lampião dizia que virou cangaceiro para vingar o pai. Só que a conta não fecha.', 'Era o que ele dizia', 'O pai foi mesmo'),
        u('A versão dele era de cinema: o pai, um inocente, morto pela polícia. E o filho, em busca de vingança.', 'Era o que ele dizia'),
        u('O pai foi mesmo morto. Mas a briga começou antes.', 'O pai foi mesmo'),
        u('Já havia confusão com vizinhos, acusação de roubo de gado, tiroteio. E os irmãos já andavam armados.', 'Antes da morte', 'Em 1918'),
        u('E a vingança? Só pela metade. Um processo de 1922 acusa Lampião de matar o homem que teria entregado o pai.', 'E a tal vingança'),
        u('Já os apontados como principais culpados viveram décadas a mais que os irmãos cangaceiros.', 'Mas os apontados'),
        f('Mas a história era boa. E muita gente ainda conta do jeito que ele queria.', T)], pergunta='Você acreditava nessa versão?',
      capa=dict(foto='lampiao_1927', titulo='A VINGANÇA|PELA METADE', faixa='Lampião'),
      yt=['Lampião entrou no cangaço para vingar o pai?', 'A vingança de Lampião ficou pela metade'],
      desc='Lampião dizia que virou cangaceiro para vingar o pai. As fontes mostram outra ordem.', tags='cangaço, Virgolino Ferreira, sertão, Pernambuco, história do Brasil'),
 dict(nome='maria', fala=[
        u('O aniversário de Maria Bonita pode ter sido festejado no dia errado.', 'Durante anos', 'Um registro'),
        u('A data era 8 de março, Dia da Mulher. Perfeita demais, não é?', 'Durante anos'),
        u('Aí apareceu um registro de batismo no interior da Bahia. Pesquisadores dizem que é o dela.', 'Um registro'),
        u('E a data era outra: 17 de janeiro de 1910.', 'Um registro'),
        u('Tem mais. No bando, ela nem era Maria Bonita. Era dona Maria, ou a mulher do capitão.', 'No bando'),
        u('E Lampião e ela tiveram uma filha. Em segredo, a menina foi entregue a um aliado.', 'Em 1932'),
        f('Data em dúvida, nome trocado, filha escondida. O que mais a lenda não contou?', T)], pergunta='Qual outra data você acha boa demais?',
      capa=dict(foto='maria_bonita_1936', titulo='QUANDO ELA|NASCEU?', faixa='o batismo de Maria Bonita'),
      yt=['O aniversário de Maria Bonita pode estar errado', 'Maria Bonita nasceu mesmo no Dia da Mulher?'],
      desc='Pesquisadores acharam um registro de batismo que dizem ser o de Maria Bonita. Nele, ela nasceu em 17 de janeiro de 1910, e não em 8 de março de 1911.', tags='Maria Bonita, Dia da Mulher, Jeremoabo, Bahia, cangaço'),
 dict(nome='oito', fala=[
        u('Anunciaram a morte de Lampião pelo menos oito vezes. E ele lia os jornais.', 'A morte de Lampião', 'Lampião lia'),
        u('Em janeiro de 1938, foi de tuberculose, diziam. Ele estava vivo.', 'A morte de Lampião', 'A verdadeira'),
        u('Seis meses depois, a notícia correu de novo. Quem ia acreditar?', 'A verdadeira'),
        u('Só que era verdade. A polícia tinha cercado o bando ao amanhecer, numa grota em Sergipe.', 'A verdadeira'),
        u('Morreram Lampião, Maria Bonita e mais nove.', 'Morreram Lampião'),
        u('Desta vez, havia prova. Os soldados cortaram as cabeças.', 'Os soldados cortaram'),
        u('As dos dois viraram peça de museu. A família só conseguiu enterrar mais de trinta anos depois.', 'Os soldados cortaram', 'A família só')], pergunta='A que notícia falsa você já deu crédito?',
      capa=dict(foto='lampiao_1927', titulo='MORTO|8 VEZES', faixa='as notícias falsas de Lampião'),
      yt=['Lampião morreu 8 vezes antes de morrer', 'O fim de Lampião e os 30 anos sem enterro'],
      desc='Pelo menos oito vezes correu a notícia falsa da morte de Lampião, antes de 28 de julho de 1938.', tags='Angico, Sergipe, 1938, cangaço, notícias falsas'),
])

YT = dict(titulo='Lampião: o bandido que deu exclusividade a um cineasta',
 descricao='''Lampião matou, roubou e cuidou da própria imagem. Este dossiê separa a lenda do registro: a vingança pela metade, a patente de capitão que não valia nada, a derrota em Mossoró, Maria Bonita, o filme proibido e o fim na Grota do Angico. As fontes estão no comentário fixado.''',
 hashtags='#PopDocsBrasil #Lampião #HistóriaDoBrasil', hashtags_shorts='#shorts #lampião #cangaço',
 tags='Lampião, cangaço, Maria Bonita, PopDocsBrasil, história do Brasil, Nordeste',
 tags_longo='documentário, Virgolino Ferreira da Silva, Mossoró, Padre Cícero, Benjamin Abrahão, Angico, sertão, Coluna Prestes')
