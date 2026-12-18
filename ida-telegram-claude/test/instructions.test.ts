import { describe, expect, test } from "bun:test";
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { loadConfig } from "../src/config.js";
import { PermissionRelay } from "../src/mcp/permissions.js";
import { StdioMcpServer } from "../src/mcp/server.js";
import { PluginStore } from "../src/store.js";
import { QuestionBroker } from "../src/telegram/questions.js";

describe("StdioMcpServer instructions and MCP resources", () => {
  test("primary initialize returns instructions/instructions.md and advertises resources capability", async () => {
    const stateDir = mkdtempSync(join(tmpdir(), "tg-inst-primary-"));
    try {
      const config = loadConfig({
        MINI_APP_URL: "https://dash.example.com/miniapp",
        IDA_TELEGRAM_ROLE: "primary",
        STATE_DIR: stateDir,
      });
      const mcp = new StdioMcpServer(
        config,
        new PluginStore(stateDir),
        new QuestionBroker(stateDir),
        null,
        new PermissionRelay(stateDir)
      );
      const resp = (await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 1,
        method: "initialize",
        params: {},
      })) as any;

      const expected = readFileSync(
        join(import.meta.dir, "..", "instructions", "instructions.md"),
        "utf-8"
      ).trim();
      expect(resp.result.capabilities.resources).toEqual({});
      expect(resp.result.instructions).toBe(expected);
    } finally {
      rmSync(stateDir, { recursive: true, force: true });
    }
  });

  test("non-primary initialize omits instructions and returns empty resources list", async () => {
    const stateDir = mkdtempSync(join(tmpdir(), "tg-inst-secondary-"));
    try {
      const config = loadConfig({
        MINI_APP_URL: "https://dash.example.com/miniapp",
        STATE_DIR: stateDir,
      });
      const mcp = new StdioMcpServer(
        config,
        new PluginStore(stateDir),
        new QuestionBroker(stateDir),
        null,
        new PermissionRelay(stateDir)
      );
      const initResp = (await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 1,
        method: "initialize",
        params: {},
      })) as any;
      expect(initResp.result.instructions).toBeUndefined();
      expect(initResp.result.capabilities).toEqual({});

      const listResp = (await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 2,
        method: "resources/list",
      })) as any;
      expect(listResp.result.resources).toEqual([]);
    } finally {
      rmSync(stateDir, { recursive: true, force: true });
    }
  });

  test("resources/list and resources/read serve instructions/**/*.md as telegram:// URIs", async () => {
    const stateDir = mkdtempSync(join(tmpdir(), "tg-inst-res-"));
    const instDir = mkdtempSync(join(tmpdir(), "tg-inst-dir-"));
    try {
      writeFileSync(join(instDir, "instructions.md"), "# Main Instructions\n\nRoot body.\n");
      mkdirSync(join(instDir, "guides"), { recursive: true });
      writeFileSync(
        join(instDir, "guides", "widgets.md"),
        "---\ntitle: Widget Guide\ndescription: How to send widgets\n---\n\nWidget body.\n"
      );

      const config = loadConfig({
        MINI_APP_URL: "https://dash.example.com/miniapp",
        IDA_TELEGRAM_ROLE: "primary",
        STATE_DIR: stateDir,
      });
      const mcp = new StdioMcpServer(
        config,
        new PluginStore(stateDir),
        new QuestionBroker(stateDir),
        null,
        new PermissionRelay(stateDir),
        undefined,
        instDir
      );

      const listResp = (await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 1,
        method: "resources/list",
      })) as any;

      expect(listResp.result.resources).toEqual([
        {
          uri: "telegram://guides/widgets",
          name: "Widget Guide",
          description: "How to send widgets",
          mimeType: "text/markdown",
        },
        {
          uri: "telegram://instructions",
          name: "Main Instructions",
          mimeType: "text/markdown",
        },
      ]);

      const readResp = (await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 2,
        method: "resources/read",
        params: { uri: "telegram://guides/widgets" },
      })) as any;
      expect(readResp.result.contents).toEqual([
        {
          uri: "telegram://guides/widgets",
          mimeType: "text/markdown",
          text: "---\ntitle: Widget Guide\ndescription: How to send widgets\n---\n\nWidget body.\n",
        },
      ]);

      const missingResp = (await mcp.handleMessage({
        jsonrpc: "2.0",
        id: 3,
        method: "resources/read",
        params: { uri: "telegram://nonexistent" },
      })) as any;
      expect(missingResp.error.code).toBe(-32002);
    } finally {
      rmSync(stateDir, { recursive: true, force: true });
      rmSync(instDir, { recursive: true, force: true });
    }
  });
});
