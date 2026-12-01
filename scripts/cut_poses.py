"""Cut the character poses out of a generated sheet and make the background transparent.

Usage: cut_poses.py <sheet> <outdir> <name1,name2,...>
       cut_poses.py --turnaround <sheet> <outdir>   (model sheet: writes front.webp and close.webp)

Poses are found as large connected shapes (text labels and titles are small and are
dropped), ordered row by row, left to right, and saved as <outdir>/<name>.webp.
"""
import sys
from collections import Counter, deque
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

TOLERANCE = 18
ISLAND_TOLERANCE = 5
MIN_ISLAND = 150
SCALE = 4  # analyse a downscaled mask for speed
MIN_HEIGHT_RATIO = 0.45  # a pose is at least this fraction of the tallest shape
PAD = 6


def border_colour(rgb: Image.Image):
    """The most common colour along the image border (robust when a corner lands on a label)."""
    w, h = rgb.size
    edge = [rgb.getpixel((x, y)) for x in range(0, w, 3) for y in (0, h - 1)] + [rgb.getpixel((x, y)) for y in range(0, h, 3) for x in (0, w - 1)]
    return Counter((r // 8 * 8, g // 8 * 8, b // 8 * 8) for r, g, b in edge).most_common(1)[0][0]


def background_mask(im: Image.Image, bg=None) -> Image.Image:
    """L-mode mask: 255 where the pixel is background reachable from the borders."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    bg = bg or rgb.getpixel((3, 3))
    px = rgb.load()
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()

    def is_bg(x, y):
        r, g, b = px[x, y]
        return abs(r - bg[0]) <= TOLERANCE and abs(g - bg[1]) <= TOLERANCE and abs(b - bg[2]) <= TOLERANCE

    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if mp[x, y] or not is_bg(x, y):
            continue
        mp[x, y] = 255
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))

    # Background enclosed by a figure (between legs, inside an arm loop): islands of the exact
    # background colour, big enough not to be a white highlight in an eye.
    def is_island(x, y):
        r, g, b = px[x, y]
        return abs(r - bg[0]) <= ISLAND_TOLERANCE and abs(g - bg[1]) <= ISLAND_TOLERANCE and abs(b - bg[2]) <= ISLAND_TOLERANCE

    seen = bytearray(w * h)
    for sy in range(h):
        for sx in range(w):
            i = sy * w + sx
            if seen[i] or mp[sx, sy] or not is_island(sx, sy):
                continue
            region, q2 = [], deque([(sx, sy)])
            seen[i] = 1
            while q2:
                x, y = q2.popleft()
                region.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and not mp[nx, ny] and is_island(nx, ny):
                        seen[ny * w + nx] = 1
                        q2.append((nx, ny))
            if len(region) >= MIN_ISLAND:
                for x, y in region:
                    mp[x, y] = 255
    return mask


def foreground_alpha(im: Image.Image) -> Image.Image:
    """Soft alpha of everything that is not the sheet background.

    Uses the rembg AI matting model (isnet-anime, made for drawn characters) when it is
    installed: it follows the ink outline, so no grey halo stays glued to the figure.
    Falls back to flood-filling the background colour. A sheet that already ships with real
    transparency keeps its own alpha: the matting would only guess it worse (dark outfits).
    """
    if has_alpha(im):
        return im.getchannel("A").point(lambda v: 0 if v < 24 else v)
    try:
        from rembg import new_session, remove
    except ImportError:
        return background_mask(im).point(lambda v: 255 - v).filter(ImageFilter.GaussianBlur(0.6))
    global _SESSION
    if _SESSION is None:
        _SESSION = new_session("isnet-anime")
    cut = remove(im.convert("RGB"), session=_SESSION)
    if MATTE == "hybrid":
        # the AI picks the figure (no labels, shadows or neighbours); the flood fill gives back the
        # dark outline the AI eats on thin parts like fingers, only in a thin band around the figure
        ai = cut.getchannel("A")
        zone = ai.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MaxFilter(7))
        # only drawn pixels (ink and colour) come back, never near-white background caught between legs
        bg = border_colour(im.convert("RGB"))
        inked = im.convert("RGB").point(lambda v: v).convert("RGB")
        ink = Image.new("L", im.size, 0)
        ip, rp = ink.load(), inked.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b = rp[x, y]
                if max(abs(r - bg[0]), abs(g - bg[1]), abs(b - bg[2])) > 40:
                    ip[x, y] = 255
        back = ImageChops.multiply(flood_alpha(im), ink)
        return Image.composite(ImageChops.lighter(ai, back), ai, zone)
    # Keep only pixels the flood fill also calls foreground, so faint background specks never survive.
    hard = background_mask(im).point(lambda v: 0 if v else 255).filter(ImageFilter.MaxFilter(5))
    return Image.composite(cut.getchannel("A"), Image.new("L", im.size, 0), hard)


_SESSION = None

# "ai" (rembg) or "hybrid" (rembg plus the flood fill's outline). Flood keeps every drawn pixel, outlines included; use it for flat white sheets.
MATTE = "ai"


def flood_alpha(im: Image.Image) -> Image.Image:
    """Alpha from the background flood fill: the figure stays fully opaque, and background pixels
    take a soft alpha by how far they are from the background colour (the anti-aliased ink edge)."""
    rgb = im.convert("RGB")
    bg = border_colour(rgb)
    bgmask = background_mask(im, bg)
    w, h = rgb.size
    px, mp = rgb.load(), bgmask.load()
    # soft alpha only right next to the drawing (its anti-aliased edge), never for JPEG noise further out
    near = bgmask.point(lambda v: 0 if v else 255).filter(ImageFilter.MaxFilter(5)).load()
    alpha = Image.new("L", (w, h), 255)
    ap = alpha.load()
    for y in range(h):
        for x in range(w):
            if mp[x, y]:
                if not near[x, y]:
                    ap[x, y] = 0
                    continue
                r, g, b = px[x, y]
                d = max(abs(r - bg[0]), abs(g - bg[1]), abs(b - bg[2]))
                ap[x, y] = 0 if d < 10 else min(255, int((d - 10) * 255 / (TOLERANCE - 10)))
    return alpha


def has_alpha(im: Image.Image) -> bool:
    """True when the sheet's background is already transparent (a fifth or more of it fully clear)."""
    if im.mode != "RGBA":
        return False
    hist = im.getchannel("A").histogram()
    return hist[0] >= 0.2 * im.width * im.height


def defringe(rgba: Image.Image, bg) -> Image.Image:
    """Remove the background colour mixed into semi-transparent edge pixels: c = (c - (1-a)*bg) / a."""
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if 0 < a < 255:
                f = a / 255
                px[x, y] = tuple(max(0, min(255, round((c - (1 - f) * k) / f))) for c, k in ((r, bg[0]), (g, bg[1]), (b, bg[2]))) + (a,)
    return rgba


def components(fg: Image.Image):
    """Connected foreground shapes as (bbox in full-size coords, set of downscaled pixels)."""
    small = fg.resize((fg.width // SCALE, fg.height // SCALE))
    w, h = small.size
    p = small.load()
    seen = set()
    boxes = []
    for y in range(h):
        for x in range(w):
            if p[x, y] < 128 or (x, y) in seen:
                continue
            q = deque([(x, y)]); seen.add((x, y))
            x0 = x1 = x; y0 = y1 = y
            pixels = []
            while q:
                cx, cy = q.popleft()
                pixels.append((cx, cy))
                x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and p[nx, ny] >= 128:
                        seen.add((nx, ny)); q.append((nx, ny))
            boxes.append(((x0 * SCALE, y0 * SCALE, (x1 + 1) * SCALE, (y1 + 1) * SCALE), pixels))
    return boxes


def reading_order(boxes):
    boxes = sorted(boxes, key=lambda b: (b[1] + b[3]) / 2)
    rows, current = [], [boxes[0]]
    for b in boxes[1:]:
        prev = current[-1]
        overlap = min(prev[3], b[3]) - max(prev[1], b[1])
        if overlap > 0.5 * min(prev[3] - prev[1], b[3] - b[1]):
            current.append(b)
        else:
            rows.append(current); current = [b]
    rows.append(current)
    return [b for row in rows for b in sorted(row, key=lambda b: b[0])]


# Model sheets: four views side by side (front first) and a round close-up top right.
# The views often touch, so they are cut from fixed regions (fractions of the sheet).
FRONT_REGION = (0.0, 0.0, 0.25, 0.9)
CLOSE_REGION = (0.735, 0.0, 1.0, 0.76)


def cut_region(im, region):
    """Largest shape inside a region of the sheet, as a padded transparent crop.
    The matting runs on the region alone, which follows the outline closer than the whole sheet."""
    w, h = im.size
    box = (int(region[0] * w), int(region[1] * h), int(region[2] * w), int(region[3] * h))
    a = foreground_alpha(im.crop(box))
    shapes = components(a.point(lambda v: 255 if v > 128 else 0))
    if not shapes:
        sys.exit(f"nothing found in region {region}")
    (bx0, by0, bx1, by1), pixels = max(shapes, key=lambda s: len(s[1]))
    own = Image.new("L", (a.width // SCALE, a.height // SCALE), 0)
    op = own.load()
    for px, py in pixels:
        op[px, py] = 255
    own = own.resize(a.size, Image.NEAREST).filter(ImageFilter.MaxFilter(2 * SCALE + 1))
    piece = im.crop(box)
    piece.putalpha(Image.composite(a, Image.new("L", a.size, 0), own))
    piece = piece.crop(piece.getchannel("A").getbbox())
    if not has_alpha(im):
        piece = defringe(piece, im.convert("RGB").getpixel((3, 3)))
    framed = Image.new("RGBA", (piece.width + 2 * PAD, piece.height + 2 * PAD), (0, 0, 0, 0))
    framed.paste(piece, (PAD, PAD))
    return framed


def turnaround(sheet: Path, outdir: Path):
    im = Image.open(sheet).convert("RGBA")
    outdir.mkdir(parents=True, exist_ok=True)
    for name, region in (("front", FRONT_REGION), ("close", CLOSE_REGION)):
        piece = cut_region(im, region)
        piece.save(outdir / f"{name}.webp", "WEBP", quality=90, method=6)
        print(f"{name}: {piece.size[0]}x{piece.size[1]}")


def grid(spec: str, sheet: Path, outdir: Path, names: list[str]):
    """For sheets whose poses touch each other: one pose per cell of a rows x cols grid, read left to right."""
    rows, cols = (int(n) for n in spec.lower().split("x"))
    if len(names) != rows * cols:
        sys.exit(f"a {rows}x{cols} grid has {rows * cols} cells, but {len(names)} names were given")
    im = Image.open(sheet).convert("RGBA")
    outdir.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        piece = cut_region(im, (c / cols, r / rows, (c + 1) / cols, (r + 1) / rows))
        piece.save(outdir / f"{name}.webp", "WEBP", quality=90, method=6)
        print(f"{name}: {piece.size[0]}x{piece.size[1]}")


def main(argv):
    if len(argv) == 4 and argv[1] == "--turnaround":
        return turnaround(Path(argv[2]), Path(argv[3]))
    if len(argv) == 6 and argv[1] == "--grid":
        return grid(argv[2], Path(argv[3]), Path(argv[4]), argv[5].split(","))
    if len(argv) != 4:
        sys.exit(__doc__)
    sheet, outdir, names = Path(argv[1]), Path(argv[2]), argv[3].split(",")
    im = Image.open(sheet).convert("RGBA")
    alpha = foreground_alpha(im)
    fg = alpha.point(lambda v: 255 if v > 128 else 0)

    shapes = components(fg)
    tallest = max(b[3] - b[1] for b, _ in shapes)
    kept = [(b, px) for b, px in shapes if (b[3] - b[1]) >= MIN_HEIGHT_RATIO * tallest]
    pixels_of = {b: px for b, px in kept}
    poses = reading_order([b for b, _ in kept])
    if len(poses) != len(names):
        sys.exit(f"found {len(poses)} poses in {sheet.name}, but {len(names)} names were given")

    outdir.mkdir(parents=True, exist_ok=True)
    for name, box in zip(names, poses):
        # Keep only this pose's own pixels, so neighbours inside the box don't leak in.
        own = Image.new("L", (fg.width // SCALE, fg.height // SCALE), 0)
        op = own.load()
        for px, py in pixels_of[box]:
            op[px, py] = 255
        own = own.resize(fg.size, Image.NEAREST).filter(ImageFilter.MaxFilter(2 * SCALE + 1))
        pose = im.copy()
        pose.putalpha(Image.composite(alpha, Image.new("L", fg.size, 0), own))
        x0, y0, x1, y1 = pose.getchannel("A").getbbox()
        crop = pose.crop((x0, y0, x1, y1))
        framed = Image.new("RGBA", (crop.width + 2 * PAD, crop.height + 2 * PAD), (0, 0, 0, 0))
        framed.paste(crop if has_alpha(im) else defringe(crop, im.convert("RGB").getpixel((3, 3))), (PAD, PAD))
        crop = framed
        crop.save(outdir / f"{name}.webp", "WEBP", quality=90, method=6)
        print(f"{name}: {crop.size[0]}x{crop.size[1]}")


if __name__ == "__main__":
    main(sys.argv)
