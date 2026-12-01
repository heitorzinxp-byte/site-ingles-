import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def run_cli(sheet, outdir, names):
    subprocess.run(
        [sys.executable, "-I", str(ROOT / "scripts" / "cut_poses.py"), str(ROOT / sheet), str(outdir), names],
        check=True,
    )


def test_cuts_eight_transparent_poses(tmp_path):
    run_cli("assets-src/bento-sheet.png", tmp_path, "a,b,c,d,e,f,g,h")
    files = sorted(tmp_path.glob("*.webp"))
    assert len(files) == 8
    im = Image.open(files[0])
    assert im.mode == "RGBA"
    assert im.getpixel((0, 0))[3] == 0  # canto transparente
    assert im.getchannel("A").getbbox() is not None  # tem personagem


def test_poses_are_tall_figures_not_labels(tmp_path):
    run_cli("assets-src/kennedy-sheet.png", tmp_path, "a,b,c,d,e,f,g,h")
    for f in tmp_path.glob("*.webp"):
        w, h = Image.open(f).size
        assert h > 300, f"{f.name} too short ({h}px): a text label was picked up"


def test_wrong_name_count_fails(tmp_path):
    r = subprocess.run(
        [sys.executable, "-I", str(ROOT / "scripts" / "cut_poses.py"), str(ROOT / "assets-src/bento-sheet.png"), str(tmp_path), "a,b"],
        capture_output=True,
    )
    assert r.returncode != 0


def test_no_slivers_of_neighbouring_poses(tmp_path):
    """Opaque pixels touching the left/right crop edge mean a neighbour leaked in."""
    run_cli("assets-src/bento-sheet.png", tmp_path, "a,b,c,d,e,f,g,h")
    for f in tmp_path.glob("*.webp"):
        a = Image.open(f).getchannel("A")
        w, h = a.size
        for x in (0, 1, 2, w - 3, w - 2, w - 1):
            col = sum(1 for y in range(h) if a.getpixel((x, y)) > 128)
            assert col == 0, f"{f.name}: {col} opaque pixels at column {x}"


def test_enclosed_background_is_removed(tmp_path):
    """Gaps closed off by the figure (between legs, inside an arm loop) must be transparent too."""
    run_cli("assets-src/bento-sheet.png", tmp_path, "a,b,c,d,e,f,g,h")
    bg = Image.open(ROOT / "assets-src/bento-sheet.png").convert("RGB").getpixel((3, 3))
    for f in tmp_path.glob("*.webp"):
        im = Image.open(f).convert("RGBA")
        near_bg = sum(
            1
            for r, g, b, a in im.getdata()
            if a > 200 and abs(r - bg[0]) <= 4 and abs(g - bg[1]) <= 4 and abs(b - bg[2]) <= 4
        )
        assert near_bg < 300, f"{f.name}: {near_bg} opaque background-coloured pixels left"


def test_turnaround_mode_takes_front_view_and_close_up(tmp_path):
    for sheet in ("assets-src/ozzie-sheet.png", "assets-src/vox-sheet.png"):
        out = tmp_path / sheet.split("/")[-1]
        subprocess.run(
            [sys.executable, "-I", str(ROOT / "scripts" / "cut_poses.py"), "--turnaround", str(ROOT / sheet), str(out)],
            check=True,
        )
        front = Image.open(out / "front.webp")
        close = Image.open(out / "close.webp")
        assert front.height > 600 and front.width < 520, f"{sheet}: front {front.size}"
        assert close.width > 280 and close.height > 280, f"{sheet}: close {close.size}"
        assert front.getpixel((0, 0))[3] == 0


def halo_pixels(img, sheet):
    bg = Image.open(ROOT / sheet).convert("RGB").getpixel((3, 3))
    return sum(
        1
        for r, g, b, a in img.convert("RGBA").get_flattened_data()
        if a > 40 and abs(r - bg[0]) <= 22 and abs(g - bg[1]) <= 22 and abs(b - bg[2]) <= 22
    )


def test_cutouts_have_no_light_halo(tmp_path):
    """The grey sheet background must not stay glued around the outline (the 'png thrown on the page' look)."""
    run_cli("assets-src/bento-sheet.png", tmp_path / "b", "a,b,c,d,e,f,g,h")
    assert halo_pixels(Image.open(tmp_path / "b" / "a.webp"), "assets-src/bento-sheet.png") < 1200
    subprocess.run(
        [sys.executable, "-I", str(ROOT / "scripts" / "cut_poses.py"), "--turnaround", str(ROOT / "assets-src/lola-sheet.png"), str(tmp_path / "l")],
        check=True,
    )
    assert halo_pixels(Image.open(tmp_path / "l" / "front.webp"), "assets-src/lola-sheet.png") < 1200


def test_grid_mode_keeps_the_sheets_own_transparency(tmp_path):
    """Vox's expression sheet is already transparent and its poses touch: grid mode gives 8 tall poses
    whose alpha is the sheet's own (no AI matting guessing at dark clothes)."""
    import subprocess, sys
    names = "welcome,proud,fake-faint,thinking,cheering,missed-you,laughing,wink"
    subprocess.run([sys.executable, "-I", "scripts/cut_poses.py", "--grid", "2x4", "assets-src/vox-expressions.png", str(tmp_path), names], check=True, capture_output=True)
    files = sorted(tmp_path.glob("*.webp"))
    assert len(files) == 8
    for f in files:
        im = Image.open(f)
        assert im.height > 400, f"{f.name} is too short"
        assert im.getpixel((0, 0))[3] == 0
        # the sheet's alpha is binary-ish at the ink line; native alpha keeps most pixels fully opaque
        a = im.getchannel("A").histogram()
        assert sum(a[241:]) > 0.3 * sum(a[1:]), f"{f.name} lost its own alpha"
