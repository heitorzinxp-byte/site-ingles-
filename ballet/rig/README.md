# Rig 2D — Funtime Foxy e Ballora
- `rigbuild.py` recorta o desenho do canal (`rascunhos/etapa3_vistas/estilo.py`) em peças com pivô e contorno próprios → `partes/` + `*.rig.json`.
- `rig.py` é o motor de cinemática direta: `Rig("foxy").render(pose)`. Pose = ângulos por peça (horário +), `root`, `rootang`, `ground` (encosta os pés no chão), `var` (expressões da cabeça, mão aberta/fechada, casaco), `hide`.
- Peças: cabeça (expressões), tronco, cauda, braço, antebraço, mão (punho gira), coxa, canela. A Ballora tem braços novos articulados.
- O filme `filme3.py` usa o rig nas cenas de frente. Os giros ainda trocam as vistas desenhadas (frente, 3/4, perfil, costas).
