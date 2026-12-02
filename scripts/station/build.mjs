// Builds the "Estação Varanda" maquette: a two-storey Brazilian corner house turned community radio
// station, drawn as an open dollhouse in isometric. Writes src/features/home/station.generated.ts.
//   node scripts/station/build.mjs
// World units are centimetres: x runs along the street front, y goes back into the lot, z goes up.
// The camera looks from +x +y, so the walls at x = 0 and y = 0 stand and the street-side walls are cut away.

import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./iso-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..", "..");
const POSES = JSON.parse(readFileSync(join(HERE, "poses.json"), "utf8"));

const W = 960; // house along x
const D = 460; // house depth along y
const FLOOR = 300; // storey height
const SLAB = 22;
const WALL = 18;
const PORCH = 300; // porch depth in front of the house (y from D to D + PORCH)
const UP = FLOOR + SLAB; // upper floor level
const UP_WALL = 250;

const WIDTH = 1000;
const HEIGHT = 860;

const P = k.fitProjection(
  [
    ...k.boxCorners({ x: -120, y: -60, w: W + 200, d: D + PORCH + 134 }, -30, 0),
    [W - 40, 20, UP + UP_WALL + 380],
    [0, 0, UP + UP_WALL + 230],
  ],
  WIDTH,
  HEIGHT,
  { pad: 6, azimuth: 40 },
);

const at = (p) => k.iso(p, P);
const S = (paths, style = {}) => k.solidSvg(paths, { crease: "none", ...style });
const L = (d, style) => k.lineSvg(d, style);
const D0 = (points, style) => k.dotsSvg(points, style);
const box = (x, y, w, d, z, h, bevel = 0, r = 0) => k.slabOf({ x, y, w, d, r }, z, h, P, r ? 6 : 1, bevel);
const mat = (name, ...parts) => `<g class="m-${name}">${parts.join("")}</g>`;
const r1 = (n) => Math.round(n * 10) / 10;

// ---------- street and lot ----------

function street() {
  const out = [];
  const lot = { x: -120, y: -60, w: W + 200, d: D + PORCH + 120, r: 0 };
  out.push(`<path class="iso-halo" d="${k.haloOf(lot, -30, 30, P)}"/>`);
  out.push(mat("soil", S(k.slabOf(lot, -30, 26, P, 1))));
  // Copacabana-style pavement: black waves on white, between the curb and the porch
  const walk = { x: -120, y: D + PORCH, w: W + 200, d: 120, r: 0 };
  out.push(mat("pave", S(k.slabOf(walk, -4, 4, P, 1))));
  const waves = [];
  for (let row = 0; row < 4; row++) {
    const y0 = walk.y + 18 + row * 26;
    const pts = [];
    for (let x = walk.x + 6; x <= walk.x + walk.w - 6; x += 10) pts.push([x, y0 + Math.sin((x / 70) * Math.PI) * 9, 0.2]);
    waves.push(k.pathOf(k.pointsAt(pts, P)));
  }
  out.push(`<g class="wave">${waves.map((d) => `<path d="${d}"/>`).join("")}</g>`);
  out.push(mat("curb", S(box(-120, walk.y + walk.d, W + 200, 14, -30, 34))));
  // garden strip along x = -120..0 with a palm in a pot
  out.push(mat("grass", S(box(-110, 40, 100, D + PORCH - 60, -4, 6))));
  return out.join("");
}

// ---------- ground floor ----------

const ROOMS = {};
const ACTORS = [];
const LAMPS = [];

/** A room: its visible opening (for the hit area, the outline and the night shade) and a plaque anchor. */
function room(id, plan, z, h, label, covered = false, outdoor = false) {
  const { x, y, w, d } = plan;
  const x1 = x + w;
  const y1 = y + d;
  const floor = [[x, y, z], [x1, y, z], [x1, y1, z], [x, y1, z]];
  const top = covered ? [[x, y1, z + h - 8], [x1, y1, z + h - 8], [x1, y, z + h - 8]] : [[x, y, z + h], [x1, y, z + h], [x, y1, z + h]];
  const d0 = k.pathOf(hull([...floor, ...top].map((p) => at(p))), true);
  const anchor = at(covered ? [x + w / 2, y1 - 20, z + h - 40] : [x + w / 2, y + d / 2, z + h + 26]).map(r1);
  const shade = outdoor ? k.pathOf(floor.map((p) => at(p)), true) : d0;
  ROOMS[id] = { label, d: d0, shade, anchor, plaque: !outdoor || id === "surprise" };
}

