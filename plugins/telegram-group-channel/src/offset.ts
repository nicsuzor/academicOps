import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

interface OffsetPayload {
  offset: number;
}

export class OffsetStore {
  private readonly filePath: string;
  private offset: number | undefined;

  constructor(stateDir: string) {
    mkdirSync(stateDir, { recursive: true });
    this.filePath = join(stateDir, "offset.json");
    this.offset = this.load();
  }

  private load(): number | undefined {
    if (!existsSync(this.filePath)) return undefined;
    try {
      const raw = JSON.parse(readFileSync(this.filePath, "utf-8")) as Partial<OffsetPayload>;
      return typeof raw.offset === "number" && Number.isInteger(raw.offset) ? raw.offset : undefined;
    } catch {
      return undefined;
    }
  }

  public getOffset(): number | undefined {
    return this.offset;
  }

  public saveOffset(nextOffset: number): void {
    this.offset = nextOffset;
    writeFileSync(this.filePath, JSON.stringify({ offset: nextOffset }), "utf-8");
  }
}
