# Guia — vídeo "Quem roubou o cupcake da Chica?"
Pipeline: Python (Pillow + NumPy) desenha cada quadro na grade nativa 270x480, amplia 4x (NEAREST) para 1080x1920 a 30 fps e envia por pipe ao FFmpeg (H.264 + AAC, loudnorm -14 LUFS).
## Pastas
- `audio/` narração (v1 = 101,5 s; v2_agil = 79,1 s, usada) + `audio/eleven/` música e 15 SFX do ElevenLabs (nenhuma voz foi regerada).
- `prod/roteiro.txt`, `prod/palavras_v2.json` (tempo de cada palavra), `prod/narr_fast.py` (gera a narração ágil: tempo 1,18x e pausas curtas).
- `prod/lib/` cenários (`bgs.py`, `dining_room.py`, `scenery.py`), props (`props.py`: cupcake, arcade, babador), braços IK (`arms.py`), fonte pixel (`pxfont.py`), sprites (`cupgfx.py`, `chars_*.py`), `orig_chars.py` (rascunho de personagens originais, não usado).
- `prod/render15.py`, `render_v2.py`, `render_v3.py` versões do render (v3 = cena 1 refeita + cena 2 reaproveitada). `prod/runs/` vídeos entregues.
## Como rodar
`cd cupcake/prod && RUN=nome python3 render_v3.py` (quadros de teste: `python3 render_v3.py frames 1.5 3.0`). Cada versão vai para `runs/<RUN>/`, nunca sobrescreve.
## Regras
Legendas Inter ExtraBold y=1385; marca d'água "heitorzinxp" central; HUD "CAM 03" em y=88 nativo; relógio do arcade 16:20 legível e sem destaque; capuz discreto na mesa.
## Estado
Entregue: parte 1 (0–13 s). Faltam cenas 3–8 (suspeitos, contagem, reconstrução, revelação).
