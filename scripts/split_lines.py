"""Cut one ElevenLabs take (all of a character's lines, separated by [long pause]) into one MP3 per line.

usage: python scripts/split_lines.py <take.mp3> <outdir> <who> <line text>...

Each output is named by line_key(who, text), the same key the site computes (src/client/voice.ts),
so the player finds the file for a line without any manifest.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

NOISE_DB = -38
MIN_SILENCE = 0.3
EDGE = 0.08  # seconds of silence kept around each line


def line_key(who: str, text: str) -> str:
    """FNV-1a 32-bit over 'who|text', as 8 hex digits. Must match lineKey in src/client/voice.ts."""
    h = 0x811C9DC5
    for byte in f"{who}|{text}".encode("utf-8"):
        h ^= byte
        h = (h * 0x01000193) & 0xFFFFFFFF
    return f"{who}-{h:08x}"


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def silences(path: Path) -> list[tuple[float, float]]:
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", f"silencedetect=noise={NOISE_DB}dB:d={MIN_SILENCE}", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(starts, ends))


def cut_points(gaps: list[tuple[float, float]], total: float, n_lines: int) -> list[tuple[float, float]]:
    """The n-1 longest inner gaps split the take; returns (start, end) of each line's speech."""
    inner = [g for g in gaps if g[0] > 0.05 and g[1] < total - 0.05]
    if len(inner) < n_lines - 1:
        raise ValueError(f"found {len(inner)} pauses, need {n_lines - 1}")
    chosen = sorted(sorted(inner, key=lambda g: g[1] - g[0], reverse=True)[: n_lines - 1])
    lead = next((g[1] for g in gaps if g[0] <= 0.05), 0.0)
    tail = next((g[0] for g in gaps if g[1] >= total - 0.05), total)
    bounds = [lead] + [x for g in chosen for x in g] + [tail]
    return [(bounds[i], bounds[i + 1]) for i in range(0, len(bounds), 2)]


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print(__doc__)
        return 2
    take, outdir, who, *lines = argv
    src, out = Path(take), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    total = duration(src)
    segments = cut_points(silences(src), total, len(lines))
    for (start, end), text in zip(segments, lines):
        a, b = max(0.0, start - EDGE), min(total, end + EDGE)
        dest = out / f"{line_key(who, text)}.mp3"
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
             "-ac", "1", "-b:a", "64k", str(dest)],
            check=True,
        )
        print(f"{b - a:5.2f}s  {len(text):3d} chars  {dest.name}  {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
