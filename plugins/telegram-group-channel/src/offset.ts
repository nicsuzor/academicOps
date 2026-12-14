import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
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
    let contents: string;
    try {
      contents = readFileSync(this.filePath, "utf-8");
    } catch (err) {
      if ((err as NodeJS.ErrnoException)?.code === "ENOENT") {
        return undefined;
      }
      throw err;
    }

    const raw = JSON.parse(contents) as Partial<OffsetPayload>;
    if (typeof raw.offset !== "number" || !Number.isInteger(raw.offset)) {
      throw new Error(`Invalid offset in ${this.filePath}: expected integer`);
    }
    return raw.offset;
  }

  public getOffset(): number | undefined {
    return this.offset;
  }

  public saveOffset(nextOffset: number): void {
    this.offset = nextOffset;
    writeFileSync(this.filePath, JSON.stringify({ offset: nextOffset }), "utf-8");
  }
}
