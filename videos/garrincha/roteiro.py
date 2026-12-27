"""Garrincha: A ALEGRIA DO POVO. Tudo que se escreve à mão fica aqui (ver motor/dossie.py). Depois de mudar: motor.py videos/garrincha roteiro"""
from dossie import *

NOME = 'Garrincha'
LINK = ''
SEMPRE = {}
RECONFERIR = []
F = {
 'NYT': ('Jeré Longman, The New York Times, na Folha de S.Paulo (11/7/2026)', 'https://bresserpereira.org.br/images/26.07-Garrincha_heroi_alegria_do_povo.pdf'),
 'SESC': ('Sesc São Paulo, com trechos da biografia de Ruy Castro', 'https://portal.sescsp.org.br/online/artigo/compartilhar/9946_ANJO+EXTRAORDINARIO'),
 'LANCE': ('Lance!, os caras das Copas: Garrincha', 'https://www.lance.com.br/copa-do-mundo/caras-das-copas-garrincha-genio-que-chamou-responsa.html'),
 'JB': ('Jornal do Brasil, 30 anos sem Garrincha (19/1/2013)', 'https://www.jb.com.br/esportes/noticias/2013/01/19/amp/ha-30-anos-o-futebol-perdia-garrincha-o-anjo-das-pernas-tortas.html'),
 'AJ': ('Al Jazeera, Garrincha: Brazil’s Joy of the People (13/12/2022)', 'https://www.aljazeera.com/features/2022/12/13/football-portraits-manuel-francisco-dos-santos-aka-garrincha'),
 'USP': ('USP, Portal Contemporâneo da América Latina e Caribe: Garrincha', 'https://sites.usp.br/portalatinoamericano/garrincha-mane'),
 'JP': ('Jovem Pan, velado no Maracanã', 'https://jovempan.com.br/?p=6305'),
 'JP2': ('Jovem Pan, a despedida de 1973', 'https://jovempan.com.br/?p=4745'),
}

