import { afterEach, describe, expect, test } from "bun:test";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { loadConfig } from "../src/config.js";
import { parseGroupUpdate, sanitizeChannelMeta, type TelegramUpdate } from "../src/inbound.js";
import { OffsetStore } from "../src/offset.js";
import { GroupPoller } from "../src/poller.js";
import { GroupMcpServer } from "../src/server.js";

const tempDirs: string[] = [];

function makeTempDir(): string {
  const dir = mkdtempSync(join(tmpdir(), "tg-group-test-"));
  tempDirs.push(dir);
  return dir;
}

afterEach(() => {
  while (tempDirs.length > 0) {
    const dir = tempDirs.pop();
    if (dir) rmSync(dir, { recursive: true, force: true });
  }
});

describe("US-2 AC-2.1: Fail-fast configuration with zero defaults", () => {
  const baseEnv = () => ({
    TELEGRAM_BOT_TOKEN: "123456:TEST_TOKEN",
    TELEGRAM_GROUP_IDS: "-1001234567890",
    TELEGRAM_ALLOWED_SENDER_IDS: "111,222",
    TELEGRAM_ALLOW_BOTS: "true",
    STATE_DIR: makeTempDir(),
    TELEGRAM_API_BASE_URL: "https://api.telegram.org",
  });

  test("loads valid explicit configuration", () => {
    const cfg = loadConfig(baseEnv());
    expect(cfg.botToken).toBe("123456:TEST_TOKEN");
    expect(cfg.groupIds).toEqual([-1001234567890]);
    expect(cfg.allowAllSenders).toBe(false);
    expect(cfg.allowedSenderIds).toEqual([111, 222]);
    expect(cfg.allowBots).toBe(true);
    expect(cfg.apiBaseUrl).toBe("https://api.telegram.org");
    expect(cfg.threadId).toBeUndefined();
  });

  test("supports wildcard sender allowlist and optional thread ID", () => {
    const cfg = loadConfig({
      ...baseEnv(),
      TELEGRAM_ALLOWED_SENDER_IDS: "*",
      TELEGRAM_ALLOW_BOTS: "false",
      TELEGRAM_THREAD_ID: "42",
    });
    expect(cfg.allowAllSenders).toBe(true);
    expect(cfg.allowedSenderIds).toEqual([]);
    expect(cfg.allowBots).toBe(false);
    expect(cfg.threadId).toBe(42);
  });

  for (const key of [
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_GROUP_IDS",
    "TELEGRAM_ALLOWED_SENDER_IDS",
    "TELEGRAM_ALLOW_BOTS",
    "STATE_DIR",
    "TELEGRAM_API_BASE_URL",
  ] as const) {
    test(`throws when required ${key} is missing`, () => {
      const env = baseEnv();
      delete env[key];
      expect(() => loadConfig(env)).toThrow(key);
    });
  }

  test("throws when TELEGRAM_ALLOW_BOTS is not true or false", () => {
    expect(() => loadConfig({ ...baseEnv(), TELEGRAM_ALLOW_BOTS: "yes" })).toThrow("TELEGRAM_ALLOW_BOTS");
  });

  test("server entrypoint exits non-zero with stderr error when required env is missing", async () => {
    const proc = Bun.spawn(["bun", "run", join(import.meta.dir, "..", "server.ts")], {
      env: { PATH: process.env.PATH ?? "" },
      stdout: "pipe",
      stderr: "pipe",
    });
    const exitCode = await proc.exited;
    const stderr = await new Response(proc.stderr).text();
    expect(exitCode).not.toBe(0);
    expect(stderr).toContain("TELEGRAM_BOT_TOKEN");
  });
});

