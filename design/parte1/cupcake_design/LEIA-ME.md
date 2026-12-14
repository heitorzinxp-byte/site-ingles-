# Projeto "Quem roubou o cupcake da Chica?" — arquivo para continuar depois

Vídeo vertical 1080x1920, 30 fps, estilo pixel art (FNAF). Tudo é desenhado por código (Python + Pillow + NumPy) numa grade nativa 270x480, ampliada 4x sem suavização, e enviada ao FFmpeg.

## Como começou (o que veio nos 4 zips)
Roteiro, narração do Heitor (v1, 101 s, e a versão ágil 1,18x de 79 s), 15 efeitos e a trilha do ElevenLabs, a biblioteca de desenho (`lib/`), os renders v1–v3 e a parte 1 do vídeo (0–13 s, cena do ladrão e do Freddy). Faltavam as cenas 3 a 8.

## O que foi feito nesta conversa
1. **Cenas 3–8 (13 s em diante):** Foxy na Pirate Cove, Bonnie no arcade, Chica na cozinha, pergunta com Freddy e as fotos, contagem 3-2-1, rebobinar, câmera da sala de jogos (relógio 16:20), ladrão no refeitório, revelação do Bonnie e encerramento.
2. **Ajustes pedidos:** Chica não deixa mais o cupcake na mesa (fala e animação removidas); Bonnie centralizado no arcade usando as duas mãos (manche e botões, o jogo reage ao manche); Foxy afiando o gancho com golpes, pedra girando e faíscas, com som bem mais suave; HUD "CAM 02" mais alto para não cobrir o relógio.
3. **Voz:** trechos regravados com a voz clonada **Heitor** (voice_id `KAPjQ8EyAuAPkzzkTRKx`, modelo eleven_v3, stability .5, similarity .85, style .25): pedido de like/inscrição, contagem, sussurro e a frase nova "Mas antes de eu revelar...". O resto da narração é o arquivo original do Heitor (não incluído aqui).
4. **Mixagem:** efeitos abaixam sob a voz; trecho 34–49 s com efeitos discretos; loudness -14 LUFS.
5. **Efeitos novos (ElevenLabs):** gancho suave, arcade jogando, botões, raiva do Bonnie, Chica lavando, revelação, trilha de tensão, pop final.
Gasto de créditos ElevenLabs nesta sessão: cerca de 570 (limite combinado: 1.500).

## Pastas
- `imagens/` modelos dos personagens, cenários (cada fundo em PNG), props (arcade, babador) e as folhas `modelos_e_cenarios_v1-3.png`.
- `audio_efeitos/` 15 efeitos e trilha originais + 8 efeitos novos. **Sem narração.**
- `codigo/` scripts de render (`render_v4.py` é o final), geração de voz/efeitos (`gen_voice.py`, `gen_sfx.py`, chave via variável `ELEVENLABS_API_KEY`, nunca no código), montagem da narração (`narr_v4.py`), roteiro, tempos das palavras (`palavras_v4.json`) e âncoras de sincronia (`anchors_v4.json`), e `lib/` com todos os desenhos.

## Para refazer
O render precisa dos áudios da narração (não incluídos): `audio/narracao_heitor_v2_agil.wav`, `audio/v4/linha6_v3.*`, `contagem_v3.*`, `sussurro.*`, `frase_v3.*`, e dos efeitos em `audio/eleven/` e `audio/v4/`. Estrutura esperada: `cupcake/audio`, `cupcake/prod` (scripts + `lib`). Depois: `cd cupcake/prod && RUN=nome python3 render_v4.py`.

## Regras do vídeo
Legendas Inter ExtraBold y=1385; marca d'água "heitorzinxp"; HUD de câmera em y=88 (CAM 02 em y=62); relógio do arcade 16:20 legível e sem destaque; capuz discreto na mesa; narração sempre com a voz Heitor.

## Segurança
A chave do ElevenLabs que foi colada no chat deve ser revogada e trocada. Ela não está neste arquivo.
