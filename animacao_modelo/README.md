# Modelo de animação pixel art: Golden Freddy vs. Puppet

Pipeline 100% em código (Python + Pillow + numpy/scipy + ffmpeg), sem assets de terceiros.

## Ordem para gerar
1. `gf_vs_puppet/etapa2/sprites.py`: desenha os sprites e as animações (140x200, pés em 70,188).
2. `gf_vs_puppet/etapa3/cenario.py`: cenário do salão em camadas (parallax) e Prize Corner.
3. `gf_vs_puppet/etapa5/cenas.py`: vídeo narrado (270x480 ampliado 4x, legendas em pixel). Precisa de `voz/legendas.json` e de `voz/narracao_final.wav`, gerados por `voz/montar.py` a partir da gravação.
4. `gf_vs_puppet/etapa6/audio.py`: trilha chiptune por cena, efeitos e ambiente, sintetizados, sem direitos autorais.
5. **Versão universal (a melhor):** rode `etapa7/build.py`, que gera `etapa7/universal.py` a partir de `cenas.py`, depois `etapa7/audio_u.py` e por fim `etapa7/universal.py`.
   - Sem falas nem texto em nenhum idioma, a 24 fps.
   - Zoom de impacto, transição em íris, vinheta e poeira na luz.
   - Ícones universais: "?", "!", coroa, silhuetas com "?" e botões de like e inscrever.
   - Marca d'água "heitorzinxp" percorrendo a tela de cima a baixo a cada 15 s.
6. Juntar vídeo e áudio:
   `ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af "loudnorm=I=-14:TP=-1.5,alimiter=limit=0.84:level=false" -shortest out.mp4`
7. Thumbs: `thumb/thumb_poderes.py`, a versão Full HD com os poderes dos dois.

## Regras de estilo
- Pixel art com tamanho de pixel inteiro: posições inteiras, sem rotação nem escala fracionada.
- Áreas seguras dos Shorts: y entre 360 e 1420.

`voz/Silk-Bold.ttf` é a fonte Silkscreen, licença SIL OFL.
