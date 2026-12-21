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

  test("returns verdict trace and summary from a wrapped PASS result payload", async () => {
    const service = mockService(() =>
      Response.json({
        result: {
          verdict: "PASS",
          id: "v-2",
          summary: "Core claim matches primary build output.",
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
      verdict: "PASS",
      verdict_id: "v-2",
      reasons: ["Source confirms exit code 0."],
      summary: "Core claim matches primary build output.",
    });
    expect(sent).toContain("sendRichMessage");
  });

  test("fails closed and does not send on an unrecognised verdict", async () => {
    const service = mockService(() =>
      Response.json({
        verdict: "UNKNOWN",
        summary: "Unrecognised status.",
      })
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("did the build pass?", {});
    const out = await sendRichMessage(mcp, "The build passed.");

    expect(out.isError).toBe(true);
    expect(out.text).toContain("no recognised verdict");
    expect(sent).not.toContain("sendRichMessage");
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

  test("uses the replied-to inbound prompt even when newer messages arrive in the same and another thread", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS", verdict_id: "v-10" }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const dispatchAsk = "Rename this thread to dispatch and post dispatch reports here.";
    mcp.emitChannelNotification(dispatchAsk, { chat_id: "1111111111", message_thread_id: "500", message_id: "100" });
    mcp.emitChannelNotification("Why were backticks not used for that identifier?", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "105",
    });
    mcp.emitChannelNotification("List every delayed review item from yesterday.", {
      chat_id: "1111111111",
      message_thread_id: "600",
      message_id: "110",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Dispatched worker for the formatting fix.",
      message_thread_id: 500,
      reply_to: 100,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body).toEqual({
      ask: dispatchAsk,
      claims: "Dispatched worker for the formatting fix.",
    });
    expect(sent).toContain("sendRichMessage");
  });

  test("persists inbound prompt lookup for reply_to across a plugin restart", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS", verdict_id: "v-11" }));
    const first = makeServer({ HEARSAY_URL: service.url });
    const originalAsk = "Send the weekly build summary once the run finishes.";
    first.mcp.emitChannelNotification(originalAsk, {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "200",
    });

    const restarted = makeServer({ HEARSAY_URL: service.url }, first.dir);
    const out = await sendRichMessage(restarted.mcp, {
      markdown: "Weekly build summary: green.",
      message_thread_id: 500,
      reply_to: 200,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.ask).toBe(originalAsk);
    expect(restarted.sent).toContain("sendRichMessage");
  });

  test("uses the target thread's latest inbound prompt when reply_to is unset", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Thread alpha ask.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "300",
    });
    mcp.emitChannelNotification("Thread beta ask.", {
      chat_id: "1111111111",
      message_thread_id: "600",
      message_id: "301",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Answer for thread alpha.",
      message_thread_id: 500,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.ask).toBe("Thread alpha ask.");
  });

  test("falls back to latest inbound prompt in chat when target thread has no recorded prompts", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Latest chat-wide ask.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "310",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Posting into a newly created thread.",
      message_thread_id: 900,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.ask).toBe("Latest chat-wide ask.");
  });

  test("uses explicit ask when reply_to is unset", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Unrelated latest message.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "400",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Here is a table formatting example.",
      ask: "Demonstrate table formatting.",
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.ask).toBe("Demonstrate table formatting.");
  });

  test("uses explicit ask when reply_to is not in the recorded inbound prompts", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Unrelated latest message.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "401",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Follow-up clarification.",
      reply_to: 9999,
      ask: "Clarify the earlier bot message.",
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.ask).toBe("Clarify the earlier bot message.");
  });

  test("prefers recorded reply_to prompt over explicit ask when both are provided", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Recorded prompt for message 410.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "410",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Answering message 410.",
      reply_to: 410,
      ask: "Caller-supplied fallback ask.",
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.ask).toBe("Recorded prompt for message 410.");
  });

  test("proactive mode still runs the claim check against the standing instruction and sends on PASS", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS", verdict_id: "v-proactive" }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Unrelated later question in the same thread.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "500",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Dispatch report: worker finished the documentation update.",
      message_thread_id: 500,
      proactive: true,
      ask: "Post all task dispatches in the dispatch thread.",
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body).toEqual({
      ask: "Proactive message (no inbound ask; standing instruction): Post all task dispatches in the dispatch thread.",
      claims: "Dispatch report: worker finished the documentation update.",
    });
    expect(sent).toContain("sendRichMessage");
  });

  test("proactive mode refuses to send when the claim check returns FAIL", async () => {
    const service = mockService(() => Response.json({ verdict: "FAIL", reasons: ["Missing source."] }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const out = await sendRichMessage(mcp, {
      markdown: "Unverified proactive claim.",
      proactive: true,
      ask: "Post all task dispatches in the dispatch thread.",
    });

    expect(out.isError).toBe(true);
    expect(out.text).toContain("FAIL");
    expect(sent).not.toContain("sendRichMessage");
  });

  test("proactive mode fails closed without a non-empty ask", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    const omitted = await sendRichMessage(mcp, { markdown: "Proactive report.", proactive: true });
    const blank = await sendRichMessage(mcp, { markdown: "Proactive report.", proactive: true, ask: "   " });

    expect(omitted.isError).toBe(true);
    expect(omitted.text).toContain("requires a non-empty ask");
    expect(blank.isError).toBe(true);
    expect(blank.text).toContain("requires a non-empty ask");
    expect(service.requests).toHaveLength(0);
    expect(sent).not.toContain("sendRichMessage");
  });

  test("system notices do not overwrite the recorded inbound prompt", async () => {
    const service = mockService(() => Response.json({ verdict: "PASS" }));
    const { mcp } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Actual user request.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "600",
    });
    mcp.emitChannelNotification("Question delivery failed: timeout", {
      event: "question_delivery_failed",
      chat_id: "1111111111",
      message_thread_id: "500",
    });

    const out = await sendRichMessage(mcp, {
      markdown: "Answering the user request.",
      message_thread_id: 500,
    });

    expect(out.isError).toBe(false);
    expect(service.requests).toHaveLength(1);
    expect(service.requests[0].body.ask).toBe("Actual user request.");
  });

  test("tools/list advertises ask and proactive parameters and precedence on send_rich_message", async () => {
    const { mcp } = makeServer({});
    const res = await mcp.handleMessage({ jsonrpc: "2.0", id: 2, method: "tools/list" });
    const tools = ((res?.result as any)?.tools ?? []) as Array<any>;
    const sendTool = tools.find((t) => t.name === "send_rich_message");

    expect(sendTool).toBeDefined();
    expect(sendTool.inputSchema.properties.ask).toBeDefined();
    expect(sendTool.inputSchema.properties.proactive).toBeDefined();
    expect(sendTool.description).toContain("reply_to");
    expect(sendTool.description).toContain("proactive");
    expect(sendTool.description).toContain("ask");
  });

  test("includes collapsed markdown details section in claim-check claims without stripping angle-bracket URLs or inequalities", async () => {
    const collapsedEvidence = "CI run exit code 0 (0 < 1 failure) at <https://ci.example.test/run/42>.";
    const service = mockService((body) =>
      String(body.claims).includes("CI run exit code 0")
        ? Response.json({ verdict: "PASS", verdict_id: "v-md-details" })
        : Response.json({ verdict: "REVISE", findings: ["Missing evidence for build result."] }),
    );
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Did the build pass?", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "700",
    });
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
    const service = mockService(() => Response.json({ verdict: "PASS", verdict_id: "v-html-details" }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Did the migration succeed?", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "701",
    });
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
    const service = mockService(() => Response.json({ verdict: "PASS", verdict_id: "v-blocks-details" }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Summarize the check results.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "702",
    });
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
    const service = mockService(() => Response.json({ verdict: "PASS", verdict_id: "v-strip-transient" }));
    const { mcp, sent } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Report status.", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "703",
    });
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
    const service = mockService(() => Response.json({ verdict: "PASS", verdict_id: "v-turn-log" }));
    const { mcp, store } = makeServer({ HEARSAY_URL: service.url });

    mcp.emitChannelNotification("Did tests pass?", {
      chat_id: "1111111111",
      message_thread_id: "500",
      message_id: "704",
    });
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
