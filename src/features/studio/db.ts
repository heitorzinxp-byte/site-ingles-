"use client";
/**
 * The studio's storage: IndexedDB in this browser. Uploaded files are kept as blobs with their metadata,
 * next to characters, animation projects and cutscenes. Nothing leaves the device (see docs/estudio-2.5d.md).
 */
import { useCallback, useEffect, useState } from "react";
import { type AssetCategory, type AssetKind, type Cutscene, type Project, kindOf, uid } from "./model";

export type Asset = {
  id: string;
  name: string;
  mime: string;
  kind: AssetKind;
  category: AssetCategory;
  size: number;
  width?: number;
  height?: number;
  character?: string;
  episode?: number;
  scene?: string;
  project?: string;
  /** Set on files the studio made from another (background removed, frame export). The original is never replaced. */
  derivedFrom?: string;
  note?: string;
  createdAt: number;
  blob: Blob;
};

export type CharacterDoc = {
  id: string;
  name: string;
  identity: string;
  style: string;
  palette: string[];
  clothing: string;
  accent: "cyan" | "red" | "neutral";
  /** Built-in characters keep their art in the project; this record only adds notes and extra references. */
  builtIn: boolean;
  mainAsset?: string;
  createdAt: number;
};

type Stores = { assets: Asset; characters: CharacterDoc; projects: Project; cutscenes: Cutscene };
export type StoreName = keyof Stores;

const DB = "estudio-2.5d";
const VERSION = 1;
let opening: Promise<IDBDatabase> | null = null;

function open(): Promise<IDBDatabase> {
  if (typeof indexedDB === "undefined") return Promise.reject(new Error("Este navegador não tem IndexedDB: o estúdio não consegue guardar arquivos aqui."));
  opening ??= new Promise((resolve, reject) => {
    const req = indexedDB.open(DB, VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      for (const name of ["assets", "characters", "projects", "cutscenes"]) if (!db.objectStoreNames.contains(name)) db.createObjectStore(name, { keyPath: "id" });
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => {
      opening = null;
      reject(req.error ?? new Error("Não foi possível abrir o armazenamento do estúdio."));
    };
  });
  return opening;
}

function run<T>(store: StoreName, mode: IDBTransactionMode, fn: (s: IDBObjectStore) => IDBRequest): Promise<T> {
  return open().then(
    (db) =>
      new Promise<T>((resolve, reject) => {
        const tx = db.transaction(store, mode);
        const req = fn(tx.objectStore(store));
        tx.oncomplete = () => resolve(req.result as T);
        tx.onerror = () => reject(tx.error ?? new Error("Falha ao gravar no armazenamento do estúdio."));
      }),
  );
}

export const all = <K extends StoreName>(s: K) => run<Stores[K][]>(s, "readonly", (o) => o.getAll());
export const get = <K extends StoreName>(s: K, id: string) => run<Stores[K] | undefined>(s, "readonly", (o) => o.get(id));
export const put = <K extends StoreName>(s: K, value: Stores[K]) => {
  changed();
  return run<IDBValidKey>(s, "readwrite", (o) => o.put(value));
};
export const del = (s: StoreName, id: string) => {
  changed();
  return run<undefined>(s, "readwrite", (o) => o.delete(id));
};

// pages listen to one event so every list refreshes after a write
const EVENT = "estudio:changed";
function changed() {
  queueMicrotask(() => window.dispatchEvent(new Event(EVENT)));
}

/** All records of a store, newest first, refreshed after any write. */
export function useStore<K extends StoreName>(s: K) {
  const [items, setItems] = useState<Stores[K][] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(() => {
    all(s)
      .then((x) => {
        setItems([...x].sort((a, b) => ("createdAt" in b ? (b.createdAt as number) : 0) - ("createdAt" in a ? (a.createdAt as number) : 0)));
        setError(null);
      })
      .catch((e: Error) => setError(e.message));
  }, [s]);
  useEffect(() => {
    load();
    window.addEventListener(EVENT, load);
    return () => window.removeEventListener(EVENT, load);
  }, [load]);
  return { items, error, loading: items === null && !error };
}

const urls = new Map<string, string>();
/** A blob URL for an asset, made once and reused. */
export function assetUrl(a: Asset): string {
  let u = urls.get(a.id);
  if (!u) {
    u = URL.createObjectURL(a.blob);
    urls.set(a.id, u);
  }
  return u;
}

function imageSize(blob: Blob): Promise<{ width: number; height: number } | null> {
  return new Promise((resolve) => {
    const img = new Image();
    const u = URL.createObjectURL(blob);
    img.onload = () => {
      resolve({ width: img.naturalWidth, height: img.naturalHeight });
      URL.revokeObjectURL(u);
    };
    img.onerror = () => {
      resolve(null);
      URL.revokeObjectURL(u);
    };
    img.src = u;
  });
}

export const MAX_UPLOAD = 200 * 1024 * 1024;

/** Saves uploaded files as new assets. Rejects types the studio cannot use and files over 200 MB. */
export async function saveFiles(files: File[] | FileList, meta: Partial<Asset> & { category: AssetCategory }): Promise<{ saved: Asset[]; rejected: string[] }> {
  const saved: Asset[] = [];
  const rejected: string[] = [];
  for (const f of Array.from(files)) {
    const kind = kindOf(f.name, f.type);
    if (kind === "other") {
      rejected.push(`${f.name}: tipo não suportado`);
      continue;
    }
    if (f.size > MAX_UPLOAD) {
      rejected.push(`${f.name}: maior que 200 MB`);
      continue;
    }
    const size = kind === "image" || kind === "gif" || kind === "svg" ? await imageSize(f) : null;
    const asset: Asset = { id: uid(), name: f.name, mime: f.type || "application/octet-stream", kind, size: f.size, createdAt: Date.now(), blob: f, ...size, ...meta };
    await put("assets", asset);
    saved.push(asset);
  }
  return { saved, rejected };
}

export function download(name: string, blob: Blob) {
  const u = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = u;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 4000);
}
