"""Elis Regina: DO TÚMULO AO HINO. Tudo que se escreve à mão fica aqui (ver motor/dossie.py). Depois de mudar: motor.py videos/elis roteiro"""
from dossie import *

NOME = 'Elis Regina'
LINK = ''
SEMPRE = {}
RECONFERIR = []
F = {
 'CRAVO': ('Dicionário Cravo Albin da Música Popular Brasileira: Elis Regina', 'https://dicionariompb.com.br/artista/elis-regina/'),
 'UFU': ('ArtCultura, Universidade Federal de Uberlândia, Elis Regina e a Olimpíada do Exército (2025)', 'https://seer.ufu.br/index.php/artcultura/article/download/80231/42219/376640'),
 'CIE': ('Documento do Centro de Informações do Exército sobre Elis Regina (1971), em Documentos Revelados', 'https://documentosrevelados.com.br/documento-confidencial-do-exercito-sobre-elis-regina/'),
 'ECO': ('ECO, Da vida e morte de Elis Regina Carvalho Costa', 'https://eco.sapo.pt/opiniao/da-vida-e-morte-de-elis-regina-carvalho-costa/'),
 'OPOVO': ('O Povo, notícia de 20/1/1982, reproduzida em 2025', 'https://mais.opovo.com.br/colunistas/opovo-e-historia/2025/01/19/elis-morre-a-musica-esta-de-luto.html'),
 'BOSCO': ('João Bosco em entrevista à revista Cult, reproduzida por Outras Palavras', 'https://outraspalavras.net/outrasmidias/o-feitico-de-elis-que-hoje-chegaria-aos-80/'),
 'UEM': ('Universidade Estadual de Maringá, a história do álbum Elis & Tom (2024)', 'https://uemfm.uem.br/index.php/2294-entre-os-conflitos-a-harmonia-conheca-a-historia-do-album-elis-tom'),
}

