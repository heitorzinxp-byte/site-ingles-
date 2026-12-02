// Builds the objects that appear during the episodes' conversations: small isometric figures made with the
// anatomy kit (scripts/station/iso-kit.mjs), each part tagged with its English name so the learner can tap it.
// Writes src/features/episode/props/props.generated.ts.
//   node scripts/props/build.mjs
// World units are millimetres; x and y lie on the table, z goes up. The camera looks from +x +y, so the faces
// that point to +x and +y are the ones seen, and things are painted from low x + y to high x + y.

import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "../station/iso-kit.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const W = 360;
const H = 270;

function kit(P) {
  const at = (p) => k.iso(p, P);
  const S = (paths, o = {}) => k.solidSvg(paths, { crease: "faint", ...o });
  return {
    at,
    box: (x, y, w, d, z, h, bevel = 0, r = 0, o) => S(k.slabOf({ x, y, w, d, r }, z, h, P, r ? 8 : 1, bevel), o),
    cyl: (cx, cy, r, z, h, o, steps = 32, bevel = 0) => S(k.cylinder(cx, cy, r, z, h, P, steps, bevel), o),
    /** A rounded lump (tomato, egg, rice mound): stacked discs that narrow toward the top and bottom. */
    lump: (cx, cy, r, z, h, o, steps = 28) => {
      const rows = [0.62, 0.86, 1, 0.96, 0.82, 0.58];
      return rows.map((f, i) => S(k.cylinder(cx, cy, r * f, z + (h * i) / rows.length, h / rows.length + 0.4, P, steps), { crease: "none", ...o })).join("");
    },
    ln: (a, b, tone = "mid") => k.lineSvg(k.segment(a, b, P), { tone }),
    poly: (pts, tone = "mid", closed = false) => k.lineSvg(k.pathOf(pts.map(at), closed), { tone }),
    ring: (cx, cy, r, z, tone = "mid", steps = 40) => k.lineSvg(k.ring(cx, cy, r, z, P, steps), { tone }),
    dots: (pts, size = 1.3, tone = "mid") => k.dotsSvg(pts.map(at), { size, tone }),
    wire: (a, b, via = []) => k.wireSvg(at(a), at(b), { via: via.map(at), tone: "hi", size: 1.6 }),
    halo: (plan, z = 0) => `<path class="iso-halo" d="${k.haloOf({ r: 0, ...plan }, z, 1, P)}"/>`,
    m: (name, ...s) => `<g class="m-${name}">${s.join("")}</g>`,
    part: (id, ...s) => `<g data-part="${id}">${s.join("")}</g>`,
  };
}

function figure(bounds, draw, azimuth = 40) {
  const P = k.fitProjection(bounds, W, H, { pad: 16, azimuth });
  PROPS_P = P;
  return `<svg xmlns="http://www.w3.org/2000/svg" class="iso-svg" viewBox="0 0 ${W} ${H}" aria-hidden="true">${draw(kit(P)).join("")}</svg>`;
}

const PROPS = {};
/** The projection of the figure being drawn, for the few spots that call the kit directly. */
let PROPS_P;
const prop = (id, title, pt, parts, bounds, draw, azimuth) => (PROPS[id] = { title, pt, parts, svg: figure(bounds, draw, azimuth) });
const corners = (x0, y0, x1, y1, z0, z1) => k.boxCorners({ x: x0, y: y0, w: x1 - x0, d: y1 - y0 }, z0, z1);

// ---------------------------------------------------------------- episode 1

