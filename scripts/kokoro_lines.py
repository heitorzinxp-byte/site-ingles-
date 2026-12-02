"""Render episode lines with Kokoro (free, local). Usage: kokoro_lines.py [--force] <lines.tsv who\\tmood\\ten> <outdir> <model dir>
Each line becomes <outdir>/<line_key>.mp3, the same key the site looks up (see split_lines.py)."""
import subprocess, sys, tempfile
from pathlib import Path
import soundfile as sf
from kokoro_onnx import Kokoro
sys.path.insert(0, str(Path(__file__).parent))
from split_lines import line_key

# Kokoro voices picked to sit near each character's ElevenLabs voice (docs/vozes.md).
VOICES = {
    "bento": ("pm_alex", 1.0),      # Brazilian male, like Saulo
    "kennedy": ("am_puck", 1.05),   # young, bright American, like Jeffery S
    "dusty": ("am_fenrir", 0.95),   # deep, easygoing American cook
    "roxanne": ("af_nicole", 0.92), # soft, precise
    "kai": ("am_echo", 0.84),       # calm, beachy, almost yawning
    # Juno: 19, low and a little raspy, unhurried and casual, as if chewing gum all day (a blend of two voices)
    "juno": ({"af_alloy": 0.6, "af_jessica": 0.4}, 1.02),
    "vox": ("bm_fable", 1.08, "en-gb"),
    "recording": ("am_michael", 0.95),
    "pemberton": ("bm_george", 0.88, "en-gb"),  # older British gentleman, unhurried and elegant
}

force = "--force" in sys.argv
args = [a for a in sys.argv[1:] if a != "--force"]
tsv, out, models = args[0], Path(args[1]), Path(args[2])
out.mkdir(parents=True, exist_ok=True)
k = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
for row in Path(tsv).read_text().splitlines():
    who, _mood, en = row.split("\t")
    dest = out / f"{line_key(who, en)}.mp3"
    if dest.exists() and not force:
        continue
    voice, speed, lang = (*VOICES[who], "en-us")[:3]
    if isinstance(voice, dict):  # a blend of Kokoro voices, weighted
        voice = sum(k.get_voice_style(n) * w for n, w in voice.items())
    audio, sr = k.create(en, voice=voice, speed=speed, lang=lang)
    with tempfile.NamedTemporaryFile(suffix=".wav") as w:
        sf.write(w.name, audio, sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w.name, "-af", "silenceremove=1:0:-50dB,areverse,silenceremove=1:0:-50dB,areverse", "-ac", "1", "-b:a", "64k", str(dest)], check=True)
    print(who, en)