# ---------------------------------------------------------------- roteiro do longo
R = [
 # abertura
 (dict(t='photo', bg='garrincha_1962', cap='Garrincha', date='1962'),
  [f('Pelé e Garrincha jogaram juntos 40 vezes pela Seleção. Não perderam nenhuma.', C, 'AJ LANCE', 'AJ: "Brazil never lost in 40 games". LANCE: "jamais perderam com a camisa do Brasil juntos, com 36 vitórias e quatro empates".', acha='never lost in 40 games'),
   f('Um virou rei. O outro não conseguiu nem empréstimo para comprar uma casa.', C, 'AJ', 'AJ: "He did not even have enough to help secure a loan to buy a house".', acha='secure a loan to buy a house')]),
 (dict(t='photo', bg='pernas', cap='As pernas de Garrincha', date='1962'),
  [f('Ele tinha as pernas tortas, uma mais curta que a outra. Um médico chegou a chamá-lo de aleijado.', C, 'AJ', 'AJ: "A doctor would later examine him and declare him a “cripple”".', 'A palavra é da fonte, usada para mostrar o erro do médico.', acha='A doctor would later examine him'),
   f('E foi com essas pernas que ele fez o mundo rir.', C, 'NYT', 'NYT: "o estádio se encheu de risos".', acha='o estádio se encheu de risos')]),
 (dict(t='name', name='GARRINCHA', role='Ponta-direita · 1933-1983', src='The New York Times, na Folha, 2026', bg='garrincha_1962'),
  [f('Este é o dossiê de Mané Garrincha.', T)]),
 (dict(t='title', dur=6, bg='maracana'), []),

 # 1
 cap('01', 'Quem foi Garrincha?', 'pau_grande'),
 (dict(t='photo', bg='pau_grande', cap='Pau Grande, em Magé', date=''),
  [f('Manuel Francisco dos Santos nasceu em 28 de outubro de 1933, em Pau Grande, uma vila de Magé, no estado do Rio. Os avós tinham sido escravizados.', C, 'NYT', 'NYT: "Manuel Francisco dos Santos nasceu em 28 de outubro de 1933, em uma família empobrecida na vila de Pau Grande"; "seus avós haviam sido escravizados".', acha='nasceu em 28 de outubro de 1933'),
   f('A irmã Rosa achou o menino parecido com um passarinho do lugar, a garrincha. O apelido pegou.', C, 'SESC NYT', 'SESC: "foi chamado de Garrincha pela primeira vez pela irmã mais velha, Rosa"; "O apelido pegou". NYT: "Sua irmã mais velha achava que ele se parecia com um passarinho".', acha='pela irmã mais velha, Rosa')]),
 (dict(t='quote', q='Um passarinho pequeno, bobo, marrom, que canta bonito e não se adapta ao cativeiro.', who='Ruy Castro, sobre a garrincha', src='Estrela Solitária, no Sesc São Paulo', bg='passarinho'),
  [f('É um passarinho que canta bonito e não se adapta ao cativeiro, escreveu Ruy Castro, o biógrafo dele.', C, 'SESC', 'SESC: "que canta bonito e não se adapta ao cativeiro".', acha='não se adapta ao cativeiro'),
   f('A primeira bola foi feita com a meia de uma tia, cheia de jornal. Aos 14 anos, ele já era operário de fábrica.', C, 'NYT SESC', 'NYT: "Sua primeira bola foi feita de jornais enfiados nas meias de uma tia". SESC: "Começou a trabalhar adolescente, aos 14 anos, nos idos de 1947, na fábrica América Fabril".', acha='jornais enfiados nas meias de uma tia')]),

 (dict(t='photo', bg='campo_barro', cap='', date=''),
  [f('Aprendeu a driblar descalço, num campo de barro. Se perdesse a bola, ela rolava barranco abaixo.', C, 'NYT', 'NYT: "Ele aprendeu a jogar descalço, desenvolvendo seu drible astuto em um campo de barro irregular onde um passo em falso podia significar perder a bola em um barranco".', acha='Ele aprendeu a jogar descalço')]),

 # 2
 cap('02', 'Quanto custou o gênio?', 'garrincha_1957'),
 (dict(t='status', kicker='QUEM DEIXOU PASSAR', rows=[['Vasco, 1950', 'Não treinou'], ['São Cristóvão, 1951', 'Não aproveitou'], ['Fluminense, 1951', 'Desprezou']], src='Jornal do Brasil, 2013', bg='maracana'),
  [f('Os grandes clubes do Rio deixaram Garrincha passar.', C, 'JB', 'JB: "foi rejeitado em diversas "peneiras"".', acha='foi rejeitado em diversas'),
   f('No Vasco, ele nem treinou: tinha deixado a chuteira em casa, com vergonha, porque ela estava velha e rasgada.', C, 'JB', 'JB: "No Vasco da Gama (1950) nem chegou a treinar, pois deixou a chuteira velha e rasgada em casa, com vergonha".', acha='deixou a chuteira velha e rasgada em casa'),
   f('São Cristóvão e Fluminense não quiseram.', C, 'JB', 'JB: "Em 1951, não foi aproveitado pelo São Cristóvão e desprezado pelo Fluminense".', acha='desprezado pelo Fluminense')]),
 (dict(t='fact', kicker='O PREÇO DE GARRINCHA', big='500 CRUZEIROS', sub='na época, uma bicicleta', src='USP, Portal da América Latina', bg='garrincha_1957'),
  [f('Um jogador do Botafogo apitou uma pelada do time de Pau Grande e viu o ponta marcar cinco gols. Mandou ele aparecer no clube. Ele não foi.', C, 'JB', 'JB: "foi convidado para apitar uma partida entre o Pau Grande"; "marcara nada menos que cinco gols"; "prometeu ir, mas jamais cumpriu o combinado".', acha='prometeu ir, mas jamais cumpriu o combinado'),
   f('Só chegou lá em 1953, levado por um sócio. Custou 500 cruzeiros. O preço de uma bicicleta.', C, 'USP JB', 'USP: "foi vendido ao Botafogo, aos vinte anos, por quinhentos cruzeiros (o equivalente a 27 dólares ou, na época, o preço de uma bicicleta)". JB: "levou Garrincha consigo ao clube".', acha='o preço de uma bicicleta'),
   f('Na estreia, fez três gols.', C, 'AJ', 'AJ: "on his debut for Botafogo in 1953, he scored three times against Bonsucesso".', acha='he scored three times against Bonsucesso')]),

 # 3
 cap('03', 'O que ele fez em três minutos?', 'suecia_1958'),
 (dict(t='photo', bg='suecia_1958', cap='Seleção Brasileira na Copa da Suécia', date='1958'),
  [f('Copa de 1958, na Suécia. Garrincha começou no banco.', C, 'NYT', 'NYT: "o Brasil manteve Garrincha no banco nas duas primeiras partidas".', acha='manteve Garrincha no banco'),
   f('No terceiro jogo, contra a poderosa União Soviética, o técnico mandou a campo Garrincha e um garoto de 17 anos, Pelé.', C, 'LANCE NYT', 'NYT: "Ele começou a terceira como titular, com Pelé, então com 17 anos, contra a União Soviética". LANCE: "O duelo com a União Soviética também seria a estreia de Pelé".', acha='também seria a estreia de Pelé')]),
 (dict(t='timeline', kicker='15 DE JUNHO DE 1958', ev=[['Primeiro', 'Os dribles'], ['Depois', 'Trave e travessão'], ['Minuto 3', 'Gol de Vavá']], cur=2, bg='suecia_1958'),
  [f('A bola rolou. O drible de Garrincha deixou três soviéticos no chão, e o estádio riu.', C, 'NYT', 'NYT: "o drible audacioso de Garrincha deixou três jogadores soviéticos no chão, e o estádio se encheu de risos".', acha='deixou três jogadores soviéticos no chão'),
   f('Ele chutou na trave. Passou para Pelé, que acertou o travessão. No terceiro minuto, gol de Vavá.', C, 'NYT', 'NYT: "Ele acertou um chute na trave, depois passou para Pelé em um chute que desviou no travessão. No terceiro minuto, o atacante Vavá marcou".', acha='No terceiro minuto, o atacante Vavá marcou')]),
 (dict(t='quote', q='Os três maiores minutos da história do futebol.', who='Gabriel Hanot, jornalista francês', src='The New York Times, na Folha, 2026', bg='suecia_1958'),
  [f('Um jornalista francês chamou aquilo de os três maiores minutos da história do futebol.', C, 'NYT', 'NYT: "Gabriel Hanot, um jornalista francês, chamou de "os três maiores minutos da história do futebol"".', acha='os três maiores minutos da história do futebol'),
   f('Duas semanas depois, o Brasil era campeão do mundo pela primeira vez.', C, 'AJ', 'AJ: "On June 29, 1958"; "Brazil won their first World Cup with a 5-2 win over Sweden".', acha='Brazil won their first World Cup')]),

 (dict(t='fact', kicker='A NUMERAÇÃO DE 1958', big='CAMISA 11', sub='os números saíram quase por acaso', src='Lance!', bg='suecia_1958'),
  [f('O técnico soviético disse que nunca tinha visto um jogador igual.', C, 'LANCE', 'LANCE: "Garrincha é um verdadeiro assombro. É um jogador como jamais vi igual".', acha='É um jogador como jamais vi igual'),
   f('E Garrincha nem usava a 7, o número que ele tornou famoso. Na Suécia, os números saíram quase por acaso. A dele foi a 11.', C, 'LANCE', 'LANCE: "Em 58, ele havia vestido a 11 - na Suécia, a numeração tinha sido definida de forma curiosa, baseada na ordem das malas dos jogadores em arrumação na porta de um hotel".', 'A história das malas é uma versão. Outra, da Jovem Pan, diz que um dirigente uruguaio preencheu os números ao acaso.', acha='baseada na ordem das malas dos jogadores')]),

 # 4
 cap('04', 'Como ele ganhou uma Copa sem Pelé?', 'garrincha_1962'),
 (dict(t='photo', bg='chile_1962', cap='Seleção Brasileira na Copa do Chile', date='1962'),
  [f('Copa de 1962, no Chile. No segundo jogo, Pelé se machucou e não voltou mais.', C, 'LANCE', 'LANCE: "Pelé sofreu um estiramento muscular e ali a Copa terminou para ele".', acha='ali a Copa terminou para ele'),
   f('Garrincha, o brincalhão, ficou sério. O jornalista Sandro Moreyra contou que ele fez o que nunca tinha feito: gol de cabeça e de pé esquerdo.', A, 'LANCE', 'LANCE: "De repente parou de brincar, virou sério"; "Fez o que nunca tinha feito. Gols de cabeça, pé esquerdo".', 'Relato do jornalista Sandro Moreyra.', acha='De repente parou de brincar, virou sério'),
   f('Foram dois gols na Inglaterra e dois no Chile, o dono da casa.', C, 'LANCE', 'LANCE: "marcou dois em vitória por 3 a 1"; "Mané fez os dois primeiros de triunfo brasileiro por 4 a 2".', acha='marcou dois em vitória por 3 a 1')]),
 (dict(t='quote', q='Garrincha, de que planeta você veio?', who='Manchete do jornal chileno El Mercurio, 1962', src='The New York Times, na Folha, 2026', bg='garrincha_1962'),
  [f('Um jornal chileno perguntou na manchete: Garrincha, de que planeta você veio?', C, 'NYT', 'NYT: "Um jornal chileno, El Mercurio, perguntou em uma manchete: "Garrincha, de Que Planeta Você Veio?"".', acha='de Que Planeta Você Veio')]),
 (dict(t='photo', bg='chile_1962', cap='Copa do Chile', date='1962'),
  [f('Só que, na semifinal, cansado de apanhar, ele deu um chute no traseiro de um chileno. Foi expulso.', C, 'LANCE', 'LANCE: "cansado de apanhar do marcador Rojas, revidou uma entrada desleal com um pontapé no traseiro do lateral. O árbitro peruano Arturo Yamasaki expulsou Garrincha".', acha='cansado de apanhar do marcador Rojas'),
   f('Estava fora da final. Mas, no julgamento, a única testemunha, um bandeirinha uruguaio, não apareceu.', C, 'LANCE', 'LANCE: "o assistente uruguaio Esteban Marino não apareceu para depor no julgamento"; "teria bancado sua viagem para fora do país".', acha='não apareceu para depor no julgamento'),
   f('Conta-se que os dirigentes brasileiros pagaram uma viagem para ele. Ex-jogadores ouviram falar disso, mas não confirmam.', A, 'LANCE', 'LANCE: "a CBD teria bancado sua viagem para fora do país. Ex-jogadores da Seleção não confirmam a história".', acha='não confirmam a história'),
   f('Garrincha jogou a final com febre. O Brasil foi bicampeão, e ele, o melhor da Copa.', C, 'NYT', 'NYT: "depois jogou com febre na final"; "eleito o melhor jogador da Copa do Mundo".', acha='jogou com febre na final')]),

 # 5
 cap('05', 'Por que o povo o amava mais que Pelé?', 'garrincha_povo'),
 (dict(t='quote', q='Em toda a história do futebol, ninguém fez mais gente feliz.', who='Eduardo Galeano, escritor uruguaio', src='Futebol ao Sol e à Sombra, 1995', bg='garrincha_povo'),
  [f('Garrincha driblava o marcador, deixava ele chegar perto outra vez e só então chutava para o gol.', C, 'NYT', 'NYT: "Driblava um marcador, depois deixava que ele o alcançasse antes de chutar zombeteiramente para o gol".', acha='depois deixava que ele o alcançasse'),
   f('Num jogo no México, em 1958, a torcida começou a gritar olé, como numa tourada. Dizem que o olé do futebol nasceu ali.', A, 'NYT', 'NYT: "Garrincha é frequentemente creditado por inspirar os primeiros gritos de "Olé" no futebol, durante uma partida pelo clube na Cidade do México em fevereiro de 1958".', acha='inspirar os primeiros gritos de'),
   f('O escritor Eduardo Galeano resumiu: ninguém fez mais gente feliz.', C, 'NYT', 'NYT: ""Em toda a história do futebol", acrescentou Galeano, "ninguém fez mais gente feliz."".', acha='ninguém fez mais gente feliz')]),
 (dict(t='cols', kicker='DOIS GÊNIOS', cols=[['Pelé', 'Simboliza vencer'], ['Garrincha', 'Simboliza jogar por prazer']], src='Alex Bellos, Futebol: O Brasil em Campo, 2002', bg='garrincha_pele'),
  [f('O escritor Alex Bellos resumiu assim: o brasileiro põe Pelé num pedestal, mas não o ama como ama Garrincha.', A, 'NYT', 'NYT: "Enquanto os brasileiros colocam Pelé em um pedestal, eles não o amam da mesma forma que amam Garrincha".', acha='eles não o amam da mesma forma que amam Garrincha'),
   f('Um simboliza vencer. O outro, jogar pelo prazer de jogar.', A, 'NYT', 'NYT: "Pelé, acima de tudo, simboliza vencer. Garrincha simboliza jogar pelo prazer de jogar".', acha='Garrincha simboliza jogar pelo prazer de jogar')]),

 (dict(t='quote', q='Se há um deus que regula o futebol, esse deus é sobretudo irônico e farsante.', who='Carlos Drummond de Andrade, sobre Garrincha, em 1983', src='Jornal do Brasil', bg='garrincha_povo'),
  [f('O poeta Carlos Drummond de Andrade escreveu que, se existe um deus do futebol, ele é irônico e farsante. E Garrincha foi seu enviado, para zombar de tudo e de todos.', C, 'JB', 'JB: "Se há um deus que regula o futebol, esse deus é sobretudo irônico e farsante, e Garrincha foi um de seus delegados incumbidos de zombar de tudo e de todos, nos estádios".', acha='esse deus é sobretudo irônico e farsante')]),

 # 6
 cap('06', 'O que parou Garrincha?', 'garrincha_1964'),
 (dict(t='photo', bg='garrincha_1964', cap='Garrincha', date='1964'),
  [f('As pernas que faziam o drible também doíam. Aos poucos, o joelho acabou.', C, 'AJ', 'AJ: "The shape of his legs was beginning to cause him terrible pain".', acha='was beginning to cause him terrible pain'),
   f('Os médicos queriam operar desde 1959. Ele fugiu da cirurgia até 1964. Já era tarde.', C, 'AJ', 'AJ: "He had been advised to have an operation to correct his legs as far back as 1959 but had refused until he was finally forced to in 1964. By then it was too late".', acha='By then it was too late')]),
 (dict(t='cols', kicker='O SALÁRIO', cols=[['O que ele queria', 'Ganhar como Pelé'], ['O que recebia', 'Menos que Amarildo']], src='Jornal do Brasil, 2013', bg='garrincha_1964'),
  [f('No Botafogo, o herói de duas Copas ganhava menos que um companheiro mais novo, Amarildo.', C, 'JB', 'JB: "recebia um salário menor até mesmo que o jovem companheiro de time Amarildo".', acha='recebia um salário menor até mesmo'),
   f('Não guardou dinheiro. Ou gastou, ou se aproveitaram dele.', C, 'AJ', 'AJ: "He had not saved any of his earnings from his career, either because he had spent them or been taken advantage of by others".', acha='been taken advantage of by others')]),
 (dict(t='photo', bg='garrincha_1966', cap='Copa da Inglaterra', date='1966'),
  [f('Na Copa de 1966, contra a Hungria, ele fez a última partida pela Seleção. Foi a única que perdeu com aquela camisa.', C, 'AJ NYT', 'NYT: "não perdeu nenhuma partida em que Garrincha jogou até seu 50º e último jogo oficial". AJ: "his 50th and final appearance for Brazil".', 'O total de jogos varia: 50 (NYT e Al Jazeera), 55 (CBF), 60 (USP). Fica fora da voz.', acha='his 50th and final appearance for Brazil')]),

 (dict(t='photo', bg='botafogo_1964', cap='Botafogo', date='1964'),
  [f('Podia ter ido embora. Juventus, Inter de Milão e Real Madrid ofereceram muito dinheiro. Ele preferiu ficar no Brasil.', C, 'AJ', 'AJ: "despite lucrative approaches from Juventus, Inter Milan and Real Madrid, Garrincha was content to remain in Brazil".', acha='was content to remain in Brazil')]),

 # 7
 cap('07', 'Quem era Garrincha fora do campo?', 'elza_1967'),
 (dict(t='photo', bg='elza_1967', cap='Elza Soares', date='1967'),
  [f('Em 1962, ele conheceu a cantora Elza Soares, madrinha da Seleção na Copa. Era casado, com oito filhas.', C, 'NYT SESC', 'SESC: "que foi convidada para ser a madrinha da Copa do Mundo". NYT: "deixou sua primeira esposa, Nair Marques, e suas oito filhas".', acha='Nair Marques, e suas oito filhas'),
   f('Quando ele foi viver com Elza, o país se escandalizou.', C, 'NYT', 'NYT: "uma união tumultuada que se tornou um escândalo nacional".', acha='se tornou um escândalo nacional')]),
 (dict(t='photo', bg='estrada_noite', cap='', date=''),
  [f('A bebida foi tomando conta. Em 1969, ele bateu o carro. A mãe de Elza morreu no acidente.', C, 'NYT AJ', 'NYT: "Em 1969, supostamente dirigindo bêbado e sem faróis no escuro, Garrincha sofreu um acidente que matou sua sogra". AJ: "killed his mother-in-law, Dona Rosario".', 'A suspeita de embriaguez é da fonte, com "supostamente"; fica na planilha, não na voz.', acha='sofreu um acidente que matou sua sogra'),
   f('Em 1977, Elza foi embora, depois que ele a agrediu com socos e chutes.', C, 'NYT', 'NYT: "Elza deixou Garrincha em 1977 depois que ele a socou e chutou".', acha='depois que ele a socou e chutou'),
   f('A alegria que ele deu ao povo não apaga isso.', T)]),

 (dict(t='photo', bg='carnaval_1980', cap='Carnaval no Rio', date='1980'),
  [f('Vieram as internações: quinze em quatro anos.', C, 'SESC', 'SESC: "Internações eram frequentes e, como descrito em sua biografia, chegaram a quinze num período de quatro anos".', acha='chegaram a quinze num período de quatro anos'),
   f('Em 1980, a Mangueira o homenageou na avenida. Ele desfilou sob efeito de calmantes, pouco depois de sair de uma clínica.', C, 'SESC', 'SESC: "Em 1980, foi homenageado pela escola de samba Estação Primeira de Mangueira"; "sob efeito de tranquilizantes, apenas três dias depois de receber alta de uma clínica".', 'Um artigo acadêmico fala em alta no mês anterior; por isso "pouco depois".', acha='apenas três dias depois de receber alta')]),

 # 8
 cap('08', 'Como o Brasil se despediu de Garrincha?', 'maracana'),
 (dict(t='fact', kicker='JOGO DA GRATIDÃO, 1973', big='131.555 PAGANTES', sub='Maracanã, 19 de dezembro', src='Jornal do Brasil, 2013', bg='maracana'),
  [f('Em dezembro de 1973, fizeram um jogo no Maracanã para ajudar Garrincha, que estava sem dinheiro.', C, 'JB JP2', 'JB: "também serviu para aliviar a complicada situação financeira do craque". JP2: "em 19 de dezembro de 1973, ficou conhecido como “jogo da gratidão”".', acha='aliviar a complicada situação financeira do craque'),
   f('Mais de 131 mil pessoas pagaram para ver um homem de 40 anos correr por meia hora.', C, 'JB JP2', 'JB: "reuniu nada menos que 131.555 pagantes". JP2: "Aos 40 anos de idade, o atleta esteve em campo na primeira meia hora de partida".', acha='nada menos que 131.555 pagantes'),
   f('Aos 30 minutos, o juiz parou o jogo. Garrincha deu a última volta olímpica, e muita gente chorou.', C, 'JB', 'JB: "Aos 30 minutos do primeiro tempo, o árbitro Armando Marques parou o jogo para que Garrincha desse sua última volta olímpica"; "arrancando lágrimas de milhares de pessoas".', acha='desse sua última volta olímpica')]),
 (dict(t='photo', bg='funeral_1983', cap='Despedida de Garrincha', date='1983'),
  [f('Ele morreu em 20 de janeiro de 1983, no Rio, aos 49 anos, por complicações do alcoolismo.', C, 'SESC JP', 'SESC: "após frequentes internações e complicações decorrentes do alcoolismo". JP: "49 anos, morreu ontem às 6 horas, na Casa de Saúde Doutor Eiras, em Botafogo, Rio de Janeiro".', acha='complicações decorrentes do alcoolismo'),
   f('O velório foi no Maracanã. O caixão deu mais uma volta no gramado, em cima de um caminhão dos bombeiros.', C, 'JP', 'JP: "um caminhão dos Bombeiros deu a volta olímpica no gramado".', acha='deu a volta olímpica no gramado'),
   f('Depois seguiu para Pau Grande. Foram 65 quilômetros com gente na beira da estrada e em cima das passarelas.', C, 'NYT', 'NYT: "se enfileiraram nas estradas e passarelas de pedestres"; "a cerca de 65 km de distância, perto de Pau Grande".', acha='nas estradas e passarelas de pedestres')]),
 (dict(t='quote', q='Aqui descansa em paz aquele que foi a Alegria do Povo.', who='Lápide de Garrincha', src='The New York Times, na Folha, 2026', bg='pau_grande'),
  [f('Na lápide, está escrito: aqui descansa em paz aquele que foi a alegria do povo.', C, 'NYT', 'NYT: "Aqui descansa em paz aquele que foi a Alegria do Povo".', acha='Aqui descansa em paz aquele que foi'),
   f('O menino que tinha vergonha da chuteira rasgada parou o Maracanã duas vezes.', I, 'JB JP', 'JB: "com vergonha"; "parou o jogo". JP: "O corpo de Mané foi velado no Maracanã".', acha='com vergonha')]),
 (dict(t='end'), [f('Este dossiê foi feito só com fontes públicas, listadas no comentário fixado.', T)]),
 (dict(t='end', credits=True, bg='garrincha_1962'), [f('Se esta história te fez pensar, inscreva-se no canal.', T), f('Toda semana, um novo dossiê.', T)]),
]

