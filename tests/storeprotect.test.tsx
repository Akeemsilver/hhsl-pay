// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { newData } from "../src/model";

const stored = vi.hoisted(() => ({ state: "ok" as "ok" | "failed" | "cleared", saveOk: true, saves: 0 }));
vi.mock("../src/storage", async () => {
  const real = await vi.importActual<typeof import("../src/storage")>("../src/storage");
  return {
    ...real,
    loadStored: async () => ({ data: { ...newData(), userName: "Test Person" }, state: stored.state }),
    saveData: async () => { stored.saves++; return stored.saveOk; },
    markHadData: async () => {},
    requestPersistence: async () => false,
  };
});
import { StoreProvider, useStore } from "../src/store";

afterEach(() => { cleanup(); stored.state = "ok"; stored.saveOk = true; stored.saves = 0; });

function Probe() {
  const { data, update, cleared } = useStore();
  return <div><span>{data.userName}{cleared ? " cleared" : ""}</span><button onClick={() => update((d) => ({ ...d, userName: "Changed" }))}>edit</button></div>;
}

describe("the store protects saved data", () => {
  it("shows a message and no app when the data cannot be read, and saves nothing", async () => {
    stored.state = "failed";
    render(<StoreProvider><Probe /></StoreProvider>);
    expect(await screen.findByText("Could not read your data")).toBeTruthy();
    expect(screen.queryByText("edit")).toBeNull();
    expect(stored.saves).toBe(0);
  });

  it("Try again reads the data again and opens the app", async () => {
    stored.state = "failed";
    render(<StoreProvider><Probe /></StoreProvider>);
    await screen.findByText("Could not read your data");
    stored.state = "ok";
    await act(async () => { fireEvent.click(screen.getByText("Try again")); });
    expect(await screen.findByText("Test Person")).toBeTruthy();
  });

  it("warns when a change could not be saved, and the warning can be dismissed", async () => {
    stored.saveOk = false;
    render(<StoreProvider><Probe /></StoreProvider>);
    await screen.findByText("Test Person");
    vi.useFakeTimers();
    await act(async () => { fireEvent.click(screen.getByText("edit")); await vi.advanceTimersByTimeAsync(200); });
    vi.useRealTimers();
    expect((await screen.findByRole("alert")).textContent).toContain("could not be saved");
    fireEvent.click(screen.getByText("OK"));
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("passes on that the data was cleared", async () => {
    stored.state = "cleared";
    render(<StoreProvider><Probe /></StoreProvider>);
    expect(await screen.findByText("Test Person cleared")).toBeTruthy();
  });
});
