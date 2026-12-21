// @vitest-environment jsdom
import { beforeEach, describe, expect, it, vi } from "vitest";
import { newData } from "../src/model";

// A tiny stand-in for IndexedDB: a map, with switches to make reads or writes fail.
const mem = new Map<string, unknown>();
const fail = { read: false, write: false, abort: false };

function fakeIdb() {
  const open = () => {
    const req: any = {};
    setTimeout(() => {
      if (fail.read) { req.error = new Error("blocked"); req.onerror?.(); return; }
      req.result = {
        createObjectStore: () => {},
        transaction: (_: string, mode?: string) => {
          const tx: any = {};
          tx.objectStore = () => ({
            get: (k: string) => { const r: any = {}; setTimeout(() => { if (fail.read) { r.error = new Error("read"); r.onerror?.(); } else { r.result = mem.get(k); r.onsuccess?.(); } }); return r; },
            put: (v: unknown, k: string) => { setTimeout(() => { if (fail.write) { tx.error = new Error("quota"); tx.onerror?.(); } else if (fail.abort) { tx.error = new Error("quota"); tx.onabort?.(); } else { mem.set(k, v); tx.oncomplete?.(); } }); return {}; },
          });
          void mode;
          return tx;
        },
      };
      req.onsuccess?.();
    });
    return req;
  };
  vi.stubGlobal("indexedDB", { open });
}

beforeEach(() => {
  mem.clear(); localStorage.clear(); fail.read = fail.write = fail.abort = false;
  fakeIdb();
  vi.resetModules();
});

const withData = () => ({ ...newData(), userName: "Test Person" });

describe("saved data is protected", () => {
  it("starts fresh on a first start", async () => {
    const { loadStored } = await import("../src/storage");
    expect((await loadStored()).state).toBe("ok");
  });

  it("reads back what was saved", async () => {
    const { saveData, loadStored } = await import("../src/storage");
    expect(await saveData(withData())).toBe(true);
    const r = await loadStored();
    expect(r.state).toBe("ok");
    expect(r.data.userName).toBe("Test Person");
  });

  it("says the data was cleared when the marker survives but the data is gone", async () => {
    const { saveData, loadStored } = await import("../src/storage");
    await saveData(withData());
    await new Promise((r) => setTimeout(r, 20));
    mem.delete("app-data");
    expect((await loadStored()).state).toBe("cleared");
  });

  it("does not call an empty first start cleared, and an erase on purpose is not reported as lost", async () => {
    const { saveData, loadStored, clearHadData } = await import("../src/storage");
    await saveData(withData());
    await new Promise((r) => setTimeout(r, 20));
    await clearHadData();
    mem.delete("app-data");
    expect((await loadStored()).state).toBe("ok");
  });

  it("refuses to start blank when the storage cannot be read on a phone that held data", async () => {
    const { saveData, loadStored } = await import("../src/storage");
    await saveData(withData());
    await new Promise((r) => setTimeout(r, 20));
    fail.read = true;
    expect((await loadStored()).state).toBe("failed");
  });

  it("still starts when the storage cannot be read on a first start (for example a private tab)", async () => {
    fail.read = true;
    const { loadStored } = await import("../src/storage");
    expect((await loadStored()).state).toBe("ok");
  });

  it("reports a failed save, including a save the phone cancelled because it is full", async () => {
    const { saveData } = await import("../src/storage");
    fail.write = true;
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => { throw new Error("full"); });
    expect(await saveData(withData())).toBe(false);
    fail.write = false; fail.abort = true;
    expect(await saveData(withData())).toBe(false);
    vi.restoreAllMocks();
  });
});