const shades = (ids) => ids.map((id) => `<path class="room-shade" data-shade-room="${id}" d="${ROOMS[id].shade}"/>`).join("");

function actor(id, pose, x, y, z, height, room) {
  const size = POSES[`${id}/${pose}`];
  if (!size) throw new Error(`missing pose ${id}/${pose}`);
  const foot = at([x, y, z]);
  const hh = k.screenRise(height, P);
  const ww = (hh * size[0]) / size[1];
  const box0 = { x: r1(foot[0] - ww / 2), y: r1(foot[1] - hh), w: r1(ww), h: r1(hh) };
  ACTORS.push({ id, pose, room, ...box0, depth: k.depthOf([x, y, z], P) });
  const shadow = `<ellipse class="actor-shadow" cx="${r1(foot[0])}" cy="${r1(foot[1])}" rx="${r1(ww * 0.42)}" ry="${r1(ww * 0.12)}"/>`;
  return `${shadow}<image class="actor" data-room="${room}" href="/characters/${id}/${pose}.webp" x="${box0.x}" y="${box0.y}" width="${box0.w}" height="${box0.h}" preserveAspectRatio="none"/>`;
}

/** A lamp whose glow is switched by the room's state (CSS, see HomeStation). */
function lamp(roomId, x, y, z, radius = 36) {
  const [cx, cy] = at([x, y, z]);
  LAMPS.push(roomId);
  return `<g class="lamp" data-lamp="${roomId}"><ellipse cx="${r1(cx)}" cy="${r1(cy)}" rx="${r1(radius * P.scale * 1.6)}" ry="${r1(radius * P.scale)}"/><circle cx="${r1(cx)}" cy="${r1(cy)}" r="${r1(4 * P.scale * 1.3)}"/></g>`;
}

function backWalls(z, h, mat0, mat1, top = true) {
  // wall along y at x = 0 (left back) and wall along x at y = 0 (right back)
  return [
    mat(mat0, S(box(-WALL, 0, WALL, D, z, h))),
    mat(mat1, S(box(-WALL, -WALL, W + WALL, WALL, z, h))),
    top ? L(k.lineOnTop([-WALL, -WALL], [W, -WALL], z + h, P), { tone: "lo" }) : "",
  ].join("");
}

