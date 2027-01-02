# Voz

| | |
|---|---|
| Serviço | ElevenLabs, modelo Eleven v4 |
| Voz | `UNBIyLbtFB9k7FKW8wJv` |
| Marca de emoção | `[serious]` antes de cada fala |
| Estabilidade | 0,35 (quanto menor, mais expressiva) |
| Semelhança | 0,75 |
| Respiro | 0,2 s a mais de silêncio depois de cada cena |

## Como é gravada
A chave fica no projeto da nuvem, e não neste computador. O caminho:
1. O roteiro aprovado vai para o GitHub (`git push`).
2. Na nuvem, `regrava.py` mostra quantas falas faltam e quantos caracteres vão custar.
3. Com `--gravar`, ele grava e guarda cada fala em `videos\<dossiê>\audio\`.
4. Aqui, `git pull` traz a voz.

Cada fala é paga **uma vez**. O nome do arquivo sai do texto, da voz e do modelo: mudou uma vírgula, é outra fala e gasta de novo.

## Se a chave mudar de lugar
O programa procura a chave em `.popdocs\elevenlabs.txt`, na sua pasta de usuário. Com ela ali, `regrava.py --gravar` funciona em qualquer computador.

## O acabamento
Feito pelo motor, sem custo, em `le_voz()` no `comum.py`: todas as falas no mesmo volume, um pouco de presença e um freio no som de "s".

## Trocar de voz
Mude `voice_id`, `voice_model` e `voice_settings` no `video.json` do dossiê. **Todas** as falas dele ficam por gravar. Teste antes com `teste_voz.py`.

## Sem ElevenLabs
`motor.py videos\<dossiê> --teste` usa uma voz sintética grátis, para ouvir o ritmo do roteiro antes de gastar.
