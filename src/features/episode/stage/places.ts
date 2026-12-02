import * as THREE from "three";
import type { PlaceId } from "@/domain/episode/types";

/**
 * Each place is a small toy-theatre set: a deck with a visible front lip, a painted back wall,
 * a few solid props, and its own light. Painted details are drawn on canvases at load time.
 */

export type Lighting = {
  background: string;
  sky: string;
  ground: string;
  hemi: number;
  key: string;
  keyIntensity: number;
  fill?: { color: string; intensity: number; position: [number, number, number] };
};

export type BuiltPlace = { group: THREE.Group; lighting: Lighting; voice: THREE.MeshStandardMaterial | null; dispose: () => void };

const WALL_Z = -2.2;
const DECK_FRONT = 3.6;

function canvasTexture(w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, repeat?: [number, number]): THREE.CanvasTexture {
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d");
  if (ctx) draw(ctx);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  if (repeat) {
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(...repeat);
  }
  return tex;
}

function paintText(c: CanvasRenderingContext2D, text: string, x: number, y: number, size: number, color: string, align: CanvasTextAlign = "center") {
  c.font = `${size}px "Lilita One", "Arial Rounded MT Bold", sans-serif`;
  c.textAlign = align;
  c.textBaseline = "middle";
  c.fillStyle = color;
  c.fillText(text, x, y);
}

const tiles = (base: string, line: string) =>
  canvasTexture(256, 256, (c) => {
    c.fillStyle = base;
    c.fillRect(0, 0, 256, 256);
    c.strokeStyle = line;
    c.lineWidth = 6;
    c.strokeRect(0, 0, 256, 256);
    c.fillStyle = "rgba(255,255,255,0.08)";
    c.fillRect(10, 10, 110, 110);
  }, [7, 3.5]);

const planks = () =>
  canvasTexture(512, 256, (c) => {
    const tones = ["#9a6a43", "#8c5e3a", "#a37350", "#94643f"];
    for (let i = 0; i < 8; i++) {
      c.fillStyle = tones[i % tones.length];
      c.fillRect(0, i * 32, 512, 32);
      c.fillStyle = "rgba(40,20,10,0.55)";
      c.fillRect(0, i * 32 + 29, 512, 3);
      c.fillRect(((i * 197) % 400) + 40, i * 32, 3, 32);
    }
  }, [3, 3]);

type Mat = THREE.MeshStandardMaterial;

function mat(color: string, extra: Partial<THREE.MeshStandardMaterialParameters> = {}): Mat {
  return new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0, ...extra });
}

