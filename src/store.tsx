import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { hasContent, loadStored, markHadData, requestPersistence, saveData } from "./storage";
import { newData, type AppData } from "./model";

interface Store {
  data: AppData;
  update: (fn: (d: AppData) => AppData) => void;
  replace: (d: AppData) => void;
  persistent: boolean;
  /** Nothing was stored, but this phone is known to have held data: something removed it. */
  cleared: boolean;
}

const Ctx = createContext<Store | null>(null);

export function useStore(): Store {
  const s = useContext(Ctx);
  if (!s) throw new Error("useStore outside provider");
  return s;
}

/** Shown instead of the app when the saved data could not be read, so nothing is saved over it. */
function DataProblem({ onRetry }: { onRetry: () => void }) {
  return (
    <div className="app"><main>
      <div className="welcome">
        <h1>Could not read your data</h1>
        <p className="muted">Your days and settings are still on this phone. Nothing has been changed or deleted. The phone did not let the app open its storage this time.</p>
        <p className="muted">Close the app completely and open it again, or tap Try again. If it keeps happening, restart the phone.</p>
        <button className="primary" onClick={onRetry}>Try again</button>
      </div>
    </main></div>
  );
}

export function StoreProvider({ children }: { children: ReactNode }) {
  const [data, setData] = useState<AppData | null>(null);
  const [failed, setFailed] = useState(false);
  const [cleared, setCleared] = useState(false);
  const [saveFailed, setSaveFailed] = useState(false);
  const [persistent, setPersistent] = useState(false);
  const latest = useRef<AppData | null>(null);
  const timer = useRef<number | undefined>(undefined);

  const load = useCallback(() => {
    setFailed(false);
    void loadStored().then((r) => {
      if (r.state === "failed") { setFailed(true); return; }
      latest.current = r.data;
      setCleared(r.state === "cleared");
      setData(r.data);
      // Phones that already hold data get the marker too, so a later empty start can be told apart from a first start.
      if (hasContent(r.data)) void markHadData();
    });
  }, []);

  useEffect(() => {
    load();
    requestPersistence().then(setPersistent);
  }, [load]);

  const flush = useCallback(() => {
    window.clearTimeout(timer.current);
    if (latest.current) void saveData(latest.current).then((ok) => setSaveFailed(!ok));
  }, []);

  useEffect(() => {
    const onHide = () => document.visibilityState === "hidden" && flush();
    document.addEventListener("visibilitychange", onHide);
    window.addEventListener("pagehide", flush);
    return () => {
      document.removeEventListener("visibilitychange", onHide);
      window.removeEventListener("pagehide", flush);
    };
  }, [flush]);

  const replace = useCallback((d: AppData) => {
    latest.current = d;
    setData(d);
    if (hasContent(d)) setCleared(false);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(flush, 100);
  }, [flush]);

  const update = useCallback((fn: (d: AppData) => AppData) => {
    replace(fn(latest.current ?? newData()));
  }, [replace]);

  if (failed) return <DataProblem onRetry={load} />;
  if (!data) return <div className="loading">Loading…</div>;
  return (
    <Ctx.Provider value={{ data, update, replace, persistent, cleared }}>
      {saveFailed && (
        <div className="save-warning" role="alert">
          <span>Your last change could not be saved. The phone may be nearly full. Free up some space, then make the change again. You can also make a backup in Settings, Backup &amp; restore.</span>
          <button onClick={() => setSaveFailed(false)}>OK</button>
        </div>
      )}
      {children}
    </Ctx.Provider>
  );
}
