# Balé — avaliação de ferramentas e rascunhos (exploração 1)

Status: **rascunhos**, não definitivos. Nada de rig definitivo, nenhum arquivo do sistema de animação foi alterado.

## O que foi feito
- Quadros extraídos dos vídeos Nightmare v5/v6 e folha `elenco_v6` (em `rascunhos/referencias_canal/`) para calibrar o acabamento: ~140×200 px lógicos, contorno 1 px, rampas com desvio de matiz, juntas aparentes.
- Biblioteca mínima `rascunhos/codigo/pxlib.py` (máscara por peça, sombreamento por forma deslocada, contorno automático de 1 px).
- 4 rodadas de revisão visual de Funtime Foxy e Ballora (`rodada1..4*.png`).

## Rodadas
1. Frente. Formas geométricas, sem focinho, tutu em laje, cabelo "capacete".
2. Focinho e tufos de bochecha, orelhas curvas, cauda fofa; tutu em camadas, pontas, rosto. Faltavam gancho legível e *port de bras*.
3. Gancho erguido, braços arredondados, mechas sem pompom, **perfis**.
4. Gancho curto e grosso, focinho separado do crânio, rosto de perfil da Ballora.

## Pendências de fidelidade (precisam das imagens de referência do usuário)
Nenhuma imagem de referência dos personagens foi recebida. Cores, chapéu pirata da Foxy, cor dos olhos, penteado e vestido da Ballora foram desenhados de memória e **podem divergir dos jogos**. Conferir contra as referências antes de qualquer decomposição.

## PixelLab (API/MCP)
- Acessível (REST `/v2` e MCP `/mcp`), mas **toda chamada autenticada retornou 401 "Invalid API token"**, inclusive após cadastro de nova credencial pelo formulário seguro. Nenhuma imagem foi gerada; **não há comparação de qualidade medida**.
- O que a documentação indica (não verificado na prática): personagens com 4/8 direções (`create_character`), animação por esqueleto (`animate_with_skeleton_v3`, `estimate_skeleton`), edição e limpeza de pixel art. Saída = sprite completo por direção, não peças separadas; tamanho de canvas limitado.

## Código (Pillow) — resultado medido
- Prós: contorno/paleta idênticos ao canal; **peças separadas por construção** (cada parte já é uma máscara, pronta para rig com pivôs); controle total de poses, expressões e consistência entre vistas.
- Contras: perfis exigem redesenho manual por vista (consistência é trabalho do artista, não automática); rosto/cabelo orgânicos pedem várias rodadas.

## Recomendação provisória
Pillow como ferramenta de produção definitiva (único caminho que entrega peças separadas, no padrão do canal). PixelLab só como apoio de referência de pose, **se** o token passar a funcionar, e só depois de um teste real.

---
## Atualização — referências recebidas (rodadas 5–7)
Imagens recebidas: `ballet/referencias/funtime_foxy_ref.jpg` e `ballora_ref.jpg`.

**Correções que as referências impuseram (rodadas 1–4 ficaram em `rascunhos/obsoletas_sem_referencia/`):**
- Foxy: **sem chapéu pirata e sem gancho** (eram invenção minha). Corpo creme com painéis rosa, alto-falante circular no peito, olhos âmbar, focinho rosa com nariz preto e pintinhas roxas, boca cheia de dentes, gravata vermelha, orelhas de interior rosa, cacho de antena, joelheiras rosa, 3 rebites pretos por canela, pés de 5 dedos, mãos com unhas rosa, cauda rosa com listras brancas.
- Ballora: paleta correta é **azul-marinho** (cabelo, peitoral, short, caneleiras de losango, sapatilhas), pele branca, saia **magenta de pétalas com bolinhas douradas**, brincos dourados, bochechas magenta, boca costurada com dentes, braços erguidos com mãos juntas, em ponta.

**Estado honesto (rodada 7):** paleta, peças e pose estão certas; **a qualidade ainda não alcança as referências**.
- Foxy: cabeça ainda larga e "de urso", braços grossos, mãos pouco articuladas, pouco volume nos creme.
- Ballora: rosto largo e pouco refinado (cílios, sobrancelha azul), saia lê como faixa em vez de pétalas, falta o recorte/brilho das caneleiras e sapatilhas.
- Causa: as referências são renders 3D densos; ao traçar em código a ~260 px de altura com contorno de 1 px, o detalhe fino (mãos, rosto) se perde. Precisa de mais rodadas manuais ou de resolução lógica maior (ex. 320–400 px) para o rosto/mãos.
- Perfis e demais vistas ainda não foram refeitos com as referências (só existe frente).

---
## Atualização — resolução maior (rodada 8)
Decisão do usuário: subir a resolução. Canvas agora **260×355 (Foxy)** e **260×414 (Ballora)** px lógicos (antes ~190×265). Espessura de linhas e faixas escaladas junto.
- `pxlib.py` (versão nova em `codigo_v2/`) ganhou **volume automático**: faixas de sombra/luz proporcionais ao tamanho da peça + transição pontilhada (dither). O `pxlib.py` antigo em `codigo/` foi mantido intacto.
- Resultado: linhas mais limpas e peças com volume visível. **Subir a resolução sozinho não aproximou as formas das referências**; o limite é a modelagem das formas.
- Ainda falta (fica para a Etapa 2, peça a peça, que também é a decomposição do rig): cabeça da Foxy mais fiel (hoje "de urso"), mãos articuladas, rosto da Ballora (olhos, sobrancelha, boca), saia em pétalas pontudas com cantos arredondados, caneleira em treliça (não losangos soltos), sapatilhas de ponta, juntas e painéis das pernas.
- Sprites nativos (PNG transparente) em `rascunhos/sprites_nativos/`.

