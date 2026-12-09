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

## 2. Roteiro e timeline (40 s)
| Tempo | Cena |
|---|---|
| 0.0–1.5 | **Gancho**: raposa em pirueta, tropeça, cauda gira, flash + estrelas de tontura; corte seco para o título ícone (sapatilha) |
| 1.5–6 | Estúdio. Raposa chega, vê a professora fazer arabesque perfeito sob holofote. "!" nos olhos |
| 6–14 | Tentativas: plié (joelhos rangem, cai sentada), relevé (balança, usa a cauda de apoio), braços trocados. SFX cômicos |
| 14–20 | Professora demonstra em câmera lenta: 1ª posição → plié → relevé → port de bras; corrige o braço da raposa com toque suave |
| 20–27 | Montagem de prática junto à barra; a raposa espelha a professora, erros diminuem; cortes cada vez mais fluidos |
| 27–36 | **Apresentação**: luz muda (holofote quente, partículas), raposa faz sequência limpa + pirueta completa + pose final; professora aplaude, pétalas/confete |
| 36–40 | Final like/inscrever: raposa clica de verdade nos botões, botão dourado "heitorzinxp" no meio |
Marca d'água "heitorzinxp" percorrendo a tela; tudo dentro de y 360–1420.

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
