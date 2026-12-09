"""Linha de comando do motor2d.

  python3 cli.py validate cena.json
  python3 cli.py frame    cena.json 2.5 saida.png [--debug]
  python3 cli.py sheet    cena.json saida.png [--n 12] [--times 0.5,1,2] [--debug]
  python3 cli.py gif      cena.json saida.gif [--t0 0 --t1 3]
  python3 cli.py audio    cena.json saida.wav
  python3 cli.py render   cena.json saida.mp4 [--jobs 8] [--crf 18]
  python3 cli.py points   cena.json no x y [--t0 0 --t1 5 --step .5]   (posição no mundo de um ponto local)
"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor2d import Scene

def main(argv=None):
    ap = argparse.ArgumentParser(description='motor2d')
    ap.add_argument('cmd', choices=['validate', 'frame', 'sheet', 'gif', 'audio', 'render', 'points'])
    ap.add_argument('scene'); ap.add_argument('rest', nargs='*')
    ap.add_argument('--debug', action='store_true'); ap.add_argument('--n', type=int, default=12); ap.add_argument('--times')
    ap.add_argument('--t0', type=float, default=0); ap.add_argument('--t1', type=float); ap.add_argument('--step', type=float, default=.5)
    ap.add_argument('--jobs', type=int); ap.add_argument('--crf', type=int, default=18)
    a = ap.parse_args(argv); sc = Scene.load(a.scene); t = time.time()
    if a.cmd == 'validate':
        sc.frame(0); sc.frame(sc.dur - 1e-3)
        print(f'ok: {len(sc.nodes)} nós, {len(sc.assets)} imagens, {len(sc.tracks)} trilhas, {len(sc.uses)} usos de clipe, {len(sc.sounds)} sons, {sc.dur}s @ {sc.fps} fps')
    elif a.cmd == 'frame': sc.frame(float(a.rest[0]), a.debug).save(a.rest[1])
    elif a.cmd == 'sheet': sc.sheet(a.rest[0], [float(x) for x in a.times.split(',')] if a.times else None, a.n, debug=a.debug)
    elif a.cmd == 'gif': sc.gif(a.rest[0], a.t0, a.t1)
    elif a.cmd == 'audio': sc.mix_audio(a.rest[0])
    elif a.cmd == 'render': sc.render(a.rest[0], a.jobs, a.crf, scene_path=os.path.abspath(a.scene))
    elif a.cmd == 'points':
        node, x, y = a.rest[0], float(a.rest[1]), float(a.rest[2]); t1 = a.t1 if a.t1 is not None else sc.dur; tt = a.t0
        while tt <= t1 + 1e-9: print(f'{tt:6.2f}s  {sc.point(tt, node, (x, y))}'); tt += a.step
    if a.cmd != 'points': print(f'{a.cmd} pronto em {time.time() - t:.1f}s')

if __name__ == '__main__': main()