function ground() {
  const out = [];
  out.push(mat("floor-wood", S(box(0, 0, W, D, 0, 6))));
  // floorboards on the studio and the hall
  const boards = [];
  for (let y = 30; y < D; y += 30) boards.push(k.lineOnTop([0, y], [W, y], 6, P));
  out.push(L(boards.join(""), { tone: "faint" }));
  out.push(backWalls(0, FLOOR, "wall-in", "wall-in-b"));

  // ---- hall (x 0..384): Kai's review corner, behind the porch
  room("review", { x: 0, y: 0, w: 384, d: D }, 0, FLOOR, "Recepção da Kai", true);
  out.push(mat("rug", S(box(40, 170, 300, 200, 6, 2), { tone: "faint" })));
  out.push(mat("sofa", S(box(30, 20, 270, 90, 6, 50, 3)), S(box(30, 20, 270, 26, 56, 60, 3)), S(box(30, 20, 26, 90, 56, 30, 2)), S(box(274, 20, 26, 90, 56, 30, 2))));
  out.push(mat("surf", S(k.slabOf({ x: 330, y: 4, w: 30, d: 12, r: 14 }, 6, 220, P, 8, 1))));
  out.push(mat("radio", S(box(90, 4, 120, 40, 160, 70, 2)), S(k.cylinder(120, 44, 14, 170, 0.5, P, 20), { tone: "mid" })));
  out.push(D0([at([180, 44.5, 210]), at([190, 44.5, 210])], { size: 2, tone: "hi" }));
  out.push(lamp("review", 190, 220, 250, 60));
  out.push(actor("kai", "front", 250, 400, 6, 179, "review"));

  // partition between the hall and the studio, with a window
  out.push(mat("wall-in", S(box(384, 0, 16, D, 6, 120)), S(box(384, 0, 16, 60, 126, FLOOR - 126)), S(box(384, D - 140, 16, 140, 126, FLOOR - 126)), S(box(384, 60, 16, D - 200, 236, FLOOR - 236))));
  out.push(mat("glass", S(box(390, 60, 4, D - 200, 126, 110), { tone: "faint" })));

  // ---- studio (x 400..960): today's episode, on the open street corner
  room("episode", { x: 400, y: 0, w: W - 400, d: D }, 0, FLOOR, "Estúdio", true);
  const foam = [];
  for (let i = 0; i < 8; i++) for (let j = 0; j < 3; j++) foam.push(S(box(430 + i * 62, -2, 52, 6, 110 + j * 52, 44, 0.8), { tone: "lo" }));
  out.push(mat("foam", ...foam));

  // mixing desk with faders and knobs
  out.push(mat("desk", S(box(540, 120, 300, 110, 6, 80, 1.2))));
  out.push(mat("desk-top", S(box(550, 128, 280, 92, 86, 10, 0.8))));
  const faders = [];
  for (let i = 0; i < 10; i++) faders.push(k.lineOnTop([566 + i * 26, 150], [566 + i * 26, 200], 96.4, P));
  out.push(L(faders.join(""), { tone: "lo" }));
  out.push(D0(Array.from({ length: 10 }, (_, i) => at([566 + i * 26, 160 + ((i * 7) % 30), 96.6])), { size: 1.6, tone: "hi" }));
  out.push(D0(Array.from({ length: 10 }, (_, i) => at([566 + i * 26, 138, 96.6])), { size: 1.1, tone: "mid" }));
  // the on-air box standing on the desk, facing the street
  out.push(mat("metal", S(box(660, 130, 10, 10, 96, 14)), S(box(750, 130, 10, 10, 96, 14))));
  out.push(mat("onair", S(box(630, 124, 160, 22, 110, 40, 1), { lit: true })));
  out.push(k.faceTextSvg(k.sideMatrix([710, 146.3, 0], 122, P, "left"), "NO AR", { size: 26, tone: "hi", anchor: "middle" }).replace('class="iso-face-text"', 'class="iso-face-text onair-text"'));
  for (const [mx, my] of [[590, 300], [800, 310]]) {
    out.push(mat("metal", S(k.cylinder(mx, my, 18, 6, 4, P, 24)), S(k.cylinder(mx, my, 2.4, 10, 130, P, 12)), S(k.cylinder(mx, my - 14, 8, 140, 26, P, 18), { tone: "hi" })));
    out.push(L(k.ring(mx, my - 14, 8, 153, P, 18), { tone: "lo" }));
  }
  out.push(lamp("episode", 690, 220, 250, 80));
  out.push(actor("gustavo", "standing", 700, 330, 6, 170, "episode"));
  return out.join("");
  return out.join("");
}

function frontStubs(z, h, material) {
  // the cut street-side walls: low sills so the rooms stay open
  return [mat(material, S(box(W, 0, WALL, D + WALL, z, h)), S(box(0, D, W, WALL, z, h)))].join("");
}

// ---------- porch ----------

