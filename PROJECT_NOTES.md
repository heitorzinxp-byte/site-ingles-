# PROJECT_NOTES — animação pixel art (heitorzinxp)

Checkout: worktree `/home/user/fnaf` = `origin/claude/new-session-xtcejv` @ caebb69 (detached). Nada alterado nos originais.

## Ambiente confirmado
Python3 + Pillow + NumPy + SciPy 1.18 + ffmpeg; fonte Inter em /usr/share/fonts; Silkscreen em animacao_modelo/voz/.

## Núcleo reutilizável
- fvf/chars.py: base de tudo (SE, SR, finish, flip, freddy, foxy). 140×200, pés (70,188).
- tvw/chars5.py: biblioteca central (toy, mangle, bb, w_bonnie, cap, joint, eye, teeth, body, arms, hand, polish, holes). Importa fvf, gfg/chars4, sbj/chars3.
- sbj/video3.py: utilitários (cl, ee, eo, lerp, icon, pop_icon, star, dizzy, sweat, static, wipe, opening, shake, WM, VIG, SILK).
- tvw/video6.py: put, dark, burst, dust, speed, flagp, SPR, TXT, TN; pipeline universal mais maduro (rf, rox, ff o reaproveitam).
- Áudio: alib.py (ff/mg/rf/rox, cópias), audio*.py procedurais; sfx/ banco de 17 recortes.
- Rig por peças: mg/rig_mg.py + mg/anim2_mg.py (EVENTS sincroniza audio2_mg).

## Riscos conhecidos
- Caminhos absolutos /tmp/claude-0/s/503472244315/...: mg/video_mg.py (SILK), mg/sheet_mg.py, gf_vs_puppet/thumb/thumb.py e thumb_u.py, fvf/thumb.py (prévia). Trocar por animacao_modelo/voz/Silk-Bold.ttf antes de rodar.
- Caminho absoluto /home/user/site-ingles-/...: mg/chars_mg.py (_PP), tvw/thumb5.py, rox/thumb_rx.py — funcionam só se o checkout estiver nesse caminho.
- rf/audio_rf.py exige fox48.wav e mm48.wav (voz), ausentes do repo.
- gf_vs_puppet/etapa7/universal.py é gerado por build.py (não versionado); etapa5 exige voz/legendas.json e narracao_final.wav (ausentes).
- sml/tl_sml.py: PROVIDER = placeholder; integração dos sprites de chars_sml/chars_orig ainda não feita. SML é o projeto inacabado (etapa 3).
- Vídeos saem como *_sem_audio.mp4 + mix*.wav; juntar com o ffmpeg do README (loudnorm -14).

## Status
Completos (universal entregue): fvf, sbj, gfg, tvw, gf_vs_puppet, mg, ff, rf, rox. Inacabado: sml.

## REGRA PERMANENTE — GANCHO (vale para todas as criações a partir de 2026-12-08)
- Todo vídeo abre com um GANCHO de exatamente 1.5 s (constante `HOOK_DUR` em `animacao_modelo/regras.py`).
- Precisa ser MUITO apelativo, para segurar todo mundo: o clímax mais forte do episódio, sem tela "parada".
  - Imagem forte já no quadro 0, com flash, quadro de impacto, tremida, zoom e cortes secos (cerca de 0.3–0.5 s cada).
  - Golpe sonoro no 1º milésimo: sem fade-in. Mux com `alimiter ... latency=1`; nunca um limitador sem compensação de atraso.
  - Universal: nada de texto ou fala. Deixa a pergunta "como chegou nisso?" e corta para a história ou para o VS.