function box(w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number): THREE.Mesh {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function deck(group: THREE.Group, floor: THREE.Texture, lip: string) {
  const depth = DECK_FRONT - WALL_Z;
  const top = new THREE.Mesh(new THREE.PlaneGeometry(14, depth), mat("#ffffff", { map: floor, roughness: 0.6 }));
  top.rotation.x = -Math.PI / 2;
  top.position.set(0, 0, WALL_Z + depth / 2);
  top.receiveShadow = true;
  group.add(top);
  group.add(box(14, 0.36, 0.1, mat(lip), 0, -0.18, DECK_FRONT));
}

function wall(group: THREE.Group, texture: THREE.Texture) {
  const w = new THREE.Mesh(new THREE.PlaneGeometry(14, 6.4), mat("#ffffff", { map: texture, roughness: 0.9 }));
  w.position.set(0, 3.2, WALL_Z);
  w.receiveShadow = true;
  group.add(w);
}

function loudspeaker(group: THREE.Group, x: number, y: number): Mat {
  const glow = mat("#3a4256", { emissive: new THREE.Color("#ffd27a"), emissiveIntensity: 0 });
  group.add(box(0.42, 0.3, 0.2, mat("#2b3142", { roughness: 0.5 }), x, y, WALL_Z + 0.12));
  const grille = new THREE.Mesh(new THREE.CircleGeometry(0.1, 24), glow);
  grille.position.set(x, y, WALL_Z + 0.225);
  group.add(grille);
  group.add(box(0.05, 0.6, 0.05, mat("#2b3142"), x, y + 0.45, WALL_Z + 0.05));
  return glow;
}

function busWall(extra: (c: CanvasRenderingContext2D) => void) {
  return canvasTexture(1400, 640, (c) => {
    c.fillStyle = "#cfe0ea";
    c.fillRect(0, 0, 1400, 640);
    c.fillStyle = "#9fb9cb";
    c.fillRect(0, 530, 1400, 110);
    c.fillStyle = "#7f9db3";
    c.fillRect(0, 522, 1400, 10);
    for (let x = 0; x < 1400; x += 70) {
      c.fillStyle = "rgba(255,255,255,0.18)";
      c.fillRect(x, 536, 2, 104);
    }
    extra(c);
  });
}

function departures(c: CanvasRenderingContext2D, x: number, y: number) {
  c.fillStyle = "#1d2b4a";
  c.beginPath();
  c.roundRect(x, y, 260, 118, 12);
  c.fill();
  paintText(c, "PARTIDAS", x + 16, y + 20, 18, "#ffd84d", "left");
  const rows = [["09:40", "SÃO PAULO", "13"], ["09:55", "CAMPINAS", "07"], ["10:10", "SANTOS", "21"]];
  rows.forEach(([h, city, gate], i) => {
    const ry = y + 50 + i * 24;
    c.font = '15px ui-monospace, "Courier New", monospace';
    c.textAlign = "left";
    c.fillStyle = "#ffcf6a";
    c.fillText(h, x + 20, ry);
    c.fillText(city, x + 80, ry);
    c.fillText(gate, x + 225, ry);
  });
}

function bench(group: THREE.Group, x: number, z: number) {
  const yellow = mat("#f2c230", { roughness: 0.5 });
  const leg = mat("#4b5563");
  group.add(box(1.5, 0.08, 0.45, yellow, x, 0.46, z));
  group.add(box(1.5, 0.4, 0.07, yellow, x, 0.78, z - 0.2));
  for (const dx of [-0.65, 0.65]) group.add(box(0.07, 0.46, 0.4, leg, x + dx, 0.23, z));
}

function suitcase(group: THREE.Group, x: number, z: number, w: number, h: number, patch: boolean, y0 = 0) {
  const shell = mat("#23252b", { roughness: 0.35, metalness: 0.15 });
  group.add(box(w, h, 0.3, shell, x, y0 + h / 2 + 0.02, z));
  group.add(box(w * 0.4, 0.06, 0.06, mat("#4b5563"), x, y0 + h + 0.07, z));
  if (patch) group.add(box(0.18, 0.12, 0.01, mat("#34a853"), x + w * 0.2, y0 + h - 0.14, z + 0.155));
  else group.add(box(0.12, 0.18, 0.01, mat("#f4f4f4"), x - w * 0.25, y0 + h - 0.18, z + 0.155));
}

function cart(group: THREE.Group, x: number, z: number) {
  const blue = mat("#2f6fd6", { roughness: 0.4, metalness: 0.3 });
  group.add(box(1.7, 0.06, 0.7, blue, x, 0.32, z));
  group.add(box(0.06, 0.8, 0.7, blue, x - 0.82, 0.7, z));
  const wheel = mat("#1f2937");
  for (const dx of [-0.65, 0.65]) for (const dz of [-0.25, 0.25]) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.06, 16), wheel);
    w.rotation.x = Math.PI / 2;
    w.position.set(x + dx, 0.12, z + dz);
    w.castShadow = true;
    group.add(w);
  }
  suitcase(group, x - 0.35, z, 0.58, 0.72, false, 0.33);
  suitcase(group, x + 0.35, z, 0.5, 0.62, true, 0.33);
}

