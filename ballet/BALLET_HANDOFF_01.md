# Handoff 01 — fim da Etapa 1 (análise)

- Código do canal: zip `canal_tudo_codigo_1.zip` (extraído só em scratchpad; reenviar na próxima sessão se ela for nova). Docs em `ballet/` do repo `site-ingles-`, branch `ccr-a40c98a6-0r487n`.
- Stack: Python + Pillow + NumPy (+SciPy) → pipe FFmpeg libx264 crf 16–18, 1080×1920, áudio 48 kHz loudnorm −14.
- Base a reutilizar: `nm/nightmare/asset/rig_core.py` (rig afim), `cup/cup_v9.py` (mola+IK), `sbj/video3.py` (ícones/efeitos), `nm/audio_boss.py` + `musica/trilhas.py` (áudio).
- Pendências para o usuário: confirmar **30 fps** (recente) vs 24 fps (REGRAS.md).
- Limitações: sem `.mp4` para assistir; sem banco de SFX `.wav`; personagens antigos são fan-art → não usar como design.
- Próximo passo (Etapa 2): criar os dois designs definitivos (model sheet 3 vistas, paleta, expressões, decomposição em peças) com pixel-art-studio; revisar prévias ×8 em 2 passes.