---
## Etapa 2 — cabeças (rodadas 9 e cabeças 1–3)
Cabeças redesenhadas como peças próprias com **splines** (curvas suaves) e comparadas recortadas contra a referência (`rascunhos/etapa2_cabecas/*_vs_ref.png`). Código: `etapa2_cabecas/heads.py` (função `foxy_head` e `ballora_head`, cada uma já uma peça isolável para o rig).
- Cabeças 1→3 corrigiram erros de proporção: olhos da Foxy ~2× grandes demais; orelhas redondas (agora amêndoas altas e pontudas); máscara rosa invadindo a lateral; cabelo da Ballora cobrindo as sobrancelhas e coque como bola separada (agora cúpula alta com arco de contas); pálpebras e rosto largos demais.
- Resultado: **a Foxy lê como raposa e a Ballora como bailarina**. Ainda falta: sobrancelha/pálpebra da Ballora mais suaves, costura central pontilhada, cílios, brilho nos olhos da Foxy, cacho de antena mais volumoso, cabos nas orelhas.
- Corpos (rodada 9): ainda em formas simples. Pendentes: mãos articuladas, saia em pétalas pontudas, treliça das caneleiras, sapatilhas de ponta, painéis/juntas das pernas e do tronco.

---
## Etapa 2 — corpos (rodada 10) e novas referências
Novas referências em `ballet/referencias/`: `funtime_foxy_ref2_tpose`, `funtime_foxy_ref3_frente`, `ballora_ref2_danca`, `ballora_ref3_tpose`. Elas confirmam: abdômen rosa na Foxy, cauda em foice rosa com faixa branca, mãos de dedos longos com unhas escuras, 4 dedos com garras no pé; Ballora com saia de bainha branca recortada, caneleiras de treliça, mãos pálidas com unha azul, costura preta na cintura.
- Pedido do usuário: "o design deve ficar parecido com os do arquivo que ensinam". **Interpretação adotada (a confirmar):** acabamento limpo do elenco do canal (`elenco_v6`), sem granulado. O dither da rodada 8 foi removido do `pxlib.py` (versão em `etapa2_corpos/`).
- Feito: pelve rosa, joelheiras, 4 dedos e garras, mãos com juntas, saia com bainha e dobras, treliça diagonal, faixas pretas de junta.
- Ainda abaixo da referência: cauda da Foxy (bulbo simples), mãos (dedos finos), treliça da Ballora (lê como losangos), saia ainda estreita e "cortina", sapatilhas sem arco de ponta, discos escuros de ombro grandes demais.

## Estilo do canal (rodadas 1–3, `rascunhos/estilo_canal/`)
Após o envio de 6 vídeos do canal, os personagens foram redesenhados no método do canal (ImageDraw em tela 2x, 3 tons por material, LANCZOS + alfa binário + contorno), com formas grossas e legíveis. Resultado: ~240x300 e 240x390 px.
Ainda fraco: cauda da Foxy (clava fina, sem foice), saia da Ballora ainda plana, mãos sem dedos, perfis/expressões inexistentes. Não é versão final.

### Estilo do canal, rodadas 4–6
Cauda da Foxy reduzida e recolorida (carmim com faixa branca); paletas ajustadas às referências (cinza-claro, rosa salmão, pele creme da Ballora, azul periwinkle). Pendente: cauda ainda é uma massa com pescoço fino, não uma foice limpa; refinar saia, mãos, rosto da Ballora.

### Estilo do canal, rodadas 7–8
Cauda refeita como foice por polígono (centro curvo + largura variável), mancha branca de um lado; dedos longos articulados na mão da Foxy; mãos com dedos na Ballora; pregas e brilho na saia; costura central e cílios no rosto da Ballora; cabos nas orelhas da Foxy.
Pendente: a faixa branca da cauda ainda não segue a referência; saia da Ballora ainda sem ondulação 3D; mãos da Ballora pequenas; perfis, expressões e peças do rig.

### Estilo do canal, rodadas 9–10
Saia da Ballora com borda ondulada, camada de trás, pregas, brilho e bolinhas pendentes; mãos da Ballora maiores; painéis segmentados nas coxas da Foxy.
Pendente: mancha branca da cauda em diagonal, tronco/pelve segmentados da Foxy, mãos da Ballora ainda simples, perfis, expressões, peças do rig.

### Folha de expressões v1 (`estilo_canal/folha_expressoes_v1.png`)
Foxy: curiosa, esforço, tontura, frustração, orgulho. Ballora: serena, aprovação, correção, palmas. Parametrizadas em `estilo.py` (`EX` e `BE`; `python3 estilo.py saida.png`).
Pendente: sobrancelhas da Ballora sutis demais; boca da frustração da Foxy pouco legível; perfis (ainda não feitos); decomposição em peças.

### Etapa 3 (vistas) e refino
- Refino: painéis lilás nos braços/coxas da Ballora, fitas no tornozelo, ombros menores; Foxy com cinto, costuras, anéis de junta; `polish()` (luz de borda, sombra, grão) aplicado nos dois.
- Vistas: frente, 3/4, perfil e costas dos dois (`ballet/rascunhos/etapa3_vistas/`). O 3/4 é a frente comprimida (0,88) com o rosto virado: não é corpo realmente girado.
- Minireena segura as placas (cabo passa atrás do punho).
- Vídeos de teste e página para visualização em `ballet/entregas_visuais/`.
Pendente: peças do rig, teste de 5 s, vistas de 3/4 reais, fita e manivela.