prop(
  "suitcase",
  "suitcase",
  "a mala do Kennedy",
  [
    { id: "handle", en: "handle", pt: "alça" },
    { id: "wheel", en: "wheels", pt: "rodinhas" },
    { id: "zipper", en: "zipper", pt: "zíper" },
    { id: "lock", en: "lock", pt: "cadeado" },
    { id: "tag", en: "luggage tag", pt: "etiqueta da bagagem" },
    { id: "patch", en: "green patch", pt: "remendo verde" },
  ],
  corners(-20, -20, 420, 200, 0, 800),
  ({ box, cyl, ln, poly, ring, dots, wire, halo, m, part }) => {
    const out = [halo({ x: -10, y: -10, w: 420, d: 190, r: 40 })];
    const wheel = (x, y) => m("rubber", box(x - 18, y - 14, 36, 28, 34, 10, 1.2), cyl(x, y, 16, 8, 26, {}, 20), ring(x, y, 7, 34, "hi", 16));
    out.push(part("wheel", wheel(30, 28), wheel(370, 28)));
    // telescopic handle at the back, behind the carry handle
    out.push(part("handle",
      m("metal", cyl(150, 30, 7, 560, 200, {}, 16), cyl(250, 30, 7, 560, 200, {}, 16), cyl(150, 30, 11, 556, 16, {}, 18), cyl(250, 30, 11, 556, 16, {}, 18)),
      m("grip", box(132, 16, 136, 28, 756, 30, 4, 10)),
      ln([140, 44, 772], [260, 44, 772], "faint"),
    ));
    // the hard shell
    const ribsY = [70, 135, 200, 265, 330].map((x) => ln([x, 170, 70], [x, 170, 530], "faint"));
    const ribsX = [40, 85, 130].map((y) => ln([400, y, 70], [400, y, 530], "faint"));
    out.push(m("shell", box(0, 0, 400, 170, 40, 520, 4, 34)), ...ribsY, ...ribsX);
    out.push(part("zipper",
      ln([400, 86, 60], [400, 86, 548], "hi"),
      poly([[36, 86, 560], [364, 86, 560]], "hi"),
      m("metal", box(392, 80, 12, 12, 480, 34, 1)),
    ));
    out.push(part("lock", m("metal", box(176, 170, 48, 6, 508, 34, 1.2)), dots([[188, 176.5, 516], [200, 176.5, 516], [212, 176.5, 516]], 2.1, "hi")));
    // carry handle on top, in front of the telescopic one
    out.push(part("handle", m("grip", box(150, 66, 16, 36, 560, 16, 1.5), box(234, 66, 16, 36, 560, 16, 1.5), box(146, 72, 108, 24, 576, 18, 3, 8))));
    // corner guards and their screws
    for (const [x, y] of [[26, 26], [374, 26], [26, 144], [374, 144]]) out.push(m("guard", cyl(x, y, 26, 40, 22, {}, 24)));
    out.push(dots([[26, 170.5, 52], [374, 170.5, 52], [400.5, 144, 52], [400.5, 26, 52]], 1.8));
    out.push(part("patch", m("patch", box(244, 170, 76, 3, 436, 62, 0.6)), dots([0, 1, 2, 3, 4, 5].flatMap((i) => [[250 + i * 12.8, 173.5, 492], [250 + i * 12.8, 173.5, 442]]), 0.9, "hi")));
    out.push(part("tag",
      wire([160, 100, 578], [276, 174, 404], [[214, 170, 520]]),
      m("tag", box(250, 172, 56, 4, 330, 76, 0.8)),
      ring(278, 176, 4, 396, "hi", 14),
      ln([258, 176.5, 372], [298, 176.5, 372], "mid"),
      ln([258, 176.5, 360], [290, 176.5, 360], "mid"),
      ln([258, 176.5, 346], [294, 176.5, 346], "faint"),
    ));
    out.push(part("wheel", wheel(30, 142), wheel(370, 142)));
    return out;
  },
);

prop(
  "claim-ticket",
  "claim ticket",
  "o comprovante da bagagem",
  [
    { id: "barcode", en: "barcode", pt: "código de barras" },
    { id: "number", en: "claim number", pt: "número do comprovante" },
    { id: "flight", en: "flight number", pt: "número do voo" },
    { id: "stub", en: "stub", pt: "canhoto (a parte que se destaca)" },
  ],
  corners(-10, -10, 330, 170, 0, 30),
  ({ box, ln, poly, dots, halo, m, part }) => {
    const z = 18.4;
    const out = [halo({ x: 0, y: 0, w: 320, d: 160, r: 12 }), m("tray", box(0, 0, 320, 160, 0, 14, 2, 12))];
    out.push(m("paper", box(24, 20, 270, 118, 14, 4, 0.4, 4)));
    out.push(part("stub", m("stub", box(224, 20, 70, 118, 14, 4.2, 0.4, 4)), dots(Array.from({ length: 13 }, (_, i) => [224, 26 + i * 8.8, z]), 0.9, "lo")));
    const bars = [];
    let x = 40;
    for (let i = 0; i < 24; i++) {
      const wide = (i * 37) % 5 === 0 ? 2.2 : 1;
      bars.push(k.lineSvg(k.lineOnTop([x, 34], [x, 74], z, PROPS_P), { tone: wide > 1 ? "hi" : "mid" }));
      x += wide > 1 ? 5 : 3.4;
    }
    out.push(part("barcode", ...bars));
    out.push(part("number", m("ink", box(40, 88, 64, 30, z - 0.2, 0.4)), ...[0, 1, 2, 3].map((i) => ln([46 + i * 15, 112, z + 0.4], [52 + i * 15, 96, z + 0.4], "hi"))));
    out.push(part("flight", poly([[124, 92, z], [200, 92, z]], "mid"), poly([[124, 104, z], [180, 104, z]], "mid"), poly([[124, 116, z], [192, 116, z]], "faint")));
    out.push(poly([[236, 40, z], [280, 40, z]], "mid"), poly([[236, 56, z], [270, 56, z]], "faint"), poly([[236, 100, z], [282, 100, z]], "mid"));
    return out;
  },
);

// ---------------------------------------------------------------- episode 2

