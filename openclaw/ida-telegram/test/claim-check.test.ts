import { afterEach, describe, expect, test } from "bun:test";
import { mkdtempSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { loadConfig } from "../src/config.js";
import { PluginStore } from "../src/store.js";
import { QuestionBroker } from "../src/telegram/questions.js";
import { PermissionRelay } from "../src/mcp/permissions.js";
import { TelegramBotClient } from "../src/telegram/bot.js";
import { StdioMcpServer } from "../src/mcp/server.js";

/**
 * Pre-send claim check on send_rich_message, exercised end to end through the
 * MCP server against a local mock of the claim-checking service. No request
 * leaves this machine: the service is a Bun.serve listener on a free port and
 * the Telegram API call is stubbed on the bot client.
 */
describe("send_rich_message pre-send claim check", () => {
  const cleanups: Array<() => void> = [];

  afterEach(() => {
    while (cleanups.length > 0) cleanups.pop()!();
  });

  function mockService(respond: (body: any) => Response) {
    const requests: Array<{ path: string; body: any }> = [];
    const server = Bun.serve({
      port: 0,
      hostname: "127.0.0.1",
      async fetch(req) {
        const body = await req.json();
        requests.push({ path: new URL(req.url).pathname, body });
        return respond(body);
      },
    });
    const stop = () => server.stop(true);
    cleanups.push(stop);
    return { url: `http://127.0.0.1:${server.port}`, requests, stop };
  }

  function makeServer(env: Record<string, string>) {
    const dir = mkdtempSync(join(tmpdir(), "ida-claim-check-"));
    cleanups.push(() => rmSync(dir, { recursive: true, force: true }));
    const config = loadConfig({
      TELEGRAM_BOT_TOKEN: "mock-token",
      IDA_TELEGRAM_ROLE: "primary",
      ALLOWED_USER_IDS: "1111111111",
      STATE_DIR: dir,
      MINI_APP_URL: "https://dash.example.test",
      VOICE_REPLIES: "off",
      ...env,
    });
    const store = new PluginStore(config.stateDir);
    const broker = new QuestionBroker(config.stateDir);
    const permRelay = new PermissionRelay(config.stateDir);
    const bot = new TelegramBotClient(config, broker, permRelay, () => {}, store);
    const sent: string[] = [];
    (bot as any).callApi = async (method: string) => {
      sent.push(method);
      return { ok: true, result: { message_id: 123 } };
    };
    const mcp = new StdioMcpServer(config, store, broker, bot, permRelay);
    return { mcp, store, sent };
  }

  async function sendRichMessage(mcp: StdioMcpServer, markdown: string) {
    const res = await mcp.handleMessage({
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: { name: "send_rich_message", arguments: { markdown } },
    });
    const result = res?.result as any;
    return { isError: result?.isError === true, text: String(result?.content?.[0]?.text ?? "") };
  }

  const longPrompt = "Please check whether the build passed. ".repeat(40).trim();

  test("posts the full inbound prompt as ask and sends when the verdict is PASS", async () => {
    const service = mockService(() =>
      Response.json({
        verdict: "PASS",
        verdict_id: "v-1",
        reasons: ["All claims cite primary build output."],
      })
    );
    const { mcp, store, sent } = makeServer({ HEARSAY_URL: `${service.url}/` });

    mcp.emitChannelNotification(longPrompt, {});
    const out = await sendRichMessage(mcp, "The build passed.");

    expect(longPrompt.length).toBeGreaterThan(240);
    expect(store.getRecentTurns(1)[0].text.length).toBeLessThanOrEqual(240);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].path).toBe("/adjudicate");
    expect(service.requests[0].body).toEqual({
      ask: longPrompt,
      claims: "The build passed.",
    });
    const payload = JSON.parse(out.text);
    expect(payload.success).toBe(true);
    expect(payload.claim_check).toEqual({
      verdict: "PASS",
      verdict_id: "v-1",
      reasons: ["All claims cite primary build output."],
    });
    expect(sent).toContain("sendRichMessage");
  });

  test("returns verdict trace and summary when the verdict is AMENDED", async () => {
    const service = mockService(() =>
      Response.json({
        result: {
          verdict: "AMENDED",
          id: "v-2",
          summary: "Trimmed unsupported adjective; core claim stands.",
          findings: [{ reason: "Source confirms exit code 0." }],
        },
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("did the build pass?", {});
    const out = await sendRichMessage(mcp, "The build passed.");

    const payload = JSON.parse(out.text);
    expect(payload.success).toBe(true);
    expect(payload.claim_check).toEqual({
      verdict: "AMENDED",
      verdict_id: "v-2",
      reasons: ["Source confirms exit code 0."],
      summary: "Trimmed unsupported adjective; core claim stands.",
    });
    expect(sent).toContain("sendRichMessage");
  });

  test("does not send when the verdict is REVISE and returns the service's reasons", async () => {
    const service = mockService(() =>
      Response.json({ verdict: "REVISE", findings: ["No source is given for the build result."] })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("did the build pass?", {});
    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("REVISE");
    expect(out.text).toContain("No source is given for the build result.");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("makes no request and sends normally when HEARSAY_URL is unset", async () => {
    const service = mockService(() => Response.json({ verdict: "FAIL" }));
    const { mcp, sent } = makeServer({});

    mcp.emitChannelNotification("did the build pass?", {});
    const out = await sendRichMessage(mcp, "The build passed.");

    expect(service.requests).toHaveLength(0);
    expect(JSON.parse(out.text).success).toBe(true);
    expect(sent).toContain("sendRichMessage");
  });

  test("surfaces an HTTP error from the service and does not send", async () => {
    const service = mockService(() => new Response("upstream exploded", { status: 503 }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("did the build pass?", {});
    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("HTTP 503");
    expect(out.text).toContain("upstream exploded");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("surfaces an unreachable service and does not send", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });
    service.stop(); // the port now refuses connections

    mcp.emitChannelNotification("did the build pass?", {});
    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text.trim().length).toBeGreaterThan(0);
    expect(sent).not.toContain("sendRichMessage");
  });

  test("treats a response with no verdict as a failure and does not send", async () => {
    const service = mockService(() => Response.json({ ok: true }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("no recognised verdict");
    expect(sent).not.toContain("sendRichMessage");
  });
});
