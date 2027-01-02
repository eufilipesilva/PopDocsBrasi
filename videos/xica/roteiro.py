"""Xica da Silva: A MULHER QUE A LENDA ESCONDEU. Tudo que se escreve à mão fica aqui (ver motor/dossie.py). Depois de mudar: motor.py videos/xica roteiro"""
from dossie import *

NOME = 'Xica da Silva'
LINK = ''
SEMPRE = {}
RECONFERIR = ['O Salgueiro desfilou mesmo com o enredo sobre Xica em 8/2/2027? Em que lugar ficou? O roteiro só diz que a escola escolheu o enredo; o resultado entra na descrição.',
              'O testamento já foi restaurado e aberto à consulta? O roteiro só fala do anúncio de 2023.']
_T = 'https://www.tjmg.jus.br/portal-tjmg/noticias/'
_N = 'Tribunal de Justiça de Minas Gerais, especial Chica da Silva: '
F = {
 'AVEN': ('Aventuras na História, Chica da Silva: senhora de procedência', 'https://aventurasnahistoria.com.br/noticias/acervo/chica-silva-senhora-procedencia-435631.phtml'),
 'AGCRJ': ('Revista do Arquivo Geral da Cidade do Rio de Janeiro, João Gustavo Melo e Leonardo Antan, sobre o desfile de 1963', 'https://revistaagcrj.rio.br/index.php/ojs/article/download/403/376/748'),
 'CTX': (_N + 'contexto histórico', _T + 'chica-da-silva/contexto-historico.htm'),
 'MITO': (_N + 'a construção do mito', _T + 'chica-da-silva/construcao-do-mito.htm'),
 'DESC': (_N + 'desconstrução do mito', _T + 'chica-da-silva/desconstrucao-do-mito.htm'),
 'TEST': (_N + 'o testamento', _T + 'chica-da-silva/o-testamento.htm'),
 'TJ25': ('Tribunal de Justiça de Minas Gerais, lançamento do documentário (26/2/2025)', _T + 'documentario-e-reportagens-sobre-chica-da-silva-sao-lancados-em-solenidade-no-edificio-sede-do-tjmg.htm'),
 'FAP': ('Revista Pesquisa FAPESP, "Chica da Silva sem X" (2003)', 'https://revistapesquisa.fapesp.br/chica-da-silva-sem-x/'),
 'FOLHA': ('Agência O Globo, na Folha de Pernambuco (26/5/2026)', 'https://www.folhape.com.br/cultura/ela-e-imensa-e-toda-vez-que-aparece-arrebenta-fica-gigante-diz/489868/'),
 'CM': ('Correio da Manhã (26/11/2026)', 'https://www.correiodamanha.com.br/cultura/carnaval/2026/11/337783-a-volta-de-xica-ao-palco-que-a-consagrou.html'),
}