prop(
  "microphone",
  "backup microphone",
  "o microfone reserva",
  [
    { id: "grille", en: "grille", pt: "grade (onde a voz entra)" },
    { id: "switch", en: "on/off switch", pt: "botão de liga/desliga" },
    { id: "stand", en: "stand", pt: "pedestal" },
    { id: "cable", en: "cable", pt: "cabo" },
    { id: "plug", en: "plug", pt: "plugue" },
  ],
  corners(-90, -90, 260, 110, 0, 430),
  ({ box, cyl, ln, ring, dots, wire, halo, m, part }) => {
    const out = [halo({ x: -80, y: -80, w: 160, d: 160, r: 80 })];
    out.push(part("stand",
      m("base", cyl(0, 0, 74, 0, 16, {}, 40, 2)),
      ring(0, 0, 58, 16, "faint"),
      dots([0, 1, 2, 3, 4, 5].map((i) => [Math.cos(i * 1.047) * 66, Math.sin(i * 1.047) * 66, 16.5]), 1.4),
      m("metal", cyl(0, 0, 7, 16, 190, {}, 16), cyl(0, 0, 12, 120, 16, {}, 20)),
      m("grip", box(-14, -14, 28, 28, 200, 24, 2, 6)),
    ));
    out.push(part("cable", wire([0, 10, 212], [190, 70, 6], [[10, 60, 120], [60, 90, 10]])));
    out.push(part("plug", m("metal", box(176, 58, 44, 24, 0, 16, 1.5, 4), cyl(226, 70, 5, 4, 8, {}, 12))));
    out.push(m("body", cyl(0, 0, 20, 224, 120, {}, 28, 1)));
    out.push(part("switch", m("switch", box(10, 17, 12, 6, 290, 24, 0.8)), ln([16, 23.5, 296], [16, 23.5, 308], "hi")));
    out.push(m("band", cyl(0, 0, 23, 340, 10, {}, 28)));
    const grille = [m("grille", cyl(0, 0, 30, 350, 64, {}, 32, 2), cyl(0, 0, 24, 414, 8, {}, 28, 1))];
    for (const z of [362, 374, 386, 398]) grille.push(ring(0, 0, 30.2, z, "faint"));
    for (let i = 0; i < 9; i++) {
      const a = -0.35 + (i / 8) * 2.2;
      grille.push(ln([Math.cos(a) * 30.4, Math.sin(a) * 30.4, 352], [Math.cos(a) * 30.4, Math.sin(a) * 30.4, 412], "faint"));
    }
    out.push(part("grille", ...grille));
    return out;
  },
);

prop(
  "old-key",
  "old key",
  "a chave antiga do chaveiro",
  [
    { id: "ring", en: "key ring", pt: "argola" },
    { id: "keychain", en: "keychain", pt: "chaveiro" },
    { id: "symbol", en: "symbol", pt: "símbolo" },
    { id: "bow", en: "bow", pt: "cabeça da chave" },
    { id: "teeth", en: "teeth", pt: "dentes da chave" },
  ],
  corners(-20, -20, 360, 180, 0, 40),
  ({ box, cyl, ln, poly, ring, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 340, d: 160, r: 20 }), m("felt", box(0, 0, 340, 160, 0, 10, 1.5, 18))];
    out.push(part("keychain", m("brass", cyl(70, 60, 42, 10, 8, {}, 36, 1.2)), ring(70, 60, 34, 18.2, "faint")));
    // the station's old emblem: a little antenna and two waves
    out.push(part("symbol",
      poly([[70, 72, 18.4], [70, 46, 18.4]], "hi"),
      poly([[62, 72, 18.4], [70, 50, 18.4], [78, 72, 18.4]], "hi"),
      k.lineSvg(k.onTop([0, 1, 2, 3, 4, 5, 6].map((i) => [70 + Math.cos(3.6 + i * 0.36) * 14, 46 + Math.sin(3.6 + i * 0.36) * 14]), 18.4, PROPS_P), { tone: "hi" }),
      k.lineSvg(k.onTop([0, 1, 2, 3, 4, 5, 6].map((i) => [70 + Math.cos(3.6 + i * 0.36) * 22, 46 + Math.sin(3.6 + i * 0.36) * 22]), 18.4, PROPS_P), { tone: "mid" }),
    ));
    out.push(part("ring", m("steel", cyl(130, 76, 26, 10, 4, {}, 36)), m("felt", cyl(130, 76, 21, 10, 4.4, { crease: "none" }, 32)), ring(130, 76, 26, 14.2, "hi")));
    out.push(part("bow", m("iron", cyl(176, 84, 24, 10, 7, {}, 32, 1)), m("felt", cyl(176, 84, 9, 10, 7.4, { crease: "none" }, 20)), ring(176, 84, 18, 17.2, "faint")));
    out.push(m("iron", box(198, 78, 22, 14, 10, 7, 0.8), cyl(222, 85, 8, 10, 8, {}, 20), box(228, 79, 92, 11, 10, 6, 0.6)));
    out.push(ln([232, 84.5, 16.2], [316, 84.5, 16.2], "faint"));
    out.push(part("teeth", m("iron", box(296, 90, 8, 18, 10, 6, 0.4), box(308, 90, 6, 12, 10, 6, 0.4), box(286, 90, 6, 10, 10, 6, 0.4))));
    return out;
  },
);

