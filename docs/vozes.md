# Vozes dos personagens (ElevenLabs, plano grátis)

Cada fala tem um MP3 em `public/audio/epNN/<chave>.mp3`. A chave é `quem-<FNV-1a de "quem|texto">`,
calculada igual em `src/client/voice.ts` (site) e `scripts/split_lines.py` (cortador).
Se faltar o arquivo, o site usa a voz do navegador; o teste `every line has its recorded voice` avisa.

## Elenco (ids em `src/content/speakers.ts`, campo `eleven`)

| Personagem | Voz |
|---|---|
| Bento | Saulo, inglês com sotaque brasileiro |
| Kennedy | Jeffery S |
| Paulo | Teddy Twinkle |
| Mario | Mark |
| Gustavo | Killian |
| Kai Lani | Mike Deez |
| Funcionário | Ford |
| Gravação (alto-falante) | Andrew, locutor anos 50 |
| Mr. Pemberton | Giles, narrador britânico aristocrático |

## Como gravar um episódio novo (gasta ~1 crédito por letra; o plano grátis dá 10.000/mês)

1. Por personagem, junte todas as falas dele numa única geração, modelo `eleven_v4`, 1 versão,
   com a emoção antes de cada fala (`[nervous]`, `[dramatically]`...) e `[long pause]` entre elas.
2. Baixe o MP3 bruto para `assets-src/audio/epNN/<quem>.mp3`.
3. Corte: `python3 scripts/split_lines.py assets-src/audio/epNN/<quem>.mp3 public/audio/epNN <quem> "fala 1" "fala 2" ...`
   (as falas na mesma ordem da geração). Confira se cada duração bate com o tamanho do texto.
4. Rode `npx vitest run src/content`.

Episódio 1: 72 falas, 4.530 créditos, mais as 10 palavras novas da tela de fim na voz do Bento, 237 créditos (dezembro de 2026).

Episódio 2: 64 falas e 6 palavras novas, 4.429 créditos (todo o saldo de dezembro de 2026).

## Kokoro (grátis, local) — a partir do Episódio 3

Os créditos do ElevenLabs acabaram em dezembro, então o Episódio 3 foi gravado com o Kokoro (`pip install kokoro-onnx`, modelo `kokoro-v1.0.onnx` + `voices-v1.0.bin` do release do kokoro-onnx). Ele roda na máquina, sem conta e sem limite, mas não tem marcação de emoção.

```bash
python3 scripts/kokoro_lines.py falas.tsv public/audio/ep03 <pasta-do-modelo>
```

`falas.tsv` tem uma fala por linha: `quem<TAB>humor<TAB>texto em inglês`. Cada fala vira `<line_key>.mp3`, a mesma chave que o site procura.

| Personagem | Voz Kokoro | Por quê |
|---|---|---|
| Bento | `pm_alex` (velocidade 1.0) | timbre brasileiro, perto do Saulo |
| Kennedy | `am_puck` (1.05) | jovem e animado, perto do Jeffery S |
| Dusty | `am_fenrir` (0.95) | grave e tranquilo (o Kokoro não faz sotaque texano) |
| Roxanne | `af_nicole` (0.92) | suave e precisa |
| Kai | `am_echo` (0.92) | calmo, perto do Mike Deez |
| Mr. Pemberton | `bm_george` (0.88, pronúncia britânica `en-gb`) | senhor britânico, elegante e sem pressa. Substituiu o Giles do ElevenLabs no Episódio 2 (a gravação antiga segue em `assets-src/audio/ep02`) |