R = [
 # abertura
 (dict(t='photo', bg='igreja_sao_francisco', cap='Igreja de São Francisco de Assis, em Diamantina', date=''),
  [f('Uma mulher nasceu escravizada e foi enterrada na igreja dos brancos mais ricos da cidade.', C, 'FAP CTX', 'FAP: "foi enterrada no cemitério da Igreja de São Francisco de Assis, privilégio dos brancos endinheirados". CTX: "herdaria da mãe a condição de escravizada".', 'O TJMG diz que o enterro foi no assoalho da igreja e que os restos foram depois para o cemitério ao lado.', acha='privilégio dos brancos endinheirados'),
   f('Um livro disse que ela não tinha beleza nem atrativo nenhum. Um romance a transformou em mulher cruel.', C, 'MITO', 'MITO: "não possuía graças, não possuía beleza"; "não possuía atrativo nenhum"; "Ele a apresenta como uma mulher malévola, ciumenta e cruel".', 'Livro de Joaquim Felício dos Santos, 1868; romance de Agripa Vasconcelos, 1966.', acha='uma mulher malévola, ciumenta e cruel')]),
 (dict(t='fact', kicker='12 DE NOVEMBRO DE 1770', big='O TESTAMENTO', sub='quatro folhas, linha vermelha e lacre', src='Tribunal de Justiça de Minas Gerais', bg='papel_antigo'),
  [f('Mas ela deixou a própria versão: um testamento, fechado com linha vermelha e lacre.', C, 'TEST', 'TEST: "cerrado com cinco pontos de linha vermelha e outros tantos pingos de lacre da mesma".', acha='cinco pontos de linha vermelha')]),
 (dict(t='name', name='XICA DA SILVA', role='Francisca da Silva de Oliveira · Minas Gerais, século 18', src='Tribunal de Justiça de Minas Gerais', bg='tejuco'),
  [f('Este é o dossiê de Xica da Silva: a mulher que a lenda escondeu.', T)]),
 (dict(t='title', dur=6, bg='tejuco'), []),

 # 1
 cap('01', 'Quem foi Xica da Silva?', 'milho_verde'),
 (dict(t='fact', kicker='NOS DOCUMENTOS', big='FRANCISCA', sub='da Silva de Oliveira', src='Tribunal de Justiça de Minas Gerais', bg='papel_antigo'),
  [f('Nos documentos, o nome dela é Francisca da Silva de Oliveira.', C, 'TEST', 'TEST: "eu, Francisca da Silva de Oliveira".', acha='eu, Francisca da Silva de Oliveira'),
   f('Xica da Silva é o apelido que aparece num livro de 1868, mais de setenta anos depois da morte dela.', C, 'MITO', 'MITO: "ali ganha a alcunha de “Xica da Silva”"; "publicado em 1868, portanto, mais de sete décadas depois da morte dela".', 'Historiadores escrevem Chica, com CH. O vídeo usa o X, a forma mais conhecida.', acha='mais de sete décadas depois da morte dela')]),
 (dict(t='photo', bg='milho_verde', cap='Milho Verde, no Serro, Minas Gerais', date=''),
  [f('Ela nasceu em Milho Verde, um povoado do Serro, em Minas Gerais, entre 1731 e 1735.', C, 'DESC', 'DESC: "Nascimento: Arraial de Milho Verde, Vila do Príncipe do Serro Frio (Serro/MG), entre 1731 e 1735".', acha='entre 1731 e 1735'),
   f('A mãe, Maria da Costa, tinha sido trazida da África como escravizada. O pai era um militar branco, que nunca a reconheceu.', C, 'CTX', 'CTX: "filha do militar branco Antônio Caetano de Sá e de Maria da Costa, que foi trazida ao Brasil, como escravizada, da Costa da Mina, na África"; "nunca seria reconhecida pelo pai".', acha='nunca seria reconhecida pelo pai'),
   f('Da mãe, ela herdou a escravidão.', C, 'CTX', 'CTX: "herdaria da mãe a condição de escravizada".', acha='herdaria da mãe a condição de escravizada')]),
 (dict(t='photo', bg='mapa_diamantes', cap='Mapa da região dos diamantes', date=''),
  [f('Perto dali, a terra dava diamantes. No século dezoito, a região foi um dos maiores centros de extração do mundo.', C, 'CTX', 'CTX: "reconhecida como um dos maiores centros de extração de diamantes do mundo, no século XVIII".', acha='um dos maiores centros de extração de diamantes do mundo'),
   f('Ainda adolescente, ela teve um filho, Simão, com um dos seus donos, um médico português que tinha cerca de 60 anos.', C, 'MITO', 'MITO: "ainda adolescente, teve um filho com um dos seus proprietários, o médico português Manuel Pires Sardinha, que à época tinha cerca de 60 anos de idade".', 'Tema sensível: dito uma vez, sem imagem e fora dos Shorts.', acha='ainda adolescente, teve um filho'),
   f('Uma historiadora que trabalha no Museu do Diamante diz: não sabemos em que circunstâncias essa criança foi gerada.', A, 'MITO', 'MITO: "Não sabemos em que circunstâncias essa criança foi gerada".', 'Fala de Jaqueline Ribeiro, historiadora e monitora do Museu do Diamante.', acha='Não sabemos em que circunstâncias')]),

 # 2
 cap('02', 'Como ela ficou livre?', 'tejuco'),
 (dict(t='photo', bg='tejuco', cap='Arraial do Tejuco, hoje Diamantina', date=''),
  [f('Em agosto de 1753, chegou ao arraial do Tejuco, hoje Diamantina, um homem de 26 anos: João Fernandes de Oliveira.', C, 'DESC CTX', 'DESC: "ele chega ao Tejuco em agosto de 1753". CTX: "ela, com cerca de 20 anos, e ele, com 26 anos".', 'A árvore genealógica do mesmo especial traz 1720 como nascimento dele, o que não bate com 26 anos. Seguimos o texto.', acha='ele chega ao Tejuco em agosto de 1753'),
   f('Era formado em Coimbra, e vinha comandar o contrato dos diamantes.', C, 'DESC', 'DESC: "Ele havia se formado em Direito Canônico em Coimbra"; "para assumir a administração do contrato de diamantes".', acha='se formado em Direito Canônico em Coimbra'),
   f('João Fernandes comprou Francisca do médico. Ela tinha cerca de 20 anos.', C, 'DESC CTX', 'DESC: "comprou do médico português Manuel Pires Sardinha a escravizada Francisca". CTX: "ela, com cerca de 20 anos".', acha='comprou do médico português Manuel Pires Sardinha')]),
 (dict(t='fact', kicker='A CARTA DE ALFORRIA', big='25 DE DEZEMBRO DE 1753', sub='Francisca da Silva é livre', src='Tribunal de Justiça de Minas Gerais', bg='papel_antigo'),
  [f('Poucos meses depois, ele fez uma coisa rara: deu a ela a liberdade. A carta foi registrada no dia de Natal de 1753.', C, 'DESC FAP', 'DESC: "foi alforriada por João Fernandes poucos meses depois de ser adquirida"; "registrada em 25 de dezembro de 1753". FAP: "fato raro entre os proprietários mineiros".', acha='poucos meses depois de ser adquirida'),
   f('Naquele tempo, segundo a historiadora Júnia Furtado, os homens costumavam libertar a companheira só no testamento.', A, 'DESC', 'DESC: "Eles costumavam dar a liberdade a elas apenas em seus testamentos".', acha='apenas em seus testamentos'),
   f('Em abril de 1754, nasceu a primeira filha dos dois.', C, 'DESC', 'DESC: "em abril de 1754 já nasce a primeira filha: Francisca de Paula".', acha='em abril de 1754 já nasce a primeira filha')]),

 # 3
 cap('03', 'Como ela vivia?', 'casa_chica'),
 (dict(t='fact', kicker='A FAMÍLIA', big='14 FILHOS', sub='13 com João Fernandes, mais Simão', src='Tribunal de Justiça de Minas Gerais', bg='casa_chica'),
  [f('Os dois nunca se casaram, mas viveram juntos, à vista de todos, por cerca de 17 anos.', C, 'DESC TEST', 'DESC: "além de pública, relação do casal foi duradoura"; "ao longo de aproximadamente 17 anos de relacionamento". TEST: "Declaro que nunca fui casada".', 'A FAPESP conta 16 anos; o TJMG, 17.', acha='aproximadamente 17 anos de relacionamento'),
   f('Tiveram treze filhos: nove meninas e quatro meninos. E ele reconheceu todos.', C, 'DESC', 'DESC: "nove meninas e quatro meninos"; "o contratador de diamantes reconheceu toda essa descendência em seu testamento".', acha='nove meninas e quatro meninos')]),
 (dict(t='photo', bg='casa_chica', cap='A casa de Xica da Silva, em Diamantina', date=''),
  [f('A casa da família tinha 17 cômodos e capela particular. No censo de 1774, a dona registrada era ela.', C, 'DESC', 'DESC: "17 cômodos"; "em censo de domicílios do Tejuco, em 1774, foi registrado como sendo de propriedade de Chica da Silva, possuía uma capela particular".', acha='foi registrado como sendo de propriedade de Chica da Silva'),
   f('Na chácara deles havia teatro, ópera e saraus. João Fernandes mantinha até uma banda de músicos.', C, 'DESC', 'DESC: "O casal possuía uma chácara, no bairro da Palha, na qual eram apresentadas peças de teatro e óperas e onde ocorriam saraus, e o contratador de diamantes mantinha uma banda de músicos".', acha='mantinha uma banda de músicos'),
   f('Ela entrou para as principais irmandades religiosas do lugar. Uma delas, a de São Francisco de Assis, reunia a elite.', C, 'DESC', 'DESC: "Chica da Silva pertencia às principais irmandades do Tejuco"; "a de São Francisco de Assis e a de Nossa Senhora do Carmo — as duas últimas congregavam a elite".', acha='pertencia às principais irmandades do Tejuco')]),
 (dict(t='photo', bg='igreja_carmo', cap='Igreja do Carmo, em Diamantina', date=''),
  [f('Existe uma lenda famosa: Xica teria mandado pôr a torre da igreja do Carmo nos fundos, para não ouvir os sinos.', A, 'DESC', 'DESC: "é a única cuja torre foi construída nos fundos da edificação"; "Chica da Silva exigiu essa alteração para não ser incomodada pelo som dos sinos".', acha='para não ser incomodada pelo som dos sinos'),
   f('Não se sustenta. A casa ficava a poucos passos, e o som chegaria lá do mesmo jeito.', A, 'DESC', 'DESC: "Na avaliação de Jaqueline Ribeiro, nenhuma das hipóteses se sustenta"; "não impediria que o repicar dos sinos chegasse até sua casa, a poucos passos da Igreja".', acha='nenhuma das hipóteses se sustenta')]),

 # 4
 cap('04', 'O que ela quis para os filhos?', 'macaubas'),
 (dict(t='photo', bg='macaubas', cap='Recolhimento de Macaúbas, em Santa Luzia', date=''),
  [f('As nove filhas foram alfabetizadas. No século dezoito, isso não era pouco.', C, 'DESC', 'DESC: "Chica da Silva teve todas as nove filhas alfabetizadas, o que não é pouco, se pensarmos que estamos falando do século XVIII".', acha='todas as nove filhas alfabetizadas'),
   f('Elas viveram como internas no Recolhimento de Macaúbas, o principal colégio da época para moças.', C, 'DESC', 'DESC: "viveram como internas suas nove filhas"; "Macaúbas, o principal educandário da época".', acha='o principal educandário da época'),
   f('E, para visitar as filhas, o casal mandou construir uma casa bem ao lado.', C, 'DESC', 'DESC: "passavam temporadas ali, visitando as filhas. Por isso, o casal mandou construir ao lado do recolhimento uma casa".', acha='mandou construir ao lado do recolhimento uma casa')]),
 (dict(t='timeline', kicker='A SEPARAÇÃO', ev=[['Setembro de 1770', 'Morre o pai de João Fernandes'], ['Dezembro de 1770', 'Ele embarca para Lisboa'], ['1779', 'Morre em Portugal']], cur=1, bg='lisboa'),
  [f('Em setembro de 1770, o companheiro dela, João Fernandes, perdeu o pai e teve de ir a Portugal disputar a herança.', C, 'DESC', 'DESC: "João Fernandes volta a Portugal para disputar com a madrasta a herança do pai, que havia morrido em 8 de setembro de 1770".', acha='disputar com a madrasta a herança do pai'),
   f('Levou três dos quatro filhos homens. E levou também Simão, que não era filho dele.', C, 'DESC', 'DESC: "leva consigo três filhos do sexo masculino, deixando apenas o mais novo, e leva com ele também Simão Pires Sardinha, o filho que Chica teve com o proprietário anterior".', acha='leva com ele também Simão Pires Sardinha'),
   f('Para a historiadora Júnia Furtado, era o empenho do casal em dar aos filhos a melhor educação.', A, 'DESC', 'DESC: "esse movimento é mais um a revelar o empenho do casal em oferecer a melhor educação para os filhos".', acha='oferecer a melhor educação para os filhos'),
   f('João Fernandes não conseguiu voltar. Morreu em 1779, sem reencontrar Francisca.', C, 'TEST', 'TEST: "de onde não conseguirá voltar"; "ele acaba falecendo, em 1779, sem reencontrar Chica da Silva".', acha='sem reencontrar Chica da Silva')]),

 # 5
 cap('05', 'O que diz o testamento?', 'papel_antigo'),
 (dict(t='quote', q='Declaro que nunca fui casada e que tenho quatorze filhos naturais.', who='Francisca da Silva de Oliveira, no testamento', src='Tribunal de Justiça de Minas Gerais', bg='papel_antigo'),
  [f('Em 12 de novembro de 1770, com João Fernandes já a caminho de Portugal, Francisca ditou o testamento.', C, 'TEST', 'TEST: "ela já havia se despedido do companheiro no momento em que o texto é ditado, pois o documento escrito em Macaúbas é datado de 12 de novembro de 1770".', 'O embarque para Lisboa foi em 24 de dezembro; em novembro ele já tinha deixado o Tejuco.', acha='ela já havia se despedido do companheiro'),
   f('Declarou que nunca foi casada, deu o nome dos catorze filhos e mandou dividir tudo em partes iguais, sem diferença alguma.', C, 'TEST', 'TEST: "Declaro que nunca fui casada e que tenho quatorze filhos naturais"; "entrem igualmente e sem diferença alguma na Repartição de todos os meus bens".', acha='entrem igualmente e sem diferença alguma'),
   f('Às filhas, deixou também as joias e o ouro. A Simão, uma casa.', C, 'TEST', 'TEST: "todo o ouro lavrado que se achar por meu falecimento em joias e peças com diamantes ou sem eles, pertença única e privativamente às ditas minhas filhas"; "deixa a Simão, no testamento, além do que lega igualmente a todos os herdeiros, uma morada de casas".', acha='uma morada de casas')]),
 (dict(t='fact', kicker='PARA A MÃE', big='300 OITAVAS DE OURO', sub='“por estar muito pobre”', src='Testamento, no Tribunal de Justiça de Minas Gerais', bg='papel_antigo'),
  [f('E cuidou da mãe, que estava, nas palavras dela, muito pobre: deixou trezentas oitavas de ouro.', C, 'TEST', 'TEST: "a dita minha Mãe, Maria da Costa, por estar muito pobre, tenho a assistido até o presente"; "trezentas oitavas de ouro".', 'A quantia valia se a mãe vivesse mais que ela. Oitava: medida de peso da época.', acha='trezentas oitavas de ouro'),
   f('Aos filhos, pediu que continuassem a sustentar a avó.', C, 'TEST', 'TEST: "recomendo a todos os meus filhos e filhas, pela minha bênção e pela de Jesus Cristo, lhe continuem a mesma assistência".', acha='lhe continuem a mesma assistência'),
   f('Muita gente contou que ela ficou desamparada quando o companheiro partiu. O testamento mostra o contrário: joias, ouro, casas e também pessoas escravizadas.', C, 'TEST', 'TEST: "ao contrário do que foi decantado em narrativas posteriores"; "não ficou desassistida financeiramente"; "joias, peças com diamantes, ouro, casas e um significativo número de escravizados".', 'Os escravizados são o assunto do capítulo seguinte.', acha='não ficou desassistida financeiramente')]),

 # 6
 cap('06', 'Ela também teve escravizados?', 'mineracao'),
 (dict(t='quote', q='A maior parte dos meus bens consiste em escravos.', who='Francisca da Silva de Oliveira, no testamento', src='Tribunal de Justiça de Minas Gerais', bg='papel_antigo'),
  [f('Depois de livre, ela também teve escravizados. O testamento diz com todas as letras: eram a maior parte dos bens dela.', C, 'TEST', 'TEST: "Como a maior parte dos meus bens consiste em escravos".', acha='a maior parte dos meus bens consiste em escravos'),
   f('Ao longo da vida, foram pelo menos 104 pessoas. E ela libertou poucas.', C, 'DESC', 'DESC: "Chica da Silva foi proprietária, ao longo de sua vida, de pelo menos 104 cativos"; "teve muitos escravizados — e alforriou poucos deles".', 'Em 2003, a FAPESP registrou uma única referência clara de alforria dada por ela.', acha='de pelo menos 104 cativos')]),
 (dict(t='photo', bg='mineracao', cap='Mineração de diamantes, em desenho do século 18', date=''),
  [f('A historiadora Júnia Furtado explica que, entre os libertos, isso era comum: era um modo de ser aceito no mundo dos livres.', A, 'DESC', 'DESC: "embora cause estranheza nos tempos atuais, era comum à época"; "um mecanismo essencial para sua inserção no mundo dos livres".', acha='um mecanismo essencial para sua inserção no mundo dos livres'),
   f('Isso explica, mas não apaga. Também é a história dela.', T),
   f('E ela não foi a única a subir na vida. Em 1774, quase duzentas das quinhentas e onze casas do Tejuco eram chefiadas por mulheres negras ou mestiças.', C, 'AVEN TEST', 'AVEN: "as outras 229 casas eram comandadas por mulheres livres ou forras. E, dessas, 197 eram negras ou mulatas". TEST: "cerca de 50% dos domicílios eram chefiados ‘por mulheres de cor’, a maioria delas africanas"; "um censo de 1774, que só abrangeu pessoas livres".', 'São 511 casas no censo.', acha='197 eram negras ou mulatas'),
   f('O historiador Eduardo França Paiva resume: são muitas as Chicas da Silva. Ela foi apenas a mais conhecida.', A, 'TEST', 'TEST: "São muitas as ‘Chicas da Silva’; ela foi apenas a mais conhecida".', acha='ela foi apenas a mais conhecida')]),

 # 7
 cap('07', 'Quem inventou a Xica cruel?', 'diamantina_riedel'),
 (dict(t='photo', bg='igreja_sao_francisco', cap='Igreja de São Francisco de Assis, em Diamantina', date=''),
  [f('Francisca morreu em fevereiro de 1796. Foi enterrada na igreja de São Francisco de Assis, como tinha pedido.', C, 'TEST', 'TEST: "com a morte dela, em 15 de fevereiro de 1796, no Arraial do Tejuco"; "E assim foi feito. Nos assoalhos do interior da Igreja de São Francisco de Assis"; "Francisca foi enterrada".', 'O Tribunal de Minas dá o dia 15; a biógrafa Júnia Furtado, o dia 16.', acha='em 15 de fevereiro de 1796')]),
 (dict(t='cols', kicker='COMO NASCEU A LENDA', cols=[['1868', 'Um livro sem documentos'], ['1966', 'Um romance com cenas inventadas']], src='Tribunal de Justiça de Minas Gerais', bg='diamantina_riedel'),
  [f('Em 1868, o advogado Joaquim Felício dos Santos publicou um livro sobre a região. Em pouco mais de duas páginas, falou de Xica da Silva.', C, 'MITO', 'MITO: "Em apenas um deles, em pouco mais de duas páginas, Joaquim Felício fala sobre Francisca da Silva".', acha='em pouco mais de duas páginas'),
   f('Escreveu que ela não tinha graça, nem beleza, nem espírito. Segundo Júnia Furtado, ele não se baseou em documentos.', C, 'MITO', 'MITO: "não possuía graças, não possuía beleza, não possuía espírito"; "Joaquim Felício não se baseia em documentações para falar sobre Chica da Silva".', acha='não se baseia em documentações'),
   f('Em 1966, veio um romance: Chica que manda, de Agripa Vasconcelos.', C, 'MITO', 'MITO: "Outra obra literária, surgida em 1966"; "estão no livro ‘Chica que manda’, de Agripa Vasconcelos".', acha='surgida em 1966')]),
 (dict(t='fact', kicker='É FICÇÃO', big='OS DENTES NA BANDEJA', sub='cena criada pelo romance de 1966', src='Tribunal de Justiça de Minas Gerais', bg='livro_antigo'),
  [f('Nele, por ciúme, ela manda arrancar os dentes de uma mulher escravizada e servir numa bandeja de prata.', C, 'MITO', 'MITO: "Chica faz a mulher oferecer ao contratador de diamantes, em uma bandeja de prata, os próprios dentes, que ela havia mandado arrancar".', acha='em uma bandeja de prata, os próprios dentes'),
   f('A cena foi inventada pelo escritor. Mas o livro fez tanto sucesso que muita gente repete a história como verdade.', C, 'MITO', 'MITO: "é uma das histórias criadas por Agripa Vasconcelos"; "o livro de Agripa fez tanto sucesso"; "se tornou a memória coletiva oral sobre ela, embora sejam histórias criadas".', acha='é uma das histórias criadas por Agripa Vasconcelos')]),

 # 8
 cap('08', 'Como a verdade voltou?', 'carnaval'),
 (dict(t='fact', kicker='CARNAVAL DE 1963', big='CAMPEÃ', sub='o Salgueiro com Xica da Silva', src='Agência O Globo', bg='carnaval'),
  [f('No Carnaval de 1963, o Salgueiro levou Xica da Silva para a avenida.', C, 'FOLHA', 'FOLHA: "No carnaval de 1963, o Salgueiro apresentou "Xica da Silva"".', acha='No carnaval de 1963, o Salgueiro apresentou'),
   f('Isabel Valença desfilou com peruca de pérolas e uma fantasia de mais de vinte e cinco quilos. E a escola ganhou o primeiro título só dela.', C, 'FOLHA CM AGCRJ', 'AGCRJ: "pesando mais de 25 quilos". FOLHA: "enfeitada com pérolas"; "o seu segundo titulo e o primeiro sozinha". CM: "conquistou o primeiro título só seu".', 'O título de 1960 foi dividido com outras quatro escolas. A revista do Arquivo Geral mede a peruca em 55 centímetros e a cauda em 3 metros; a Folha dá 1,10 metro e 7 metros.', acha='enfeitada com pérolas'),
   f('Depois vieram o filme, com Zezé Motta, nos anos 1970, e a novela, com Taís Araújo, em 1996.', C, 'CM FOLHA', 'CM: "Zezé Motta, a do cinema dos anos 1970, e Taís Araújo, a da novela". FOLHA: "entre 1996 e 1997".', 'O filme, de Cacá Diegues, é de 1976 (TJMG).', acha='a do cinema dos anos 1970')]),
 (dict(t='photo', bg='serro', cap='Serro, Minas Gerais', date=''),
  [f('Enquanto isso, a mulher de verdade estava nos arquivos. Júnia Furtado achou a carta de alforria no Fórum do Serro.', C, 'DESC', 'DESC: "Vasculhando arquivos no Fórum do Serro, a professora Júnia Furtado localizou a Carta de Alforria de Francisca da Silva".', acha='localizou a Carta de Alforria de Francisca da Silva'),
   f('O testamento, ela procurou e não encontrou.', C, 'DESC', 'DESC: "esperava encontrar o testamento da personagem, no Fórum do Serro, mas nunca conseguiu localizá-lo".', acha='mas nunca conseguiu localizá-lo'),
   f('Quem achou foi um tabelião, João Bosco de Moura e Silva, com a ajuda da professora Maria Eremita de Souza, nos anos 1980.', C, 'TEST', 'TEST: "localizado no Fórum da Comarca do Serro pelo tabelião João Bosco de Moura e Silva, com a ajuda da professora e historiadora Maria Eremita de Souza, em meados da década de 1980".', acha='em meados da década de 1980'),
   f('Durante anos, ele mostrou o livro a quem ia ao cartório. Depois, com medo de que sumisse, guardou num cofre, em casa.', C, 'TEST', 'TEST: "Eu mostrava o livro, mas não deixava que ele saísse do cartório"; "ele ficou com receio de o testamento de Chica da Silva ser extraviado"; "guardá-lo em um cofre em sua casa".', acha='guardá-lo em um cofre em sua casa'),
   f('Mais tarde, entregou o documento a uma juíza. Em 2023, o Tribunal de Justiça de Minas anunciou a descoberta.', C, 'TJ25 TEST', 'TJ25: "deu a notícia no evento comemorativo dos 150 anos do Tribunal de Justiça, em 2023". TEST: "o tabelião João Bosco entregou o documento à juíza".', acha='dos 150 anos do Tribunal de Justiça, em 2023')]),
 (dict(t='fact', kicker='CARNAVAL DE 2027', big='XICA DE NOVO', sub='o Salgueiro volta ao enredo', src='Agência O Globo', bg='carnaval'),
  [f('E o Salgueiro escolheu Xica outra vez para o Carnaval de 2027. Agora, com o testamento como base.', C, 'FOLHA', 'FOLHA: "para o carnaval de 2027"; "O documento, que servirá de base para o enredo do Salgueiro".', 'Vale mesmo depois do desfile. Resultado: ver RECONFERIR.', acha='que servirá de base para o enredo do Salgueiro')]),
 (dict(t='quote', q='Que todos os meus filhos e filhas entrem igualmente e sem diferença alguma.', who='Francisca da Silva de Oliveira, no testamento', src='Tribunal de Justiça de Minas Gerais', bg='papel_antigo'),
  [f('Por mais de um século, outros contaram quem foi Xica da Silva. No testamento que ela ditou, quem fala é ela.', I, 'TEST MITO', 'TEST: "pedi e roguei a Francisco José de Sales que este meu testamento e última vontade escrevesse". MITO: "publicado em 1868".', 'Fecho do canal. O texto foi ditado por ela e escrito por outra pessoa.', acha='este meu testamento e última vontade')]),
 (dict(t='end'), [f('Este dossiê foi feito só com fontes públicas, listadas no comentário fixado.', T)]),
 (dict(t='end', credits=True, bg='tejuco'), [f('Se essa história te fez pensar, inscreva-se no canal e compartilhe com os amigos.', T), f('Toda semana, um novo vídeo. Até mais!', T)]),
]

