"""Testes do motor2d: python3 test_motor2d.py"""
import os, sys, math, json, tempfile, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from motor2d import Scene, Track, EASE

def _scene(nodes, **kw):
    d = tempfile.mkdtemp(); Image.new('RGBA', (10, 40), (255, 0, 0, 255)).save(os.path.join(d, 'r.png'))
    data = dict(output=dict(size=[200, 200], fps=10, duration=1, background=[0, 0, 0], smooth=False), assets={'r': 'r.png'}, nodes=nodes, **kw)
    return Scene(data, d)

def test_interp():
    tr = Track([[0, 0, 'linear'], [1, 10]]); assert tr(-1) == 0 and tr(.5) == 5 and tr(2) == 10
    tr = Track([[0, 'a', 'step'], [1, 'b']]); assert tr(.99) == 'a' and tr(1) == 'b'
    tr = Track([[0, [0, 0], 'linear'], [2, [4, 8]]]); assert tr(1) == [2, 4]
    for n, f in EASE.items():
        if n != 'step': assert abs(f(0)) < 1e-6 and abs(f(1) - 1) < 1e-6, n
    assert abs(Track([[0, 0, 'bezier:.25,.1,.25,1'], [1, 1]])(1) - 1) < 1e-6

def test_pivot_fixed_under_rotation():
    sc = _scene({'a': {'image': 'r', 'pivot': [5, 35], 'x': 100, 'y': 100}}, tracks={'a.rot': [[0, 0, 'linear'], [1, 90]]})
    for t in (0, .3, .7, 1): x, y = sc.point(t, 'a', (5, 35)); assert abs(x - 100) < 1e-6 and abs(y - 100) < 1e-6

def test_child_follows_parent():
    sc = _scene({'a': {'image': 'r', 'pivot': [5, 0], 'x': 100, 'y': 100},
                 'b': {'image': 'r', 'pivot': [5, 0], 'parent': 'a', 'x': 5, 'y': 40}}, tracks={'a.rot': [[0, 90]]})
    x, y = sc.point(0, 'b', (5, 0))      # ponta de 'a' (40 px abaixo do pivô) girada 90° -> 40 px à esquerda
    assert abs(x - 60) < 1e-6 and abs(y - 100) < 1e-6, (x, y)

def test_clip_add_and_weight():
    sc = _scene({'a': {'image': 'r', 'x': 50}}, clips={'c': {'duration': 1, 'loop': True, 'mode': 'add', 'tracks': {'a.x': [[0, 10, 'linear'], [1, 10]]}}},
                timeline=[{'clip': 'c', 'start': 0, 'end': 1, 'weight': .5}])
    assert abs(sc.props(.5)['a']['x'] - 55) < 1e-6

def test_render_pixels_and_cycle_error():
    sc = _scene({'a': {'image': 'r', 'pivot': [0, 0], 'x': 20, 'y': 30}})
    im = np.asarray(sc.frame(0)); assert tuple(im[31, 21]) == (255, 0, 0) and tuple(im[10, 10]) == (0, 0, 0)
    try: _scene({'a': {'parent': 'b'}, 'b': {'parent': 'a'}}); assert False
    except ValueError as e: assert 'ciclo' in str(e)

def test_example_end_to_end():
    H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exemplo')
    subprocess.run([sys.executable, os.path.join(H, 'gerar_placeholders.py')], check=True, capture_output=True)
    sc = Scene.load(os.path.join(H, 'cena_teste.json'))
    assert [round(s['t'], 2) for s in sc.sounds] == [0.2, 2.0, 3.6]     # sfx do keyframe sincronizado com o marcador "golpe"
    assert sc.props(2.0)['alvo']['image'] == 'alvo_hit' and sc.props(2.2)['alvo']['image'] == 'alvo'
    assert sc.frame(2.0).size == (1080, 1920)

if __name__ == '__main__':
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