prop(
  "tape-recorder",
  "tape recorder",
  "o gravador antigo",
  [
    { id: "reel", en: "reels", pt: "carretéis" },
    { id: "tape", en: "tape", pt: "fita" },
    { id: "buttons", en: "buttons", pt: "botões" },
    { id: "record", en: "record button", pt: "botão de gravar" },
    { id: "meter", en: "meter", pt: "medidor de volume" },
    { id: "speaker", en: "speaker", pt: "alto-falante" },
  ],
  corners(-10, -10, 340, 230, 0, 120),
  ({ box, cyl, ln, poly, ring, dots, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 330, d: 220, r: 14 }), m("case", box(0, 0, 330, 220, 0, 84, 3, 12))];
    out.push(m("deck", box(10, 10, 310, 200, 84, 4, 1, 8)));
    const reel = (x, y) => [
      m("reel", cyl(x, y, 62, 88, 6, {}, 40, 0.8)),
      m("tape", cyl(x, y, 40, 94, 3, {}, 36)),
      ...[0, 1, 2].map((i) => ln([x + Math.cos(i * 2.094) * 12, y + Math.sin(i * 2.094) * 12, 97.2], [x + Math.cos(i * 2.094) * 38, y + Math.sin(i * 2.094) * 38, 97.2], "faint")),
      m("metal", cyl(x, y, 9, 94, 10, {}, 16)),
    ];
    out.push(part("reel", ...reel(86, 74)));
    out.push(part("reel", ...reel(244, 74)));
    out.push(part("tape", poly([[86, 114, 96], [140, 150, 96], [190, 150, 96], [244, 114, 96]], "hi"), m("metal", box(150, 140, 30, 18, 88, 14, 1)), m("metal", cyl(140, 150, 5, 88, 14, {}, 12), cyl(190, 150, 5, 88, 14, {}, 12))));
    out.push(part("meter", m("meter", box(36, 168, 70, 34, 88, 3, 0.6)), poly([[50, 194, 91.4], [64, 176, 91.4]], "hi"), poly([[42, 196, 91.4], [100, 196, 91.4]], "faint")));
    const keys = [["key", 150], ["key", 172], ["key", 194], ["key", 216]];
    out.push(part("buttons", ...keys.map(([c, x]) => m(c, box(x, 176, 18, 26, 88, 9, 1)))));
    out.push(part("record", m("rec", box(238, 176, 18, 26, 88, 11, 1)), dots([[247, 189, 99.6]], 2.4, "hi")));
    out.push(m("knob", cyl(290, 188, 12, 88, 14, {}, 20)), k.lineSvg(k.knurl(290, 188, 12, 90, 101, 14, PROPS_P), { tone: "faint" }));
    out.push(part("speaker", dots(Array.from({ length: 36 }, (_, i) => [200 + (i % 12) * 9, 220.6, 18 + Math.floor(i / 12) * 14]), 1.5, "mid")));
    out.push(ln([20, 220.5, 70], [130, 220.5, 70], "faint"), ln([330.5, 20, 70], [330.5, 200, 70], "faint"));
    return out;
  },
);

// ---------------------------------------------------------------- episode 3