const BUILDERS: Record<PlaceId, (g: THREE.Group) => { lighting: Lighting; voice: Mat | null }> = {
  rodoviaria(g) {
    deck(g, tiles("#d7dde3", "#b3bcc6"), "#6b7a8c");
    wall(g, busWall((c) => {
      departures(c, 600, 380);
      c.fillStyle = "#d94a3a";
      c.beginPath();
      c.roundRect(900, 410, 110, 48, 10);
      c.fill();
      paintText(c, "SAÍDA", 955, 435, 24, "#ffffff");
    }));
    bench(g, -2.5, -1.5);
    const voice = loudspeaker(g, 2.3, 2.45);
    return {
      lighting: { background: "#9db8cc", sky: "#e4f1ff", ground: "#8d8070", hemi: 1.6, key: "#fff3e0", keyIntensity: 2.6 },
      voice,
    };
  },
  balcao(g) {
    deck(g, tiles("#d9d3c7", "#b9b0a1"), "#6b5d4c");
    wall(g, canvasTexture(1400, 640, (c) => {
      c.fillStyle = "#d9d4ea";
      c.fillRect(0, 0, 1400, 640);
      c.fillStyle = "#2f5d9e";
      c.beginPath();
      c.roundRect(580, 390, 240, 70, 14);
      c.fill();
      paintText(c, "BAGAGENS", 700, 416, 28, "#ffffff");
      paintText(c, "LUGGAGE", 700, 444, 17, "#cfe0ff");
      c.fillStyle = "#bfb8d6";
      for (let i = 0; i < 6; i++) c.fillRect(140 + i * 210, 470, 120, 60);
    }));
    const wood = mat("#b07a4f", { roughness: 0.55 });
    g.add(box(4.2, 1.05, 0.7, mat("#2f5d9e", { roughness: 0.5 }), 0.4, 0.52, -1.55));
    g.add(box(4.4, 0.08, 0.86, wood, 0.4, 1.08, -1.55));
    const lamp = mat("#fff6d8", { emissive: new THREE.Color("#ffd27a"), emissiveIntensity: 0.15 });
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.3, 24, 1, true), mat("#2b2f3a", { side: THREE.DoubleSide }));
    shade.position.set(0.4, 2.55, -1.5);
    g.add(shade);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), lamp);
    bulb.position.set(0.4, 2.43, -1.5);
    g.add(bulb);
    g.add(box(0.03, 1.6, 0.03, mat("#2b2f3a"), 0.4, 3.5, -1.5));
    suitcase(g, -2.4, -1.75, 0.6, 0.74, false);
    return {
      lighting: { background: "#b7b0cf", sky: "#f3efff", ground: "#8a7a66", hemi: 1.4, key: "#ffefd6", keyIntensity: 2.4, fill: { color: "#ffd9a0", intensity: 5, position: [0.4, 2.3, -1.0] } },
      voice: lamp,
    };
  },
  portao13(g) {
    deck(g, tiles("#d4dbe2", "#aeb8c3"), "#5d6c80");
    wall(g, busWall((c) => {
      c.fillStyle = "#e8f3fb";
      c.fillRect(380, 380, 260, 140);
      c.strokeStyle = "#7f9db3";
      c.lineWidth = 8;
      c.strokeRect(380, 380, 260, 140);
      c.fillRect(506, 380, 8, 140);
      c.fillStyle = "#1d2b4a";
      c.beginPath();
      c.roundRect(790, 370, 150, 150, 16);
      c.fill();
      paintText(c, "PORTÃO", 865, 396, 22, "#ffd84d");
      paintText(c, "13", 865, 466, 76, "#ffffff");
    }));
    cart(g, -2.2, -1.35);
    const voice = loudspeaker(g, 2.6, 2.45);
    return {
      lighting: { background: "#a3c3dd", sky: "#e9f5ff", ground: "#867a6c", hemi: 1.6, key: "#fff6e8", keyIntensity: 2.7 },
      voice,
    };
  },
  estudio(g) {
    deck(g, planks(), "#4a2f1c");
    wall(g, canvasTexture(1400, 640, (c) => {
      c.fillStyle = "#2c3066";
      c.fillRect(0, 0, 1400, 640);
      for (let i = 0; i < 12; i++) for (let j = 0; j < 3; j++) {
        c.fillStyle = (i + j) % 2 ? "#3a3f78" : "#343970";
        c.fillRect(380 + i * 54 - 160, 330 + j * 60, 48, 54);
      }
      c.fillStyle = "#e8413a";
      c.beginPath();
      c.roundRect(600, 260, 200, 56, 12);
      c.fill();
      paintText(c, "NO AR", 700, 289, 34, "#fff6e6");
    }));
    // the mixing desk against the back wall, with a row of lit knobs
    g.add(box(3.2, 0.8, 0.9, mat("#2d2f52"), 0, 0.4, -1.55));
    g.add(box(3.0, 0.08, 0.8, mat("#45487a"), 0, 0.84, -1.55));
    const knob = mat("#ffe9a8", { emissive: new THREE.Color("#ffc44d"), emissiveIntensity: 0.6 });
    for (let i = 0; i < 10; i++) g.add(box(0.06, 0.04, 0.06, knob, -1.3 + i * 0.29, 0.9, -1.4));
    return {
      lighting: { background: "#1d2147", sky: "#c9c3ff", ground: "#3a2a3a", hemi: 1.3, key: "#ffe3c2", keyIntensity: 2.3, fill: { color: "#ff8a6b", intensity: 4, position: [0, 2.6, -1.4] } },
      voice: loudspeaker(g, 2.4, 2.45),
    };
  },
  sala(g) {
    deck(g, tiles("#8a7a66", "#6f6252"), "#4a3f33");
    wall(g, canvasTexture(1400, 640, (c) => {
      c.fillStyle = "#5a5470";
      c.fillRect(0, 0, 1400, 640);
      c.fillStyle = "#4a4560";
      for (let s = 0; s < 3; s++) c.fillRect(250, 330 + s * 70, 900, 8);
      const tones = ["#8c6a46", "#7a5a3a", "#a07850", "#6b5a7a"];
      for (let s = 0; s < 3; s++) for (let i = 0; i < 14; i++) {
        c.fillStyle = tones[(i + s) % 4];
        c.fillRect(262 + i * 62, 290 + s * 70, 52, 40);
      }
    }));
    const crate = mat("#9a6f45", { roughness: 0.8 });
    for (const [x, z, s] of [[-2.6, -1.3, 0.7], [-2.0, -1.5, 0.5], [2.3, -1.4, 0.8], [2.9, -0.9, 0.5]] as const) g.add(box(s, s, s, crate, x, s / 2, z));
    const cable = mat("#23252b", { roughness: 0.5 });
    for (const x of [-1.2, 1.4]) {
      const coil = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.05, 8, 24), cable);
      coil.rotation.x = Math.PI / 2;
      coil.position.set(x, 0.05, -0.6);
      coil.castShadow = true;
      g.add(coil);
    }
    return {
      lighting: { background: "#2b2840", sky: "#d8cfff", ground: "#5a4a3a", hemi: 1.1, key: "#ffd9a8", keyIntensity: 2.0, fill: { color: "#ffd27a", intensity: 3, position: [0, 2.8, 0] } },
      voice: null,
    };
  },
  cozinha(g) {
    deck(g, tiles("#d9cfb8", "#a89a7c"), "#6b5a44");
    wall(g, canvasTexture(1400, 640, (c) => {
      c.fillStyle = "#e8dcc0";
      c.fillRect(0, 0, 1400, 640);
      for (let y = 300; y < 520; y += 34) for (let x = (y / 34) % 2 ? 0 : 34; x < 1400; x += 68) {
        c.fillStyle = "#f4efe2";
        c.fillRect(x + 2, y + 2, 64, 30);
      }
      c.fillStyle = "#7a5233";
      c.fillRect(140, 250, 420, 18);
      c.fillRect(840, 250, 420, 18);
      const jars = ["#d94a3a", "#ffd84d", "#5fd3c4", "#b79cff", "#ff8a6b"];
      for (let i = 0; i < 10; i++) {
        c.fillStyle = jars[i % 5];
        c.fillRect(160 + i * 40 + (i > 4 ? 560 : 0), 200, 28, 50);
      }
      c.fillStyle = "#ffd84d";
      c.beginPath();
      c.roundRect(580, 150, 240, 70, 16);
      c.fill();
      paintText(c, "COZINHA", 700, 186, 30, "#1b1b1b");
    }));
    const counter = mat("#8c6a46", { roughness: 0.7 });
    const top = mat("#cfd4d8", { roughness: 0.35, metalness: 0.2 });
    for (const x of [-2.6, 2.6]) {
      g.add(box(2.2, 0.9, 0.7, counter, x, 0.45, -1.7));
      g.add(box(2.3, 0.06, 0.78, top, x, 0.93, -1.7));
    }
    const iron = mat("#23252b", { roughness: 0.4, metalness: 0.6 });
    const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.24, 0.08, 24), iron);
    pan.position.set(2.4, 1.0, -1.6);
    pan.castShadow = true;
    g.add(pan, box(0.45, 0.04, 0.06, iron, 2.85, 1.02, -1.6));
    const red = mat("#d94a3a", { roughness: 0.4 });
    for (const dx of [0, 0.18, 0.36]) {
      const t = new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 8), red);
      t.position.set(-3.1 + dx, 1.04, -1.6);
      g.add(t);
    }
    g.add(box(0.12, 0.34, 0.12, mat("#ffd84d", { roughness: 0.2 }), -2.2, 1.13, -1.6));
    const lamp = mat("#fff1c4", { emissive: new THREE.Color("#ffc65c"), emissiveIntensity: 1.2 });
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 10), lamp);
    bulb.position.set(0, 3.1, -0.6);
    g.add(bulb);
    return {
      lighting: { background: "#3a2e28", sky: "#fff0d0", ground: "#6b5a44", hemi: 1.2, key: "#ffe2b8", keyIntensity: 2.1, fill: { color: "#ffd27a", intensity: 5, position: [0, 2.9, 0] } },
      voice: lamp,
    };
  },
  biblioteca(g) {
    deck(g, planks(), "#4a2c18");
    wall(g, canvasTexture(1400, 640, (c) => {
      c.fillStyle = "#3b2a3a";
      c.fillRect(0, 0, 1400, 640);
      const tones = ["#8c3a3a", "#2f62b8", "#c9a43a", "#3f6d5a", "#7a4f8a", "#b9814f"];
      for (const x0 of [60, 520, 980]) {
        c.fillStyle = "#5a3a22";
        c.fillRect(x0, 150, 360, 420);
        for (let r = 0; r < 4; r++) {
          c.fillStyle = "#3a2414";
          c.fillRect(x0, 236 + r * 100, 360, 10);
          let x = x0 + 12;
          for (let i = 0; x < x0 + 340; i++) {
            const w = 16 + ((i * 7 + r * 3) % 4) * 6;
            c.fillStyle = tones[(i + r + x0) % tones.length];
            c.fillRect(x, 166 + r * 100 + ((i * 5) % 3) * 4, w, 70 - ((i * 5) % 3) * 4);
            x += w + 3;
          }
        }
      }
      c.fillStyle = "#ffd84d";
      c.beginPath();
      c.roundRect(590, 70, 220, 60, 14);
      c.fill();
      paintText(c, "BIBLIOTECA", 700, 101, 26, "#1b1b1b");
    }));
    const wood = mat("#7a5233", { roughness: 0.7 });
    g.add(box(2.6, 0.08, 1.2, wood, 0, 0.9, -0.9));
    for (const x of [-1.2, 1.2]) g.add(box(0.1, 0.9, 1, wood, x, 0.45, -0.9));
    const paper = mat("#efe3c6", { roughness: 0.9 });
    g.add(box(1.1, 0.01, 0.7, paper, -0.1, 0.95, -0.85));
    const lamp = mat("#fff1c4", { emissive: new THREE.Color("#ffc65c"), emissiveIntensity: 1.3 });
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.2, 20), mat("#2f8f6a"));
    shade.position.set(0, 3.05, -0.4);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), lamp);
    bulb.position.set(0, 2.95, -0.4);
    g.add(shade, bulb);
    return {
      lighting: { background: "#221a2a", sky: "#ffe2b8", ground: "#4a2c18", hemi: 1.0, key: "#ffd9a8", keyIntensity: 1.9, fill: { color: "#ffc65c", intensity: 5, position: [0, 2.9, -0.2] } },
      voice: lamp,
    };
  },
  varanda(g) {
    deck(g, planks(), "#5a3a22");
    wall(g, canvasTexture(1400, 640, (c) => {
      for (let i = 0; i < 14; i++) {
        c.fillStyle = i % 2 ? "#7a4f33" : "#83573a";
        c.fillRect(i * 100, 0, 100, 640);
        c.fillStyle = "rgba(30,15,5,0.5)";
        c.fillRect(i * 100 + 97, 0, 3, 640);
      }
      const sky = c.createLinearGradient(0, 380, 0, 520);
      sky.addColorStop(0, "#3b3f8f");
      sky.addColorStop(0.55, "#e0779a");
      sky.addColorStop(1, "#ffc46b");
      c.fillStyle = sky;
      c.fillRect(390, 380, 230, 140);
      c.strokeStyle = "#4a2c18";
      c.lineWidth = 12;
      c.strokeRect(390, 380, 230, 140);
      c.fillRect(499, 380, 12, 140);
      c.fillStyle = "#ffd84d";
      c.beginPath();
      c.roundRect(720, 400, 270, 70, 16);
      c.fill();
      paintText(c, "ESTAÇÃO VARANDA", 855, 436, 28, "#1b1b1b");
    }));
    const bulbs: Mat[] = [];
    for (let i = 0; i < 11; i++) {
      const x = -3.5 + i * 0.7;
      const y = 2.75 - Math.sin((i / 10) * Math.PI) * 0.25;
      const m = mat("#fff1c4", { emissive: new THREE.Color("#ffc65c"), emissiveIntensity: 1.4 });
      bulbs.push(m);
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), m);
      b.position.set(x, y, WALL_Z + 0.3);
      g.add(b);
    }
    g.add(box(0.9, 0.55, 0.5, mat("#5f8fd0", { roughness: 0.5 }), 2.6, 0.28, -1.6));
    const radio = box(0.5, 0.32, 0.22, mat("#d94a3a", { roughness: 0.4 }), 2.6, 0.72, -1.6);
    g.add(radio);
    return {
      lighting: { background: "#2b2550", sky: "#ffc98a", ground: "#3b2a3a", hemi: 1.2, key: "#ffcf96", keyIntensity: 2.2, fill: { color: "#ffb35c", intensity: 7, position: [0, 2.9, 0.3] } },
      voice: bulbs[5],
    };
  },
};

export function buildPlace(place: PlaceId): BuiltPlace {
  const group = new THREE.Group();
  const { lighting, voice } = BUILDERS[place](group);
  return {
    group,
    lighting,
    voice,
    dispose() {
      group.traverse((o) => {
        const mesh = o as THREE.Mesh;
        if (!mesh.isMesh) return;
        mesh.geometry.dispose();
        for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) {
          for (const v of Object.values(m)) if ((v as THREE.Texture)?.isTexture) (v as THREE.Texture).dispose();
          m.dispose();
        }
      });
    },
  };
}

export const STAGE = { WALL_Z, DECK_FRONT };
