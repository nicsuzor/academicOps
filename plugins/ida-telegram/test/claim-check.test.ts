import { afterEach, describe, expect, test } from "bun:test";
import { existsSync, mkdtempSync, rmSync } from "node:fs";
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
 * MCP server against a local mock of the claims-only checking service. No
 * request leaves this machine: the service is a Bun.serve listener on a free
 * port and the Telegram API call is stubbed on the bot client.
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

  function makeServer(env: Record<string, string>, existingDir?: string) {
    const dir = existingDir ?? mkdtempSync(join(tmpdir(), "ida-claim-check-"));
    if (!existingDir) {
      cleanups.push(() => rmSync(dir, { recursive: true, force: true }));
    }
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
    (bot as any).callApi = async (method: string, payload?: any) => {
      sent.push(method);
      const threadId = payload?.message_thread_id;
      return {
        ok: true,
        result: {
          message_id: 123,
          ...(threadId !== undefined ? { message_thread_id: threadId } : {}),
        },
      };
    };
    const mcp = new StdioMcpServer(config, store, broker, bot, permRelay);
    return { mcp, store, sent, dir };
  }

  async function sendRichMessage(mcp: StdioMcpServer, argsOrMarkdown: string | Record<string, unknown>) {
    const args = typeof argsOrMarkdown === "string" ? { markdown: argsOrMarkdown } : argsOrMarkdown;
    const res = await mcp.handleMessage({
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: { name: "send_rich_message", arguments: args },
    });
    const result = res?.result as any;
    return { isError: result?.isError === true, text: String(result?.content?.[0]?.text ?? "") };
  }

  test("posts only claims and sends on a clean response with metadata", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-a1b2c3d4",
        clean: true,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_01",
        argdown: "[Build]: Build passed.",
        module_findings: [{ module_id: "logic", status: "COMPLETED", objections_argdown: null }],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: `${service.url}/` });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].path).toBe("/adjudicate");
    expect(service.requests[0].body).toEqual({
      claims: "The build passed.",
    });
    const payload = JSON.parse(out.text);
    expect(payload.success).toBe(true);
    expect(payload.claim_check).toEqual({
      clean: true,
      ref_id: "hearsay-a1b2c3d4",
      exchange_id: "ex_01",
    });
    expect(sent).toContain("sendRichMessage");
  });

  test("sends and returns claim_check metadata from a wrapped JSON-RPC result payload", async () => {
    const service = mockService(() =>
      Response.json({
        result: {
          ref_id: "hearsay-b2c3d4e5",
          clean: true,
          incomplete: false,
          format_valid: true,
          exchange_id: "ex_02",
          argdown: "[Build]: Build passed.",
          module_findings: [],
        },
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(false);
    const payload = JSON.parse(out.text);
    expect(payload.success).toBe(true);
    expect(payload.claim_check).toEqual({
      clean: true,
      ref_id: "hearsay-b2c3d4e5",
      exchange_id: "ex_02",
    });
    expect(sent).toContain("sendRichMessage");
  });

  test("does not send when clean is false and returns ref_id and objections", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-c3d4e5f6",
        clean: false,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_03",
        argdown: "[Build]: Build passed.\n// hearsay objections\n[Unsourced]: No source is given for the build result.",
        module_findings: [
          {
            module_id: "hearsay",
            status: "COMPLETED",
            objections_argdown: "[Unsourced]: No source is given for the build result.",
          },
        ],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("hearsay-c3d4e5f6");
    expect(out.text).toContain("No source is given for the build result.");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("does not send when format_valid is false and surfaces rejection_reason", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: null,
        clean: false,
        incomplete: true,
        format_valid: false,
        exchange_id: "ex_04",
        rejection_reason: "input is whitespace-only",
        argdown: "[Input-Rejected]: The submission was rejected before review ran: input is whitespace-only",
        module_findings: [],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "   ");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("whitespace-only");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("fails closed and does not send when a Stage 2 lens is incomplete", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-d4e5f607",
        clean: false,
        incomplete: true,
        format_valid: true,
        exchange_id: "ex_05",
        argdown: "[Check-Incomplete-logic]: The logic lens could not complete: timeout.",
        module_findings: [
          {
            module_id: "logic",
            status: "TIMEOUT",
            error_detail: "50s exceeded",
            objections_argdown: null,
          },
        ],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("incomplete");
    expect(out.text).toContain("logic");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("fails closed and does not send on Stage 1 failure", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: null,
        clean: false,
        incomplete: true,
        format_valid: true,
        exchange_id: "ex_06",
        argdown: "[Restate-Failed]: provider returned empty response",
        module_findings: [],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("Restate-Failed");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("fails visibly and does not send when HEARSAY_URL is unset", async () => {
    const service = mockService(() => Response.json({ clean: true, incomplete: false }));
    const { mcp, sent } = makeServer({});

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("HEARSAY_URL");
    expect(service.requests).toHaveLength(0);
    expect(sent).not.toContain("sendRichMessage");
  });

  test("surfaces an HTTP error from the service and does not send", async () => {
    const service = mockService(() => new Response("upstream exploded", { status: 503 }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("HTTP 503");
    expect(out.text).toContain("upstream exploded");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("surfaces an unreachable service and does not send", async () => {
    const service = mockService(() => Response.json({ clean: true, incomplete: false }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });
    service.stop();

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text.trim().length).toBeGreaterThan(0);
    expect(sent).not.toContain("sendRichMessage");
  });

  test("fails visibly on a non-JSON response body and does not send", async () => {
    const service = mockService(() => new Response("not-json", { status: 200 }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("non-JSON");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("fails visibly on a malformed response missing clean or incomplete booleans", async () => {
    const service = mockService(() => Response.json({ ok: true }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("unrecognised");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("fails closed when clean is true but module_findings contains objections_argdown", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-e5f60718",
        clean: true,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_07",
        argdown: "[Build]: Build passed.",
        module_findings: [
          {
            module_id: "hearsay",
            status: "COMPLETED",
            objections_argdown: "[Gap]: Claim lacks citation.",
          },
        ],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("Claim lacks citation.");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("fails closed when clean is true but module_findings contains a TIMEOUT lens", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-f6071829",
        clean: true,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_08",
        argdown: "[Build]: Build passed.",
        module_findings: [
          {
            module_id: "logic",
            status: "TIMEOUT",
            error_detail: "deadline exceeded",
            objections_argdown: null,
          },
        ],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("logic");
    expect(out.text).toContain("TIMEOUT");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("tools/list omits obsolete proactive machinery and describes HEARSAY_URL pre-send check", async () => {
    const { mcp } = makeServer({});
    const res = await mcp.handleMessage({ jsonrpc: "2.0", id: 2, method: "tools/list" });
    const tools = ((res?.result as any)?.tools ?? []) as Array<any>;
    const sendTool = tools.find((t) => t.name === "send_rich_message");

    expect(sendTool).toBeDefined();
    expect(sendTool.inputSchema.properties.proactive).toBeUndefined();
    expect(Object.keys(sendTool.inputSchema.properties)).not.toContain("a" + "sk");
    expect(sendTool.description).toContain("HEARSAY_URL");
    expect(sendTool.description).toContain("unset");
  });

  test("emitChannelNotification does not persist inbound_prompts.json", () => {
    const { mcp, dir } = makeServer({});

    mcp.emitChannelNotification("Hello from Telegram.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "100",
    });

    expect(existsSync(join(dir, "inbound_prompts.json"))).toBe(false);
  });

  test("includes collapsed markdown details section in claim-check claims without stripping angle-bracket URLs or inequalities", async () => {
    const collapsedEvidence = "CI run exit code 0 (0 < 1 failure) at <https://ci.example.test/run/42>.";
    const service = mockService((body) =>
      String(body.claims).includes("CI run exit code 0")
        ? Response.json({
            ref_id: "hearsay-11111111",
            clean: true,
            incomplete: false,
            format_valid: true,
            exchange_id: "ex_md",
            argdown: "[Build]: Build passed.",
            module_findings: [],
          })
        : Response.json({
            ref_id: "hearsay-11111112",
            clean: false,
            incomplete: false,
            format_valid: true,
            exchange_id: "ex_md_fail",
            argdown: "// hearsay objections\nMissing evidence for build result.",
            module_findings: [],
          })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, {
      markdown: `Build passed.\n\n<details><summary>Evidence</summary>\n${collapsedEvidence}\n</details>`,
      message_thread_id: 500,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.claims).toContain("Build passed.");
    expect(service.requests[0].body.claims).toContain("Evidence");
    expect(service.requests[0].body.claims).toContain("CI run exit code 0");
    expect(service.requests[0].body.claims).toContain("0 < 1 failure");
    expect(service.requests[0].body.claims).toContain("https://ci.example.test/run/42");
    expect(sent).toContain("sendRichMessage");
  });

  test("includes collapsed html details section in claim-check claims", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-22222222",
        clean: true,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_html",
        argdown: "[Migration]: Succeeded.",
        module_findings: [],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, {
      html: "<p>Migration succeeded.</p><details open><summary>Proof</summary><p>Applied 3 revisions with zero errors.</p></details>",
      message_thread_id: 500,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.claims).toContain("Migration succeeded.");
    expect(service.requests[0].body.claims).toContain("Proof");
    expect(service.requests[0].body.claims).toContain("Applied 3 revisions with zero errors.");
    expect(sent).toContain("sendRichMessage");
  });

  test("includes details block content in claim-check claims while excluding thinking blocks", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-33333333",
        clean: true,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_blocks",
        argdown: "[Checks]: Green.",
        module_findings: [],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, {
      blocks: [
        { type: "thinking", text: "Internal draft reasoning to omit." },
        { type: "paragraph", text: [{ type: "plain", text: "Checks are green." }] },
        {
          type: "details",
          summary: "Command output",
          blocks: [{ type: "paragraph", text: [{ type: "plain", text: "14 passed, 0 failed." }] }],
        },
      ],
      message_thread_id: 500,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.claims).toContain("Checks are green.");
    expect(service.requests[0].body.claims).toContain("Command output");
    expect(service.requests[0].body.claims).toContain("14 passed, 0 failed.");
    expect(service.requests[0].body.claims).not.toContain("Internal draft reasoning to omit.");
    expect(sent).toContain("sendRichMessage");
  });

  test("strips tg-thinking and tg-button-row while keeping details evidence in claim-check claims", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-44444444",
        clean: true,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_strip",
        argdown: "[Status]: Green.",
        module_findings: [],
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, {
      markdown:
        "Status: green.\n\n<tg-thinking>Outer transient thought.</tg-thinking>\n\n<details><summary>Evidence</summary>\n<tg-thinking>Nested transient thought.</tg-thinking>\nVerified exit code 0.\n</details>\n\n<tg-button-row>Open report</tg-button-row>",
      message_thread_id: 500,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.claims).toContain("Status: green.");
    expect(service.requests[0].body.claims).toContain("Verified exit code 0.");
    expect(service.requests[0].body.claims).not.toContain("Outer transient thought.");
    expect(service.requests[0].body.claims).not.toContain("Nested transient thought.");
    expect(service.requests[0].body.claims).not.toContain("Open report");
    expect(sent).toContain("sendRichMessage");
  });

  test("keeps the recorded outbound turn log free of collapsed details evidence", async () => {
    const service = mockService(() =>
      Response.json({
        ref_id: "hearsay-55555555",
        clean: true,
        incomplete: false,
        format_valid: true,
        exchange_id: "ex_turn_log",
        argdown: "[Tests]: Passed.",
        module_findings: [],
      })
    );
    const { mcp, store } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, {
      markdown: "Tests passed.\n\n<details><summary>Logs</summary>\nDetailed log line 9876.\n</details>",
      message_thread_id: 500,
    });

    expect(out.isError).toBe(false);
    const lastTurn = store.getRecentTurns(1)[0];
    expect(lastTurn.direction).toBe("out");
    expect(lastTurn.text).toContain("Tests passed.");
    expect(lastTurn.text).not.toContain("Detailed log line 9876.");
  });
});
