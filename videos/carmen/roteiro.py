"""Carmen Miranda: A PEQUENA NOTÁVEL. Tudo que se escreve à mão fica aqui (ver motor/dossie.py). Depois de mudar: motor.py videos/carmen roteiro"""
from dossie import *

NOME = 'Carmen Miranda'
LINK = ''
SEMPRE = {}
RECONFERIR = []
F = {
 'GAZ': ('Gazeta do Povo, Carmen centenária, com Stella Caymmi', 'https://www.gazetadopovo.com.br/caderno-g/carmen-centenaria-bf0vo89woa8x328v436jrufym/'),
 'CRAVO': ('Dicionário Cravo Albin da Música Popular Brasileira: Carmen Miranda', 'https://dicionariompb.com.br/artista/carmen-miranda/'),
 'ALESP': ('Assembleia Legislativa de São Paulo, acervo histórico', 'https://www.al.sp.gov.br/noticia/?id=270370'),
 'ENCY': ('Kendall W. Brown, Women in World History, Encyclopedia.com', 'https://encyclopedia.com/women/encyclopedias-almanacs-transcripts-and-maps/miranda-carmen-1909-1955'),
 'TIME': ('TIME, lista de salários do Tesouro dos Estados Unidos relativa a 1945', 'https://time.com/archive/6785229/the-big-money'),
 'HERALD': ('Motion Picture Herald, volume 163 (1946), rendas de 1944', 'https://archive.org/stream/motionpictureher163unse/motionpictureher163unse_djvu.txt'),
 'POVO': ('DW, no O Povo, 70 anos sem Carmen Miranda (6/8/2025)', 'https://www.opovo.com.br/vidaearte/2025/08/06/70-anos-sem-carmen-miranda-por-que-a-quotpequena-notavel-quot-ganhou-fama-internacional.html'),
}