function porch() {
  const out = [];
  const y0 = D + WALL;
  out.push(mat("tile", S(box(-40, y0, W + 80, PORCH - WALL, -4, 24))));
  // checkerboard tiles, the porch floor of every grandmother's house
  const tiles = [];
  for (let i = 0; i < 25; i++) for (let j = 0; j < 7; j++) if ((i + j) % 2 === 0) {
    const x = -32 + i * 40;
    const y = y0 + 6 + j * 40;
    if (x + 40 <= W + 40 && y + 40 <= D + PORCH) tiles.push(k.onTop([[x, y], [x + 40, y], [x + 40, y + 40], [x, y + 40]], 20.2, P, true));
  }
  out.push(`<path class="checker" d="${tiles.join("")}"/>`);
  room("pattern-of-the-day", { x: -40, y: y0, w: 560, d: PORCH - WALL }, 20, 200, "Varanda do Bento", false, true);
  room("kennedy-questions", { x: 520, y: y0, w: 480, d: PORCH - WALL }, 20, 200, "Mesa do Kennedy", false, true);
  // Kennedy's table with pão de queijo and coffee
  out.push(mat("table", S(k.cylinder(760, y0 + 140, 6, 20, 70, P, 12)), S(k.cylinder(760, y0 + 140, 56, 90, 6, P, 36))));
  out.push(mat("cheese", ...[[740, y0 + 130], [770, y0 + 122], [756, y0 + 150]].map(([x, y]) => S(k.cylinder(x, y, 7, 96, 6, P, 14)))));
  out.push(mat("cup", S(k.cylinder(790, y0 + 150, 7, 96, 12, P, 14))));
  // bench and plants
  out.push(mat("bench", S(box(20, y0 + 20, 200, 50, 20, 40, 2)), S(box(20, y0 + 20, 200, 12, 60, 50, 2))));
  for (const [px, py] of [[-10, y0 + 40], [-10, y0 + 230], [500, y0 + 20]]) {
    out.push(mat("pot", S(k.cylinder(px, py, 22, 20, 40, P, 20))));
    out.push(mat("leaf", S(k.cylinder(px, py, 30, 60, 50, P, 10), { tone: "lo" }), S(k.cylinder(px + 6, py - 4, 20, 110, 36, P, 9), { tone: "lo" })));
  }
  out.push(lamp("pattern-of-the-day", 240, y0 + 120, 230, 60));
  out.push(lamp("kennedy-questions", 760, y0 + 120, 230, 50));
  out.push(actor("bento", "welcome", 330, y0 + 100, 20, 175, "pattern-of-the-day"));
  out.push(actor("kennedy", "curious", 730, y0 + 70, 20, 172, "kennedy-questions"));
  return out.join("");
}

// the front steps sit in front of the porch railing, so they and the brothers on them are painted after it
function steps() {
  const out = [];
  // the brothers on the front steps
  out.push(mat("step", S(box(380, D + PORCH, 200, 40, -26, 24)), S(box(380, D + PORCH + 40, 200, 40, -26, 12))));
  room("brothers-story", { x: 380, y: D + PORCH, w: 220, d: 80 }, -26, 170, "Escada dos irmãos", false, true);
  out.push(actor("paulo", "standing", 430, D + PORCH + 58, -14, 135, "brothers-story"));
  out.push(actor("mario", "standing", 510, D + PORCH + 18, -2, 145, "brothers-story"));
  return out.join("");
}

function porchFront() {
  const out = [];
  const yF = D + PORCH - 14;
  // columns and railing on the street side
  for (const cx of [-30, 300, 640, W + 30]) out.push(mat("column", S(box(cx - 12, yF - 12, 24, 24, 20, FLOOR - 60, 1.2))));
  const rails = [];
  for (let x = -18; x < W + 20; x += 22) if (x < 370 || x > 600) rails.push(S(box(x - 3, yF - 3, 6, 6, 20, 70, 0.4)));
  out.push(mat("rail", ...rails));
  out.push(mat("rail", S(box(-30, yF - 6, 400, 12, 90, 8, 0.6)), S(box(600, yF - 6, W - 570, 12, 90, 8, 0.6))));
  // an open pergola instead of a roof, so the studio stays in view
  const beamZ = FLOOR - 40;
  out.push(mat("bench", S(box(-40, D + 4, 16, PORCH - 6, beamZ, 12, 0.6)), S(box(W + 22, D + 4, 16, PORCH - 6, beamZ, 12, 0.6))));
  out.push(mat("bench", S(box(-42, yF - 10, W + 84, 14, beamZ, 14, 0.6))));
  // string lights along the porch beam
  const bulbs = [];
  for (let i = 0; i <= 20; i++) {
    const x = -30 + i * ((W + 60) / 20);
    bulbs.push(at([x, D + PORCH - 10, FLOOR - 60 - Math.sin((i / 20) * Math.PI * 4) ** 2 * 18]));
  }
  out.push(`<path class="cord" d="${k.pathOf(bulbs)}"/>`);
  out.push(`<g class="bulbs">${bulbs.map(([x, y]) => `<circle cx="${r1(x)}" cy="${r1(y + 3)}" r="${r1(3.4 * P.scale * 1.4)}"/>`).join("")}</g>`);
  return out.join("");
}

