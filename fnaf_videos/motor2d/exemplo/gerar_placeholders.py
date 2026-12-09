"""Gera ativos de TESTE (formas geométricas neutras e bipes) só para verificar o motor.
Não são arte do projeto: troque pelos PNG/WAV reais na cena."""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets'); os.makedirs(D, exist_ok=True)

def box(name, w, h, col):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=col, outline=(20, 20, 20, 255), width=2); d.rectangle([2, 2, w - 3, 5], fill=(255, 255, 255, 90))
    im.save(os.path.join(D, name))
def disc(name, r, col):
    im = Image.new('RGBA', (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=col, outline=(20, 20, 20, 255), width=2); im.save(os.path.join(D, name))
box('base.png', 120, 30, (90, 90, 110, 255))
box('seg_a.png', 24, 110, (200, 120, 60, 255))
box('seg_b.png', 20, 90, (60, 160, 200, 255))
disc('junta.png', 14, (240, 220, 80, 255))
disc('alvo.png', 22, (220, 60, 70, 255))
disc('alvo_hit.png', 22, (255, 240, 240, 255))
box('chao.png', 540, 40, (40, 44, 52, 255))
im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); ImageDraw.Draw(im).polygon([(16, 0), (20, 12), (32, 16), (20, 20), (16, 32), (12, 20), (0, 16), (12, 12)], fill=(255, 250, 200, 255)); im.save(os.path.join(D, 'faisca.png'))
SR = 48000
def beep(name, f, d, decay):
    t = np.arange(int(d * SR)) / SR; x = np.sin(2 * np.pi * f * t) * np.exp(-t * decay) * .6
    wavfile.write(os.path.join(D, name), SR, x.astype(np.float32))
beep('impacto.wav', 90, .4, 9); beep('clique.wav', 1400, .08, 60); beep('nota.wav', 440, 1.2, 2)
print('placeholders em', D)