prop(
  "skillet",
  "cast-iron skillet",
  "a frigideira de ferro do avô do Dusty",
  [
    { id: "pan", en: "skillet", pt: "frigideira" },
    { id: "handle", en: "handle", pt: "cabo" },
    { id: "helper", en: "helper handle", pt: "alça de apoio" },
    { id: "hole", en: "hanging hole", pt: "furo para pendurar" },
    { id: "burner", en: "burner", pt: "boca do fogão" },
  ],
  corners(-190, -150, 360, 150, 0, 90),
  ({ box, cyl, ring, dots, halo, m, part }) => {
    const out = [halo({ x: -170, y: -150, w: 500, d: 300, r: 30 })];
    out.push(part("burner",
      m("stove", box(-170, -150, 340, 300, 0, 18, 2, 14)),
      m("burner", cyl(0, 0, 62, 18, 8, {}, 36)),
      m("metal", box(-150, -8, 300, 16, 26, 8, 1), box(-8, -130, 16, 260, 26, 8, 1)),
      dots([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((i) => [Math.cos(i * 0.5236) * 56, Math.sin(i * 0.5236) * 56, 26.4]), 1.3, "hi"),
    ));
    out.push(part("helper", m("iron", box(-176, -22, 52, 44, 66, 14, 2, 18))));
    out.push(part("pan", m("iron", cyl(0, 0, 134, 34, 48, {}, 48, 3)), m("iron-in", cyl(0, 0, 120, 81.6, 0.6, { crease: "none", flat: true }, 48)), ring(0, 0, 127, 82, "faint", 48)));
    out.push(part("handle", m("iron", box(124, -18, 210, 36, 62, 18, 2.5, 10))));
    out.push(part("hole", m("iron-in", cyl(302, 0, 8, 80.2, 0.4, { crease: "none", flat: true }, 16)), ring(302, 0, 8, 80.8, "hi", 16)));
    return out;
  },
);

prop(
  "inventory",
  "kitchen inventory",
  "o que tem na despensa",
  [
    { id: "tomatoes", en: "three tomatoes", pt: "três tomates" },
    { id: "oil", en: "bottle of oil", pt: "garrafa de óleo" },
    { id: "rice", en: "rice", pt: "arroz" },
    { id: "eggs", en: "eggs", pt: "ovos" },
  ],
  corners(-10, -10, 440, 200, 0, 270),
  ({ box, cyl, lump, ln, ring, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 430, d: 190, r: 10 }), m("shelf", box(0, 0, 430, 190, 0, 16, 2, 6))];
    out.push(part("oil",
      m("oil", cyl(330, 54, 30, 16, 150, {}, 32, 1), cyl(330, 54, 20, 166, 24, {}, 28), cyl(330, 54, 11, 190, 34, {}, 18)),
      m("label", cyl(330, 54, 30.6, 60, 60, {}, 32)),
      m("cap", cyl(330, 54, 13, 224, 16, {}, 18, 1)),
      ring(330, 54, 30.8, 100, "faint"),
    ));
    out.push(part("rice", m("rice", box(36, 24, 110, 66, 16, 120, 3, 12), box(46, 30, 90, 54, 136, 22, 2, 10)), ln([60, 90.5, 50], [130, 90.5, 50], "mid"), ln([60, 90.5, 64], [116, 90.5, 64], "faint")));
    out.push(part("eggs",
      m("carton", box(180, 100, 150, 74, 16, 28, 2, 6)),
      ...[0, 1, 2].flatMap((i) => [0, 1].map((j) => m("egg", lump(206 + i * 48, 120 + j * 34, 15, 40, 26)))),
    ));
    const tomato = (x, y) => [m("tomato", lump(x, y, 34, 16, 56)), m("stem", cyl(x, y, 7, 72, 4, {}, 10)), ln([x - 10, y, 74], [x + 10, y, 74], "hi"), ln([x, y - 10, 74], [x, y + 10, 74], "hi")];
    out.push(part("tomatoes", ...tomato(56, 132), ...tomato(118, 150), ...tomato(86, 172)));
    return out;
  },
);

prop(
  "pf",
  "PF (prato feito)",
  "um prato feito brasileiro",
  [
    { id: "rice", en: "rice", pt: "arroz" },
    { id: "beans", en: "beans", pt: "feijão" },
    { id: "meat", en: "steak", pt: "bife" },
    { id: "salad", en: "salad", pt: "salada" },
    { id: "egg", en: "fried egg", pt: "ovo frito" },
    { id: "fork", en: "fork and knife", pt: "garfo e faca" },
  ],
  corners(-180, -180, 260, 180, 0, 80),
  ({ box, cyl, lump, ring, dots, halo, m, part }) => {
    const out = [halo({ x: -170, y: -170, w: 340, d: 340, r: 170 }), m("plate", cyl(0, 0, 168, 0, 12, {}, 56, 2)), ring(0, 0, 124, 12.2, "faint", 56)];
    out.push(part("beans", m("beans", lump(-58, -50, 58, 12, 26)), dots([[-70, -60, 38.5], [-48, -44, 38.5], [-62, -36, 38.5], [-44, -66, 38.5], [-76, -46, 38.5]], 2.2, "hi")));
    out.push(part("rice", m("rice", lump(54, -58, 62, 12, 40))));
    out.push(part("meat", m("meat", box(-120, 10, 104, 70, 12, 14, 3, 20)), ...[0, 1, 2].map((i) => k.lineSvg(k.lineOnTop([-104 + i * 30, 22], [-90 + i * 30, 70], 26.2, PROPS_P), { tone: "faint" }))));
    out.push(part("egg", m("egg-white", cyl(36, 40, 46, 12, 5, { crease: "none" }, 36)), m("yolk", lump(40, 38, 17, 17, 12))));
    out.push(part("salad", m("leaf", box(-18, 96, 52, 40, 12, 9, 2, 16), box(30, 92, 42, 34, 12, 12, 2, 14)), m("tomato", cyl(-4, 108, 13, 21, 4, {}, 20), cyl(48, 104, 12, 24, 4, {}, 20))));
    out.push(part("fork", m("metal", box(196, -130, 12, 250, 0, 4, 0.6, 4), box(222, -130, 12, 250, 0, 4, 0.6, 4)), m("wood", box(194, 40, 16, 84, 4, 6, 1, 6), box(220, 40, 16, 84, 4, 6, 1, 6))));
    return out;
  },
  42,
);



// ---------------------------------------------------------------- Lola's corner

