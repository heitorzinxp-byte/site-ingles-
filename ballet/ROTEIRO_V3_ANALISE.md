# Roteiro v3.1 — 50 s de história + 3 s de cartão = 53 s

Substitui o "roteiro v2 (40 s)" de `BALLET_PRODUCTION_PLAN.md` (branch `origin/ccr-a40c98a6-0r487n`, não alterado). Versão anterior desta análise: `rascunhos/roteiro_v3/ROTEIRO_V3_ANALISE_v1_antes_das_decisoes.md`.

## Decisões do usuário (fechadas)
1. **Duração:** 50 s de história + 3 s de cartão = **53 s**, 1080×1920, 30 fps. Se o limite for 50 s: cortar 1 s do treino, 1 s do dueto e 1 s do começo da caixa.
2. **Cartão final:** depois da piada, com clique real e botão dourado "heitorzinxp" (regra permanente). **Sem loop.**
3. **Sem gancho.** Foi erro do roteiro. O acessório foi removido. A Foxy **gira o próprio pulso 360°** e a **mão é peça separada** no rig (`hand_sprite()` em `estilo.py`, pivô no punho).
4. **Minireena:** referência recebida (`referencias/minireena_ref.jpg`) e desenhada a partir dela (boneca de madeira cor de pele, máscara branco-rosada com olhos pretos e boca preta, saia curta de babados, sapatilhas de ponta). Continua sendo versão de trabalho.
5. **Foxy de cabeça para baixo:** caída no chão, encostada na caixa, pernas para cima. Não é pendurada.

## Beats (com o pulso no lugar do gancho)
| Tempo | Beat | Peças / efeitos |
|---|---|---|
| 0–2 | CLACK: placa 0 bate na tela; câmera recua; Foxy caída encostada no pedestal, pernas para cima, **pulso ainda girando**; Ballora imóvel na ponta | placa 0 (frente da câmera), mão da Foxy girando, Ballora relevé; zoom-out |
| 2–6 | Ballora, de olhos fechados, faz passo perfeito: 10; olhos da Foxy brilham | passo, placa 10, olhos com brilho |
| 6–11 | Foxy acerta plié: 3; comemora **girando o pulso**: vrrr, CLACK, 0; Ballora nega com o dedo sem olhar | plié, mão girando, placas 3 e 0, dedo da Ballora |
| 11–19 | Música arrasta, Ballora desacelera como boneca de corda; gira a manivela; Foxy quer ajudar: **encaixa a mão e gira o pulso como furadeira** na manivela; música dispara, Ballora vira tornado; Minireena tonta ergue **dois 0 simultâneos** | manivela, mão-peça girando, giro rápido (precisa de vistas), 2 placas 0 |
| 19–27 | Foxy **prende a mão atrás das costas com uma fita**; 3 acertos: 3, 6, 9; ao fundo Ballora começa a girar o pulso e para antes de fazer barulho | fita, braço atrás das costas, placas 3/6/9 |
| 27–32 | Dueto sincronizado; falta a pose final; Minireena já levanta o 10 | coreografia dupla, placa 10 |
| 32–39 | Música morre; Ballora tomba na pirueta; Foxy tenta a manivela com a outra mão, lento; olha o 10, a mão presa, ela; arrebenta a fita: VRRRRR | queda parcial, fita rasgando |
| 39–45 | CLACK, 0; música volta; ela completa a pirueta; silêncio; Ballora abre os olhos pela 1ª vez; placa 1 antes do 0 | placa 0 e 1, olhos abertos |
| 45–50 | Foxy vai comemorar com o pulso, se segura; vrrr; o 1 cai; era Ballora, de olhos fechados, girando o pulso; ela aponta para ele; rosto da Foxy se escancara; Minireena joga o 0 na câmera | placa 1 caindo, pulso da Ballora, rosto indignado |
| 50–53 | **Cartão final**: like/inscrever com clique real e botão dourado | card, cursor, clique |

O "vrrr" conduz a história: primeiro é erro, depois salva Ballora, no fim a denuncia.

## Área segura
Texto das regras: y 360–1420 de 1920. No quadro atual (`frame_t1_1080.png`) tudo ocupa y≈340–1410: personagens reduzidos (FS=0.3 em `estilo.py`: Foxy 144×180, Ballora 144×234 lógicos). As placas do topo passam 20 px do limite superior (340 contra 360); a ajustar quando a câmera/escala for fechada. Minireena fica no alto, longe dos botões do Shorts.

## Limitações reais (inalteradas)
- **Giros (pirueta, tornado, queda):** exigem vistas de **perfil, 3/4 e costas**, que ainda não existem. Sem elas o giro seria uma imagem deslizando.
- **Peças do rig:** decomposição ainda não feita. Já existe: mão da Foxy separada (peça com pivô no punho). Faltam: tronco, braços, pernas, cabeça, mandíbula, orelhas, cauda; fita, manivela e placas como props.
- **Pulso da Ballora:** "gira o pulso" também exige mão separada.
- **PixelLab:** sem teste (token 401). **Áudio:** procedural.

## Entregue nesta etapa (antes das vistas extras e das peças, como pedido)
- Gancho removido; mão da Foxy como peça separada com pulso girando (cópias fantasma em ângulos −70°, −35°, 0°).
- Minireena refeita pela referência, com 1 ou 2 placas.
- Pedestal sob a caixa (a Minireena fica no alto), Foxy caída encostada nele.
- Três quadros: `frame_t0_1080.png` (CLACK), `frame_t1_1080.png` (recuo, 0:01), `frame_t15_1080.png` (dois zeros, 11–19 s).
