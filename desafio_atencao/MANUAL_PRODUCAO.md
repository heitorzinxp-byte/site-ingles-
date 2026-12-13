# Manual de produção — Shorts "Desafio de Atenção" (heitorzinxp)

Catálogo do método usado no Piloto 01 (run16 final, 28,8 s, 865 quadros). Reutilizável para novos desafios.

## 1. Formato e regras do canal
- 1080x1920, 30 fps, grade nativa 270x480 ampliada ×4 com NEAREST (nunca suavizar). Zoom 2× = recorte 135x240 → ×2 → ×4.
- Sem idioma escrito: conteúdo universal (ícones, números, símbolos). Exceções aprovadas: LIKE / INSCREVA-SE.
- Marca d'água `heitorzinxp` (sem @): Inter SemiBold 44 px, cinza translúcido (~0,40), centralizada, desliza na vertical em 15 s (ping-pong), faixa y nativo 100–290 para não cobrir contagem e botões.
- Áudio: procedural (NumPy) + narração do usuário (ElevenLabs enviada pelo usuário). Loudnorm −14, `alimiter=limit=0.8:level=0` (sem isso o pico vai a 0 dB). Meta: média ≈ −14 dB, pico ≈ −1 dB.
- Quadro seguro Shorts: HUD no topo/meio, nada importante embaixo (interface do Shorts).

## 2. Estrutura do roteiro (fórmula)
1. Gancho (banner "ENCONTRE O ANIMATRÔNICO" até ~4,5 s) → 2. procura limpa → 3. contagem 5→1 com barra (brilho de 1 px nos olhos a partir de ~8 s) → 4. pausa seca (0,3 s de silêncio absoluto, congela) → 5. revelação: flash 2 quadros + zoom 2× + contorno #FFD700 na silhueta COMPLETA + "ESTAVA AQUI!" → 6. "Mandou bem se achou." logo após a revelação (sem silêncio >0,3 s) → 7. CTA com a voz do Heitor, animações amarradas às palavras → 8. teaser (olhos na fresta da porta, passos, respiração).
- Parâmetros em render.py: `ZE` (fim do zoom), `MB` (início de "Mandou bem"), `CTA0` (início do CTA), `T0` (teaser), `NF` (total). Tudo que vem depois é indexado por eles; mover um implica mover os demais.

## 3. Arquitetura do código (desafio_atencao/)
- `room.py` cenário + sprites + dinâmicos (lâmpada pisca a cada 3,25 s, disco, TV, arcade, cata-vento etc.), Bonnie escuro e atrás de caixas/serpentinas, longe do centro.
- `render.py` quadros, HUD, marca d'água, mixagem, ffmpeg. `sound.py` música/SFX (groove 120 bpm = 15 quadros/tempo). `cta.py` animações do CTA (k = quadro − CTA0). `pxfont.py` fonte 5x7. `fx.py` dithering/mariposas/vela.
- Rodar: `RUN=runN python3 render.py` (cria runs/runN; ffmpeg `-n`); `python3 render.py t 400 445` salva quadros de teste; `python3 render.py audio` só áudio.
- Cada versão entregue vai para uma pasta `runs/` nova. Nunca sobrescrever entregues; backups `render_vNN_backup.py`.

## 4. Áudio e narração
- Narração única `narr.wav` recortada por pausas. Mapa confirmado por correlação: 0–2,40 gancho; 2,77–3,95; 4,49–5,13; 5,56–7,46; 7,77–9,48; 9,82–11,67 "Olha onde ele estava escondido!"; 11,99–13,24 "Mandou bem se achou."; 13,58–20,16 = "Comenta antes ou depois" (REMOVIDO, não usar).
- CTA `heitor_cta.wav` (9,3 s): 4 blocos (comentários / quantos segundos demorou / achou difícil? / like e inscreva-se). LIKE≈7,0 s, INSCREVA≈7,78 s após o início.
- Nunca gerar voz no ElevenLabs sem pedido (conector restrito não tem a voz Heitor; o usuário envia o mp3).
- Verificação obrigatória: correlação cruzada normalizada do áudio final contra cada trecho (0,9–0,99 = presente, ~0,1 = ausente) + detecção de silêncios >0,2 s. Sem ASR disponível, não afirmar o texto de cada trecho sem isso.

## 5. Lições
- Nunca assumir frases pelo tamanho do trecho: o trecho 9,82–13,24 continha duas frases.
- Contorno de revelação deve cobrir a silhueta inteira do sprite, não só o visível.
- Dificuldade: testar com pessoas (3) — o usuário achou em ~5 s na rodada 8; depois escureci Bonnie, tirei olhos e pus serpentinas.
- Marca d'água fixa/flutuante: o usuário prefere vertical centralizada, 15 s.
- Entregar sempre com SendUserFile + commit na branch `ccr-bdb68f7b-muqo27`; dizer honestamente que não se ouviu o áudio.

## 6. Publicação
`publicacao/thumbnail_1080x1920.png` e `publicacao/titulo_descricao.md` (3 títulos, descrição com hashtags, comentário fixado).
