# Roteiro v3 (50 s) — análise de produção

Este roteiro **substitui o "roteiro v2 (40 s)"** de `BALLET_PRODUCTION_PLAN.md` (branch `origin/ccr-a40c98a6-0r487n`). Nada daquele documento foi alterado.

## 1. O que o roteiro pede (resumo técnico)
| Tempo | Beat | Elementos necessários | Marcos sonoros |
|---|---|---|---|
| 0–2 | CLACK, placa 0 bate na tela; câmera recua; Foxy de cabeça para baixo, gancho girando; Ballora imóvel na ponta | placa 0 (frente da câmera), Foxy invertida + gancho girando, Ballora relevé, zoom-out | CLACK no 1º ms (regra do gancho 1,5 s) |
| 2–6 | Ballora de olhos fechados faz passo perfeito: placa 10; olhos da Foxy brilham | passo (relevé→passé), placa 10, olhos da Foxy com brilho | acorde da melodia, chime |
| 6–11 | Foxy faz plié: placa 3; comemora girando o gancho: vrrr, CLACK, 0; Ballora nega com o dedo sem olhar | plié, gancho girando (peça própria), dedo indicador da Ballora | 1º "vrrr" = erro |
| 11–19 | Música arrasta, Ballora desacelera (boneca de corda); gira a manivela; Foxy encaixa o gancho na manivela e gira forte; música dispara, Ballora vira tornado; jurada tonta ergue dois 0 | manivela animada, gancho encaixado, giro rápido, Minireena tonta com 2 placas 0 | música lenta → acelerada |
| 19–27 | Foxy amarra o gancho nas costas com fita; 3 acertos: 3, 6, 9; Ballora ao fundo começa a girar o pulso e para | fita, braço atrás das costas, 3 poses, placas 3/6/9, pulso da Ballora | instrumentos entram na melodia |
| 27–32 | Dueto sincronizado; jurada levanta o 10 | coreografia dupla, pose final | melodia plena |
| 32–39 | Música morre; Ballora tomba na pirueta; Foxy tenta manivela com a outra mão, lento; olha 10, gancho, Ballora; arrebenta a fita: VRRRRR | queda parcial em câmera lenta, fita rasgando, olhares | silêncio + vrrr |
| 39–45 | CLACK, 0; música volta; ela completa a pirueta; silêncio; Ballora abre os olhos pela 1ª vez; placa 1 antes do 0 | placa 0 e 1, olhos abertos, pirueta completa | melodia orquestrada, silêncio |
| 45–50 | Foxy se segura; vrrr; o 1 cai; Ballora de olhos fechados girando o pulso; aponta para ele; Foxy indignado; jurada joga o 0 na câmera, emendando no começo | placa 1 caindo, pulso da Ballora, dedo apontando, rosto indignado, loop | vrrr = denúncia |

Total: 9 cenas, 50 s. Placas usadas: 0, 1, 3, 6, 9, 10.

## 2. Pontos que exigem decisão sua (não decidi sozinho)
1. **Duração.** O plano antigo fechou 43 s (40 + 3 de cartão final). Este roteiro tem 50 s e termina emendando no começo (loop). Preciso saber se a duração final é 50 s.
2. **Cartão final.** `REGRAS.md`/GUIA exigem like/inscrever com clique real e botão dourado "heitorzinxp". O final em loop (jurada joga o 0 na câmera) não deixa espaço para ele. Opções: (a) cartão curto sobreposto nos últimos ~3 s; (b) cartão antes do último gag; (c) dispensar no vídeo (quebra regra permanente — só com sua autorização).
3. **Gancho na Foxy.** Funtime Foxy não tem gancho no jogo; o roteiro depende dele. Implementei como **acessório opcional na mão direita** (`EX['hook']`), sem alterar o resto do design. Confirmar que o gancho é intencional.
4. **Minireena.** Não recebi referência. O rascunho é uma boneca estilo Ballora em tamanho pequeno (cabelo azul com coque, saia magenta, olhos fechados, orelhas à mostra para "julgar de ouvido"). Preciso de referência para fidelidade.
5. **Foxy de cabeça para baixo.** O roteiro não diz de onde ela pende. No rascunho está solta no ar; podemos pendurá-la na manivela, numa corda ou num trapézio.

## 3. Limitações reais
- **Giros (pirueta, tornado, "vira um tornado").** Exigem as vistas de **perfil, 3/4 e costas**, que ainda não existem (só frente). Sem elas o giro seria um sprite deslizando ou achatado, o que o seu briefing proíbe. Proposta: desenhar 4 vistas por personagem (frente, 3/4, perfil, costas) e alternar com *motion smear*. Isso é trabalho novo, ~2 etapas.
- **Peças separadas para o rig.** A decomposição ainda não foi feita (você pediu para esperar o design). O gancho precisa ser peça própria (gira como hélice), assim como fita, manivela, placas e pulso da Ballora.
- **Altura na área segura.** O quadro do gancho ocupa y≈196–1410 de 1920; a área segura é y 360–1420. A placa fica acima de 360. É preciso reduzir os personagens ~15% (parâmetro `FS` em `estilo.py`) ou reorganizar a composição.
- **PixelLab** continua sem teste (token 401).
- **Áudio** será procedural (uma melodia de caixa de música que arrasta, dispara, ganha instrumentos, morre e volta orquestrada; "vrrr" como motivo narrativo: erro → salva Ballora → denuncia).

## 4. O que já está pronto (esta sessão)
- Adereços: gancho (mão direita da Foxy), placas 0/1/3/6/9/10, caixa de música com manivela, Minireena (rascunho), palco com holofote.
- Foxy com gancho e olhos brilhantes; Ballora em relevé (frente).
- Quadro de composição do 0:00 (`rascunhos/roteiro_v3/quadro_0s_gancho_layout.png`).
- Folha de expressões v1 (Foxy x5, Ballora x4).

## 5. Próximos passos propostos
1. Resolver as 5 decisões acima.
2. Vistas de perfil, 3/4 e costas (Foxy e Ballora) e Minireena com referência.
3. Decomposição em peças + `*.rig.json` + teste de 5 s (plié, giro, queda, recuperação).
4. Storyboard dos 9 quadros-chave no formato 1080×1920.
5. Timeline, áudio procedural, mux, QA, thumb.
