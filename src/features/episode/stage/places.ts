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
  glow.side = THREE.DoubleSide;
  const horn = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.26, 0.42, 20, 1, true), glow);
  horn.rotation.x = Math.PI / 2;
  horn.position.set(x, y, WALL_Z + 0.25);
  horn.castShadow = true;
  group.add(horn);
  group.add(box(0.08, 0.5, 0.08, mat("#3a4256"), x, y + 0.3, WALL_Z + 0.06));
  return glow;
}

function busWall(extra: (c: CanvasRenderingContext2D) => void) {
  return canvasTexture(1400, 640, (c) => {
    c.fillStyle = "#cfe0ea";
    c.fillRect(0, 0, 1400, 640);
    c.fillStyle = "#9fb9cb";
    c.fillRect(0, 430, 1400, 210);
    c.fillStyle = "#7f9db3";
    c.fillRect(0, 422, 1400, 10);
    for (let x = 0; x < 1400; x += 70) {
      c.fillStyle = "rgba(255,255,255,0.18)";
      c.fillRect(x, 436, 2, 204);
    }
    extra(c);
  });
}

function departures(c: CanvasRenderingContext2D, x: number, y: number) {
  c.fillStyle = "#1d2b4a";
  c.beginPath();
  c.roundRect(x, y, 520, 230, 18);
  c.fill();
  paintText(c, "PARTIDAS", x + 30, y + 36, 34, "#ffd84d", "left");
  const rows = [["09:40", "SÃO PAULO", "13"], ["09:55", "CAMPINAS", "07"], ["10:10", "SANTOS", "21"]];
  rows.forEach(([h, city, gate], i) => {
    const ry = y + 92 + i * 46;
    c.font = '28px ui-monospace, "Courier New", monospace';
    c.textAlign = "left";
    c.fillStyle = "#ffcf6a";
    c.fillText(h, x + 30, ry);
    c.fillText(city, x + 150, ry);
    c.fillText(gate, x + 450, ry);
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
      departures(c, 440, 70);
      c.fillStyle = "#d94a3a";
      c.beginPath();
      c.roundRect(1080, 210, 210, 90, 14);
      c.fill();
      paintText(c, "SAÍDA", 1185, 256, 44, "#ffffff");
    }));
    bench(g, -3.4, -1.4);
    const voice = loudspeaker(g, 3.1, 4.4);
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
      c.roundRect(470, 60, 460, 120, 20);
      c.fill();
      paintText(c, "BAGAGENS", 700, 104, 50, "#ffffff");
      paintText(c, "LUGGAGE", 700, 152, 30, "#cfe0ff");
      c.fillStyle = "#bfb8d6";
      for (let i = 0; i < 5; i++) c.fillRect(120 + i * 250, 300, 150, 110);
    }));
    const wood = mat("#b07a4f", { roughness: 0.55 });
    g.add(box(4.2, 1.05, 0.7, mat("#2f5d9e", { roughness: 0.5 }), 0.4, 0.52, -1.55));
    g.add(box(4.4, 0.08, 0.86, wood, 0.4, 1.08, -1.55));
    const lamp = mat("#fff6d8", { emissive: new THREE.Color("#ffd27a"), emissiveIntensity: 0.15 });
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.3, 24, 1, true), mat("#2b2f3a", { side: THREE.DoubleSide }));
    shade.position.set(0.4, 3.0, -1.5);
    g.add(shade);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), lamp);
    bulb.position.set(0.4, 2.88, -1.5);
    g.add(bulb);
    g.add(box(0.03, 1.2, 0.03, mat("#2b2f3a"), 0.4, 3.75, -1.5));
    suitcase(g, -2.9, -1.6, 0.6, 0.74, false);
    return {
      lighting: { background: "#b7b0cf", sky: "#f3efff", ground: "#8a7a66", hemi: 1.4, key: "#ffefd6", keyIntensity: 2.4, fill: { color: "#ffd9a0", intensity: 6, position: [0.4, 2.7, -1.1] } },
      voice: lamp,
    };
  },
  portao13(g) {
    deck(g, tiles("#d4dbe2", "#aeb8c3"), "#5d6c80");
    wall(g, busWall((c) => {
      c.fillStyle = "#e8f3fb";
      c.fillRect(120, 80, 520, 220);
      c.strokeStyle = "#7f9db3";
      c.lineWidth = 10;
      c.strokeRect(120, 80, 520, 220);
      c.fillRect(375, 80, 10, 220);
      c.fillStyle = "#1d2b4a";
      c.beginPath();
      c.roundRect(820, 70, 300, 260, 24);
      c.fill();
      paintText(c, "PORTÃO", 970, 120, 40, "#ffd84d");
      paintText(c, "13", 970, 230, 150, "#ffffff");
    }));
    cart(g, -2.9, -1.2);
    const voice = loudspeaker(g, 3.4, 4.4);
    return {
      lighting: { background: "#a3c3dd", sky: "#e9f5ff", ground: "#867a6c", hemi: 1.6, key: "#fff6e8", keyIntensity: 2.7 },
      voice,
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
      const sky = c.createLinearGradient(0, 90, 0, 360);
      sky.addColorStop(0, "#3b3f8f");
      sky.addColorStop(0.55, "#e0779a");
      sky.addColorStop(1, "#ffc46b");
      c.fillStyle = sky;
      c.fillRect(170, 90, 420, 270);
      c.strokeStyle = "#4a2c18";
      c.lineWidth = 16;
      c.strokeRect(170, 90, 420, 270);
      c.fillRect(372, 90, 16, 270);
      c.fillStyle = "#ffd84d";
      c.beginPath();
      c.roundRect(800, 120, 440, 130, 22);
      c.fill();
      paintText(c, "ESTAÇÃO VARANDA", 1020, 188, 52, "#1b1b1b");
    }));
    const bulbs: Mat[] = [];
    for (let i = 0; i < 11; i++) {
      const x = -5 + i;
      const y = 4.6 - Math.sin((i / 10) * Math.PI) * 0.45;
      const m = mat("#fff1c4", { emissive: new THREE.Color("#ffc65c"), emissiveIntensity: 1.4 });
      bulbs.push(m);
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), m);
      b.position.set(x, y, WALL_Z + 0.3);
      g.add(b);
    }
    g.add(box(0.9, 0.55, 0.5, mat("#5f8fd0", { roughness: 0.5 }), 3.4, 0.28, -1.5));
    const radio = box(0.5, 0.32, 0.22, mat("#d94a3a", { roughness: 0.4 }), 3.4, 0.72, -1.5);
    g.add(radio);
    return {
      lighting: { background: "#2b2550", sky: "#ffc98a", ground: "#3b2a3a", hemi: 1.2, key: "#ffcf96", keyIntensity: 2.2, fill: { color: "#ffb35c", intensity: 9, position: [0, 3.6, 0.5] } },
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
