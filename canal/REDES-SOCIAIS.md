# PopDocsBrasil no TikTok e no Instagram

Guia para criar os perfis e postar os Shorts. Os textos prontos (nome, @, bio, link) estão em `canal/redes.json` e aparecem no Estúdio local, aba **Redes → Perfil do canal**, com botão de copiar. As legendas de cada vídeo ficam na mesma aba, em **Posts deste episódio**.

Nada é publicado pelo Claude nem pelo Estúdio. Você cria as contas e posta pelo app de cada rede.

## 1. Que conta usar

Como no YouTube (ver `CRIAR-CANAL.md`), crie as duas contas com o **e-mail do canal**, o mesmo da conta Google do PopDocsBrasil, e não com a sua conta pessoal. No Instagram, crie pelo app com "Criar nova conta" usando esse e-mail; não ligue a conta à Central de Contas do seu perfil pessoal.

Ative a verificação em duas etapas nas duas no primeiro dia.

## 2. Perfil

| Campo | TikTok | Instagram |
|---|---|---|
| Nome | PopDocsBrasil | PopDocsBrasil |
| @ | `popdocsbrasil` (se ocupado: `popdocsbr`, `popdocs_brasil`, `popdocsbrasil.oficial`) | `popdocsbrasil` (se ocupado: `popdocsbr`, `popdocs.brasil`, `popdocsbrasil.oficial`) |
| Foto | `canal/foto-perfil.png` (800x800, recorta bem em círculo) | a mesma |
| Bio | Dossiês sobre vidas que marcaram a história. Fatos checados, fontes citadas. (76 caracteres) | Dossiês em vídeo sobre vidas que marcaram a história. / Fatos checados, fontes citadas. / Dossiê completo toda semana no YouTube 👇 (126 caracteres, em três linhas) |
| Link | link do canal no YouTube | link do canal no YouTube |
| Tipo de conta | pessoal (padrão) | profissional, tipo "Criador de conteúdo" (é grátis e libera as estatísticas) |

- Confira se o endereço do canal é mesmo `https://www.youtube.com/@PopDocsBrasil` antes de colar. Se o @ que ficou no YouTube foi outro (`@PopDocsBR`, por exemplo), use o certo e corrija em `redes.json` pelo Estúdio.
- Use o mesmo @ nas três redes, se estiver livre, para quem procura achar o canal.
- O banner do YouTube não é usado em nenhuma das duas.

Limites que valem para os textos acima (de fontes secundárias, confira no app):
- Bio do Instagram: 150 caracteres, e aceita até 5 links ([Bitly](https://bitly.com/blog/instagram-character-limit/), [Metricool](https://metricool.com/characters-social-media/)).
- Bio do TikTok: 80 caracteres é o número mais citado, mas o TikTok não publica um limite oficial ([Sprout Social](https://sproutsocial.com/insights/tiktok-bios/)).
- Link no perfil do TikTok: as fontes dizem que só aparece depois de 1.000 seguidores, ou numa conta comercial verificada ([Adaptly](https://adaptlypost.com/blog/link-in-bio)). Até lá, a legenda diz "no canal PopDocsBrasil" para a pessoa procurar no YouTube.

## 3. Rotina de cada Short

1. O dossiê completo vai ao ar no YouTube primeiro. O Short chama para ele.
2. No Estúdio, aba **Redes**, escolha o Short. O vídeo para baixar, o texto da capa e as duas legendas estão lá.
3. Poste no TikTok e no Instagram no mesmo dia, seguindo a lista "Na hora de postar" da aba e marcando cada item.
4. Depois de postar, cole o link do post e mude a situação para **Postado**. O Estúdio guarda a data.

### Rótulo de IA

A narração é voz sintética (ElevenLabs). O TikTok exige rótulo em conteúdo gerado por IA com imagem, áudio ou vídeo realistas, e pode remover ou limitar o post sem ele ([central de ajuda do TikTok](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content)). Por isso a lista da aba manda ligar o rótulo nas duas redes. As legendas também dizem "Narração: voz sintética".

### Hashtags

Cada legenda leva 5 hashtags. Várias fontes dizem que o Instagram passou a aceitar no máximo 5 por post e Reel desde dezembro de 2025 ([Business Today](https://www.businesstoday.in/technology/news/story/no-more-hashtag-stuffing-instagram-limits-hashtag-usage-to-just-5-per-reel-and-post-507444-2025-12-19), [Social Media Today](https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/)), e outras dizem que a página oficial ainda fala em 30 ([Circleboom](https://circleboom.com/blog/how-many-hashtags-should-you-use-on-instagram-in-2026/)). Com 5, a legenda serve nos dois casos.

### Horário

O canal ainda não tem dados para escolher um horário. Anote a hora de cada post nas notas da aba e compare nas estatísticas das duas redes depois de umas quatro semanas.

## 4. Os três primeiros

Os resumos escritos (até 60 s) estão em `videos/<nome>/saidas/shorts/<nome>-escrito-vertical.mp4` e as legendas, com situação "Pronto para postar", em `videos/<nome>/redes.json`.

| Vídeo | Capa | Observação |
|---|---|---|
| Diesel | SUMIU NO MAR | Fala da hipótese de suicídio: a legenda leva o CVV (188, cvv.org.br), como o cartão final do vídeo. |
| Eastman | APERTE O BOTÃO | Música de Kevin MacLeod com licença CC BY 4.0: o crédito na legenda é obrigatório e já está lá. Aviso de marca da Kodak. |
| Kellogg | O MÉDICO DE BRANCO | Aviso de que o canal não tem ligação com Kellogg's, Kellanova ou Mars. |

As legendas só usam frases da narração dos Shorts, que já passaram pela checagem, mais o convite e o rodapé do canal.

## 5. Arquivos

- `canal/redes.json`: perfil nas duas redes e notas (editado pela aba Redes).
- `videos/<nome>/redes.json`: por Short, texto da capa, legenda do TikTok e do Instagram, situação, link do post e os itens marcados da lista.
- `motor/redes.py`: a lista de conferência e o rascunho automático (botão "Gerar rascunho": monta a legenda com as primeiras falas do Short e o rodapé do canal, para revisar).
