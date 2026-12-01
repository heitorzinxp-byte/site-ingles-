"""Cuts the v2 model sheets (Bento, Kennedy, the brothers) by fixed regions and writes the poses
under the names the site already uses, so episodes and the station keep working unchanged.
usage: python3 -I scripts/cut_cast_v2.py"""
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import cut_poses  # noqa: E402
from cut_poses import cut_region  # noqa: E402

TOP, BOTTOM = (0.0, 0.47), (0.49, 1.0)
EIGHT = [(i / 8, (i + 1) / 8) for i in range(8)]
SEVEN = [(i / 7, (i + 1) / 7) for i in range(7)]
SHEETS = {
    # who: (sheet, top-row columns, bottom-row columns, names in reading order)
    "bento": ("bento-sheet-v2.jpg", [(0.0, 0.235), (0.26, 0.44), (0.44, 0.61), (0.61, 0.78), (0.78, 1.0)], EIGHT,
              ["close", "front", "side", "back", "three-quarter",
               "welcome", "proud", "fake-faint", "cheering", "thinking", "laughing", "missed-you", "wink"]),
    "gustavo": ("gustavo-sheet-v2.jpg", [(0.235, 0.42), (0.42, 0.6), (0.6, 0.78), (0.78, 1.0)], EIGHT,
                ["standing", "side", "back", "three-quarter", "telling", "so-sure", "caught-wrong", "right",
                 "thinking", "proud", "worried", "thumbs-up"]),
    "paulo": ("paulo-sheet-v2.jpg", [(0.23, 0.42), (0.42, 0.6), (0.6, 0.78), (0.78, 1.0)], EIGHT,
              ["standing", "side", "back", "three-quarter", "telling", "so-sure", "caught-wrong", "right",
               "thinking", "proud", "worried", "jump"]),
    "mario": ("mario-sheet-v2.jpg", [(0.08, 0.31), (0.31, 0.52), (0.52, 0.72), (0.72, 0.95)], EIGHT,
              ["standing", "side", "back", "three-quarter", "telling", "so-sure", "caught-wrong", "right",
               "smirk", "wink", "pointing", "thumbs-up"]),
    "kennedy": ("kennedy-sheet-v2.png", [(0.17, 0.35), (0.35, 0.52), (0.52, 0.69), (0.69, 0.88)], SEVEN,
                ["front", "side", "back", "curious", "confused", "skeptical", "mind-blown", "laughing", "impressed", "phone", "hyped"]),
}

def main():
    root = Path(__file__).parent.parent
    for who, (sheet, top, bottom, names) in SHEETS.items():
        # flat white sheets keep every outline with the flood matte; the checkerboard one needs the AI
        cut_poses.MATTE = "ai" if sheet.endswith(".png") else "hybrid"
        im = Image.open(root / "assets-src" / sheet).convert("RGBA")
        # widen each cell so hands and guitars that cross its edge stay whole; the largest shape is still the pose
        wide = lambda x0, x1, m: (max(0.0, x0 - m), min(1.0, x1 + m))
        regions = [(*wide(x0, x1, 0.02)[:1], TOP[0], wide(x0, x1, 0.02)[1], TOP[1]) for x0, x1 in top]
        m = 0.02 if who == "paulo" else 0.04  # Paulo's jump pose reaches into its neighbour's cell
        regions += [(*wide(x0, x1, m)[:1], BOTTOM[0], wide(x0, x1, m)[1], BOTTOM[1]) for x0, x1 in bottom]
        assert len(regions) == len(names), who
        out = root / "public" / "characters" / who
        out.mkdir(parents=True, exist_ok=True)
        for name, region in zip(names, regions):
            piece = cut_region(im, region)
            piece.save(out / f"{name}.webp", "WEBP", quality=90, method=6)
        print(who, len(names), "poses")

if __name__ == "__main__":
    main()
