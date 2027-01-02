# Vídeo, som e capas

## Vídeo longo
| | |
|---|---|
| Tamanho | 1920 × 1080, 30 quadros por segundo |
| Formato | MP4, H.264 pela placa NVIDIA, cor BT.709 |
| Peso | cerca de 8 Mb por segundo: 9 minutos dão uns 540 MB |
| Qualidade medida | VMAF 97 de 100, comparado com a imagem sem perda |
| Cópia leve | 1280 × 720, uns 100 MB, usada na Ilha de edição |

## Shorts
| | |
|---|---|
| Tamanho | 1080 × 1920, 30 quadros por segundo |
| Duração | cerca de 40 s, nunca mais de 58 |
| Peso | uns 12 MB cada |
| Área livre | o texto fica entre 176 e 1.372 pixels de altura, longe dos botões do YouTube, do Instagram e do TikTok |
| Primeiro quadro | é a capa |

## Som
| | Longo | Shorts |
|---|---|---|
| Volume | -14 LUFS | -14,5 a -15 LUFS |
| Pico | -0,9 dB | -4 dB |
| Formato | AAC 224 a 256 kb/s | AAC 192 kb/s |

A música é livre e abaixa sozinha quando a voz entra. O padrão do canal são duas peças de Erik Satie, que se revezam a cada dois capítulos.

As outras músicas livres estão em `motor\trilhas.json`, com autor, licença e endereço. Os arquivos ficam na pasta de trabalho, em `estudio\trilhas`, e `python motor\trilhas.py` baixa os que faltarem. Só entra domínio público, CC0 e CC BY. **CC BY-SA não**: ela obrigaria o vídeo inteiro a ter a mesma licença.

## Capas
| | |
|---|---|
| Longo | JPG, 1280 × 720 |
| Short | JPG, 1080 × 1920, tirada do primeiro quadro |

## Limites do YouTube
Título: 100 caracteres. Descrição: 5.000. Tags: 500. Comentário: 10.000. O `publicar.py` e o `entrega.py` avisam quando algo passa.

## O que o motor confere no arquivo pronto
Duração igual à do som, erro de leitura, tela preta, imagem parada por mais de 9 segundos e som idêntico ao aprovado.
