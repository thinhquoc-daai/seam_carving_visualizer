/// <reference lib="webworker" />
import { LearningSession } from "./learningSession";
import type { Direction, Raster } from "./core";

type Request =
  | { action: "start"; image: Raster; direction: Direction }
  | { action: "advance"; count: number; byLine?:boolean };

let session: LearningSession | null = null;
self.onmessage = (event: MessageEvent<Request>) => {
  try {
    if (event.data.action === "start") {
      session = new LearningSession(event.data.image, event.data.direction);
      self.postMessage({ action: "ready", batch: session.prepareEnergy() });
    } else {
      if (!session) throw new Error("Phiên học chưa sẵn sàng.");
      self.postMessage({ action: "batch", batch: event.data.byLine?session.advanceLine():session.advance(event.data.count) });
    }
  } catch (error) {
    self.postMessage({ action: "error", error: error instanceof Error ? error.message : String(error) });
  }
};
