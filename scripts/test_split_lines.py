import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from split_lines import cut_points, duration, line_key, main  # noqa: E402


def test_line_key_is_stable_and_matches_the_site():
    # value checked against lineKey() in src/client/voice.test.ts
    assert line_key("kai", "Nice. No pressure. Just keep showing up.") == line_key("kai", "Nice. No pressure. Just keep showing up.")
    assert line_key("kai", "a") != line_key("bento", "a")
    assert line_key("bento", "There you are, partner!") == "bento-689566b5"


def test_cut_points_uses_the_longest_pauses_and_skips_breaths():
    gaps = [(0.0, 0.2), (1.6, 2.1), (3.0, 4.6), (5.3, 5.9), (6.7, 8.1), (9.9, 10.0)]
    assert cut_points(gaps, 10.0, 3) == [(0.2, 3.0), (4.6, 6.7), (8.1, 9.9)]


def test_cut_points_refuses_when_pauses_are_missing():
    try:
        cut_points([(1.0, 1.5)], 5.0, 3)
    except ValueError as err:
        assert "need 2" in str(err)
    else:
        raise AssertionError("expected ValueError")


def tone(path: Path, pattern: str):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", pattern, str(path)], check=True)


def test_main_writes_one_file_per_line(tmp_path):
    # 1s tone, 1.5s silence, 1s tone, 1.5s silence, 1s tone
    take = tmp_path / "take.mp3"
    expr = "aevalsrc='if(lt(mod(t\\,2.5)\\,1)\\,0.5*sin(2*PI*440*t)\\,0)':d=6"
    tone(take, expr)
    out = tmp_path / "out"
    assert main([str(take), str(out), "kai", "one", "two", "three"]) == 0
    files = sorted(out.iterdir())
    assert len(files) == 3
    for f in files:
        assert 0.9 < duration(f) < 1.4