// ---------- upper floor ----------

function upper() {
  const out = [];
  out.push(mat("slab", S(box(-WALL, -WALL, W + WALL * 2, D + WALL * 2, FLOOR, SLAB, 1.2))));
  out.push(mat("floor-wood-up", S(box(0, 0, W, D, UP, 4))));
  out.push(backWalls(UP, UP_WALL, "wall-up", "wall-up-b"));
  // windows on the back walls, lit from inside
  for (const wx of [90, 330, 620, 820]) out.push(mat("window", S(box(wx, -WALL - 1, 90, 4, UP + 90, 110, 0.8), { tone: "lo" })));
  // partitions: a cross of low walls making four rooms
  out.push(mat("wall-up", S(box(420, 0, 14, D, UP, 160)), S(box(0, 240, W, 14, UP, 160))));

  // library (x 0..420, y 0..240): Juno and Mr. Pemberton
  room("reading", { x: 0, y: 0, w: 420, d: 240 }, UP, UP_WALL, "Biblioteca");
  const books = [];
  const colours = ["b1", "b2", "b3", "b4"];
  for (let shelf = 0; shelf < 4; shelf++) {
    out.push(mat("shelf", S(box(20, 2, 300, 36, UP + 20 + shelf * 52, 6))));
    for (let i = 0; i < 18; i++) books.push(mat(colours[(i * 3 + shelf) % 4], S(box(26 + i * 16, 6, 12, 28, UP + 26 + shelf * 52, 30 + ((i * 7 + shelf * 3) % 12)))));
  }
  out.push(...books);
  out.push(lamp("reading", 200, 120, UP + 200, 50));
  out.push(actor("juno", "front", 150, 170, UP + 4, 170, "reading"));
  out.push(actor("pemberton", "front", 330, 150, UP + 4, 187, "reading"));

  // music room (x 434..960, y 0..240): Lola
  room("song", { x: 434, y: 0, w: W - 434, d: 240 }, UP, UP_WALL, "Sala de música");
  out.push(mat("piano", S(box(470, 10, 200, 70, UP + 4, 110, 2)), S(box(470, 10, 200, 22, UP + 114, 40, 2))));
  const keys = [];
  for (let i = 0; i < 24; i++) keys.push(k.lineOnTop([474 + i * 8, 80], [474 + i * 8, 96], UP + 92, P));
  out.push(mat("keys", S(box(472, 80, 196, 18, UP + 82, 10, 0.4))));
  out.push(L(keys.join(""), { tone: "lo" }));
  // records on the wall
  for (const [rx, rz] of [[760, UP + 160], [860, UP + 180]]) {
    const ring = k.pathOf(k.pointsAt(Array.from({ length: 28 }, (_, i) => [rx + Math.cos((i / 28) * Math.PI * 2) * 34, 0.5, rz + Math.sin((i / 28) * Math.PI * 2) * 34]), P), true);
    out.push(`<path class="record" d="${ring}"/>`);
  }
  out.push(lamp("song", 700, 120, UP + 200, 50));
  out.push(actor("lola", "front", 760, 170, UP + 4, 171, "song"));

  // sound booth (x 0..420, y 254..460): Vox and Roxanne
  room("shadowing", { x: 0, y: 254, w: 206, d: D - 254 }, UP, UP_WALL, "Cabine do Vox");
  room("scene", { x: 214, y: 254, w: 206, d: D - 254 }, UP, 160, "Sala da Roxanne");
  out.push(mat("wall-up", S(box(206, 254, 8, D - 254, UP, 120))));
  out.push(mat("foam", ...Array.from({ length: 5 }, (_, i) => S(box(-2, 270 + i * 36, 6, 30, UP + 80, 90, 0.6), { tone: "lo" }))));
  out.push(mat("metal", S(k.cylinder(160, 330, 2.2, UP + 4, 140, P, 12)), S(k.cylinder(160, 320, 9, UP + 144, 24, P, 16), { tone: "hi" })));
  out.push(lamp("shadowing", 100, 360, UP + 200, 45));
  out.push(lamp("scene", 320, 360, UP + 200, 45));
  out.push(actor("vox", "front", 90, 380, UP + 4, 168, "shadowing"));
  out.push(actor("roxanne", "front", 330, 400, UP + 4, 154, "scene"));

  // workshop (x 434..960, y 254..460): Maeve builds sentences out of word blocks
  room("build-sentences", { x: 434, y: 254, w: W - 434, d: D - 254 }, UP, 160, "Oficina da Maeve");
  out.push(mat("bench-wood", S(box(480, 280, 260, 70, UP + 4, 80, 1.2))));
  const blocks = [["b1", 0], ["b2", 1], ["b3", 2], ["b4", 3], ["b2", 4]];
  for (const [c, i] of blocks) out.push(mat(c, S(box(492 + i * 46, 300, 38, 34, UP + 84, 22 + (i % 2) * 8, 0.8))));
  out.push(lamp("build-sentences", 680, 360, UP + 200, 50));
  out.push(actor("maeve", "front", 800, 390, UP + 4, 164, "build-sentences"));
  return out.join("");
}