describe("US-1: Inbound group message routing and filtering", () => {
  const mkConfig = (overrides: Record<string, unknown> = {}) => ({
    botToken: "123:ABC",
    groupIds: [-100999],
    allowAllSenders: false,
    allowedSenderIds: [42, 777],
    allowBots: true,
    stateDir: makeTempDir(),
    apiBaseUrl: "https://api.telegram.org",
    ...overrides,
  });

  test("AC-1.1: emits channel notification for allowed bot message with sanitized string meta", () => {
    const update: TelegramUpdate = {
      update_id: 10,
      message: {
        message_id: 501,
        date: 1700000000,
        chat: { id: -100999, type: "supergroup" },
        from: { id: 777, is_bot: true, first_name: "PolecatBot", username: "polecat_bot" },
        message_thread_id: 12,
        text: "[polecat_exit] task aops_123 completed",
      },
    };
    const event = parseGroupUpdate(update, mkConfig());
    expect(event).not.toBeNull();
    expect(event?.content).toBe("[polecat_exit] task aops_123 completed");
    expect(event?.meta).toEqual({
      event: "message",
      chat_id: "-100999",
      message_id: "501",
      sender_id: "777",
      sender_name: "PolecatBot",
      is_bot: "true",
      thread_id: "12",
    });
  });

  test("AC-1.2: drops updates from disallowed chat_id", () => {
    const update: TelegramUpdate = {
      update_id: 11,
      message: {
        message_id: 502,
        date: 1700000000,
        chat: { id: -100888, type: "supergroup" },
        from: { id: 42, is_bot: false, first_name: "User" },
        text: "wrong group",
      },
    };
    expect(parseGroupUpdate(update, mkConfig())).toBeNull();
  });

  test("AC-1.3: drops unlisted sender and drops bot when allowBots is false", () => {
    const unlisted: TelegramUpdate = {
      update_id: 12,
      message: {
        message_id: 503,
        date: 1700000000,
        chat: { id: -100999, type: "supergroup" },
        from: { id: 999, is_bot: false, first_name: "Intruder" },
        text: "unlisted",
      },
    };
    expect(parseGroupUpdate(unlisted, mkConfig())).toBeNull();

    const botMsg: TelegramUpdate = {
      update_id: 13,
      message: {
        message_id: 504,
        date: 1700000000,
        chat: { id: -100999, type: "supergroup" },
        from: { id: 777, is_bot: true, first_name: "PolecatBot" },
        text: "bot event",
      },
    };
    expect(parseGroupUpdate(botMsg, mkConfig({ allowBots: false }))).toBeNull();
    expect(parseGroupUpdate(botMsg, mkConfig({ allowAllSenders: true, allowBots: true }))).not.toBeNull();
  });

  test("AC-1.4: filters by configured threadId when set", () => {
    const cfg = mkConfig({ threadId: 99 });
    const otherThread: TelegramUpdate = {
      update_id: 14,
      message: {
        message_id: 505,
        date: 1700000000,
        chat: { id: -100999, type: "supergroup" },
        from: { id: 42, is_bot: false, first_name: "User" },
        message_thread_id: 12,
        text: "other thread",
      },
    };
    expect(parseGroupUpdate(otherThread, cfg)).toBeNull();

    const matchingThread: TelegramUpdate = {
      ...otherThread,
      update_id: 15,
      message: { ...otherThread.message!, message_thread_id: 99, text: "right thread" },
    };
    const event = parseGroupUpdate(matchingThread, cfg);
    expect(event?.content).toBe("right thread");
    expect(event?.meta.thread_id).toBe("99");
  });

  test("sanitizes metadata keys to [a-zA-Z0-9_] and string values", () => {
    expect(sanitizeChannelMeta({ "bad-key": 123, "1num": true, empty: undefined })).toEqual({
      bad_key: "123",
      _1num: "true",
    });
  });
});

