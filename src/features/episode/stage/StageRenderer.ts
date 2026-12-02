import * as THREE from "three";
import { SPEAKERS } from "@/content/speakers";
import type { PlaceId, Speaker } from "@/domain/episode/types";
import { buildPlace, type BuiltPlace } from "./places";

/**
 * The toy theatre. Characters are paper cut-outs standing on the deck: lit by the place's light,
 * casting real shadows (alpha-tested depth), stepping forward when they speak, squashing on pose swaps.
 */

type Actor = {
  who: Speaker;
  root: THREE.Group;
  mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshStandardMaterial>;
  blob: THREE.Mesh;
  pose: string;
  x: number;
  phase: number;
  swapAt: number;
  enterAt: number;
};

export type StageView = { place: PlaceId; cast: Speaker[]; poses: Partial<Record<Speaker, string>>; speaker: Speaker | null };

const back = (t: number) => 1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2);

export class StageRenderer {
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(32, 16 / 9, 0.1, 60);
  private hemi = new THREE.HemisphereLight("#ffffff", "#888888", 1.4);
  private key = new THREE.DirectionalLight("#ffffff", 2.5);
  private fill = new THREE.PointLight("#ffffff", 0, 9, 1.6);
  private place: BuiltPlace | null = null;
  private placeId: PlaceId | null = null;
  private actors = new Map<Speaker, Actor>();
  private textures = new Map<string, Promise<THREE.Texture>>();
  private loader = new THREE.TextureLoader();
  private timer = new THREE.Timer();
  private view: StageView | null = null;
  private camX = 0;
  private baseZ = 5;
  private disposed = false;

  constructor(private canvas: HTMLCanvasElement, private reduced: boolean) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.renderer.toneMappingExposure = 1.0;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;

    this.key.position.set(-2.6, 6, 4.6);
    this.key.target.position.set(0.4, 0.6, -1);
    this.key.castShadow = true;
    this.key.shadow.mapSize.set(1024, 1024);
    Object.assign(this.key.shadow.camera, { left: -6, right: 6, top: 5, bottom: -3, near: 1, far: 20 });
    this.key.shadow.bias = -0.0004;
    this.key.shadow.normalBias = 0.02;
    this.scene.add(this.hemi, this.key, this.key.target, this.fill);

