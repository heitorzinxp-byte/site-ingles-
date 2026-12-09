# A Primeira Aula de Balé — Análise do repositório (Etapa 1)

Fonte analisada: `canal_tudo_codigo_1.zip` (292 arquivos: 115 `.py`, 152 `.png`, 15 `.md`, 5 `.json`, 1 `.ttf`) + `GUIA_COMPLETO.md`.
Observação: o repositório git desta sessão (`site-ingles-`) é um site Next.js sem relação com o canal; o sistema de animação está só no zip. Os documentos do balé ficam em `ballet/` deste repositório.

## Estrutura (`animacao_modelo/`)
| Pasta | Conteúdo real |
|---|---|
| `fvf/chars.py` | base dos personagens desenhados em código (140×200, pés em 70,188) |
| `tvw/chars5.py`, `tvw/video6.py` | biblioteca central de partes (olho, dente, junta, mão, polimento) e pipeline "universal" mais maduro |
| `sbj/video3.py` | utilitários: easing, ícones (?, !, estrela, tontura, suor), wipe, shake, marca d'água, vinheta |
| `mg/rig_mg.py`, `mg/anim2_mg.py` | rig por peças + lista `EVENTS` que sincroniza o áudio |
| `cup/cup_v9.py` | braços com física (mola criticamente amortecida + IK de 2 ossos) |
| `nm/boss*.py` | timeline determinística 30 fps, câmera, HUD, partículas; `audio_boss.py` SFX + chiptune |
| `nm/nightmare/asset/` | rig afim hierárquico: `rig_core.py` (matrizes, `local_transform`, `inverse_affine`), `*.rig.json`, 21 peças PNG, `test_5s.py` |
| `assets/characters/nightmare/` | bíblia visual, STATUS, pedidos de referência A–E (model sheet, cabeça, membros, poses, animação) |
| `musica/trilhas.py` | síntese chiptune (sq/tri/saw, filtros SciPy, notação de notas) |
| `sfx/` | só `LEIAME.md`: os 17 `.wav` listados **não estão no zip** |
| `voz/` | `Silk-Bold.ttf` (OFL) e `montar.py` |
| `pixel-art/corvo`, `mariposa` | personagens originais 64×64 (pixel-art-studio) |
| `canal/` | banner e foto de perfil |
| `scripts/` (raiz) | recorte de poses/elenco, falas kokoro, testes |

## Ferramentas confirmadas neste ambiente
Python 3, Pillow 13.0, NumPy 2.5, FFmpeg (`/usr/bin/ffmpeg`). SciPy é usado pelo código (confirmado nas PROJECT_NOTES; reinstalar se faltar). Skill `pixel-art-studio` disponível. API PixelLab conectada (credencial no proxy), ainda não usada aqui.

## Sistema de animação
- Personagens **desenhados por código** (funções com parâmetros `lean, crouch, jaw, step, tilt, arm, eyes`) cacheadas com `lru_cache`, ou **rig por peças** (PNG + pivô + pai + z, `Image.transform(AFFINE, NEAREST)`).
- Movimento: trilhas de keyframes `tr()` (smoothstep contínuo) e `st()` (discreto); mola + IK para braços.
- Expressões: olhos/pupilas que seguem alvos, mandíbula, ícones pop (?, !, suor, estrelas).
- Render: canvas lógico pequeno (ex. 270×480, 520×1000, 540×960) ampliado por inteiro com NEAREST até 1080×1920 → pipe `rawvideo rgb24` → libx264 yuv420p crf 16–18.
- Áudio: 48 kHz, SFX sintetizados (thump, whoosh, clunk, chime, zap…) colocados nos tempos da timeline + chiptune; mix com `loudnorm I=-14:TP=-1.5` e `alimiter 0.84`; mux AAC 192k.

## Resolução / FPS
- 1080×1920 em todos os vídeos recentes.
- **Divergência:** `REGRAS.md` e os vídeos antigos usam 24 fps; `nm/` (mais recente), `cup/`, `mg/anim2` e o GUIA usam 30 fps. Proposta: 30 fps (pipeline mais novo). Confirmar.

## Regras obrigatórias encontradas
Gancho de 1,5 s (`regras.HOOK_DUR`), sem falas, música/SFX originais, marca d'água "heitorzinxp", final com clique real em like/inscrever e botão dourado "heitorzinxp" no meio, área segura y 360–1420, escala só inteira, não apagar nem sobrescrever versões.

## Limitações objetivas
1. Nenhum vídeo (`.mp4`) no zip: não houve como assistir produções; o estilo foi avaliado por PNGs (folha de modelos, cenários, QA do rig, corvo).
2. Banco `sfx/*.wav` e `cup/sons/` vazios → todo áudio será procedural.
3. Vários scripts têm caminhos absolutos antigos (`/tmp/claude-0/s/503472244315/...`) — listados em PROJECT_NOTES; o novo projeto não depende deles.
4. Quase todos os personagens existentes são fan-art de franquia protegida; servem só como referência de **acabamento técnico**, nunca de design.
5. Não há biblioteca de poses de balé; tudo será criado do zero.
