# Plano de produção — "A Primeira Aula de Balé" (~40 s, 1080×1920, 30 fps*)
*Confirmar 24 vs 30 fps (ver análise).

## 1. Personagens originais (Etapa 2)
**Raposa animatrônica "aluno"**: corpo compacto, orelhas grandes articuladas (expressivas: em pé = curiosa, caídas = frustrada), focinho com mandíbula móvel, cauda segmentada (3–4 peças, ótima para equilíbrio e comédia), faixa de suor/leotard improvisado, juntas aparentes.
**Bailarina animatrônica "professora"**: alta, pescoço longo, rosto de porcelana com pálpebras móveis, coque metálico, tutu em 2 camadas, sapatilhas de ponta, braços longos para port de bras, batuta/varinha de ensaio opcional.

Processo por personagem:
1. Model sheet frente/3⁄4/perfil + paleta (pixel-art-studio, desenhado em Python) — revisar prévia ×8, 2 passes de crítica.
2. Folha de expressões (raposa: curiosa, esforço, tontura, frustração, orgulho; professora: serena, aprovação, correção, palmas).
3. Decomposição em peças para o rig (`*.rig.json` no formato de `nm/nightmare/asset`: cabeça, orelhas, mandíbula, tronco, pélvis, coxa/canela/pé ×2, braço/antebraço/mão ×2, cauda/tutu).
4. Teste de 5 s no padrão `test_5s.py` + folha de QA. Só então o design é declarado definitivo.
PixelLab (API conectada) pode ser usado opcionalmente para referência de pose; o asset final é desenhado/ajustado à mão em código.

## 2. Roteiro v2 (40 s, enviado pelo usuário em 2026-12-09)
| Tempo | Cena | Notas técnicas |
|---|---|---|
| 0–5 | Tentativa desastrosa: raposa no palco ergue a perna, perde o equilíbrio, gira os braços; bailarina imóvel, cara de "isso vai dar trabalho" | **Gancho 0–1,5 s**: quadro 0 já com a raposa em desequilíbrio máximo, braços girando, tremor + SFX de rangido no 1º ms; corte seco para o rosto da professora (pálpebra caindo) |
| 5–10 | Primeira lição: professora demonstra braços, aponta os pés; raposa imita com braços duros e pés virados; correção delicada | contraste mola sub-amortecida (raposa) x smoothstep longo (professora); mão da professora move o braço da raposa (IK com alvo compartilhado) |
| 10–17 | Giro lento da professora; raposa gira rápido demais e para de costas/virada; professora aponta; raposa olha os pés, "?" e tenta de novo | giro = troca de vistas frente→3/4→perfil→costas (8 sprites), motion smear de 1 quadro; parada com overshoot |
| 17–25 | Montagem: braços juntos, passos laterais, giro mais controlado; professora marca o ritmo com gestos | 3–4 cortes no tempo da valsa; erro (tremor/amplitude) diminui a cada repetição por parâmetro `skill` 0→1 |
| 25–32 | Professora faz sequência e pose; raposa respira fundo, repete e acerta; professora surpresa e aprova | mesma curva de keyframes da professora aplicada à raposa com `skill=0.9`; olhos arregalados + palmas |
| 32–40 | Coreografia em dupla: giro, braços abertos, pose sincronizada; raposa exagera, quase cai, recupera com passinho elegante; reverência dos dois; preto | holofote quente, partículas, música no ápice; queda evitada = último gag; corte para preto |
| +3 s | Card final like/inscrever com clique real e botão dourado "heitorzinxp" | exigido por REGRAS.md; total ~43 s (ou comprimir a montagem 17–25 para caber em 40 s) |
Regra de ouro do roteiro: nada de PNG deslizando — todo deslocamento tem passos, peso (crouch antes/depois), antecipação e acomodação.

## 2b. Referência visual enviada (model sheet)
A imagem enviada mostra personagens de franquia protegida (raposa animatrônica branca/rosa e bailarina de coque azul). Uso permitido: só o **nível de acabamento** (model sheet com 4 vistas, folha de expressões, paleta, poses dinâmicas) e o conceito genérico "animatrônico com juntas aparentes".
Diferenças obrigatórias no design original:
- Raposa: cobre/laranja + creme + grafite (não branco/rosa); sem gravata-borboleta, sem alto-falante no peito, sem costura vertical no rosto, sem bochechas rosadas; olhos tipo lente âmbar com íris mecânica; cauda segmentada em placas; lenço de ensaio/faixa amarela.
- Professora: marfim + rosa-pó + dourado + verde-água (não azul/roxo); rosto-máscara inteiro de porcelana (sem divisão), cílios pintados e pálpebras móveis; cabelo como coroa de pétalas metálicas (não coque com pérolas); tutu em pétalas rosa-pó com borda dourada (sem guizos); pernas com caneleiras lisas e fita na sapatilha (sem trançado cruzado).

## 3. Animação técnica
- Novo diretório `animacao_modelo/ballet/` (nenhum arquivo antigo é alterado).
- `rig_ballet.py`: reaproveita `rig_core.py` (cópia/importação, sem editar o original).
- `poses_ballet.py`: poses-chave (1ª–5ª posição, plié, relevé, arabesque, pirueta em 8 vistas de rotação via troca de sprite, quedas).
- `timeline_ballet.py`: eventos com tempo → `tr()/st()`, câmera, luz, ícones, partículas, lista `EVENTS` para o áudio.
- Braços com mola + IK (padrão `cup_v9`) para o port de bras fluido; contraste "desajeitado" (mola sub-amortecida, tremor) vs "gracioso" (smoothstep longo).
- Render em pedaços paralelos → pipe FFmpeg → concat.

## 4. Áudio (sem narração)
- Trilha original em `musica/trilhas.py`: valsa 3/4 de caixinha de música (tri/sq suaves); fica desafinada/lenta nos erros e cheia e afinada na apresentação.
- SFX procedurais: rangido de junta, clunk de queda, boing da cauda, passos de ponta, palmas, brilho/chime, whoosh de pirueta.
- Mix 48 kHz, loudnorm −14 LUFS, alimiter 0.84, AAC 192k.

## 5. Entregas e QA
Folha de quadros a cada 2 s, thumb chamativa (antes/depois da raposa), vídeo final em `entregas/`.

## Etapas
2 Designs definitivos · 3 Rig + teste 5 s · 4 Cenário · 5 Timeline/animação · 6 Áudio · 7 Mux, QA, thumb.
