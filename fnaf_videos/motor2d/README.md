# motor2d: motor genérico de animação 2D por camadas

O motor anima **arquivos PNG com transparência fornecidos pelo projeto**. Ele não contém arte nem movimentos fixos. Tudo fica num arquivo de cena JSON: para mudar um movimento, edite o JSON, sem mexer no motor.

Depende de Python 3, Pillow, NumPy, SciPy e FFmpeg.

## Comandos
```
python3 cli.py validate cena.json                     # confere ativos, hierarquia, marcadores
python3 cli.py frame    cena.json 2.5 quadro.png --debug   # um quadro (debug: pivôs e nomes)
python3 cli.py sheet    cena.json folha.png --times 0.5,1,2 --debug
python3 cli.py gif      cena.json prev.gif --t0 0 --t1 3
python3 cli.py audio    cena.json mix.wav
python3 cli.py render   cena.json video.mp4 --jobs 8   # FFmpeg, partes em paralelo + áudio
python3 cli.py points   cena.json mao 12 40           # onde um ponto local de um nó está no mundo, ao longo do tempo
python3 test_motor2d.py                               # testes
```
Exemplo completo: `python3 exemplo/gerar_placeholders.py` cria formas geométricas de teste, que não são arte do projeto. Depois rode `python3 cli.py render exemplo/cena_teste.json teste.mp4`.

## Estrutura da cena
```jsonc
{
  "output":  {"size": [1080,1920], "fps": 24, "duration": 80, "pixel_scale": 3,   // 3 = renderiza em 360x640 e amplia sem blur
              "smooth": false, "background": [0,0,0]},                           // smooth=false: rotação sem suavização (pixel art)
  "markers": {"golpe": 12.4},                 // tempos nomeados; use "golpe", "golpe+0.2", "golpe-0.1" em qualquer tempo
  "assets":  {"tronco": "arte/tronco.png",
              "olhos":  {"file": "arte/olhos.png", "sheet": [32,16]}},  // spritesheet em grade -> olhos#0, olhos#1, ...
  "nodes": {
    "corpo":  {"image": "tronco", "pivot": [40,90], "x": 500, "y": 1300, "z": 0},
    "braco":  {"image": "braco",  "pivot": [8,6], "parent": "corpo", "x": 62, "y": 20, "z": 1}
    // x,y de um FILHO = onde o pivô dele fica na imagem do PAI (ex.: o ombro no tronco)
  },
  "tracks": {                                 // linha do tempo principal: "no.propriedade": [[t, valor, ease, {sfx}]]
    "braco.rot":  [[0,0], [1.2,-40,"out3"], ["golpe",70,"backout",{"sfx":"sons/impacto.wav","gain":1}], [3,0]],
    "corpo.image":[[0,"tronco"], ["golpe","tronco_dano","step"]]       // troca de imagem (expressão, quadro)
  },
  "clips": {                                  // movimentos reutilizáveis (ciclo de andar, respirar, ...)
    "andar": {"duration": 0.8, "loop": true, "mode": "set",            // set = substitui | add = soma ao valor atual
              "tracks": {"perna_e.rot": [[0,20],[0.4,-20],[0.8,20]]},
              "sounds": [{"file": "sons/passo.wav", "t": 0.1}, {"file": "sons/passo.wav", "t": 0.5}]}
  },
  "timeline": [                               // onde cada clipe toca
    {"clip": "andar", "start": 2, "end": 5, "speed": 1.2, "weight": 1, "fade_in": 0.2, "fade_out": 0.2, "target": ""}
  ],                                          // target: prefixo para reaproveitar o clipe em outro conjunto de nós
  "oscillators": [{"target": "corpo.y", "amp": 2, "freq": 0.6, "noise": 0.5, "start": 0, "end": 80}],
  "camera": {"x": [[0,540]], "y": [[0,960]], "zoom": [[0,1],["golpe",1.3,"out"]], "rot": [[0,0]]},
  "shake":  [{"t": "golpe", "amp": 10, "dur": 0.35}],
  "sounds": [{"file": "musica/tema.wav", "t": 0, "gain": 0.5, "fade_in": 1, "fade_out": 2, "loop_until": 80}],
  "overlays": [                               // fixos na tela, por cima da câmera
    {"type": "bar",  "rect": [60,380,460,30], "values": [[0,1],["golpe+0.3",0.82]], "color": [120,40,170], "reverse": true},
    {"type": "text", "text": "{v:.0f}%", "values": [[0,100],["golpe+0.3",82]], "x": 540, "y": 380, "size": 40},
    {"type": "text", "text": "@heitorzinxp", "x": 540, "y": 1770, "size": 48, "anchor": "mm", "opacity": 0.35, "font": "fontes/x.ttf"},
    {"type": "image", "image": "logo", "x": 20, "y": 20, "opacity": 0.8},
    {"type": "fade", "values": [[79,0],[80,1]], "color": [0,0,0]}
  ]
}
```

**Propriedades animáveis de cada nó:**

| Propriedade | O que faz |
|---|---|
| `x`, `y` | posição |
| `rot` | rotação em graus, sentido horário, em torno do pivô |
| `sx`, `sy`, `scale` | escala (escala negativa espelha) |
| `skx` | inclinação |
| `alpha` | opacidade, herdada pelos filhos |
| `z` | ordem de desenho, pode mudar no meio da cena |
| `visible` | mostra ou esconde |
| `image` | troca a imagem do nó |
| `tint` | cor `[r,g,b]` que multiplica a imagem |
| `brightness` | brilho |

**Outras opções de nó:** `"blend": "add"` (brilho somado, para faíscas e luz) e `"smooth": true/false`, que vale só para aquele nó.

**Easing:** `linear`, `step`, `in`, `out`, `inout`, `in3`, `out3`, `inout3`, `backin`, `backout`, `elastic`, `bounce`, `bezier:x1,y1,x2,y2`. O easing de um keyframe vale para o trecho que **sai** dele.

## Sincronia de som
- `sounds` com tempo fixo ou marcador.
- `{"sfx": ...}` num keyframe toca o som no instante exato do keyframe.
- `sounds` dentro de um clipe repetem a cada ciclo, como passos.

O motor mistura tudo em WAV estéreo de 48 kHz (reamostrando quando preciso). Na exportação, o áudio é normalizado para -14 LUFS e convertido para AAC.

## Como plugar a arte
Cada parte que se move é um PNG próprio (cabeça, mandíbula, braço, antebraço, mão…). Indique no JSON:
1. o pivô de cada parte, que é o ponto da articulação na própria imagem;
2. onde esse pivô fica na imagem do pai;
3. a ordem `z`.

Use `frame --debug` para conferir os pivôs: aparecem em magenta com o nome do nó.

**Pés no chão:** para os pés não flutuarem, coloque o pivô da raiz na sola e a raiz no `y` do chão.
