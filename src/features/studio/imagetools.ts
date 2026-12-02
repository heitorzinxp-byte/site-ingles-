"use client";
/** Image tools that run in the browser on a canvas: background removal by border colour, and palette extraction. */

export function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error("Não foi possível abrir a imagem."));
    img.src = src;
  });
}

function pixels(img: HTMLImageElement, max = 2048) {
  const k = Math.min(1, max / Math.max(img.naturalWidth, img.naturalHeight));
  const w = Math.max(1, Math.round(img.naturalWidth * k));
  const h = Math.max(1, Math.round(img.naturalHeight * k));
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d", { willReadFrequently: true })!;
  g.drawImage(img, 0, 0, w, h);
  return { c, g, w, h, data: g.getImageData(0, 0, w, h) };
}

/**
 * Removes a flat background: flood-fills from the image border over pixels close to the border colour,
 * then feathers the edge by one pixel. Good for sheets on white or flat colour; not a matting model.
 */
export async function removeBackground(src: string, tolerance = 38): Promise<Blob> {
  const img = await loadImage(src);
  const { c, g, w, h, data } = pixels(img);
  const d = data.data;
  const at = (x: number, y: number) => (y * w + x) * 4;
  // the border colour: the most common colour on the outer ring
  const counts = new Map<number, number>();
  for (let x = 0; x < w; x++) for (const y of [0, h - 1]) bump(x, y);
  for (let y = 0; y < h; y++) for (const x of [0, w - 1]) bump(x, y);
  function bump(x: number, y: number) {
    const i = at(x, y);
    const key = ((d[i] >> 3) << 10) | ((d[i + 1] >> 3) << 5) | (d[i + 2] >> 3);
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  const top = [...counts.entries()].sort((a, b) => b[1] - a[1])[0][0];
  const bg = [((top >> 10) & 31) * 8 + 4, ((top >> 5) & 31) * 8 + 4, (top & 31) * 8 + 4];
  const near = (i: number) => d[i + 3] < 10 || Math.hypot(d[i] - bg[0], d[i + 1] - bg[1], d[i + 2] - bg[2]) <= tolerance;
  const seen = new Uint8Array(w * h);
  const stack: number[] = [];
  for (let x = 0; x < w; x++) stack.push(x, (h - 1) * w + x);
  for (let y = 0; y < h; y++) stack.push(y * w, y * w + w - 1);
  while (stack.length) {
    const p = stack.pop()!;
    if (seen[p]) continue;
    if (!near(p * 4)) continue;
    seen[p] = 1;
    const x = p % w;
    if (x > 0) stack.push(p - 1);
    if (x < w - 1) stack.push(p + 1);
    if (p >= w) stack.push(p - w);
    if (p < w * (h - 1)) stack.push(p + w);
  }
  for (let p = 0; p < w * h; p++) {
    if (seen[p]) d[p * 4 + 3] = 0;
    else {
      const x = p % w;
      const edge = (x > 0 && seen[p - 1]) || (x < w - 1 && seen[p + 1]) || (p >= w && seen[p - w]) || (p < w * (h - 1) && seen[p + w]);
      if (edge) d[p * 4 + 3] = Math.min(d[p * 4 + 3], 150);
    }
  }
  g.putImageData(data, 0, 0);
  return new Promise((resolve, reject) => c.toBlob((b) => (b ? resolve(b) : reject(new Error("Falha ao gerar o PNG."))), "image/png"));
}

/** The main colours of an image (ignoring transparent and near-background pixels), as hex strings. */
export async function palette(src: string, count = 6): Promise<string[]> {
  const img = await loadImage(src);
  const { data } = pixels(img, 160);
  const d = data.data;
  const buckets = new Map<number, { n: number; r: number; g: number; b: number }>();
  for (let i = 0; i < d.length; i += 4) {
    if (d[i + 3] < 200) continue;
    const key = ((d[i] >> 5) << 6) | ((d[i + 1] >> 5) << 3) | (d[i + 2] >> 5);
    const b = buckets.get(key) ?? { n: 0, r: 0, g: 0, b: 0 };
    b.n++;
    b.r += d[i];
    b.g += d[i + 1];
    b.b += d[i + 2];
    buckets.set(key, b);
  }
  const hex = (v: number) => Math.round(v).toString(16).padStart(2, "0");
  return [...buckets.values()]
    .sort((a, b) => b.n - a.n)
    .slice(0, count)
    .map((b) => `#${hex(b.r / b.n)}${hex(b.g / b.n)}${hex(b.b / b.n)}`);
}