    this.timer.connect(document);
    this.resize();
    this.renderer.setAnimationLoop(() => this.frame());
  }

  resize(): void {
    const w = Math.max(1, this.canvas.clientWidth);
    const h = Math.max(1, this.canvas.clientHeight);
    this.renderer.setSize(w, h, false);
    const aspect = w / h;
    this.camera.aspect = aspect;
    // keep about 6 m of stage width in view, also on narrow screens
    this.baseZ = Math.max(5, (aspect < 1 ? 4.2 : 4.9) / (2 * Math.tan(THREE.MathUtils.degToRad(this.camera.fov / 2)) * aspect));
    this.camera.updateProjectionMatrix();
  }

  show(view: StageView): void {
    if (this.disposed) return;
    const prev = this.view;
    this.view = view;
    if (view.place !== this.placeId) this.setPlace(view.place);
    const castChanged = !prev || prev.place !== view.place || prev.cast.join() !== view.cast.join();
    if (castChanged) this.setCast(view.cast);
    for (const who of view.cast) {
      const info = SPEAKERS[who];
      const pose = view.poses[who] ?? info.defaultPose;
      const actor = this.actors.get(who);
      if (actor && actor.pose !== pose) void this.setPose(actor, pose, true);
    }
    const voice = this.place?.voice;
    if (voice) voice.userData.target = view.speaker && !SPEAKERS[view.speaker].art ? 2.4 : (voice.userData.base as number);
  }

  private setPlace(place: PlaceId): void {
    if (this.place) {
      this.scene.remove(this.place.group);
      this.place.dispose();
    }
    const built = buildPlace(place);
    this.place = built;
    this.placeId = place;
    this.scene.add(built.group);
    if (built.voice) built.voice.userData.base = built.voice.emissiveIntensity;
    const l = built.lighting;
    this.scene.background = new THREE.Color(l.background);
    this.scene.fog = new THREE.Fog(l.background, 12, 26);
    this.hemi.color.set(l.sky);
    this.hemi.groundColor.set(l.ground);
    this.hemi.intensity = l.hemi;
    this.key.color.set(l.key);
    this.key.intensity = l.keyIntensity;
    if (l.fill) {
      this.fill.color.set(l.fill.color);
      this.fill.intensity = l.fill.intensity;
      this.fill.position.set(...l.fill.position);
    } else this.fill.intensity = 0;
  }

  private setCast(cast: Speaker[]): void {
    const onStage = cast.filter((w) => SPEAKERS[w].art);
    for (const [who, a] of this.actors) {
      if (!onStage.includes(who)) {
        this.scene.remove(a.root);
        a.mesh.geometry.dispose();
        a.mesh.material.dispose();
        (a.mesh.customDepthMaterial as THREE.Material | undefined)?.dispose();
        this.actors.delete(who);
      }
    }
    const n = onStage.length;
    const gap = Math.min(1.2, 4.4 / Math.max(n, 1));
    const now = this.timer.getElapsed();
    onStage.forEach((who, i) => {
      const x = (i - (n - 1) / 2) * gap;
      let actor = this.actors.get(who);
      if (!actor) {
        actor = this.makeActor(who, now + i * 0.09);
        this.actors.set(who, actor);
        this.scene.add(actor.root);
        void this.setPose(actor, this.view?.poses[who] ?? SPEAKERS[who].defaultPose, false);
      }
      if (actor.enterAt >= now) actor.root.position.x = x;
      actor.x = x;
    });
  }

  private makeActor(who: Speaker, enterAt: number): Actor {
    const material = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0, alphaTest: 0.5, side: THREE.DoubleSide, color: "#ffffff" });
    material.alphaToCoverage = true;
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), material);
    mesh.castShadow = true;
    mesh.visible = false;
    const blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobTexture(), transparent: true, depthWrite: false, opacity: 0.5 }));
    blob.rotation.x = -Math.PI / 2;
    blob.position.y = 0.005;
    const root = new THREE.Group();
    root.add(blob, mesh);
    return { who, root, mesh, blob, pose: "", x: 0, phase: Math.random() * 6, swapAt: -10, enterAt };
  }

  private texture(url: string): Promise<THREE.Texture> {
    let p = this.textures.get(url);
    if (!p) {
      p = this.loader.loadAsync(url).then((t) => {
        t.colorSpace = THREE.SRGBColorSpace;
        t.anisotropy = this.renderer.capabilities.getMaxAnisotropy();
        return t;
      });
      this.textures.set(url, p);
    }
    return p;
  }

  private async setPose(actor: Actor, pose: string, squash: boolean): Promise<void> {
    const info = SPEAKERS[actor.who];
    actor.pose = pose;
    let tex: THREE.Texture;
    try {
      tex = await this.texture(`/characters/${info.art}/${pose}.webp`);
    } catch {
      return;
    }
    if (this.disposed || actor.pose !== pose) return;
    const img = tex.image as { width: number; height: number };
    const h = info.height;
    const w = (h * img.width) / img.height;
    actor.mesh.geometry.dispose();
    actor.mesh.geometry = new THREE.PlaneGeometry(w, h).translate(0, h / 2, 0);
    actor.mesh.material.map = tex;
    actor.mesh.material.needsUpdate = true;
    actor.mesh.customDepthMaterial?.dispose();
    actor.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
    actor.blob.scale.set(w * 0.95, 0.5, 1);
    actor.mesh.visible = true;
    if (squash && !this.reduced) actor.swapAt = this.timer.getElapsed();
  }

  private frame(): void {
    this.timer.update();
    const t = this.timer.getElapsed();
    const dt = Math.min(this.timer.getDelta(), 0.05);
    const k = this.reduced ? 1 : 1 - Math.exp(-dt * 7);
    const speaker = this.view?.speaker ?? null;
    const anyActorSpeaks = speaker !== null && this.actors.has(speaker);

    for (const a of this.actors.values()) {
      const talking = a.who === speaker;
      a.root.position.x += (a.x - a.root.position.x) * k;
      a.root.position.z += ((talking ? 0.35 : 0) - a.root.position.z) * k;
      const bright = !anyActorSpeaks || talking ? 1 : 0.42;
      a.mesh.material.color.lerp(new THREE.Color(bright, bright, bright), k);

      let sx = 1;
      let sy = 1;
      let lift = 0;
      if (!this.reduced) {
        const breathe = Math.sin(t * 1.7 + a.phase) * (talking ? 0.016 : 0.009);
        sy += breathe;
        sx -= breathe * 0.5;
        const p = (t - a.swapAt) / 0.32;
        if (p >= 0 && p < 1) {
          const s = Math.sin(p * Math.PI * 2) * (1 - p) * 0.1;
          sy -= s;
          sx += s * 0.6;
        }
        const e = (t - a.enterAt) / 0.5;
        if (e < 1) lift = e <= 0 ? -1.2 : (back(Math.max(e, 0)) - 1) * 1.2;
        // a talking character bobs on the beat of speech, a little, and leans with it
        if (talking) {
          a.mesh.rotation.z = Math.sin(t * 2.4 + a.phase) * 0.012;
          lift += Math.abs(Math.sin(t * 8.5 + a.phase)) * 0.012;
        }
        else a.mesh.rotation.z *= 0.9;
      }
      a.mesh.scale.set(sx, sy, 1);
      a.mesh.position.y = lift;
      a.mesh.material.opacity = 1;
      a.blob.visible = lift > -0.6;
    }

    const voice = this.place?.voice;
    if (voice) {
      const target = (voice.userData.target as number | undefined) ?? voice.emissiveIntensity;
      voice.emissiveIntensity += (target - voice.emissiveIntensity) * k;
    }

    const target = anyActorSpeaks ? (this.actors.get(speaker!)!.x * 0.18) : 0;
    this.camX += (target - this.camX) * (this.reduced ? 1 : 1 - Math.exp(-dt * 2));
    this.camera.position.set(this.camX, 1.4, this.baseZ);
    this.camera.lookAt(this.camX * 0.6, 1.0, 0);
    this.renderer.render(this.scene, this.camera);
  }

  dispose(): void {
    this.disposed = true;
    this.renderer.setAnimationLoop(null);
    this.timer.dispose();
    this.place?.dispose();
    for (const a of this.actors.values()) {
      a.mesh.geometry.dispose();
      a.mesh.material.dispose();
      (a.blob.material as THREE.Material).dispose();
      a.blob.geometry.dispose();
    }
    for (const p of this.textures.values()) void p.then((t) => t.dispose()).catch(() => {});
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}

let blob: THREE.CanvasTexture | null = null;
function blobTexture(): THREE.CanvasTexture {
  if (blob) return blob;
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const ctx = c.getContext("2d");
  if (ctx) {
    const g = ctx.createRadialGradient(64, 64, 4, 64, 64, 62);
    g.addColorStop(0, "rgba(20,16,30,0.75)");
    g.addColorStop(1, "rgba(20,16,30,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 128, 128);
  }
  blob = new THREE.CanvasTexture(c);
  return blob;
}

/** True when this browser can draw the 3D stage. */
export function hasWebGL(): boolean {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl2") || c.getContext("webgl"));
  } catch {
    return false;
  }
}

