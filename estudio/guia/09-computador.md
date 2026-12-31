# Computador e instalação

## O que precisa
| | Mínimo | Neste computador |
|---|---|---|
| Sistema | Windows 10 ou 11 | Windows 11 |
| Placa de vídeo | NVIDIA com 6 GB | RTX 2060, 6 GB |
| Memória | 16 GB | 16 GB |
| Processador | 6 núcleos | i5-8400 |
| Disco | 40 GB livres | disco F |

## Os programas usados
| Programa | Para quê | Licença |
|---|---|---|
| Python 3.14 | roda tudo | livre |
| ffmpeg 8 | grava e lê vídeo e som | livre |
| PyTorch | desenha os quadros na placa de vídeo | livre |
| OpenCV | imagens e detector de rostos (YuNet) | livre |
| Pillow | letras e tarjas | livre |
| NumPy | contas | livre |
| faster-whisper | acha a hora em que cada palavra é dita | livre |
| openpyxl | planilha de checagem | livre |
| psutil | fila, medidores e modo jogo | livre |
| Git | cópia e histórico no GitHub | livre |
| Phosphor Icons | desenhos dos infográficos | livre (MIT) |
| Natural Earth | mapas | domínio público |
| ElevenLabs | voz | **pago**, o único |

## Instalar em outro computador
1. Instale o Python (marque *Add python.exe to PATH*), o Git e o driver da NVIDIA.
2. No terminal: `winget install Gyan.FFmpeg`
3. Baixe o projeto: `git clone` do repositório.
4. Crie o ambiente e instale os pacotes:

```
python -m venv .venv
.venv\Scripts\pip install torch --index-url https://download.pytorch.org/whl/cu128
.venv\Scripts\pip install -r estudio\requirements.txt
```

5. Diga onde ficam os arquivos pesados: crie `.popdocs\pasta-de-trabalho.txt` na sua pasta de usuário, com uma linha, por exemplo `F:\popdocs-work`.
6. Rode `.venv\Scripts\python motor\trilhas.py` (baixa as músicas) e `.venv\Scripts\python estudio\programa.py instala` (cria o ícone). Abra o Estúdio e veja **Desenvolvedor → Saúde do sistema**. O que faltar aparece com o jeito de resolver.
7. As fotos voltam sozinhas: *Preparar as cenas* baixa de novo o que está no `imagens.json`.

## Como o Estúdio funciona por dentro
Um servidor pequeno em Python (`servidor.py`), sem nada de fora, conversa com uma página (`estudio.html`). Cada trabalho é um programa separado: se um falhar, o Estúdio continua de pé. Os trabalhos rodam com prioridade baixa, para o computador não travar.