prop(
  "turntable",
  "turntable",
  "o toca-discos da Lola",
  [
    { id: "record", en: "record", pt: "disco" },
    { id: "tonearm", en: "tonearm", pt: "braço da agulha" },
    { id: "platter", en: "platter", pt: "prato giratório" },
    { id: "knobs", en: "knobs", pt: "botões" },
    { id: "speaker", en: "speaker", pt: "caixa de som" },
  ],
  corners(-20, -20, 470, 260, 0, 130),
  ({ box, cyl, ln, ring, dots, wire, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 460, d: 250, r: 18 })];
    out.push(part("speaker", m("cab", box(340, 20, 110, 110, 0, 120, 3, 8)), m("cone", cyl(395, 75, 34, 120, 3, {}, 32), cyl(395, 75, 12, 123, 3, {}, 20)), ring(395, 75, 26, 123.2, "faint"), dots([[350, 130.5, 20], [440, 130.5, 20], [450.5, 30, 20], [450.5, 120, 20]], 1.6)));
    out.push(m("wood", box(0, 0, 320, 250, 0, 46, 3, 10)), ln([10, 250.5, 30], [310, 250.5, 30], "faint"));
    out.push(m("deck", box(8, 8, 304, 234, 46, 4, 1, 8)));
    out.push(part("platter", m("metal", cyl(140, 125, 104, 50, 10, {}, 48, 1.5)), ring(140, 125, 98, 60.2, "faint", 48)));
    const grooves = [86, 76, 66, 56, 46].map((r) => ring(140, 125, r, 64.4, "faint", 48));
    out.push(part("record", `<g class="spin">${m("vinyl", cyl(140, 125, 94, 60, 4, {}, 48))}${grooves.join("")}${m("label", cyl(140, 125, 30, 64, 1.2, {}, 32))}${ring(140, 125, 30, 65.4, "mid", 32)}</g>`, m("metal", cyl(140, 125, 4, 64, 8, {}, 12))));
    out.push(part("knobs", ...[0, 1, 2].map((i) => m("knob", cyl(60 + i * 40, 222, 11, 50, 12, {}, 18))), dots([[60, 222, 62.4], [100, 222, 62.4], [140, 222, 62.4]], 1.6, "hi")));
    out.push(part("tonearm", `<g class="arm">${m("metal", cyl(272, 70, 18, 50, 18, {}, 24), cyl(272, 70, 8, 68, 14, {}, 16), box(262, 60, 20, 20, 82, 8, 1))}${wire([272, 70, 86], [190, 150, 82], [[250, 110, 90]])}${m("head", box(180, 142, 22, 16, 76, 8, 1))}</g>`));
    out.push(m("led", box(250, 216, 14, 10, 50, 4, 0.6)));
    return out;
  },
);

// ---------------------------------------------------------------- more episode objects

prop(
  "pao-de-queijo",
  "cheese bread",
  "pão de queijo",
  [
    { id: "basket", en: "basket", pt: "cesta" },
    { id: "bread", en: "cheese bread", pt: "pão de queijo" },
    { id: "napkin", en: "napkin", pt: "guardanapo" },
    { id: "cup", en: "cup of coffee", pt: "xícara de café" },
  ],
  corners(-20, -20, 400, 260, 0, 120),
  ({ box, cyl, lump, ring, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 390, d: 250, r: 120 })];
    out.push(part("basket", m("wicker", cyl(150, 120, 120, 0, 50, {}, 48, 2)), ...[12, 24, 36].map((z) => ring(150, 120, 120.5, z, "faint", 48))));
    out.push(part("napkin", m("napkin", cyl(150, 120, 104, 50, 3, { crease: "none" }, 6))));
    const bun = (x, y) => m("bread", lump(x, y, 26, 52, 34));
    out.push(part("bread", bun(110, 80), bun(170, 72), bun(200, 125), bun(120, 140), bun(160, 175), bun(95, 110)));
    out.push(part("cup", m("plate", cyl(320, 190, 46, 0, 6, {}, 36, 1)), m("cupw", cyl(320, 190, 28, 6, 40, {}, 32, 1)), m("coffee", cyl(320, 190, 23, 45.6, 0.6, { crease: "none", flat: true }, 28)), m("cupw", box(346, 182, 18, 10, 18, 16, 2, 4))));
    return out;
  },
);

