import { newData, type AppData } from "./model";

const DB = "hhsl-salary-tracker";
const STORE = "kv";
const KEY = "app-data";
const TEMPLATE_KEY = "timesheet-template";
const LS_KEY = "hhsl-salary-tracker:data";

function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function idbGet(key: string = KEY): Promise<unknown> {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const req = db.transaction(STORE).objectStore(STORE).get(key);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function idbSet(value: unknown, key: string = KEY): Promise<void> {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, "readwrite");
    tx.objectStore(STORE).put(value, key);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
    // A full phone aborts the save (QuotaExceededError) instead of raising an error: that must count as a failed save too.
    tx.onabort = () => reject(tx.error ?? new Error("The save was cancelled"));
  });
}

const HAD_KEY = "had-data";
const LS_HAD = "hhsl-salary-tracker:had-data";

/** True when there is anything worth keeping: a name, a site with rates, or a logged day. */
export function hasContent(d: AppData): boolean {
  return !!d.userName || d.entries.length > 0 || d.history.sites.some((v) => Object.keys(v.value).length > 0);
}

/** Remember that this phone has held data, so an app that later opens empty can say so instead of looking brand new. */
export async function markHadData(): Promise<void> {
  const at = new Date().toISOString();
  try { if (!localStorage.getItem(LS_HAD)) localStorage.setItem(LS_HAD, at); } catch { /* ignore */ }
  try { await idbSet(at, HAD_KEY); } catch { /* ignore */ }
}

/** Called when the person erases everything on purpose, so an empty app after that is not reported as lost data. */
export async function clearHadData(): Promise<void> {
  try { localStorage.removeItem(LS_HAD); } catch { /* ignore */ }
  try { await idbSet(null, HAD_KEY); } catch { /* ignore */ }
}

async function hadData(): Promise<boolean> {
  try { if (localStorage.getItem(LS_HAD)) return true; } catch { /* ignore */ }
  try { return !!(await idbGet(HAD_KEY)); } catch { return false; }
}

/**
 * ok: the saved data was read, or this is a first start. cleared: nothing is stored but this phone is known to have held data
 * (something removed it). failed: the storage could not be read at all on a phone that held data, so nothing may be saved over it.
 */
export interface LoadResult { data: AppData; state: "ok" | "cleared" | "failed" }

export async function loadStored(): Promise<LoadResult> {
  let readable = true;
  try {
    const stored = await idbGet();
    if (stored) return { data: stored as AppData, state: "ok" };
  } catch {
    readable = false;
  }
  try {
    const raw = localStorage.getItem(LS_KEY);
    if (raw) return { data: JSON.parse(raw) as AppData, state: "ok" };
  } catch {
    /* ignore */
  }
  const had = await hadData();
  // Not readable and data is known to exist: do not start blank, because the first change would save over it.
  if (!readable && had) return { data: newData(), state: "failed" };
  return { data: newData(), state: had && readable ? "cleared" : "ok" };
}

export async function loadData(): Promise<AppData> {
  return (await loadStored()).data;
}

/** Saves the data. Returns false when the phone could not keep it (for example when it is nearly full). */
export async function saveData(data: AppData): Promise<boolean> {
  let ok = false;
  try {
    await idbSet(data);
    ok = true;
  } catch {
    /* fall back */
  }
  if (!ok) {
    try {
      localStorage.setItem(LS_KEY, JSON.stringify(data));
      ok = true;
    } catch {
      /* storage unavailable (private mode / full) */
    }
  }
  if (ok && hasContent(data)) void markHadData();
  return ok;
}

/** Ask the browser not to evict our data under storage pressure. */
export async function requestPersistence(): Promise<boolean> {
  try {
    if (navigator.storage?.persisted && (await navigator.storage.persisted())) return true;
    return (await navigator.storage?.persist?.()) ?? false;
  } catch {
    return false;
  }
}

/** The company's blank time sheet, kept only on this phone and not part of backups. */
export interface StoredTemplate {
  name: string;
  bytes: ArrayBuffer;
}

export async function loadTemplate(): Promise<StoredTemplate | null> {
  try {
    return ((await idbGet(TEMPLATE_KEY)) as StoredTemplate | undefined) ?? null;
  } catch {
    return null;
  }
}

export async function saveTemplate(t: StoredTemplate): Promise<boolean> {
  try {
    await idbSet(t, TEMPLATE_KEY);
    return true;
  } catch {
    return false;
  }
}

export async function clearTemplate(): Promise<void> {
  try {
    await idbSet(null, TEMPLATE_KEY);
  } catch {
    /* nothing stored */
  }
}