ANO = dict()
SEMANA = dict(comeca='2027-02-16', shorts=[
 dict(nome='testamento', fala=[
        f('O testamento de Xica da Silva ficou fechado por mais de 25 anos. O que tinha lá dentro?', C, 'TEST', 'TEST: "sendo reaberto quase 26 anos depois, com a morte dela".', obs='De 12/11/1770 a 2/1796: 25 anos e três meses.', acha='sendo reaberto quase 26 anos depois'),
        f('Quatro folhas, fechadas com linha vermelha e lacre. Ela ditou em 1770.', C, 'TEST', 'TEST: "em quatro folhas de papel feito em tramas de linho e algodão"; "cerrado com cinco pontos de linha vermelha e outros tantos pingos de lacre"; "escrito em 12 de novembro de 1770".', acha='cinco pontos de linha vermelha'),
        u('Primeira surpresa: ela conta que nunca foi casada. E dá o nome dos catorze filhos.', 'Declarou que'),
        u('Manda dividir tudo em partes iguais, sem diferença alguma.', 'Declarou que'),
        u('E não esquece da mãe, que estava muito pobre: deixa ouro para ela.', 'E cuidou da mãe'),
        u('Agora, o que derruba a lenda. Diziam que ela ficou desamparada quando o companheiro foi embora.', 'Muita gente contou'),
        u('Desamparada? Ela tinha joias, ouro e casas. E também pessoas escravizadas.', 'Muita gente contou')], pergunta='O que você deixaria escrito para os seus filhos?',
      capa=dict(foto='papel_antigo', titulo='O TESTAMENTO|DE XICA', faixa='o que ela deixou escrito'),
      yt=['O testamento de Xica da Silva desmente a lenda', 'O que Xica da Silva deixou para os 14 filhos?'],
      desc='Em 12 de novembro de 1770, Francisca da Silva de Oliveira, a Xica da Silva, ditou o que deixaria para os catorze filhos e para a mãe.', tags='testamento, Macaúbas, 1770, Francisca da Silva de Oliveira'),
 dict(nome='dentes', fala=[
        u('Contam que Xica da Silva mandou arrancar os dentes de uma mulher. Por ciúme.', 'Nele, por ciúme', 'A cena foi inventada'),
        u('E que mandou servir numa bandeja de prata.', 'Nele, por ciúme'),
        u('Muita gente jura que é verdade. Você já ouviu essa?', 'A cena foi inventada'),
        u('Pois ela saiu daqui: um romance de 1966, chamado Chica que manda.', 'Em 1966', 'A cena foi inventada'),
        u('O escritor inventou a cena. E o livro fez tanto sucesso que a invenção virou memória.', 'A cena foi inventada'),
        u('Quando ele escreveu isso, a Xica da Silva de verdade já tinha morrido fazia 170 anos.', 'Em 1966', 'Francisca morreu'),
        u('Ela não pôde responder. Mas deixou um testamento.', 'Mas ela deixou', sit=I)], pergunta='Você já tinha ouvido essa história?',
      capa=dict(foto='livro_antigo', titulo='ISSO NUNCA|ACONTECEU', faixa='a lenda da Xica cruel'),
      yt=['A história mais cruel sobre Xica da Silva é inventada', 'Quem inventou a Xica da Silva cruel?'],
      desc='A cena dos dentes na bandeja vem de um romance de 1966. O livro fez tanto sucesso que a ficção virou memória.', tags='Chica que manda, Agripa Vasconcelos, lenda, mito'),
 dict(nome='alforria', fala=[
        u('Um homem comprou Xica da Silva. E fez o que quase nenhum fazia.', 'Poucos meses depois', 'Naquele tempo'),
        u('Minas Gerais, 1753. João Fernandes chega para comandar o contrato dos diamantes. Tem 26 anos. Ela, cerca de 20.', 'Em agosto de 1753', 'Era formado', 'João Fernandes comprou'),
        u('Poucos meses depois da compra, ele dá a ela a liberdade.', 'Poucos meses depois'),
        u('O que tem de estranho nisso? Segundo a historiadora Júnia Furtado, os homens costumavam fazer isso só no testamento.', 'Naquele tempo'),
        u('Os dois nunca se casaram. Mas viveram juntos, à vista de todos, por cerca de 17 anos.', 'Os dois nunca'),
        u('Tiveram treze filhos.', 'Tiveram treze'),
        u('E a carta de liberdade dela foi registrada num dia fácil de lembrar: o Natal.', 'Poucos meses depois')], pergunta='Você conhecia essa parte da história?',
      capa=dict(foto='tejuco', titulo='COMPRADA|E LIBERTADA', faixa='Xica da Silva, 1753'),
      yt=['Como Xica da Silva ficou livre', 'Ele comprou Xica da Silva e a libertou poucos meses depois'],
      desc='A carta de alforria de Francisca da Silva foi registrada em 25 de dezembro de 1753. Libertar a companheira ainda em vida não era comum.', tags='alforria, João Fernandes de Oliveira, Tejuco, 1753'),
 dict(nome='filhas', fala=[
        u('No século dezoito, uma mulher que nasceu escravizada pôs as nove filhas para estudar.', 'As nove filhas', 'Da mãe'),
        u('Hoje parece pouco. Naquele tempo, não era.', 'As nove filhas'),
        u('O nome dela era Xica da Silva. E as meninas foram para o principal colégio da época para moças.', 'Elas viveram'),
        u('Ela não quis ficar longe. O casal mandou construir uma casa bem ao lado, para visitar as filhas.', 'E, para visitar'),
        u('E os meninos? O companheiro dela teve de ir a Portugal, e levou três deles.', 'Em setembro de 1770', 'Levou três'),
        u('Levou também Simão, que nem era filho dele.', 'Levou três'),
        u('Para a historiadora Júnia Furtado, era o empenho dos dois em dar aos filhos a melhor educação.', 'Para a historiadora')], pergunta='Quem lutou pelos seus estudos?',
      capa=dict(foto='macaubas', titulo='NOVE FILHAS|ALFABETIZADAS', faixa='no século 18'),
      yt=['Xica da Silva e as nove filhas alfabetizadas no século 18', 'O que Xica da Silva quis para os filhos?'],
      desc='As nove filhas de Xica da Silva foram alfabetizadas no Recolhimento de Macaúbas, o principal educandário da época em Minas.', tags='Macaúbas, educação, século 18, mulheres na história'),
 dict(nome='cofre', fala=[
        u('Um homem guardou o testamento de Xica da Silva num cofre. Dentro de casa.', 'Durante anos'),
        u('Ladrão? Não. Tabelião.', 'Quem achou'),
        u('Nos anos 1980, com a ajuda de uma professora, João Bosco de Moura e Silva achou o documento no fórum.', 'Quem achou'),
        u('Até a biógrafa de Xica da Silva tinha procurado. E não encontrou.', 'O testamento, ela'),
        u('Ele mostrava o livro a quem ia ao cartório. Mas começou a ter medo: e se alguém sumisse com aquilo?', 'Durante anos'),
        u('Foi aí que levou para o cofre.', 'Durante anos'),
        u('Mais tarde, entregou tudo a uma juíza. E, em 2023, o Tribunal de Justiça de Minas deu a notícia.', 'Mais tarde')], pergunta='Você teria guardado em casa?',
      capa=dict(foto='serro', titulo='GUARDADO|NUM COFRE', faixa='o testamento de Xica'),
      yt=['O homem que guardou o testamento de Xica da Silva num cofre', 'Como o testamento de Xica da Silva foi encontrado?'],
      desc='Um tabelião do Serro, com a ajuda de uma professora, achou o testamento de Xica da Silva nos anos 1980. O Tribunal de Justiça de Minas anunciou a descoberta em 2023.', tags='Serro, cartório, João Bosco de Moura e Silva, Maria Eremita de Souza'),
 dict(nome='torre', fala=[
        u('Uma igreja de Diamantina tem a torre no lugar errado. E puseram a culpa em Xica da Silva.', 'Existe uma lenda'),
        f('Ela fica nos fundos. E a lenda tem duas explicações.', C, 'DESC', 'DESC: "é a única cuja torre foi construída nos fundos da edificação"; "surgem duas lendas".', acha='surgem duas lendas'),
        u('A primeira: Xica não queria ouvir os sinos.', 'Existe uma lenda'),
        f('A segunda: negros não podiam passar da torre. Então ela mandou pôr a torre lá atrás.', A, 'DESC', 'DESC: "ao argumento de que negros não podiam ir além das torres, quando no interior das igrejas".', acha='negros não podiam ir além das torres'),
        u('Boas histórias. Só que não param em pé.', 'Não se sustenta'),
        u('A casa dela ficava a poucos passos: o sino chegaria lá do mesmo jeito.', 'Não se sustenta'),
        u('E ela já entrava nas igrejas, porque era das principais irmandades do lugar.', 'Ela entrou para'),
        f('Então por que a torre ficou atrás? Isso a nossa pesquisa não encontrou.', T)], pergunta='Qual lenda da sua cidade você queria conferir?', capa=dict(foto='igreja_carmo', titulo='A TORRE NO|LUGAR ERRADO', faixa='e a culpa foi para Xica'),
      yt=['A igreja com a torre no lugar errado e a lenda de Xica da Silva', 'Xica da Silva mandou mudar a torre da igreja?'],
      desc='A igreja do Carmo, em Diamantina, tem a torre nos fundos. A lenda diz que foi ordem de Xica da Silva. Fomos conferir.', tags='Igreja do Carmo, Diamantina, lenda, torre, sinos'),
 dict(nome='salgueiro', fala=[
        u('Uma fantasia de mais de vinte e cinco quilos. Uma peruca de pérolas. E uma escola que nunca tinha ganhado sozinha.', 'Isabel Valença'),
        u('Carnaval de 1963. O Salgueiro entra na avenida com Xica da Silva.', 'No Carnaval de 1963'),
        u('Quem veste a peruca é Isabel Valença. E a escola é campeã.', 'Isabel Valença'),
        u('Dali, Xica foi para o cinema, com Zezé Motta. E para a novela, com Taís Araújo.', 'Depois vieram'),
        u('Só que essa era a Xica da lenda.', 'Um livro disse', sit=I),
        u('A de verdade estava guardada em Minas, num testamento.', 'Enquanto isso', 'Quem achou'),
        u('E, para o Carnaval de 2027, o Salgueiro escolheu Xica de novo. Desta vez, com o testamento como base.', 'E o Salgueiro')], pergunta='Qual desfile você nunca esqueceu?',
      capa=dict(foto='carnaval', titulo='XICA CAMPEÃ|DO CARNAVAL', faixa='Salgueiro, 1963'),
      yt=['O desfile de Xica da Silva que deu o título ao Salgueiro', 'Xica da Silva no Carnaval: de 1963 a 2027'],
      desc='Em 1963, o Salgueiro ganhou o primeiro título só seu com Xica da Silva. Em 2027, a escola voltou ao enredo, com o testamento como base.', tags='Salgueiro, Carnaval, Isabel Valença, samba-enredo'),
])

YT = dict(titulo='Mentiram sobre Xica da Silva: o que diz o testamento dela',
          descricao='Ela nasceu escravizada, ganhou a liberdade, criou catorze filhos e foi enterrada na igreja da elite. Depois, um livro e um romance inventaram outra mulher. A história de Francisca da Silva de Oliveira contada pela carta de alforria e pelo testamento que ela ditou, só com fontes públicas. A figura da capa é uma ilustração de Carlos Julião, do século 18, e não um retrato dela.',
          hashtags='#PopDocsBrasil #XicaDaSilva #História', hashtags_shorts='#shorts #xicadasilva #historia',
          tags='Xica da Silva, Chica da Silva, Diamantina, PopDocsBrasil, dossiê, história do Brasil',
          tags_longo='documentário, biografia, Francisca da Silva de Oliveira, João Fernandes de Oliveira, contratador de diamantes, Minas Gerais, Tejuco, testamento, Salgueiro, escravidão')