prop(
  "cafezinho",
  "cafezinho",
  "um cafezinho para a visita",
  [
    { id: "thermos", en: "thermos", pt: "garrafa térmica" },
    { id: "cup", en: "small cup", pt: "xicrinha" },
    { id: "saucer", en: "saucer", pt: "pires" },
    { id: "sugar", en: "sugar bowl", pt: "açucareiro" },
    { id: "tray", en: "tray", pt: "bandeja" },
  ],
  corners(-20, -20, 380, 240, 0, 240),
  ({ box, cyl, ring, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 370, d: 230, r: 20 })];
    out.push(part("tray", m("tray", box(0, 0, 360, 220, 0, 10, 2, 16)), ring(180, 110, 0.1, 10, "faint")));
    out.push(part("thermos", m("thermos", cyl(80, 70, 36, 10, 150, {}, 32, 2)), m("thermosTop", cyl(80, 70, 30, 160, 26, {}, 28, 1.5), cyl(80, 70, 14, 186, 14, {}, 18, 1)), ring(80, 70, 36.4, 60, "faint"), ring(80, 70, 36.4, 120, "faint")));
    out.push(part("sugar", m("sugar", cyl(250, 60, 30, 10, 44, {}, 32, 1.5), cyl(250, 60, 20, 54, 8, {}, 24, 1)), m("metal", cyl(250, 60, 4, 62, 8, {}, 10))));
    out.push(part("saucer", m("plate", cyl(190, 160, 50, 10, 6, {}, 36, 1))));
    out.push(part("cup", m("cupw", cyl(190, 160, 26, 16, 32, {}, 32, 1)), m("coffee", cyl(190, 160, 21, 47.6, 0.6, { crease: "none", flat: true }, 28)), m("cupw", box(214, 152, 16, 10, 24, 14, 2, 4))));
    return out;
  },
);

// ---------------------------------------------------------------- objects that open from a tapped word

prop(
  "bench",
  "bench",
  "o banco amarelo da rodoviária",
  [
    { id: "seat", en: "seat", pt: "assento" },
    { id: "backrest", en: "backrest", pt: "encosto" },
    { id: "legs", en: "legs", pt: "pés" },
  ],
  corners(-20, -20, 460, 160, 0, 160),
  ({ box, dots, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 440, d: 140, r: 10 })];
    out.push(part("legs", ...[[20, 10], [400, 10], [20, 110], [400, 110]].map(([x, y]) => m("metal", box(x, y, 16, 16, 0, 56, 1)))));
    out.push(part("backrest", m("metal", box(20, 6, 8, 8, 56, 92, 0.6), box(412, 6, 8, 8, 56, 92, 0.6)), m("bench", box(10, 0, 420, 12, 96, 26, 1.5, 4), box(10, 0, 420, 12, 126, 26, 1.5, 4))));
    out.push(part("seat", m("bench", box(10, 14, 420, 36, 56, 10, 1.5, 4), box(10, 54, 420, 36, 56, 10, 1.5, 4), box(10, 94, 420, 36, 56, 10, 1.5, 4)), dots([[30, 130.5, 61], [410, 130.5, 61]], 1.4)));
    return out;
  },
);

prop(
  "cart",
  "baggage cart",
  "o carrinho azul de bagagem",
  [
    { id: "handle", en: "handle", pt: "alça" },
    { id: "platform", en: "platform", pt: "base" },
    { id: "wheels", en: "wheels", pt: "rodas" },
    { id: "bag", en: "bag", pt: "mala" },
  ],
  corners(-20, -20, 330, 200, 0, 220),
  ({ box, cyl, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 320, d: 180, r: 14 })];
    out.push(part("wheels", ...[[30, 20], [270, 20], [30, 160], [270, 160]].map(([x, y]) => m("rubber", cyl(x, y, 16, 0, 14, {}, 20)))));
    out.push(part("platform", m("cartBlue", box(0, 0, 300, 180, 14, 14, 2, 8))));
    out.push(part("handle", m("cartBlue", box(0, 10, 14, 14, 28, 180, 1), box(0, 156, 14, 14, 28, 180, 1), box(0, 10, 14, 160, 196, 14, 1.5, 6))));
    out.push(part("bag", m("shell", box(90, 30, 150, 100, 28, 70, 3, 14)), m("grip", box(140, 70, 50, 12, 98, 10, 1.5, 5)), m("patch", box(200, 130, 30, 2, 60, 24, 0.4))));
    return out;
  },
);

prop(
  "oven",
  "oven",
  "o forno quebrado da cozinha",
  [
    { id: "door", en: "oven door", pt: "porta do forno" },
    { id: "knobs", en: "knobs", pt: "botões" },
    { id: "stove", en: "stove", pt: "fogão" },
    { id: "burners", en: "burners", pt: "bocas" },
  ],
  corners(-20, -20, 240, 230, 0, 260),
  ({ box, cyl, ring, ln, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 230, d: 220, r: 10 }), m("ovenBody", box(0, 0, 220, 210, 0, 210, 3, 6))];
    out.push(part("stove", m("stove", box(0, 0, 220, 210, 210, 0.6, 0, 6))));
    out.push(part("burners", ...[[60, 60], [160, 60], [60, 150], [160, 150]].map(([x, y]) => m("burner", cyl(x, y, 28, 210, 6, {}, 28))), ...[[60, 60], [160, 60], [60, 150], [160, 150]].map(([x, y]) => ring(x, y, 18, 216.2, "mid", 24))));
    out.push(part("door", m("ovenDoor", box(20, 210, 180, 4, 30, 130, 1.5, 4)), m("glassDark", box(40, 214, 140, 1, 60, 70, 0.4)), m("metal", box(50, 214, 120, 6, 170, 6, 1, 3)), ln([30, 214.6, 46], [190, 214.6, 46], "faint")));
    out.push(part("knobs", ...[0, 1, 2, 3].map((i) => m("knob", box(30 + i * 46, 210, 18, 8, 182, 18, 2, 8)))));
    return out;
  },
);

