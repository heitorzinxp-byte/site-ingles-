"""Cuts the v3 model sheets (4 views on top, 8 expressions below, name plates under each pose)
and also writes the pose names the site already uses as copies of the closest new pose.
usage: python3 -I scripts/cut_cast_v3.py [who ...]"""
import shutil
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import cut_poses  # noqa: E402
from cut_poses import cut_region  # noqa: E402

TOP_Y, BOTTOM_Y = (0.0, 0.46), (0.495, 0.94)  # rows stop above their name plates
TOP_X = [(0.09, 0.33), (0.33, 0.55), (0.55, 0.77), (0.77, 1.0)]
BOTTOM_X = [(i / 8, (i + 1) / 8) for i in range(8)]
VIEWS = ["front", "side", "back", "three-quarter"]
EXPRESSIONS = ["cheering", "so-sure", "caught-wrong", "right", "telling", "missed-you", "laughing", "wink"]
PEMBERTON = ["welcome", "proud", "fake-faint", "thinking", "cheering", "missed-you", "laughing", "wink"]
# names the episodes, the station and the home rows already ask for -> new pose that fits them
ALIASES = {"welcome": "front", "proud": "so-sure", "fake-faint": "caught-wrong", "thinking": "three-quarter", "close": "front"}
# where each sheet's name plates start (rows stop just above them)
ROW_END = {"kai": (0.445, 0.905), "pemberton": (0.455, 0.925), "juno": (0.46, 0.93)}
PAD = 6


def split_row(im, y0, y1, centres):
    """Cut a row of touching figures: matte the whole row once, then cut between neighbours at
    the column with the least drawing (the valley between them), keeping each slab's main shape."""
    w, h = im.size
    box = (0, int(y0 * h), w, int(y1 * h))
    row = im.crop(box)
    a = cut_poses.foreground_alpha(row)
    solid = a.point(lambda v: 255 if v > 128 else 0)
    px = solid.load()
    profile = [sum(1 for y in range(0, solid.height, 2) if px[x, y]) for x in range(w)]
    xs = [c * w for c in centres]
    cuts = [0]
    for left, right in zip(xs, xs[1:]):
        lo, hi = int(left + (right - left) * 0.3), int(right - (right - left) * 0.3)
        cuts.append(min(range(lo, hi), key=lambda x: profile[x]))
    cuts.append(w)
    pieces = []
    for x0, x1 in zip(cuts, cuts[1:]):
        slab_a = a.crop((x0, 0, x1, a.height))
        shapes = cut_poses.components(slab_a.point(lambda v: 255 if v > 128 else 0))
        (_, pixels) = max(shapes, key=lambda s: len(s[1]))
        own = Image.new("L", (slab_a.width // cut_poses.SCALE, slab_a.height // cut_poses.SCALE), 0)
        op = own.load()
        for qx, qy in pixels:
            op[qx, qy] = 255
        own = own.resize(slab_a.size, Image.NEAREST).filter(cut_poses.ImageFilter.MaxFilter(2 * cut_poses.SCALE + 1))
        piece = row.crop((x0, 0, x1, row.height))
        piece.putalpha(Image.composite(slab_a, Image.new("L", slab_a.size, 0), own))
        piece = piece.crop(piece.getchannel("A").getbbox())
        piece = cut_poses.defringe(piece, cut_poses.border_colour(row.convert("RGB")))
        framed = Image.new("RGBA", (piece.width + 2 * PAD, piece.height + 2 * PAD), (0, 0, 0, 0))
        framed.paste(piece, (PAD, PAD))
        pieces.append(framed)
    return pieces


def plate_centres(im, band, n):
    """Centres of the n dark name plates in a horizontal band: each sits right under its figure."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    best = None
    for y in range(int(band[0] * h), int(band[1] * h), 2):
        runs, start = [], None
        for x in range(w):
            dark = sum(px[x, y]) < 260
            if dark and start is None:
                start = x
            elif not dark and start is not None:
                if x - start > 40:
                    runs.append((start + x) / 2 / w)
                start = None
        if len(runs) == n and (best is None or True):
            best = runs
            break
    if best is None:
        raise SystemExit(f"could not find {n} name plates in band {band}")
    return best


def cut(who: str):
    root = Path(__file__).parent.parent
    im = Image.open(root / "assets-src" / f"{who}-sheet-v3.jpg").convert("RGBA")
    out = root / "public" / "characters" / who
    if out.exists():
        shutil.rmtree(out)  # the new design replaces every older pose of this character
    out.mkdir(parents=True)
    top_end, bottom_end = ROW_END.get(who, (0.46, 0.94))
    names = VIEWS + (PEMBERTON if who == "pemberton" else EXPRESSIONS)
    top_c = plate_centres(im, (top_end, top_end + 0.06), 4)
    bottom_c = plate_centres(im, (bottom_end, min(0.995, bottom_end + 0.06)), 8)
    pieces = split_row(im, 0.0, top_end, top_c)
    pieces += split_row(im, 0.495, bottom_end, bottom_c)
    for name, piece in zip(names, pieces):
        piece.save(out / f"{name}.webp", "WEBP", quality=90, method=6)
    for alias, source in ALIASES.items():
        if not (out / f"{alias}.webp").exists():
            shutil.copy(out / f"{source}.webp", out / f"{alias}.webp")
    if who == "pemberton":  # his sheet's welcome pose was dropped: the front view stands in for it
        shutil.copy(out / "front.webp", out / "welcome.webp")
    print(who, len(list(out.glob("*.webp"))), "poses")


if __name__ == "__main__":
    cut_poses.MATTE = "hybrid"
    for who in sys.argv[1:] or ["roxanne", "ozzie", "juno", "kai", "pemberton", "lola", "static"]:
        cut(who)