# ---------------------------------------------------------------- roteiro do longo
R = [
 # abertura
 (dict(t='photo', bg='elis_1972', cap='Elis Regina', date='1972'),
  [f('Em 1972, Elis Regina foi enterrada viva. Num desenho.', C, 'UFU', 'UFU: "ela é colocada dentro de um jazigo no cemitério dos mortos-vivos do Cabôco Mamadô"; "O Pasquim, Rio de Janeiro, 2-8 mai. 1972".', 'Não reproduzir o cartum: mostrar cartão do canal.', acha='dentro de um jazigo no cemitério dos mortos-vivos'),
   f('O autor era o cartunista Henfil. O motivo: ela tinha cantado para o Exército, em plena ditadura.', C, 'UFU', 'UFU: "mais um cartum de Henfil acerca do show de Elis na Olimpíada".', acha='mais um cartum de Henfil acerca do show de Elis')]),
 (dict(t='photo', bg='elis_1979', cap='Elis Regina', date='1979'),
  [f('Sete anos depois, a mesma Elis gravou a canção que virou o hino da anistia.', C, 'CRAVO', 'CRAVO: "foi imediatamente apelidado de “Hino da Anistia”".', acha='foi imediatamente apelidado de'),
   f('E o mesmo Henfil pegou a caneta outra vez.', C, 'UFU', 'UFU: "o perdão do próprio Henfil a Elis Regina, no cartum"; "publicado em 1979".', acha='o perdão do próprio Henfil a Elis Regina')]),
 (dict(t='name', name='ELIS REGINA', role='Cantora · 1945-1982', src='ECO', bg='elis_1965'),
  [f('Este é o dossiê de Elis Regina.', T)]),
 (dict(t='title', dur=6, bg='elis_1965'), []),

 # 1
 cap('01', 'Quem foi Elis Regina?', 'porto_alegre'),
 (dict(t='photo', bg='porto_alegre', cap='Porto Alegre', date=''),
  [f('Elis Regina Carvalho Costa nasceu em Porto Alegre, em 17 de março de 1945.', C, 'ECO', 'ECO: "Elis Regina Carvalho Costa nasceu em Porto Alegre, em 17 de Março de 1945".', acha='nasceu em Porto Alegre, em 17 de Março de 1945'),
   f('Aos sete anos, ela foi a um programa infantil de rádio, o Clube do Guri. Na hora de cantar, se recusou.', C, 'CRAVO', 'CRAVO: "Aos sete anos de idade foi ao programa “Clube do Guri” (Rádio Farroupilha de Porto Alegre)"; "mas se recusou a cantar".', acha='mas se recusou a cantar'),
   f('Voltou em 1956, cantou, e ficou no elenco fixo. Recebia um pequeno cachê e presentes dos patrocinadores.', C, 'CRAVO', 'CRAVO: "Em 1956, neste mesmo programa, cantou pela primeira vez no rádio. Passou a integrar o elenco fixo do programa, ganhando um pequeno cachê e presentes dos patrocinadores".', acha='cantou pela primeira vez no rádio')]),
 (dict(t='fact', kicker='O PRIMEIRO CONTRATO', big='BOAS NOTAS', sub='a condição da mãe para o contrato com a Rádio Gaúcha', src='Dicionário Cravo Albin', bg='radio'),
  [f('Ainda no colégio, veio o primeiro contrato profissional. A mãe só deixou com uma condição: boas notas no colégio.', C, 'CRAVO', 'CRAVO: "Em 1959, assinou seu primeiro contrato profissional com a Rádio Gaúcha de Porto Alegre (com a condição imposta pela mãe de que tirasse boas notas no colégio)".', 'O Cravo Albin data o contrato de 1959; o Jornal do Comércio, de dezembro de 1958. O ano fica fora da voz.', acha='com a condição imposta pela mãe')]),
 (dict(t='photo', bg='radio', cap='', date=''),
  [f('Naquele programa, ela virou até secretária: lia recados e nomes de aniversariantes, e apresentava os candidatos.', C, 'CRAVO', 'CRAVO: "tornou-se secretária do programa: além de cantar, lia recados, nomes de aniversariantes e apresentava os candidatos".', acha='tornou-se secretária do programa'),
   f('E em 1961 já lançava o primeiro LP: "Viva a Brotolândia".', C, 'CRAVO', 'CRAVO: "Em 1961, gravou seu primeiro LP, também para a Continental, “Viva a Brotolândia”".', acha='gravou seu primeiro LP')]),

 # 2
 cap('02', 'Como ela virou estrela?', 'elis_1965'),
 (dict(t='photo', bg='rio_1960', cap='Rio de Janeiro', date=''),
  [f('Em março de 1964, Elis se mudou para o Rio de Janeiro. Um ano depois, o Brasil inteiro sabia quem ela era.', C, 'CRAVO', 'CRAVO: "Em março de 1964, transferiu-se para o Rio de Janeiro"; "projetando-se nacionalmente".', acha='Em março de 1964, transferiu-se')]),
 (dict(t='photo', bg='elis_1965', cap='Elis Regina', date='1965'),
  [f('Em 1965, ela venceu o festival da TV Excelsior com "Arrastão", de Edu Lobo e Vinicius de Moraes.', C, 'CRAVO', 'CRAVO: "Em 1965, venceu o I Festival Nacional de Música Popular Brasileira (TV Excelsior) com “Arrastão” (Edu Lobo e Vinícius de Morais)".', acha='Em 1965, venceu o I Festival'),
   f('Foi Vinicius quem lhe deu o apelido que pegou: Pimentinha.', C, 'ECO', 'ECO: "Vinícius chamou-lhe “Pimentinha”, apelido consagrado entre os seus próximos".', acha='Vinícius chamou-lhe')]),
 (dict(t='photo', bg='elis_jair', cap='Elis Regina e Jair Rodrigues', date=''),
  [f('Dois dias após o festival, estreou um show com Jair Rodrigues. O show virou disco, e o disco virou programa de TV.', C, 'CRAVO', 'CRAVO: "Dois dias após o festival, estreou no Teatro Paramount (SP) o show “Elis, Jair e Jongo Trio”"; "valeu à cantora e a Jair Rodrigues um contrato com a TV Record para um programa semanal".', acha='Dois dias após o festival'),
   f('Era "O Fino da Bossa", na TV Record. Elis tinha 20 anos e comandava um programa semanal de música brasileira.', C, 'CRAVO ECO', 'CRAVO: "No dia 19 de maio, estreou, na TV Record, o programa semanal “O Fino da Bossa”"; "Comandou o programa". ECO: "17 de Março de 1945".', acha='Comandou o programa')]),

 # 3
 cap('03', 'Por que ela marchou contra a guitarra?', 'passeata_1967'),
 (dict(t='photo', bg='passeata_1967', cap='Passeata da MPB, em São Paulo', date='1967'),
  [f('Em 1967, Elis foi uma das líderes de um protesto que hoje parece piada: a marcha contra a guitarra elétrica, em São Paulo.', C, 'UFU', 'UFU: "como uma das lideranças da emblemática marcha contra a guitarra elétrica ocorrida em São Paulo".', '"Parece piada" é comentário do canal.', acha='marcha contra a guitarra elétrica'),
   f('A guitarra era o símbolo. A briga era contra a americanização da música brasileira.', C, 'UFU', 'UFU: "em protesto contra a “americanização” da música brasileira".', acha='em protesto contra a'),
   f('Ao lado dela marcharam Gilberto Gil e Edu Lobo.', C, 'CRAVO', 'CRAVO: "Participou, ao lado de Gilberto Gil e Edu Lobo, de uma passeata em defesa das raízes da MPB, contra a invasão da música estrangeira".', acha='de uma passeata em defesa das raízes da MPB')]),
 (dict(t='photo', bg='olympia_1968', cap='Cartaz do Olympia, em Paris', date='1968'),
  [f('No ano seguinte, foi a vez de Paris. Em março de 1968, Elis estreou no Olympia.', C, 'CRAVO', 'CRAVO: "No dia 6 de março, estreou no Olympia de Paris".', acha='estreou no Olympia de Paris')]),
 (dict(t='quote', q='Governado por gorilas.', who='Frase atribuída a Elis, em entrevista de 1969. Ela negou', src='ECO; documento do Exército, 1971', bg='elis_1972'),
  [f('Na Europa, ela falou demais para os padrões da época. Atribuíram a ela, numa entrevista de 1969, a frase de que o Brasil era governado por gorilas.', A, 'ECO UFU', 'ECO: "a cantora teve a ousadia de dizer, numa entrevista de 1969, que o seu país era “governado por gorilas”". UFU: "em entrevista à revista holandesa Troes Nederland, em maio de 1969".', acha='governado por gorilas'),
   f('A entrevista não ficou na Europa. No fim de 1971, o Exército chamou Elis para depor. Ela negou tudo, por escrito.', C, 'UFU CIE', 'UFU: "em fins de 1971, devido às já bastante conhecidas críticas que desferiu à ditadura em entrevista à revista holandesa"; "intimada a prestar depoimento no Centro de Relações Públicas do Exército". CIE: "Nego terminantemente ter feito as declarações publicadas naquela revista".', 'Pesquisadores leem a negativa como possível defesa.', acha='em fins de 1971, devido às já bastante conhecidas')]),

 # 4
 cap('04', 'Por que Elis cantou para o Exército?', 'elis_1972'),
 (dict(t='fact', kicker='OLIMPÍADA DO EXÉRCITO', big='2 DE MAIO DE 1972', sub='ginásio do Grêmio, em Porto Alegre', src='ArtCultura, UFU, 2025', bg='porto_alegre'),
  [f('Em maio de 1972, ela subiu ao palco da Olimpíada do Exército, em Porto Alegre, sua cidade.', C, 'UFU', 'UFU: "o show realizado por Elis Regina no ginásio do Grêmio Foot-Ball Porto Alegrense, no dia 2 de maio, compondo a programação cultural da III Olimpíada do Exército".', 'O Dicionário Cravo Albin fala em setembro; o artigo da UFU, com jornais da época, prova maio.', acha='o show realizado por Elis Regina no ginásio do Grêmio'),
   f('Também tinha aparecido na TV, chamando o povo para cantar o hino nacional numa festa do governo.', C, 'UFU', 'UFU: "nessa festa, todos nós vamos cantar juntos a música de maior sucesso neste país: o nosso hino".', acha='todos nós vamos cantar juntos')]),
 (dict(t='fact', kicker='NO PASQUIM', big='O CEMITÉRIO DO CABÔCO MAMADÔ', sub='onde Henfil enterrava quem se aproximava da ditadura', src='ArtCultura, UFU, 2025', bg='elis_1972'),
  [f('A resposta veio no jornal O Pasquim. Henfil tinha um personagem, o Cabôco Mamadô, dono de um cemitério.', C, 'UFU', 'UFU: "no cemitério do Cabôco Mamadô, personagem que o cartunista acionava".', acha='no cemitério do Cabôco Mamadô'),
   f('Era lá que ele enterrava os famosos que se aproximavam da ditadura.', C, 'UFU', 'UFU: "para enterrar figuras públicas que estabeleciam relações de proximidade com a ditadura militar".', acha='para enterrar figuras públicas'),
   f('Primeiro, por causa da aparição na TV, Elis surgiu regendo um coral de mortos-vivos. Na edição seguinte, depois do show, já estava dentro do túmulo.', C, 'UFU', 'UFU: "representa Elis “Regente” à frente de um coral de mortos-vivos"; "Dessa vez, ela é colocada dentro de um jazigo no cemitério dos mortos-vivos".', acha='à frente de um coral de mortos-vivos')]),
 (dict(t='cols', kicker='POR QUE ELA ACEITOU?', cols=[['Elis, em 1978', 'Por medo'], ['O ex-empresário, em 1993', 'Pelo cachê']], src='ArtCultura, UFU, 2025', bg='elis_1972'),
  [f('Por que ela aceitou? Há duas versões.', C, 'UFU', 'UFU: "ele afirmou que Elis fora coagida a participar da Olimpíada"; "por razões estritamente comerciais".', acha='Elis fora coagida a participar'),
   f('Em 1978, Elis disse à revista Veja que foi por medo. Conhecia gente que tinha dito não e se deu mal.', A, 'UFU', 'UFU: "Eu tinha exemplos muito recentes de pessoas que disseram que não e se lascaram, então eu disse que sim"; "25 outubro de 1978 da revista Veja".', acha='disseram que não e se lascaram'),
   f('Marcos Lázaro, ex-empresário dela, contou outra história em 1993: Elis nunca reclamou, e foi pelo dinheiro.', A, 'UFU', 'UFU: "ela nunca levantou objeções à sua participação no evento"; "por razões estritamente comerciais".', acha='ela nunca levantou objeções')]),

 # 5
 cap('05', 'Quem defendeu Elis da vaia?', 'elis_1972'),
 (dict(t='photo', bg='anhembi', cap='Anhembi, em São Paulo', date=''),
  [f('O túmulo era de papel, mas o público não esqueceu.', T),
   f('Em maio de 1973, num festival da gravadora em São Paulo, o Phono 73, Elis foi recebida com vaias.', C, 'UFU', 'UFU: "O show de Elis aconteceu em 11 de maio"; "ele foi marcado pelas intensas vaias do público".', acha='marcado pelas intensas vaias do público'),
   f('Alguém gritou da plateia: vai cantar na Olimpíada do Exército!', C, 'UFU', 'UFU: "ao ouvir o gracejo “Vai cantar na Olimpíada do Exército!”".', acha='Vai cantar na Olimpíada do Exército!')]),
 (dict(t='quote', q='Respeitem a maior cantora desta terra!', who='Caetano Veloso, no Phono 73', src='Dicionário Cravo Albin', bg='elis_1972'),
  [f('Então outra voz cortou o barulho. Era Caetano Veloso, pedindo respeito à maior cantora do Brasil.', C, 'CRAVO', 'CRAVO: "foi defendida por Caetano Veloso"; "e que gritou: “Respeitem a maior cantora desta terra”".', 'A UFU diz que ele gritou de trás das cortinas; o Cravo Albin, que estava na plateia. O texto não diz de onde. As palavras exatas também variam: "desta terra" (Cravo Albin) ou "do Brasil" (UFU).', acha='Respeitem a maior cantora desta terra'),
   f('Foi no mesmo dia em que cortaram os microfones de Chico Buarque e Gilberto Gil, que cantavam "Cálice".', C, 'UFU', 'UFU: "justo no dia do episódio dos cortes dos microfones de Chico e Gil pela censura enquanto cantavam “Cálice”".', acha='cortes dos microfones de Chico e Gil')]),
 (dict(t='quote', q='Ela tinha talento, sucesso, mas não tinha prestígio.', who='Roberto de Oliveira, empresário de Elis', src='ArtCultura, UFU, 2025', bg='estrada'),
  [f('Três meses depois da vaia, Elis pegou a estrada: 36 dias de shows em universidades de São Paulo, Santa Catarina e Paraná.', C, 'CRAVO', 'CRAVO: "No dia 10 de agosto, partiu em excursão para o chamado circuito universitário"; "com a qual percorreu os estados de São Paulo, Santa Catarina e Paraná, durante trinta e seis dias".', acha='partiu em excursão para o chamado circuito universitário'),
   f('Na volta, trocou de empresário. O novo, Roberto de Oliveira, resumiu o problema: ela tinha talento e sucesso, mas não tinha prestígio.', C, 'CRAVO UFU', 'CRAVO: "Depois dessa excursão, rompeu com o empresário Marcos Lázaro". UFU: "Ela tinha talento, sucesso, mas não tinha prestígio"; "a ser empresariada por Roberto Oliveira".', acha='rompeu com o empresário Marcos Lázaro')]),

 # 6
 cap('06', 'Como ela deu a volta por cima?', 'los_angeles'),
 (dict(t='photo', bg='los_angeles', cap='Los Angeles', date=''),
  [f('Quando completou dez anos de gravadora, Elis podia pedir um presente. Outros artistas pediam carro ou dinheiro.', A, 'BOSCO', 'BOSCO: "Quando Elis comemorou dez anos de carreira na Philips/Polygram, enquanto artistas da época pediam automóveis, dinheiro, em forma de presente".', acha='artistas da época pediam automóveis'),
   f('Ela pediu um disco com Tom Jobim.', A, 'BOSCO', 'BOSCO: "ela pediu um disco com Antônio Carlos Jobim".', acha='ela pediu um disco com Antônio Carlos Jobim'),
   f('"Elis e Tom" foi gravado em Los Angeles, em 1974. Houve conflitos no estúdio, e ela chegou a querer fazer as malas.', C, 'CRAVO UEM', 'CRAVO: "O disco foi gravado nos estúdios da MGM em Los Angeles, entre os dias 22 de fevereiro e 9 de março". UEM: "a cantora até quis desistir e fazer as malas para voltar para o Brasil"; "surgiram conflitos".', acha='gravado nos estúdios da MGM em Los Angeles')]),
 (dict(t='fact', kicker='FALSO BRILHANTE', big='257 APRESENTAÇÕES', sub='280 mil pessoas em 14 meses', src='Dicionário Cravo Albin', bg='teatro'),
  [f('Em dezembro de 1975, ela estreou em São Paulo um espetáculo que juntava música e teatro: "Falso Brilhante".', C, 'CRAVO', 'CRAVO: "O espetáculo estreou dia 17 de dezembro no Teatro Bandeirantes (SP)"; "fez aulas de expressão corporal".', acha='O espetáculo estreou dia 17 de dezembro'),
   f('Ela e os músicos tiveram aulas de expressão corporal e exercícios de teatro.', C, 'CRAVO', 'CRAVO: "Junto com os músicos, fez aulas de expressão corporal com José Carlos Viola"; "exercícios de sensibilização teatral".', acha='fez aulas de expressão corporal'),
   f('Foram 257 apresentações em 14 meses. 280 mil pessoas assistiram.', C, 'CRAVO', 'CRAVO: "temporada de 14 meses"; "depois de 257 apresentações e de ter sido visto por 280 mil pessoas".', acha='depois de 257 apresentações'),
   f('No repertório estavam músicas de um compositor ainda desconhecido: Belchior.', C, 'CRAVO', 'CRAVO: "no qual cantou músicas do ainda desconhecido cantor e compositor Belchior".', acha='ainda desconhecido cantor e compositor Belchior')]),
 (dict(t='photo', bg='buenos_aires', cap='Buenos Aires', date=''),
  [f('A Elis de agora também sabia dizer não. A censura argentina proibiu o disco de "Falso Brilhante" por causa de uma música de Violeta Parra.', C, 'CRAVO', 'CRAVO: "A censura havia interditado o disco por causa da música “Gracias a la vida”, de Violeta Parra".', acha='A censura havia interditado o disco'),
   f('Convidada a cantar em Buenos Aires, ela recusou: enquanto o disco continuar proibido, não me apresento lá.', C, 'CRAVO', 'CRAVO: "Enquanto meu disco (Falso Brilhante) continuar proibido pela censura argentina, não me apresento lá"; "revelando sua recusa a levar o show para Buenos Aires".', acha='continuar proibido pela censura argentina')]),

 # 7
 cap('07', 'Como nasceu o hino da anistia?', 'anistia'),
 (dict(t='photo', bg='chaplin', cap='Charlie Chaplin', date=''),
  [f('No Natal de 1977, morreu Charlie Chaplin. Em Minas, na casa dos pais, João Bosco começou a tocar uma música dele, "Smile".', C, 'BOSCO', 'BOSCO: "Ela foi feita no Natal de 1977, no dia da morte de Charlie Chaplin"; "comecei a tocar uma música dele, em Minas Gerais, na casa dos meus pais".', acha='no dia da morte de Charlie Chaplin'),
   f('Dali saiu outra melodia. Aldir Blanc escreveu a letra: "O bêbado e a equilibrista".', C, 'BOSCO', 'BOSCO: "Dessa música, “Smile”, nasceu a melodia de “O bêbado e a equilibrista”"; "encontrei com Aldir Blanc, falei isso tudo e ele escreveu essa letra magnífica".', acha='nasceu a melodia de'),
   f('Em janeiro de 1979, Bosco mostrou a música a Elis num camarim. Ela quis gravar imediatamente.', C, 'BOSCO', 'BOSCO: "Em janeiro de 1979, eu ia gravar um especial em São Paulo com a Elis. No camarim, mostrei essa música para ela"; "Queria gravar imediatamente".', acha='Queria gravar imediatamente')]),
 (dict(t='timeline', kicker='1979', ev=[['Maio', 'Sai o compacto'], ['Agosto', 'Lei da Anistia'], ['Depois', 'Voltam os exilados']], cur=1, bg='anistia'),
  [f('O disco saiu em maio, no meio da campanha pela volta dos exilados. E a canção ganhou um apelido: hino da anistia.', C, 'CRAVO', 'CRAVO: "No dia 15 de maio, foi lançado o primeiro compacto simples gravado pela WEA"; "foi imediatamente apelidado de “Hino da Anistia”, cuja campanha se intensificava no Brasil".', 'O Cravo Albin diz que o apelido foi imediato; João Bosco, que foi um processo.', acha='cuja campanha se intensificava no Brasil'),
   f('A lei da anistia foi promulgada em agosto.', C, 'UFU', 'UFU: "A Lei n° 6.683, promulgada em 28 de agosto de 1979".', acha='promulgada em 28 de agosto de 1979'),
   f('Um dos exilados que o Brasil queria de volta era o sociólogo Betinho. Irmão de Henfil.', C, 'UFU', 'UFU: "manifestações relacionadas ao retorno dos exilados políticos ao país, inclusive o sociólogo"; "Herbert de Souza, o Betinho, irmão do cartunista Henfil".', acha='Herbert de Souza, o Betinho')]),
 (dict(t='quote', q='Elis sabe o que está cantando. Ela viveu a música.', who='Personagem de Henfil, em cartum de 1979', src='ArtCultura, UFU, 2025', bg='elis_1979'),
  [f('Ainda em 1979, Henfil fez outro cartum. Nele, os personagens escutam a canção na voz de Elis.', C, 'UFU', 'UFU: "ouvindo, atentamente, a canção “O bêbado e a equilibrista”, com Elis".', 'Capitão Zeferino, Bode Orelana e Graúna.', acha='ouvindo, atentamente, a canção'),
   f('Um deles diz: Elis sabe o que está cantando. Ela viveu a música.', C, 'UFU', 'UFU: "Orelana acrescenta: “Elis sabe o que está cantando. Ela viveu a música”".', acha='Elis sabe o que está cantando'),
   f('O homem que a tinha enterrado mostrava o perdão do mesmo jeito: desenhando.', I, 'UFU', 'UFU: "o perdão do próprio Henfil a Elis Regina, no cartum".', 'Quem chama o cartum de perdão é o artigo da UFU.', acha='o perdão do próprio Henfil a Elis Regina')]),
 (dict(t='photo', bg='vera_cruz', cap='São Bernardo do Campo', date=''),
  [f('Naquele mesmo ano, em São Bernardo do Campo, ela cantou para milhares de pessoas num show para o fundo de greve dos metalúrgicos.', C, 'CRAVO', 'CRAVO: "Participou do “Show de maio”, com renda revertida para o fundo de greve dos metalúrgicos de São Paulo"; "em São Bernardo do Campo, com cinco mil pessoas presentes".', 'O Diário do Grande ABC fala em ao menos 6 mil.', acha='fundo de greve dos metalúrgicos'),
   f('Sete anos antes, tinha sido o palco do Exército.', C, 'UFU', 'UFU: "compondo a programação cultural da III Olimpíada do Exército".', acha='III Olimpíada do Exército')]),

 # 8
 cap('08', 'Como Elis se despediu?', 'elis_1979'),
 (dict(t='fact', kicker='FESTIVAL DE MONTREUX', big='11 MINUTOS DE APLAUSOS', sub='Suíça, julho de 1979', src='Dicionário Cravo Albin', bg='elis_1979'),
  [f('Em julho de 1979, no festival de jazz de Montreux, na Suíça, a plateia aplaudiu Elis de pé por 11 minutos.', C, 'CRAVO', 'CRAVO: "apresentou-se na “Noite Brasileira” do 13º Festival de Jazz de Montreux"; "foi ovacionada de pé pela platéia durante 11 minutos".', acha='foi ovacionada de pé pela platéia durante 11 minutos')]),
 (dict(t='photo', bg='jornal_1982', cap='', date=''),
  [f('Dois anos e meio depois, em 19 de janeiro de 1982, Elis Regina morreu em São Paulo. Tinha 36 anos.', C, 'CRAVO OPOVO', 'CRAVO: "Faleceu repentinamente no dia 19 de janeiro de 1982, terça-feira, às 11h45, em São Paulo". OPOVO: "Com apenas 36 anos, era considerada a maior intérprete da música popular".', acha='Faleceu repentinamente no dia 19 de janeiro de 1982'),
   f('O laudo oficial apontou uma intoxicação por álcool e cocaína. A cantora Rita Lee escreveu que desconfiava dessa versão.', A, 'CRAVO ECO', 'CRAVO: "por intoxicação exógena aguda"; "resultado positivo para cocaína e álcool etílico". ECO: "Até hoje participo da teoria da conspiração".', 'Uma frase só, com as duas partes. Sem cena, sem quantidade, sem imagem de hospital.', acha='por intoxicação exógena aguda')]),
 (dict(t='photo', bg='sp_1980', cap='São Paulo', date=''),
  [f('O velório foi no Teatro Bandeirantes, o mesmo palco de "Falso Brilhante".', C, 'CRAVO', 'CRAVO: "Seu corpo foi levado para o Teatro Bandeirantes, onde foi velado até o dia seguinte"; "estreou dia 17 de dezembro no Teatro Bandeirantes".', acha='Seu corpo foi levado para o Teatro Bandeirantes'),
   f('Milhares de pessoas seguiram o carro dos bombeiros até o cemitério, a pé, de carro ou de moto.', C, 'CRAVO', 'CRAVO: "A pé, de carro ou moto, milhares de pessoas acompanharam o carro do Corpo de Bombeiros que levou o caixão".', acha='A pé, de carro ou moto')]),
 (dict(t='fact', kicker='A CAMISETA', big='"ELIS REGINA"', sub='no lugar de "Ordem e Progresso"', src='Dicionário Cravo Albin', bg='bandeira'),
  [f('Ela vestia uma camiseta que, dois anos antes, não pôde usar num show.', C, 'CRAVO', 'CRAVO: "Estava vestida com a camiseta que não pôde ser usada no show “Saudade do Brasil”, dois anos antes".', acha='a camiseta que não pôde ser usada no show'),
   f('Era a bandeira do Brasil. No lugar de "Ordem e Progresso", estava escrito o nome dela.', C, 'CRAVO', 'CRAVO: "a bandeira brasileira, com seu nome no lugar de “Ordem e Progresso”".', acha='com seu nome no lugar de'),
   f('Em 1972, um desenho enterrou Elis. Em 1982, o Brasil se despediu dela com a bandeira no peito.', T)]),
 (dict(t='end'), [f('Este dossiê foi feito só com fontes públicas, listadas no comentário fixado.', T)]),
 (dict(t='end', credits=True, bg='elis_1965'), [f('Se esta história te fez pensar, inscreva-se no canal.', T), f('Toda semana, um novo dossiê.', T)]),
]