// ---------- roof: water tank, antenna and Ozzie ----------

function roof() {
  const out = [];
  const top = UP + UP_WALL;
  // water tank platform over the back-left corner
  out.push(mat("slab", S(box(-WALL, -WALL, 200, 200, top, 14, 0.8))));
  out.push(mat("tank", S(k.cylinder(80, 80, 70, top + 14, 90, P, 36, 1.2))));
  out.push(L([30, 60].map((dz) => k.sideArc(80, 80, 70, top + 14 + dz, P, 30)).join(""), { tone: "lo" }));
  out.push(mat("tank-lid", S(k.cylinder(80, 80, 74, top + 104, 8, P, 36, 0.8))));
  room("surprise", { x: -WALL, y: -WALL, w: 200, d: 200 }, top, 300, "Terraço do Ozzie", false, true);
  out.push(actor("ozzie", "front", 120, 130, top + 112, 185, "surprise"));
  out.push(lamp("surprise", 80, 80, top + 260, 40));

  // Static films content by the antenna, ring light in hand
  out.push(mat("slab", S(box(W - 290, -WALL, 290 + WALL, 130, top, 14, 0.8))));
  room("influencers", { x: W - 290, y: -WALL, w: 290 + WALL, d: 130 }, top + 14, 240, "Terraço da Static", false, true);
  out.push(lamp("influencers", W - 160, 50, top + 200, 40));
  out.push(actor("static", "right", W - 170, 60, top + 14, 158, "influencers"));
  // the deck railing stands in front of her, so it is painted after
  out.push(mat("rail-up", ...Array.from({ length: 12 }, (_, i) => S(box(W - 284 + i * 24, 104, 5, 5, top + 14, 60, 0.3))), S(box(W - 288, 100, 290, 8, top + 74, 6, 0.4))));

  // the antenna: a lattice mast on the back-right corner
  const mx = W - 40;
  const my = 20;
  const mast = UP + UP_WALL + 360;
  out.push(mat("metal", S(box(mx - 30, my - 30, 60, 60, top, 10, 0.6))));
  const legs = [[-14, -14], [14, -14], [14, 14], [-14, 14]];
  const lattice = [];
  for (const [dx, dy] of legs) lattice.push(k.segment([mx + dx, my + dy, top + 10], [mx + dx * 0.3, my + dy * 0.3, mast], P));
  for (let z = top + 50; z < mast; z += 46) {
    const s = 1 - ((z - top) / (mast - top)) * 0.7;
    const ring = legs.map(([dx, dy]) => [mx + dx * s, my + dy * s, z]);
    lattice.push(k.pathOf(k.pointsAt(ring, P), true));
    lattice.push(k.segment(ring[0], [mx + legs[2][0] * s * 0.95, my + legs[2][1] * s * 0.95, z + 46], P));
  }
  out.push(L(lattice.join(""), { tone: "mid", className: "mast" }));
  // dish and the red light at the top
  out.push(mat("metal", S(k.cylinder(mx, my, 30, top + 230, 4, P, 28)), S(k.cylinder(mx, my, 3, top + 234, 30, P, 10))));
  const [bx, by] = at([mx, my, mast + 6]);
  out.push(`<g class="beacon"><circle cx="${r1(bx)}" cy="${r1(by)}" r="${r1(18 * P.scale)}"/><circle cx="${r1(bx)}" cy="${r1(by)}" r="${r1(4.5 * P.scale)}"/></g>`);
  // the station sign on the front of the upper floor balcony beam
  return out.join("");
}