# ---------------------------------------------------------------- os 7 Shorts: abertura nova + voz do longo
ANO = dict(garrincha_1957=1957, suecia_1958=1958, garrincha_1962=1962, chile_1962=1962, pernas=1962, garrincha_1964=1964, garrincha_1966=1966, elza_1967=1967, funeral_1983=1983)
SEMANA = dict(comeca='2027-02-16', shorts=[
 dict(nome='tresminutos', voz=[('03', 1, 3)], pergunta='Qual foi o maior drible que você já viu?',
      abre=f('Em três minutos, Garrincha deixou três soviéticos no chão, e o Brasil já vencia.', C, 'NYT', 'NYT: "deixou três jogadores soviéticos no chão"; "No terceiro minuto, o atacante Vavá marcou".', acha='deixou três jogadores soviéticos no chão'),
      capa=dict(foto='suecia_1958', titulo='3 MINUTOS', faixa='Garrincha, Copa de 1958'),
      yt=['Os três maiores minutos da história do futebol', 'Garrincha contra a União Soviética em 3 minutos'],
      desc='Em 15 de junho de 1958, Garrincha estreou em Copas e o Brasil fez 1 a 0 no terceiro minuto.', tags='Copa de 1958, Pelé, Vavá, União Soviética, Suécia, futebol'),
 dict(nome='bicicleta', voz=[('01', 3, 3), ('02', 1, 2)], pergunta='Quem mais foi recusado antes de virar gênio?',
      abre=f('Um gênio do futebol custou o preço de uma bicicleta.', C, 'USP', 'USP: "por quinhentos cruzeiros (o equivalente a 27 dólares ou, na época, o preço de uma bicicleta)".', acha='o preço de uma bicicleta'),
      capa=dict(foto='garrincha_1957', titulo='O PREÇO DE|UMA BICICLETA', faixa='Garrincha no Botafogo'),
      yt=['O Botafogo pagou por Garrincha o preço de uma bicicleta', 'Os clubes que deixaram Garrincha passar'],
      desc='Vasco, São Cristóvão e Fluminense deixaram Garrincha passar. O Botafogo pagou 500 cruzeiros.', tags='Botafogo, Vasco, Fluminense, São Cristóvão, Pau Grande, 1953'),
 dict(nome='expulso', voz=[('04', 2, 3)], pergunta='Você deixaria ele jogar a final?',
      abre=f('Garrincha foi expulso na semifinal. E jogou a final da Copa.', C, 'LANCE', 'LANCE: "Mané ficaria fora da final"; "pôde disputar a decisão".', acha='pôde disputar a decisão'),
      capa=dict(foto='chile_1962', titulo='EXPULSO|E CAMPEÃO', faixa='Garrincha, Copa de 1962'),
      yt=['Garrincha foi expulso e mesmo assim jogou a final', 'O bandeirinha que sumiu na Copa de 1962'],
      desc='Expulso contra o Chile, Garrincha foi liberado para a final depois que a única testemunha não apareceu.', tags='Copa de 1962, Chile, expulsão, bicampeão, Tchecoslováquia'),
 dict(nome='sempele', voz=[('04', 1, 2), ('04', 3, 3, 'Garrincha jogou a final')], pergunta='Foi a maior Copa de um jogador só?',
      abre=f('Perdemos Pelé no segundo jogo da Copa. Aí apareceu outro Garrincha.', C, 'LANCE', 'LANCE: "com a contusão de Pelé, descobriu-se um outro Garrincha".', acha='descobriu-se um outro Garrincha'),
      capa=dict(foto='garrincha_1962', titulo='DE QUE|PLANETA?', faixa='Garrincha sem Pelé, 1962'),
      yt=['Garrincha, de que planeta você veio?', 'A Copa que Garrincha ganhou sem Pelé'],
      desc='Sem Pelé, Garrincha fez dois gols na Inglaterra, dois no Chile e virou manchete.', tags='Copa de 1962, Pelé, El Mercurio, Inglaterra, Chile, futebol'),
 dict(nome='ole', voz=[('05', 1, 3)], pergunta='Pelé ou Garrincha?',
      abre=f('O grito de olé no futebol pode ter nascido por causa de Garrincha.', A, 'NYT', 'NYT: "frequentemente creditado por inspirar os primeiros gritos de "Olé" no futebol".', acha='inspirar os primeiros gritos de'),
      capa=dict(foto='garrincha_povo', titulo='O PRIMEIRO|OLÉ?', faixa='México, 1958'),
      yt=['O olé do futebol nasceu com Garrincha?', 'Pelé ou Garrincha: quem o povo amava mais?'],
      desc='Num jogo do Botafogo no México, em 1958, a torcida gritou olé como numa tourada.', tags='olé, Botafogo, México, Pelé, Eduardo Galeano, 1958'),
 dict(nome='gratidao', voz=[('06', 2, 2), ('06', 4, 4), ('08', 1, 1)], pergunta='Quem merece um jogo assim hoje?',
      abre=f('Aos 30 minutos, o juiz parou o jogo. Não foi falta.', C, 'JB', 'JB: "Aos 30 minutos do primeiro tempo, o árbitro Armando Marques parou o jogo".', acha='o árbitro Armando Marques parou o jogo'),
      capa=dict(foto='maracana', titulo='O JOGO|PAROU', faixa='a despedida de Garrincha, 1973'),
      yt=['O dia em que pararam o jogo por Garrincha', '131 mil pessoas pagaram para ver Garrincha pela última vez'],
      desc='No Jogo da Gratidão, em 1973, 131.555 pessoas pagaram para ajudar e aplaudir Garrincha.', tags='Jogo da Gratidão, Maracanã, 1973, Armando Marques, despedida'),
 dict(nome='estrada', voz=[('08', 2, 3)], pergunta='Quem é a alegria do povo hoje?',
      abre=f('Uma estrada inteira parou para Garrincha passar.', C, 'NYT', 'NYT: "se enfileiraram nas estradas e passarelas de pedestres enquanto levavam o caixão".', acha='nas estradas e passarelas de pedestres'),
      capa=dict(foto='funeral_1983', titulo='65 KM|DE ADEUS', faixa='Garrincha, janeiro de 1983'),
      yt=['Os 65 quilômetros de adeus a Garrincha', 'A última volta de Garrincha no Maracanã'],
      desc='Velado no Maracanã em 1983, Garrincha foi levado até Pau Grande por uma estrada cheia de gente.', tags='1983, Pau Grande, Magé, Maracanã, velório, Alegria do Povo'),
])

YT = dict(titulo='Garrincha: 40 jogos com Pelé, nenhuma derrota',
 descricao='''Ignorado pelos grandes clubes do Rio, comprado pelo preço de uma bicicleta e bicampeão do mundo. Este dossiê conta os três minutos contra a União Soviética, a Copa ganha sem Pelé, a expulsão que não valeu, a dor, a bebida, a violência contra Elza Soares e a despedida de 1983. As fontes estão no comentário fixado.''',
 hashtags='#PopDocsBrasil #Garrincha #Futebol', hashtags_shorts='#shorts #garrincha #futebol',
 tags='Garrincha, Mané Garrincha, PopDocsBrasil, futebol, Seleção Brasileira, Botafogo',
 tags_longo='documentário, biografia, Pelé, Copa de 1958, Copa de 1962, Elza Soares, Maracanã, Pau Grande, Jogo da Gratidão')