# ---------------------------------------------------------------- os 7 Shorts: abertura nova + voz do longo
ANO = dict(elis_1965=1965, elis_1972=1972, elis_1979=1979, passeata_1967=1967, olympia_1968=1968)
SEMANA = dict(comeca='2027-01-26', shorts=[
 dict(nome='tumulo', voz=[('04', 1, 2)], pergunta='Henfil foi justo ou cruel?',
      abre=f('Num desenho, enterraram Elis Regina dez anos antes de ela morrer.', C, 'UFU CRAVO', 'UFU: "ela é colocada dentro de um jazigo no cemitério dos mortos-vivos do Cabôco Mamadô"; "2-8 mai. 1972". CRAVO: "19 de janeiro de 1982".', 'Cartum de Henfil no Pasquim.', acha='dentro de um jazigo no cemitério dos mortos-vivos'),
      capa=dict(foto='elis_1972', titulo='ENTERRADA|VIVA', faixa='num desenho, em 1972'),
      yt=['Elis Regina foi enterrada viva num desenho', 'O cartum que enterrou Elis Regina'],
      desc='Em 1972, Elis Regina cantou na Olimpíada do Exército. Henfil respondeu no Pasquim com um túmulo desenhado.', tags='Henfil, O Pasquim, ditadura militar, Olimpíada do Exército, 1972'),
 dict(nome='vaia', voz=[('05', 1, 1, 'Em maio de 1973'), ('05', 2, 2), ('05', 3, 3, 'Três meses', 'Paraná.')], pergunta='Quem é a maior cantora do Brasil?',
      abre=f('A maior cantora do Brasil foi vaiada. Um homem gritou por ela.', C, 'CRAVO UFU', 'CRAVO: "gritou: “Respeitem a maior cantora desta terra”". UFU: "marcado pelas intensas vaias do público".', '"A maior cantora" é a opinião de Caetano, citada logo depois.', acha='Respeitem a maior cantora desta terra'),
      capa=dict(foto='elis_1972', titulo='VAIARAM|ELIS REGINA', faixa='e Caetano respondeu'),
      yt=['Vaiaram Elis Regina, e Caetano Veloso gritou', 'O dia em que Caetano defendeu Elis Regina'],
      desc='No Phono 73, em São Paulo, Elis Regina foi vaiada. Caetano Veloso saiu em defesa dela.', tags='Caetano Veloso, Phono 73, Cálice, Chico Buarque, Gilberto Gil, 1973'),
 dict(nome='hino', voz=[('07', 1, 1, 'No Natal', 'a equilibrista".'), ('07', 2, 2, 'O disco saiu', 'hino da anistia.'), ('07', 3, 3, 'Ainda em', 'viveu a música.')], pergunta='Você perdoaria?',
      abre=f('Num desenho, Henfil enterrou Elis Regina. Em outro, mostrou o perdão.', I, 'UFU', 'UFU: "o perdão do próprio Henfil a Elis Regina, no cartum".', acha='o perdão do próprio Henfil a Elis Regina'),
      capa=dict(foto='elis_1979', titulo='O HINO|DA ANISTIA', faixa='Elis Regina, 1979'),
      yt=['Como nasceu o hino da anistia na voz de Elis Regina', 'A música de Elis que virou hino da anistia'],
      desc='"O bêbado e a equilibrista" nasceu no dia da morte de Chaplin e virou o hino da anistia em 1979.', tags='O bêbado e a equilibrista, João Bosco, Aldir Blanc, Betinho, Henfil, anistia'),
 dict(nome='guitarra', voz=[('03', 1, 1, 'Em 1967', 'música brasileira.'), ('03', 3, 3)], pergunta='Você marcharia com ela?',
      abre=f('Teve gente na rua contra a guitarra elétrica. Elis Regina era uma das líderes.', C, 'UFU', 'UFU: "como uma das lideranças da emblemática marcha contra a guitarra elétrica ocorrida em São Paulo".', acha='marcha contra a guitarra elétrica'),
      capa=dict(foto='passeata_1967', titulo='CONTRA A|GUITARRA', faixa='a marcha de 1967'),
      yt=['Elis Regina marchou contra a guitarra elétrica', 'A passeata contra a guitarra elétrica existiu'],
      desc='Em 1967, Elis Regina, Gilberto Gil e Edu Lobo marcharam em São Paulo contra a americanização da música brasileira.', tags='guitarra elétrica, passeata, Gilberto Gil, Edu Lobo, MPB, 1967'),
 dict(nome='guri', voz=[('01', 1, 2)], pergunta='Você já travou na hora H?',
      abre=f('Na primeira chance de cantar no rádio, Elis Regina se recusou.', C, 'CRAVO', 'CRAVO: "mas se recusou a cantar".', acha='mas se recusou a cantar'),
      capa=dict(foto='elis_1965', titulo='ELA SE RECUSOU|A CANTAR', faixa='Elis Regina, aos 7 anos'),
      yt=['Elis Regina se recusou a cantar aos 7 anos', 'O começo de Elis Regina no rádio'],
      desc='Aos sete anos, Elis foi ao Clube do Guri e se recusou a cantar. Voltou em 1956 e não parou mais.', tags='Clube do Guri, Porto Alegre, Arrastão, Pimentinha, rádio'),
 dict(nome='brilhante', voz=[('06', 1, 1), ('06', 2, 2, 'Em dezembro', '"Falso Brilhante".'), ('06', 2, 2, 'Foram 257', 'assistiram.')], pergunta='Qual presente você pediria?',
      abre=f('Podia pedir um carro. Pediu um disco com Tom Jobim.', A, 'BOSCO', 'BOSCO: "enquanto artistas da época pediam automóveis, dinheiro, em forma de presente, ela pediu um disco com Antônio Carlos Jobim".', acha='ela pediu um disco com Antônio Carlos Jobim'),
      capa=dict(foto='elis_1972', titulo='O PRESENTE|DE ELIS', faixa='um disco com Tom Jobim'),
      yt=['O presente que Elis Regina pediu à gravadora', 'Elis Regina podia pedir um carro e pediu Tom Jobim'],
      desc='De "Elis e Tom" a "Falso Brilhante": 257 apresentações e 280 mil pessoas.', tags='Elis e Tom, Falso Brilhante, Belchior, Tom Jobim, 1974'),
 dict(nome='camiseta', voz=[('08', 3, 4)], pergunta='O que você escreveria na sua bandeira?',
      abre=f('Elis Regina foi velada com uma camiseta que não pôde usar no palco.', C, 'CRAVO', 'CRAVO: "Estava vestida com a camiseta que não pôde ser usada no show “Saudade do Brasil”".', acha='a camiseta que não pôde ser usada no show'),
      capa=dict(foto='bandeira', titulo='A CAMISETA|DE ELIS', faixa='a despedida, em 1982'),
      yt=['A camiseta que Elis Regina não pôde usar', 'O nome de Elis no lugar de Ordem e Progresso'],
      desc='No velório, Elis vestia uma camiseta com a bandeira do Brasil e o nome dela no lugar de "Ordem e Progresso".', tags='Saudade do Brasil, Teatro Bandeirantes, 1982, bandeira do Brasil'),
])

YT = dict(
 titulo='Elis Regina: enterrada viva num desenho, ela gravou o hino da anistia',
 descricao='''Em 1972, Elis Regina cantou para o Exército em plena ditadura, e o cartunista Henfil a enterrou num desenho. Sete anos depois, ela gravou "O bêbado e a equilibrista", o hino da anistia. Este dossiê conta a vaia e o grito de Caetano, a marcha contra a guitarra elétrica, o disco com Tom Jobim, os 257 espetáculos de "Falso Brilhante" e a despedida de 1982. As fontes estão no comentário fixado.''',
 hashtags='#PopDocsBrasil #ElisRegina #MPB', hashtags_shorts='#shorts #PopDocsBrasil #ElisRegina',
 tags='Elis Regina, MPB, Henfil, O Pasquim, O bêbado e a equilibrista, hino da anistia, ditadura militar',
 tags_longo='Elis Regina, MPB, Henfil, O Pasquim, O bêbado e a equilibrista, hino da anistia, ditadura militar, Falso Brilhante, Elis e Tom, Phono 73, Caetano Veloso, documentário')