function sign() {
  // a rooftop sign standing on the back wall, facing the street, like every small station's
  const top = UP + UP_WALL;
  const x0 = 300;
  const w = 560;
  const out = [];
  for (const px of [x0 + 40, x0 + w - 40]) out.push(mat("metal", S(box(px - 4, -WALL + 2, 8, 8, top, 40))));
  out.push(mat("sign", S(box(x0, -WALL, w, 12, top + 40, 84, 1.4))));
  out.push(k.faceTextSvg(k.sideMatrix([x0 + w / 2, -WALL + 12.3, 0], top + 98, P, "left"), "ESTAÇÃO VARANDA", { size: 46, tone: "hi", anchor: "middle" }).replace('class="iso-face-text"', 'class="iso-face-text sign-text"'));
  return out.join("");
}

// ---------- assemble ----------

function hull(points) {
  const pts = [...points].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lower = [];
  for (const p of pts) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
    lower.push(p);
  }
  const upperH = [];
  for (const p of [...pts].reverse()) {
    while (upperH.length >= 2 && cross(upperH[upperH.length - 2], upperH[upperH.length - 1], p) <= 0) upperH.pop();
    upperH.push(p);
  }
  return [...lower.slice(0, -1), ...upperH.slice(0, -1)];
}

const groundLayer = ground();
const porchLayer = porch();
const stepsLayer = steps();
const upperLayer = upper();
const roofLayer = roof();

const body = [
  street(),
  groundLayer,
  shades(["review", "episode"]),
  frontStubs(6, 34, "wall-out"),
  porchLayer,
  shades(["pattern-of-the-day", "kennedy-questions"]),
  porchFront(),
  stepsLayer,
  shades(["brothers-story"]),
  upperLayer,
  shades(["reading", "song", "shadowing", "scene", "build-sentences"]),
  frontStubs(UP, 46, "wall-out-up"),
  sign(),
  roofLayer,
  shades(["surprise", "influencers"]),
].join("");

const rooms = Object.entries(ROOMS).map(([id, r]) => ({ id, label: r.label, d: r.d, anchor: r.anchor, plaque: r.plaque }));

const out = `// Generated by scripts/station/build.mjs. Do not edit by hand.
export const STATION_VIEWBOX = "0 0 ${WIDTH} ${HEIGHT}";
export const STATION_ART = ${JSON.stringify(body)};
export const STATION_ROOMS: { id: string; label: string; d: string; anchor: [number, number]; plaque: boolean }[] = ${JSON.stringify(rooms)};
export const STATION_ACTORS: { id: string; pose: string; room: string; x: number; y: number; w: number; h: number; depth: number }[] = ${JSON.stringify(ACTORS)};
`;
writeFileSync(join(ROOT, "src/features/home/station.generated.ts"), out);
const paths = (body.match(/<path/g) || []).length;
console.log(`station: ${paths} paths, ${ACTORS.length} actors, ${rooms.length} rooms, ${(out.length / 1024).toFixed(0)} KB`);