# ---------------------------------------------------------------- roteiro do longo
R = [
 # abertura
 (dict(t='photo', bg='carmen_1943', cap='Carmen Miranda', date='1943'),
  [f('Diante das câmeras de TV, Carmen Miranda perdeu o ar e dobrou os joelhos.', C, 'ALESP', 'ALESP: "teve uma súbita e rápida falta de ar, caindo sobre os seus calcanhares".', '4 de agosto de 1955, programa de Jimmy Durante.', acha='uma súbita e rápida falta de ar'),
   f('O apresentador a segurou. Ela brincou e foi até o fim. Horas depois, morreu em casa.', C, 'ALESP', 'ALESP: "mas amparada por Durante, brincaram e seguiu o script até o fim"; "Eram 3:45 da madrugada daquela sexta feira, dia 5 de agosto de 1955".', acha='seguiu o script até o fim')]),
 (dict(t='photo', bg='carmen_1935', cap='Carmen Miranda', date='1935'),
  [f('Durante 25 anos, ela foi a alegria do Brasil. Primeiro aqui, depois no mundo inteiro.', C, 'ENCY ALESP', 'ENCY: "It became Brazil\'s top-selling record of 1930". ALESP: "levou o nome do Brasil para os mais distantes cantos do mundo".', '1930 a 1955.', acha="top-selling record of 1930"),
   f('E nem tinha nascido no Brasil.', C, 'ENCY', 'ENCY: "Born on February 9, 1909, in the Portuguese town of Marco de Canavezes".', acha='in the Portuguese town of Marco de Canavezes')]),
 (dict(t='name', name='CARMEN MIRANDA', role='Cantora e atriz · 1909-1955', src='Encyclopedia.com', bg='carmen_1938'),
  [f('Este é o dossiê de Carmen Miranda.', T)]),
 (dict(t='title', dur=6, bg='rio_1930'), []),

 # 1
 cap('01', 'Quem foi Carmen Miranda?', 'rio_1930'),
 (dict(t='photo', bg='marco_canaveses', cap='Marco de Canaveses, em Portugal', date=''),
  [f('Maria do Carmo Miranda da Cunha nasceu em Marco de Canaveses, Portugal, em 9 de fevereiro de 1909.', C, 'ALESP', 'ALESP: "Maria do Carmo Miranda da Cunha nasceu em Marco de Canavezes, província do Porto, em 9 de fevereiro de 1909".', acha='em 9 de fevereiro de 1909'),
   f('Veio para o Rio de Janeiro ainda bebê. O pai era barbeiro.', C, 'CRAVO', 'CRAVO: "que exercia a profissão de barbeiro"; "vindo para o Brasil com apenas 18 meses".', 'As fontes variam de 10 meses a 2 anos: por isso "ainda bebê".', acha='que exercia a profissão de barbeiro'),
   f('O apelido Carmen veio de um tio, fã da ópera de Bizet.', C, 'POVO', 'POVO: "a ideia de apelidar a pequena Maria do Carmo Miranda da Cunha de Carmen"; "ópera homônima do compositor francês Georges Bizet"; "irmão de sua mãe".', acha='de apelidar a pequena Maria do Carmo')]),
 (dict(t='photo', bg='chapeus', cap='', date=''),
  [f('Aos 15 anos, já trabalhava em loja. Vendeu gravata e aprendeu a fazer chapéu.', C, 'CRAVO ALESP', 'CRAVO: "Com apenas 15 anos começou a trabalhar como balconista de lojas de roupas femininas, de chapéus e gravatas". ALESP: "onde aprendeu o ofício".', acha='Com apenas 15 anos começou a trabalhar'),
   f('Anos depois, o mundo ia copiar o que ela punha na cabeça.', C, 'ALESP', 'ALESP: "Anos depois, usaria sua habilidade na confecção dos seus famosos turbantes"; "Suas roupas, sapatos e turbantes foram copiados pelos maiores magazines dos Estados Unidos".', acha='na confecção dos seus famosos turbantes')]),
 (dict(t='fact', kicker='O NOME ARTÍSTICO', big='5 DE MARÇO DE 1929', sub='a primeira vez como Carmen Miranda', src='Dicionário Cravo Albin', bg='radio'),
  [f('Em 1929, cantou no rádio com outro nome: Carmen Miranda. Era para o pai não descobrir.', C, 'CRAVO', 'CRAVO: "no dia 5 de março de 1929, apresentou-se pela primeira vez com o nome de Carmen Miranda, na tentativa de enganar o pai".', acha='na tentativa de enganar o pai'),
   f('Um dia, ele descobriu. Ficou furioso. Mas a filha já era famosa demais para parar.', C, 'ENCY', 'ENCY: "When he discovered her ruse, Carmen\'s father was furious, but by then there was nothing that could hold back her rising fame".', acha='When he discovered her ruse')]),

 # 2
 cap('02', 'Como ela virou a voz do Brasil?', 'carmen_1930'),
 (dict(t='fact', kicker='"TAÍ"', big='35 MIL DISCOS', sub='gravado em 27 de janeiro de 1930', src='Assembleia Legislativa de São Paulo', bg='carmen_1930'),
  [f('Em janeiro de 1930, ela gravou uma marchinha chamada "Pra você gostar de mim".', C, 'ALESP', 'ALESP: "Em 27 de janeiro de 1930, gravou aquele que seria um dos maiores sucessos na história da música popular brasileira".', acha='Em 27 de janeiro de 1930, gravou'),
   f('O povo chamou de "Taí". Vendeu 35 mil discos em um mês. Para a época, um número gigante.', C, 'POVO ALESP', 'POVO: "Em um mês, o disco vendeu 35 mil cópias". ALESP: "A venda desse disco atingiu o estratosférico número de 35 mil cópias".', acha='Em um mês, o disco vendeu 35 mil cópias')]),
 (dict(t='photo', bg='mayrink_1932', cap='Rádio Mayrink Veiga, no Rio', date=''),
  [f('Vieram o rádio, o cinema e as viagens: oito vezes a Buenos Aires.', C, 'ALESP', 'ALESP: "realizou entre 1931 e 1938 oito viagens a Buenos Aires".', acha='oito viagens a Buenos Aires'),
   f('Ela virou a cantora de rádio mais cara do Brasil.', C, 'CRAVO', 'CRAVO: "foi também a cantora de Rádio mais cara do Brasil".', acha='a cantora de Rádio mais cara do Brasil'),
   f('Foi um locutor, César Ladeira, quem criou o apelido: a Pequena Notável. Carmen tinha um metro e cinquenta e poucos.', C, 'ALESP', 'ALESP: "autor do cognome"; "já que Carmen Miranda tinha apenas 1.53 cm de altura".', acha='já que Carmen Miranda tinha apenas')]),

 (dict(t='photo', bg='sp_1937', cap='São Paulo', date=''),
  [f('Em São Paulo, em 1937, o público a carregou nos ombros do teatro até a sacada da rádio Record. Dali, ela cantou para a multidão.', C, 'ALESP', 'ALESP: "após o espetáculo foi carregada em triunfo da Rua 24 de Maio"; "até a sacada da Record, na Praça da República, de onde cantou para uma multidão".', acha='foi carregada em triunfo')]),

 (dict(t='fact', kicker='NO RÁDIO, ANOS 30', big='O MESMO CACHÊ DOS HOMENS', sub='e contrato de exclusividade', src='DW, no O Povo, 2025', bg='carmen_1935'),
  [f('Assinou contrato de exclusividade com uma rádio e ganhava o mesmo que os homens.', A, 'POVO', 'POVO: ""Carmen se tornou a primeira artista a ter contrato de exclusividade com uma rádio, a Mayrink Veiga. Ganhava o mesmo que os homens"".', 'Afirmação do jornalista Leonardo Bruno.', acha='Ganhava o mesmo que os homens'),
   f('Falava palavrão, contava piada e usava maiô. Na época, chamavam isso de mulher avançada.', A, 'POVO', 'POVO: "Era considerada uma mulher ‘avançada\' porque falava palavrão, contava piada e usava maiô".', acha='porque falava palavrão, contava piada')]),

 # 3
 cap('03', 'De onde veio a roupa de baiana?', 'carmen_1938'),
 (dict(t='photo', bg='baianas', cap='Baianas', date=''),
  [f('A roupa mais famosa de Carmen não era dela. Era das mulheres negras da Bahia.', C, 'ENCY', 'ENCY: "the African-inspired samba and the women\'s traditional dress"; "many of the African slaves imported by the planters"; "appearing on stage in bahiana clothing".', 'A fonte fala do traje tradicional das mulheres, ligado à herança africana na Bahia.', acha='appearing on stage in bahiana clothing'),
   f('E a canção que ela cantou vestida assim entrou no filme por causa de um preço.', C, 'CRAVO', 'CRAVO: "Como o compositor exigiu um preço altíssimo por sua inclusão no filme".', acha='exigiu um preço altíssimo')]),
 (dict(t='photo', bg='caymmi', cap='Dorival Caymmi', date=''),
  [f('Em "Banana da Terra", ela ia cantar músicas de Ary Barroso. Ele cobrou caro demais, e a produção pediu outro compositor.', C, 'CRAVO', 'CRAVO: "interpretaria duas músicas de Ary Barroso"; "arranjassem outro compositor que tivesse composições com temática baiana".', acha='interpretaria duas músicas de Ary Barroso'),
   f('Aí se lembraram de um jovem que tinha uma canção sobre a Bahia. Era Dorival Caymmi.', C, 'GAZ CRAVO', 'GAZ: "lembraram que havia um jovem baiano que tinha uma música que falava da Bahia". CRAVO: "A cantora lembrou-se de um jovem que lhe mostrara uma música que registrava as belezas da Bahia. Era Dorival Caymmi".', 'As versões divergem sobre quem se lembrou: Carmen, ou Braguinha e Mário Lago.', acha='lembraram que havia um jovem baiano'),
   f('A música era "O que é que a baiana tem?". Para cantar, ela se vestiu de baiana.', C, 'CRAVO', 'CRAVO: "apareceu pela primeira vez com o traje de baiana que a imortalizaria".', acha='com o traje de baiana que a imortalizaria')]),
 (dict(t='fact', kicker='O FIGURINO', big='QUASE 3 QUILOS', sub='só de turbante', src='DW, no O Povo, 2025', bg='carmen_1938'),
  [f('Com o tempo, a roupa cresceu: turbante de quase três quilos e salto altíssimo. A Pequena Notável ficava enorme.', I, 'POVO ENCY', 'POVO: "saltos plataformas (de impressionantes 20,5 centímetros!) e turbantes recheados de frutas tropicais (de quase 3 quilos!)". ENCY: "five-inch platform heels".', 'As fontes divergem sobre o salto: 20,5 centímetros ou cinco polegadas.', acha='Carmen gostava de usar saltos plataformas')]),

 # 4
 cap('04', 'Como ela conquistou a América?', 'navio_ny'),
 (dict(t='quote', q='Sem eles, não vou!', who='Carmen ao empresário Lee Shubert', src='DW, no O Povo, 2025', bg='bando_da_lua'),
  [f('Em fevereiro de 1939, um empresário da Broadway, Lee Shubert, viu Carmen no Cassino da Urca e fez um convite. Só para ela.', C, 'CRAVO POVO', 'CRAVO: "Em fevereiro de 1939, em uma apresentação no Cassino da Urca, foi vista pelo empresário Lee Schubert". POVO: "não incluía os sete integrantes do grupo Bando da Lua".', acha='foi vista pelo empresário Lee Schubert'),
   f('E os meus rapazes, ela perguntou. Era o Bando da Lua, o grupo que a acompanhava.', A, 'POVO', 'POVO: ""E os meus rapazes?", perguntou a cantora".', acha='E os meus rapazes?'),
   f('Não posso levar, ele disse. E ela: sem eles, não vou!', A, 'POVO', 'POVO: ""Não posso levá-los”, respondeu Shubert. "Sem eles, não vou!", decidiu".', acha='Sem eles, não vou!')]),
 (dict(t='quote', q='Não entendem patavinas do que canto.', who='Carmen, em carta ao amigo Almirante', src='DW, no O Povo, 2025', bg='broadway'),
  [f('Em maio, ela embarcou para Nova York com quatro músicos do grupo.', C, 'ENCY CRAVO', 'ENCY: "She sailed for New York on May 4, 1939". CRAVO: "ao lado de quatro integrantes do Bando da Lua".', acha='She sailed for New York on May 4, 1939'),
   f('Cantava em português, por poucos minutos, e virou a sensação do espetáculo.', C, 'ENCY', 'ENCY: "Although her act was brief and sung in Portuguese, she was the hit of the show".', acha='her act was brief and sung in Portuguese'),
   f('Escreveu a um amigo: não entendem patavinas do que canto, mas dizem que sou a artista estrangeira mais sensacional que apareceu aqui.', C, 'POVO', 'POVO: ""Não entendem patavinas do que canto, mas dizem que sou a artista estrangeira mais sensacional que até hoje apareceu aqui"".', acha='Não entendem patavinas do que canto')]),

 (dict(t='photo', bg='vitrine_ny', cap='', date=''),
  [f('As grandes lojas americanas copiaram as roupas, os sapatos e os turbantes dela.', C, 'ALESP', 'ALESP: "Suas roupas, sapatos e turbantes foram copiados pelos maiores magazines dos Estados Unidos".', acha='foram copiados pelos maiores magazines'),
   f('A moça que fazia chapéu para as freguesas do Rio agora ditava moda em Nova York.', I, 'ALESP', 'ALESP: "depois outra de chapéus, onde aprendeu o ofício".', acha='onde aprendeu o ofício')]),

 # 5
 cap('05', 'Por que a elite virou a cara para ela?', 'cassino_urca'),
 (dict(t='photo', bg='carmen_rio_1940', cap='Rio de Janeiro', date='1940'),
  [f('Em julho de 1940, Carmen voltou ao Rio em triunfo. Desfilou em carro aberto, com o povo na rua.', C, 'ALESP', 'ALESP: "Em julho de 1940, retornou ao Brasil, e em carro aberto, teve uma triunfal acolhida pelas ruas do Rio de Janeiro".', acha='e em carro aberto, teve uma triunfal acolhida'),
   f('Dias depois, foi cantar no Cassino da Urca, para a elite da cidade. Cumprimentou a plateia em inglês.', C, 'ENCY', 'ENCY: "She greeted the audience in English"; "the elite of Rio".', acha='She greeted the audience in English'),
   f('A plateia gelou. Diziam que ela tinha voltado americanizada.', C, 'ALESP CRAVO', 'ALESP: "teve fria recepção, acusada de se ter americanizado". CRAVO: "sendo então recebida com frieza por uma platéia seleta".', 'A Encyclopedia.com fala em vaias; Ruy Castro nega. Ficamos na frieza, em que todos concordam.', acha='teve fria recepção, acusada de se ter americanizado')]),
 (dict(t='quote', q='Disseram que eu voltei americanizada.', who='Título do samba que ela levou ao mesmo palco', src='Dicionário Cravo Albin', bg='cassino_urca'),
  [f('Uma biografia conta que Carmen saiu do palco chorando e cancelou os outros shows.', A, 'ENCY', 'ENCY: "Miranda left the stage in tears and immediately canceled the remainder of her schedule at the Cassino".', acha='Miranda left the stage in tears'),
   f('A resposta veio no mesmo cassino, com um samba novo. O título já dizia tudo: "Disseram que eu voltei americanizada".', C, 'CRAVO', 'CRAVO: "dois meses depois voltou ao Cassino para show em que apresentou com êxito “Disseram que eu voltei americanizada”".', acha='dois meses depois voltou ao Cassino'),
   f('Foi um sucesso. Mas doeu. Ela só voltaria ao Brasil 14 anos depois.', C, 'ENCY ALESP', 'ENCY: "the snub by Rio\'s elite pained and depressed her, and Miranda delayed her next return to Brazil for several years". ALESP: "depois de 14 anos de ausência".', acha='pained and depressed her')]),

 # 6
 cap('06', 'Ela foi a mulher mais bem paga dos Estados Unidos?', 'hollywood'),
 (dict(t='photo', bg='carmen_1941', cap='Carmen Miranda em "Uma Noite no Rio"', date='1941'),
  [f('Hollywood precisava dela. Em plena Segunda Guerra, os Estados Unidos queriam a América Latina por perto, e os filmes ajudavam.', C, 'ENCY', 'ENCY: "producing films that would strengthen the ties between the nations of the Western Hemisphere"; "Miranda fit perfectly with Hollywood\'s political and business needs".', acha='strengthen the ties between the nations'),
   f('Em março de 1941, Carmen deixou as mãos e os sapatos no cimento do Teatro Chinês. Foi a primeira latino-americana a receber essa honra.', C, 'ALESP', 'ALESP: "Em 24 de março de 1941, foi a primeira latino-americana"; "a honra de colocar suas mãos e sapatos no cimento da calçada do Teatro Chinês".', acha='foi a primeira latino-americana')]),
 (dict(t='cols', kicker='NAS LISTAS DA ÉPOCA', cols=[['Renda de 1944', 'Carmen Miranda, 201 mil dólares'], ['Salários de 1945', 'Ginger Rogers, 292 mil dólares']], src='Motion Picture Herald, 1946; TIME', bg='hollywood'),
  [f('Quase todo mundo repete que ela foi a mulher mais bem paga dos Estados Unidos, com 201 mil dólares num ano. E uma revista de cinema da época diz isso mesmo, na lista de 1944.', C, 'HERALD ENCY', 'HERALD: "led all of the women money-makers". ENCY: "This made her the highest-paid woman in the United States".', 'A Encyclopedia.com põe o mesmo valor em 1945; a revista de 1946, na lista de 1944. A Time dá Betty Grable como a primeira do ano anterior.', acha='led all of the women money-makers'),
   f('Já a revista Time dá outro nome para aquele ano: Betty Grable. E, em 1945, a primeira era a atriz Ginger Rogers, com 292 mil.', C, 'TIME', 'TIME: "Betty Grable, last year’s winner"; ""Ginger Rogers ($292,159) was ahead of Deanna Durbin by $30,000"; "the Treasury report for the calendar year 1945".', acha='was ahead of Deanna Durbin'),
   f('A lista da Time só contava salário pago por empresa. Então o certo é dizer: uma das mais bem pagas.', I, 'TIME', 'TIME: "It listed only salaries paid by companies".', acha='It listed only salaries paid by companies')]),
 (dict(t='fact', kicker='O CONTRATO COM LEE SHUBERT', big='50%', sub='era a parte do empresário', src='Encyclopedia.com', bg='carmen_1943'),
  [f('E nem sempre o dinheiro ficou com ela. No começo da carreira americana, metade ia para o empresário Lee Shubert.', C, 'ENCY', 'ENCY: "Miranda resented having to pay 50% to Lee Shubert, who had signed her to the original, exploitative contract".', acha='having to pay 50% to Lee Shubert'),
   f('Em 1942, ela pagou para se livrar do contrato.', C, 'ENCY', 'ENCY: "In 1942, she bought her way out of it".', acha='she bought her way out of it')]),

 (dict(t='photo', bg='cartaz_filme', cap='', date=''),
  [f('No primeiro filme americano, a confusão era total: uma brasileira, vestida de baiana, cantando em português, no papel de argentina.', C, 'ENCY', 'ENCY: "no one seemed to worry about the suitability of a Brazilian singing in Portuguese and dressed as a Bahian yet posing as an Argentine".', acha='yet posing as an Argentine'),
   f('Hollywood não ligou. Nem o público americano, que adorou.', C, 'ENCY', 'ENCY: "U.S. audiences loved the film".', acha='U.S. audiences loved the film')]),

 (dict(t='fact', kicker='UM FILME DE 1943', big='BANANAS DEMAIS', sub='para a censura do governo Vargas', src='Encyclopedia.com', bg='carmen_1943'),
  [f('Em 1943, um diretor pôs bananas e morangos na cabeça dela e a cercou de dançarinas com bananas enormes.', C, 'ENCY', 'ENCY: "outfitted her in an outlandish banana-and-strawberry headdress and surrounded her with scantily clad dancers wearing tall bananas on their heads".', acha='an outlandish banana-and-strawberry headdress'),
   f('Os americanos amaram. No Brasil, o filme irritou a censura de Getúlio Vargas.', C, 'ENCY', 'ENCY: "drew the wrath of Getúlio Vargas\' censors"; "Yet American audiences loved her campy performance".', acha='American audiences loved her campy performance')]),

 # 7
 cap('07', 'Qual foi o preço do sorriso?', 'carmen_1943'),
 (dict(t='photo', bg='carmen_1943', cap='Carmen Miranda', date='1943'),
  [f('As frutas na cabeça foram virando caricatura. E a guerra acabou.', C, 'ENCY', 'ENCY: "her Bahian image had become a caricature of itself"; "As soon as World War II ended, the U.S. saw no need to continue its Pan-American campaign".', acha='had become a caricature of itself'),
   f('Hollywood já não precisava tanto da América Latina. Os papéis bons rarearam.', C, 'ENCY', 'ENCY: "peace cut into her film opportunities".', acha='peace cut into her film opportunities')]),
 (dict(t='photo', bg='londres_1948', cap='Carmen Miranda em Londres', date='1948'),
  [f('Carmen não parou. Fez shows na Inglaterra, no Havaí e pela Europa, da Itália à Escandinávia.', C, 'ALESP', 'ALESP: "Em 1948, foi contratada para uma turnê na Inglaterra"; "uma temporada ao Havaí"; "percorrendo desde a Itália até os países escandinavos".', acha='percorrendo desde a Itália até os países escandinavos'),
   f('Tomava remédio para acordar e remédio para dormir. A depressão a levou a uma clínica, onde recebeu choques elétricos.', C, 'ENCY', 'ENCY: "she increasingly turned to amphetamines, sleeping pills, and alcohol"; "prescribed a series of electric shock treatments in a Palm Springs sanitorium".', 'Dito uma vez, sem detalhe. Fim de 1953 (Encyclopedia.com) ou início de 1954 (Cravo Albin): a data fica fora da voz.', acha='a series of electric shock treatments')]),
 (dict(t='photo', bg='congonhas_1954', cap='Aeroporto de Congonhas', date=''),
  [f('Em dezembro de 1954, enfim, o Brasil. Ela desceu do avião em São Paulo, viu os velhos amigos do rádio e não conseguiu falar.', C, 'ALESP', 'ALESP: "Em 3 de dezembro de 1954, depois de 14 anos de ausência"; "emocionada, não conseguiu falar, o choro embargou sua voz".', acha='o choro embargou sua voz'),
   f('Passou quatro meses entre a família, os teatros e as festas. Melhorou. E voltou para o trabalho, nos Estados Unidos.', C, 'ALESP ENCY', 'ALESP: "Durante quatro meses, compareceu a teatros e festas". ENCY: "She recovered some of her strength and mental stability".', acha='Durante quatro meses, compareceu a teatros e festas')]),

 # 8
 cap('08', 'Como foi a última noite de Carmen?', 'estudio_tv'),
 (dict(t='photo', bg='estudio_tv', cap='', date=''),
  [f('Na noite de 4 de agosto de 1955, ela gravou o programa do comediante Jimmy Durante. Foi ali que o ar faltou. Não consigo respirar, ela disse, sorrindo.', C, 'ALESP POVO', 'POVO: ""Não consigo respirar", arriscou um sorriso". ALESP: "Na noite de 4 de agosto de 1955, participou, em companhia de cômico Jimmy Durante, da gravação de um programa de televisão".', acha='Na noite de 4 de agosto de 1955'),
   f('Depois ainda recebeu amigos em casa e lembrou coisas do Brasil. De madrugada, o coração parou. Tinha 46 anos.', C, 'ALESP CRAVO', 'ALESP: "seguiu para sua casa, onde conversaram, beberam e rememoram algumas coisas do Brasil"; "um fulminante ataque cardíaco". CRAVO: "com apenas 46 anos".', acha='rememoram algumas coisas do Brasil')]),
 (dict(t='fact', kicker='RIO, AGOSTO DE 1955', big='MEIO MILHÃO', sub='de pessoas no cortejo, na estimativa mais repetida', src='Dicionário Cravo Albin', bg='cortejo'),
  [f('Uma semana depois, o corpo dela chegou ao Rio de avião. Cruzou a cidade num caminhão dos bombeiros, coberto pela bandeira do Brasil.', C, 'ALESP', 'ALESP: "pousava no Aeroporto do Galeão"; "Em um caminhão aberto do Corpo de Bombeiros do Distrito Federal e envolto com a Bandeira Nacional".', acha='Em um caminhão aberto do Corpo de Bombeiros'),
   f('Fala-se em meio milhão de pessoas na rua.', A, 'CRAVO', 'CRAVO: "uma multidão de fãs calculada em cerca de meio milhão de pessoas".', acha='calculada em cerca de meio milhão de pessoas'),
   f('O velho amigo Almirante tentou ler o adeus e não conseguiu. Quem o amparou foi Dorival Caymmi, o rapaz da canção da baiana.', C, 'ALESP', 'ALESP: "tentou ler sua mensagem de Adeus, mas as lágrimas embaraçaram"; "sendo amparado pelo compositor".', acha='tentou ler sua mensagem de Adeus')]),
 (dict(t='photo', bg='carmen_1935', cap='Carmen Miranda', date='1935'),
  [f('Enquanto o cortejo passava, uma chuva de papel picado caiu sobre a avenida. Era agosto, mas parecia Carnaval.', C, 'CRAVO', 'CRAVO: "Ao passar pela Avenida Rio Branco, uma chuva de papel picado deu à cena mais emoção".', '"Parecia Carnaval" é imagem do canal.', acha='uma chuva de papel picado'),
   f('Disseram que ela tinha voltado americanizada. No fim, o Brasil a cobriu com a própria bandeira.', T)]),
 (dict(t='end'), [f('Este dossiê foi feito só com fontes públicas, listadas no comentário fixado.', T)]),
 (dict(t='end', credits=True, bg='carmen_1938'), [f('Se essa história te fez pensar, inscreva-se no canal e compartilhe com os amigos.', T), f('Toda semana, um novo vídeo. Até mais!', T)]),
]