describe("US-2 AC-2.2 & AC-2.3: Offset persistence and fail-fast 409 polling", () => {
  test("AC-2.2: persists and restores update offset in STATE_DIR", () => {
    const dir = makeTempDir();
    const store1 = new OffsetStore(dir);
    expect(store1.getOffset()).toBeUndefined();
    store1.saveOffset(101);

    const store2 = new OffsetStore(dir);
    expect(store2.getOffset()).toBe(101);
  });

  test("AC-2.2: throws when offset.json is corrupt instead of silently resetting offset", () => {
    const dir = makeTempDir();
    writeFileSync(join(dir, "offset.json"), "{corrupt json", "utf-8");
    expect(() => new OffsetStore(dir)).toThrow();
  });

  test("AC-2.3: poller fails fast on 409 Conflict without retrying", async () => {
    let calls = 0;
    const server = Bun.serve({
      port: 0,
      fetch() {
        calls += 1;
        return new Response(JSON.stringify({ ok: false, error_code: 409, description: "Conflict" }), {
          status: 409,
          headers: { "content-type": "application/json" },
        });
      },
    });
    try {
      const cfg = loadConfig({
        TELEGRAM_BOT_TOKEN: "123:ABC",
        TELEGRAM_GROUP_IDS: "-100999",
        TELEGRAM_ALLOWED_SENDER_IDS: "*",
        TELEGRAM_ALLOW_BOTS: "true",
        STATE_DIR: makeTempDir(),
        TELEGRAM_API_BASE_URL: `http://127.0.0.1:${server.port}`,
      });
      const poller = new GroupPoller(cfg, new OffsetStore(cfg.stateDir), () => {});
      await expect(poller.pollOnce()).rejects.toThrow("409");
      expect(calls).toBe(1);
    } finally {
      server.stop(true);
    }
  });
});

describe("US-3: MCP channel initialization and send_group_message tool", () => {
  test("AC-3.1 & AC-3.2: initialize, send_group_message success, and disallowed chat_id rejection", async () => {
    const sentPayloads: Array<Record<string, unknown>> = [];
    const apiServer = Bun.serve({
      port: 0,
      async fetch(req) {
        if (req.url.endsWith("/sendMessage")) {
          const body = (await req.json()) as Record<string, unknown>;
          sentPayloads.push(body);
          return new Response(JSON.stringify({ ok: true, result: { message_id: 888 } }), {
            headers: { "content-type": "application/json" },
          });
        }
        return new Response("not found", { status: 404 });
      },
    });

    try {
      const cfg = loadConfig({
        TELEGRAM_BOT_TOKEN: "123:ABC",
        TELEGRAM_GROUP_IDS: "-100999",
        TELEGRAM_ALLOWED_SENDER_IDS: "*",
        TELEGRAM_ALLOW_BOTS: "true",
        STATE_DIR: makeTempDir(),
        TELEGRAM_API_BASE_URL: `http://127.0.0.1:${apiServer.port}`,
        TELEGRAM_THREAD_ID: "55",
      });
      const emitted: string[] = [];
      const mcp = new GroupMcpServer(cfg, (line) => emitted.push(line));

      const initResp = await mcp.handleMessage({ jsonrpc: "2.0", id: 1, method: "initialize" });
      expect((initResp?.result as Record<string, unknown>)?.capabilities).toEqual({
        tools: {},
        experimental: { "claude/channel": {} },
      });

      const listResp = await mcp.handleMessage({ jsonrpc: "2.0", id: 2, method: "tools/list" });
      const tools = ((listResp?.result as Record<string, unknown>)?.tools as Array<{ name: string }>) || [];
      expect(tools.map((t) => t.name)).toContain("send_group_message");

      const callOk = await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 3,
        method: "tools/call",
        params: { name: "send_group_message", arguments: { text: "hello group" } },
      });
      expect(callOk?.isError).toBeUndefined();
      expect(sentPayloads).toEqual([{ chat_id: -100999, text: "hello group", message_thread_id: 55 }]);

      const callBad = await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 4,
        method: "tools/call",
        params: { name: "send_group_message", arguments: { chat_id: -100111, text: "nope" } },
      });
      expect((callBad?.result as Record<string, unknown> | undefined)?.isError).toBe(true);
      expect(callBad?.isError).toBeUndefined();
      expect(sentPayloads).toHaveLength(1);

      mcp.emitChannelNotification("event payload", { event: "message", chat_id: "-100999" });
      expect(emitted).toHaveLength(1);
      const frame = JSON.parse(emitted[0]!);
      expect(frame.method).toBe("notifications/claude/channel");
      expect(frame.params.content).toBe("event payload");
    } finally {
      apiServer.stop(true);
    }
  });
});