// ---------------------------------------------------------------- episode 4

prop(
  "old-map",
  "old station map",
  "o mapa antigo da estação",
  [
    { id: "route", en: "route", pt: "rota, caminho" },
    { id: "reference", en: "reference number", pt: "número de referência" },
    { id: "smudge", en: "smudged corner", pt: "canto borrado" },
    { id: "page", en: "second page", pt: "segunda página" },
    { id: "lens", en: "magnifying glass", pt: "lupa" },
  ],
  corners(-20, -20, 420, 280, 0, 60),
  ({ box, cyl, ring, poly, dots, halo, m, part }) => {
    const z = 10.6;
    const out = [halo({ x: 0, y: 0, w: 400, d: 260, r: 10 }), m("desk", box(0, 0, 400, 260, 0, 8, 2, 8))];
    out.push(part("page", m("paper2", box(230, 120, 150, 120, 8, 2, 0.3, 2)), poly([[244, 140, z], [330, 140, z]], "faint"), poly([[244, 156, z], [310, 156, z]], "faint"), m("ink", box(340, 200, 24, 18, 10, 0.4))));
    out.push(m("paper", box(30, 24, 240, 170, 8, 2.4, 0.3, 2)));
    out.push(part("route", poly([[60, 60, z + 0.4], [110, 60, z + 0.4], [110, 120, z + 0.4], [190, 120, z + 0.4], [190, 160, z + 0.4], [240, 160, z + 0.4]], "hi"), dots([[60, 60, z + 0.6], [240, 160, z + 0.6]], 3, "hi")));
    out.push(...[[50, 40, 50, 30], [140, 40, 70, 50], [130, 140, 40, 40]].map(([x, y, w, d]) => k.lineSvg(k.onTop([[x, y], [x + w, y], [x + w, y + d], [x, y + d]], z, PROPS_P, true), { tone: "faint" })));
    out.push(part("reference", m("ink", box(200, 34, 50, 16, z - 0.1, 0.4))));
    out.push(part("smudge", m("smudge", cyl(230, 176, 20, z - 0.1, 0.5, { crease: "none", flat: true }, 20))));
    out.push(part("lens", m("brass", cyl(330, 70, 40, 8, 6, {}, 32, 1)), m("glass", cyl(330, 70, 33, 13.6, 0.6, { crease: "none", flat: true }, 28)), ring(330, 70, 33, 14.4, "mid"), m("wood", box(300, 100, 14, 70, 9, 8, 1.5, 6))));
    return out;
  },
);

prop(
  "service-door",
  "service door",
  "a porta de serviço trancada",
  [
    { id: "door", en: "service door", pt: "porta de serviço" },
    { id: "reader", en: "card reader", pt: "leitor de cartão" },
    { id: "card", en: "access card", pt: "cartão de acesso" },
    { id: "sign", en: "sign", pt: "placa" },
    { id: "handle", en: "door handle", pt: "maçaneta" },
  ],
  corners(-20, -20, 300, 120, 0, 300),
  ({ box, dots, halo, m, part }) => {
    const out = [halo({ x: 0, y: 0, w: 280, d: 100, r: 6 }), m("wall", box(0, 0, 280, 20, 0, 290, 1))];
    out.push(part("door", m("door", box(40, 20, 140, 6, 0, 250, 1.5, 2)), m("doorPanel", box(56, 26, 108, 1, 140, 90, 0.5), box(56, 26, 108, 1, 30, 90, 0.5))));
    out.push(part("sign", m("sign", box(70, 26, 80, 2, 236, 22, 0.5, 4))));
    out.push(part("handle", m("metal", box(160, 26, 14, 10, 120, 8, 1, 3))));
    out.push(part("reader", m("reader", box(200, 20, 36, 8, 130, 56, 1.5, 4)), m("led", box(210, 28, 16, 1, 172, 6, 0.4)), dots([[218, 28.6, 150]], 2.6, "hi")));
    out.push(part("card", m("card", box(212, 34, 52, 4, 112, 34, 0.6, 4)), m("stripe", box(212, 38, 52, 0.6, 136, 6, 0))));
    return out;
  },
);

const body = Object.entries(PROPS).map(([id, p]) => `  ${JSON.stringify(id)}: ${JSON.stringify(p)},`).join("\n");
writeFileSync(
  join(ROOT, "src/features/episode/props/props.generated.ts"),
  `// Generated by scripts/props/build.mjs. Do not edit by hand.\nexport type PropPart = { id: string; en: string; pt: string };\nexport type PropFigure = { title: string; pt: string; parts: PropPart[]; svg: string };\n\nexport const PROPS: Record<string, PropFigure> = {\n${body}\n};\n\nexport const PROP_SIZE = { width: ${W}, height: ${H} };\n`,
);
console.log(`props: ${Object.keys(PROPS).length}`);