# ---------------------------------------------------------------- os 7 Shorts: abertura nova + voz do longo
ANO = dict(carmen_1930=1930, carmen_1935=1935, carmen_1938=1938, carmen_1941=1941, carmen_1943=1943, londres_1948=1948, mayrink_1932=1932)
SEMANA = dict(comeca='2027-02-09', shorts=[
 dict(nome='ultima', fala=[
        u('Carmen Miranda perdeu o ar na frente das câmeras. E sorriu.', 'Diante das câmeras', 'Na noite de 4'),
        u('É agosto de 1955. Ela grava um programa de TV e, de repente, os joelhos dobram.', 'Na noite de 4', 'Diante das câmeras'),
        u('O apresentador a segura. Não consigo respirar, ela diz. E continua.', 'O apresentador', 'Na noite de 4'),
        u('Vai até o fim. Volta para casa, recebe os amigos, lembra coisas do Brasil.', 'O apresentador', 'Depois ainda'),
        u('De madrugada, o coração para. Carmen tinha 46 anos.', 'Depois ainda'),
        u('Anos antes, a elite do Rio tinha virado a cara para ela.', 'A plateia gelou', 'Dias depois'),
        u('Quando o corpo chegou, fala-se em meio milhão de pessoas na rua.', 'Fala-se em', 'Uma semana depois')], pergunta='Quem hoje teria uma despedida assim?',
      capa=dict(foto='carmen_1943', titulo='A ÚLTIMA|NOITE', faixa='Carmen Miranda, 1955'),
      yt=['A última noite de Carmen Miranda', 'Carmen Miranda passou mal na gravação e foi até o fim'],
      desc='Em 4 de agosto de 1955, Carmen Miranda sentiu falta de ar numa gravação de TV e seguiu até o fim. Morreu horas depois, em casa.', tags='Jimmy Durante, 1955, Almirante, Dorival Caymmi, velório'),
 dict(nome='baiana', fala=[
        u('Carmen Miranda só cantou "O que é que a baiana tem" no cinema porque alguém cobrou caro demais.', 'Em "Banana da Terra"', 'A música era'),
        u('Ela ia cantar músicas de Ary Barroso num filme. Ele deu o preço, e a produção foi atrás de outro.', 'Em "Banana da Terra"'),
        u('Aí se lembraram de um rapaz com uma canção sobre a Bahia. Um tal de Dorival Caymmi.', 'Aí se lembraram'),
        u('A música perguntava: o que é que a baiana tem? E ela se vestiu para responder.', 'A música era'),
        u('Com o tempo, a roupa cresceu: turbante de quase três quilos, salto altíssimo.', 'Com o tempo'),
        u('As lojas americanas copiaram.', 'As grandes lojas'),
        u('Só que aquela roupa já tinha dona, muito antes dela: as mulheres negras da Bahia.', 'A roupa mais famosa')], pergunta='O que mais o Brasil deve às baianas?',
      capa=dict(foto='carmen_1938', titulo='A ROUPA|DE BAIANA', faixa='de onde ela veio'),
      yt=['De onde veio a roupa de baiana de Carmen Miranda', 'A música cara que pôs Dorival Caymmi no filme de Carmen Miranda'],
      desc='Ary Barroso cobrou caro, Dorival Caymmi entrou no filme e Carmen Miranda se vestiu de baiana.', tags='Dorival Caymmi, Ary Barroso, O que é que a baiana tem, Banana da Terra, Carnaval, Bahia'),
 dict(nome='gelo', fala=[
        u('Carmen Miranda cumprimentou a plateia em inglês. E o clima acabou ali.', 'Dias depois', 'A plateia gelou'),
        u('Julho de 1940. Ela volta dos Estados Unidos famosa, e o povo vai para a rua.', 'Em julho de 1940'),
        u('Dias depois, canta para a elite do Rio, no Cassino da Urca. Fala em inglês. E a plateia gela.', 'Dias depois', 'A plateia gelou'),
        u('Diziam que ela tinha voltado americanizada. Uma biografia conta que ela saiu do palco chorando.', 'A plateia gelou', 'Uma biografia'),
        u('Agora vem a parte boa. Ela voltou ao mesmo cassino. Com um samba novo.', 'A resposta veio'),
        u('O título? Disseram que eu voltei americanizada.', 'A resposta veio'),
        u('Foi um sucesso. Mas doeu: ela só voltaria ao Brasil 14 anos depois.', 'Foi um sucesso')], pergunta='O público foi injusto com ela?',
      capa=dict(foto='cassino_urca', titulo='AMERICANIZADA?', faixa='o gelo no Cassino da Urca'),
      yt=['O dia em que a elite do Rio virou a cara para Carmen Miranda', 'Disseram que ela voltou americanizada'],
      desc='Em 1940, Carmen Miranda foi recebida com festa na rua e com frieza no Cassino da Urca. A resposta veio em samba.', tags='Cassino da Urca, Disseram que eu voltei americanizada, samba, 1940, Rio de Janeiro'),
 dict(nome='paga', fala=[
        u('Todo mundo repete que Carmen Miranda foi a mulher mais bem paga dos Estados Unidos. Fomos conferir.', 'Quase todo mundo'),
        u('Uma revista de cinema da época diz que sim: 201 mil dólares, na lista de 1944.', 'Quase todo mundo'),
        u('Já a revista Time dá outro nome para aquele ano.', 'Já a revista Time'),
        u('E, em 1945, a primeira é Ginger Rogers, atriz. 292 mil.', 'Já a revista Time'),
        u('E tem mais um detalhe. No começo, metade do que Carmen ganhava ia para o empresário.', 'E nem sempre'),
        u('Em 1942, ela pagou para se livrar do contrato.', 'Em 1942'),
        u('Então o certo é: uma das mais bem pagas. E ainda teve de comprar a própria liberdade.', 'A lista da Time só', 'Em 1942', sit=I)], pergunta='Qual outra frase todo mundo repete sem conferir?',
      capa=dict(foto='carmen_1941', titulo='A MAIS BEM|PAGA?', faixa='as listas da época'),
      yt=['Carmen Miranda foi a mulher mais bem paga dos EUA?', 'Quem era a mulher mais bem paga dos Estados Unidos?'],
      desc='Uma lista da época põe Carmen Miranda em primeiro entre as mulheres. A de 1945, publicada pela Time, traz Ginger Rogers.', tags='Ginger Rogers, Hollywood, Time, 1945, salário'),
 dict(nome='rapazes', fala=[
        u('A Broadway chamou Carmen Miranda. E ela disse: assim, não vou.', 'Em fevereiro de 1939', 'Não posso levar'),
        u('Rio, 1939. Um empresário americano vê Carmen no Cassino da Urca e faz o convite. Só para ela.', 'Em fevereiro de 1939'),
        u('E os meus rapazes, ela pergunta. Eram os músicos dela.', 'E os meus rapazes'),
        u('Não posso levar, ele diz. E ela: sem eles, não vou!', 'Não posso levar'),
        f('Quem você acha que cedeu?', T),
        u('Em maio, ela embarcou para Nova York. Com quatro deles.', 'Em maio'),
        u('Cantava em português. E escreveu a um amigo: não entendem patavinas do que canto.', 'Cantava em português', 'Escreveu a um amigo'),
        u('Mesmo assim, virou a sensação do espetáculo.', 'Cantava em português')], pergunta='Você recusaria a Broadway pelos amigos?',
      capa=dict(foto='bando_da_lua', titulo='SEM ELES,|NÃO VOU', faixa='Carmen e o Bando da Lua'),
      yt=['Carmen Miranda quase recusou a Broadway', 'Sem eles, não vou: Carmen Miranda e o Bando da Lua'],
      desc='O convite de Lee Shubert era só para Carmen Miranda. Ela exigiu levar os músicos.', tags='Bando da Lua, Broadway, Lee Shubert, Nova York, 1939'),
 dict(nome='pai', fala=[
        u('Carmen Miranda cantava escondida do pai. E o disfarce era o nome.', 'Em 1929'),
        u('O nome dela era Maria do Carmo. Tinha nascido em Portugal e veio para o Rio ainda bebê.', 'Maria do Carmo', 'Veio para o Rio'),
        u('O pai era barbeiro. E não podia nem sonhar que a filha cantava no rádio.', 'Veio para o Rio', 'Em 1929'),
        u('Um tio, fã de ópera, tinha dado a ela um apelido: Carmen. Foi com ele que ela entrou no ar.', 'O apelido Carmen', 'Em 1929'),
        u('O plano deu certo. Até o dia em que ele descobriu.', 'Um dia, ele'),
        u('Ficou furioso. Mas já era tarde: a filha dele era famosa.', 'Um dia, ele'),
        u('E o disfarce virou um dos nomes mais conhecidos do Brasil.', 'Durante 25 anos', sit=I)], pergunta='O que você já escondeu dos seus pais?',
      capa=dict(foto='carmen_1930', titulo='O NOME|SECRETO', faixa='antes de ser Carmen'),
      yt=['Por que Carmen Miranda mudou de nome', 'O símbolo do Brasil nasceu em Portugal'],
      desc='Maria do Carmo nasceu em Portugal e cantou como Carmen Miranda para o pai não descobrir.', tags='Portugal, Marco de Canaveses, rádio, 1929, nome artístico'),
 dict(nome='tai', fala=[
        u('O povo trocou o nome desta música. E ela transformou Carmen Miranda em estrela.', 'O povo chamou', 'Em janeiro de 1930'),
        u('Janeiro de 1930. Uma moça de vinte anos grava uma marchinha.', 'Em janeiro de 1930', 'Maria do Carmo'),
        u('No disco, o título era Pra você gostar de mim. Mas o povo só chamava de Taí.', 'O povo chamou', 'Em janeiro de 1930'),
        u('Em um mês, 35 mil discos. Para a época, um número gigante.', 'O povo chamou'),
        u('Ela virou a cantora de rádio mais cara do Brasil. E que tamanho você acha que ela tinha?', 'Ela virou a cantora'),
        u('Um metro e cinquenta e poucos. E um apelido, dado por um locutor: a Pequena Notável.', 'Foi um locutor')], pergunta='Qual marchinha não pode faltar no Carnaval?',
      capa=dict(foto='carmen_1930', titulo='35 MIL|DISCOS', faixa='o estouro de Taí'),
      yt=['A marchinha que fez Carmen Miranda estourar', 'Carmen Miranda e os 35 mil discos de Taí'],
      desc='"Taí" vendeu 35 mil cópias em 1930 e lançou Carmen Miranda, que se tornaria a cantora de rádio mais cara do Brasil.', tags='Taí, marchinha, Carnaval, César Ladeira, rádio, 1930'),
])

YT = dict(titulo='Carmen Miranda: a noite em que o ar faltou, e ela não parou',
 descricao='''Nasceu em Portugal, fez chapéu para outras mulheres e virou a cara do Brasil no mundo. Este dossiê conta a canção da baiana que entrou no filme porque outra saiu cara, o "sem eles, não vou" para a Broadway, o gelo no Cassino da Urca, a conta da mulher mais bem paga dos Estados Unidos e a última noite, em 1955. As fontes estão no comentário fixado.''',
 hashtags='#PopDocsBrasil #CarmenMiranda #Carnaval', hashtags_shorts='#shorts #carmenmiranda #carnaval',
 tags='Carmen Miranda, Pequena Notável, PopDocsBrasil, Carnaval, música brasileira, Hollywood',
 tags_longo='documentário, biografia, Taí, O que é que a baiana tem, Dorival Caymmi, Bando da Lua, Cassino da Urca, Broadway, Ginger Rogers')
