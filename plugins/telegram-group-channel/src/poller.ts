import type { GroupChannelConfig } from "./config.js";
import { parseGroupUpdate, type GroupChannelEvent, type TelegramUpdate } from "./inbound.js";
import type { OffsetStore } from "./offset.js";

export class PollingConflictError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "PollingConflictError";
  }
}

interface GetUpdatesResponse {
  ok: boolean;
  error_code?: number;
  description?: string;
  result?: TelegramUpdate[];
}

export class GroupPoller {
  private running = false;

  constructor(
    private readonly config: GroupChannelConfig,
    private readonly offsetStore: OffsetStore,
    private readonly onEvent: (event: GroupChannelEvent) => void
  ) {}

  public async pollOnce(): Promise<void> {
    const params = new URLSearchParams({
      timeout: "25",
      allowed_updates: JSON.stringify(["message"]),
    });
    const currentOffset = this.offsetStore.getOffset();
    if (currentOffset !== undefined) {
      params.set("offset", String(currentOffset));
    }

    const url = `${this.config.apiBaseUrl}/bot${this.config.botToken}/getUpdates?${params.toString()}`;
    const res = await fetch(url);
    const body = (await res.json()) as GetUpdatesResponse;

    if (res.status === 409 || body.error_code === 409) {
      throw new PollingConflictError(
        `409 Conflict from Telegram Bot API: ${body.description || "concurrent getUpdates poller on the same bot token"}`
      );
    }

    if (!res.ok || !body.ok) {
      throw new Error(`Telegram getUpdates failed (${res.status}): ${body.description || "unknown error"}`);
    }

    const updates = body.result || [];
    let maxUpdateId: number | undefined;
    for (const update of updates) {
      if (maxUpdateId === undefined || update.update_id > maxUpdateId) {
        maxUpdateId = update.update_id;
      }
      const event = parseGroupUpdate(update, this.config);
      if (event) {
        this.onEvent(event);
      }
    }

    if (maxUpdateId !== undefined) {
      this.offsetStore.saveOffset(maxUpdateId + 1);
    }
  }

  public async startPolling(onFatalError: (err: Error) => void): Promise<void> {
    this.running = true;
    while (this.running) {
      try {
        await this.pollOnce();
      } catch (err) {
        if (err instanceof PollingConflictError) {
          this.running = false;
          onFatalError(err);
          return;
        }
        console.error("[telegram-group-channel] Polling error:", err);
        await new Promise((resolve) => setTimeout(resolve, 2000));
      }
    }
  }

  public stop(): void {
    this.running = false;
  }
}
