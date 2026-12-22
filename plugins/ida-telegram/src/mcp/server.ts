import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { MCP_TOOLS } from "./tools.js";
import { PluginConfig } from "../config.js";
import { PluginStore } from "../store.js";
import { QuestionBroker } from "../telegram/questions.js";
import { TelegramBotClient } from "../telegram/bot.js";
import { sanitizeChannelMeta } from "../telegram/inbound.js";
import { PermissionRelay } from "./permissions.js";
import { TOOL_TIMEOUT_MS, withToolDeadline } from "./timeout.js";
import { SharedTelegramChannelCore } from "../core/channel-core.js";

const SYSTEM_CHANNEL_EVENTS = new Set([
  "poller_collision",
  "question_delivery_failed",
  "question_closed",
  "stopped_message_generation",
]);

function parseOptionalInt(value: unknown): number | undefined {
  if (typeof value === "number" && Number.isInteger(value)) return value;
  if (typeof value === "string" && /^-?\d+$/.test(value.trim())) {
    const parsed = Number.parseInt(value.trim(), 10);
    if (Number.isSafeInteger(parsed)) return parsed;
  }
  return undefined;
}

interface InstructionResource {
  uri: string;
  name: string;
  description?: string;
  mimeType: string;
  filePath: string;
}

function parseInstructionMetadata(text: string, fallbackName: string): { name: string; description?: string } {
  const fmMatch = text.match(/^---\n([\s\S]*?)\n---\n?/);
  let name = fallbackName;
  let description: string | undefined;
  if (fmMatch) {
    for (const line of fmMatch[1].split("\n")) {
      const idx = line.indexOf(":");
      if (idx === -1) continue;
      const key = line.slice(0, idx).trim();
      const val = line.slice(idx + 1).trim().replace(/^["']|["']$/g, "");
      if (key === "title" || key === "name") name = val || name;
      if (key === "description" && val) description = val;
    }
  } else {
    const heading = text.match(/^#\s+(.+)$/m);
    if (heading) name = heading[1].trim();
  }
  return { name, description };
}

export class StdioMcpServer {
  private config: PluginConfig;
  private store: PluginStore;
  private broker: QuestionBroker;
  private _bot: TelegramBotClient | null;
  private permRelay: PermissionRelay;
  private instructionsDir: string;
  public channelCore: SharedTelegramChannelCore;
  /** Per-call deadline for tools not in LONG_RUNNING_TOOLS; overridable in tests. */
  public toolTimeoutMs: number = TOOL_TIMEOUT_MS;

  constructor(
    config: PluginConfig,
    store: PluginStore,
    broker: QuestionBroker,
    bot: TelegramBotClient | null,
    permRelay: PermissionRelay,
    channelCore?: SharedTelegramChannelCore,
    instructionsDir?: string
  ) {
    this.config = config;
    this.store = store;
    this.broker = broker;
    this._bot = bot;
    this.permRelay = permRelay;
    this.instructionsDir = instructionsDir ?? join(import.meta.dir, "..", "..", "instructions");
    this.channelCore =
      channelCore ||
      new SharedTelegramChannelCore({
        config,
        store,
        broker,
        bot,
        permRelay,
        emitChannelNotification: (content, meta) => this.emitChannelNotification(content, meta),
      });
    if (!this.channelCore.emitChannelNotification) {
      this.channelCore.emitChannelNotification = (content, meta) => this.emitChannelNotification(content, meta);
    }
  }

  public get bot(): TelegramBotClient | null {
    return this._bot;
  }

  public set bot(b: TelegramBotClient | null) {
    this._bot = b;
    if (this.channelCore) {
      this.channelCore.bot = b;
    }
  }

  public emitChannelNotification(content: string, meta: Record<string, unknown>) {
    const text = String(content);
    const eventType = typeof meta.event === "string" ? meta.event : "";
    const isSystemNotice = SYSTEM_CHANNEL_EVENTS.has(eventType);
    this.store.recordTurn("in", text, 10, !isSystemNotice);
    if (!isSystemNotice) {
      const chatId = parseOptionalInt(meta.chat_id);
      const messageId = parseOptionalInt(meta.message_id);
      const threadId = parseOptionalInt(meta.message_thread_id ?? meta.thread_id);
      this.store.recordInboundPrompt(text, { chatId, messageId, threadId });
    }
    const notification = {
      jsonrpc: "2.0",
      method: "notifications/claude/channel",
      params: {
        content: text,
        meta: sanitizeChannelMeta(meta),
      },
    };
    process.stdout.write(JSON.stringify(notification) + "\n");
  }

  public emitPermissionDecision(requestId: string, behavior: "allow" | "deny") {
    const notification = {
      jsonrpc: "2.0",
      method: "notifications/claude/channel/permission",
      params: {
        request_id: String(requestId),
        behavior,
      },
    };
    process.stdout.write(JSON.stringify(notification) + "\n");
  }

  public async handleMessage(msg: Record<string, unknown>): Promise<Record<string, unknown> | null> {
    const { id, method, params } = msg;

    if (method === "initialize") {
      // FR-5.2: Non-primary instances register no tools and no channel capabilities
      if (!this.config.isPrimary) {
        return {
          jsonrpc: "2.0",
          id,
          result: {
            protocolVersion: "2024-11-05",
            capabilities: {},
            serverInfo: {
              name: "ida-telegram",
              version: "0.1.0",
            },
          },
        };
      }

      const instructions = this.loadPrimaryInstructions();
      return {
        jsonrpc: "2.0",
        id,
        result: {
          protocolVersion: "2024-11-05",
          capabilities: {
            tools: {},
            resources: {},
            experimental: {
              "claude/channel": {},
              "claude/channel/permission": {},
            },
          },
          serverInfo: {
            name: "ida-telegram",
            version: "0.1.0",
          },
          ...(instructions ? { instructions } : {}),
        },
      };
    }

    if (method === "notifications/initialized") {
      return null;
    }

    if (method === "resources/list") {
      if (!this.config.isPrimary) {
        return {
          jsonrpc: "2.0",
          id,
          result: { resources: [] },
        };
      }
      const resources = this.listInstructionResources().map(({ filePath: _fp, ...meta }) => meta);
      return {
        jsonrpc: "2.0",
        id,
        result: { resources },
      };
    }

    if (method === "resources/read") {
      if (!this.config.isPrimary) {
        return {
          jsonrpc: "2.0",
          id,
          error: { code: -32601, message: "Resources not available on non-primary instance" },
        };
      }
      const uri = (params as { uri?: string } | undefined)?.uri;
      const entry = uri ? this.listInstructionResources().find((r) => r.uri === uri) : undefined;
      if (!entry) {
        return {
          jsonrpc: "2.0",
          id,
          error: { code: -32002, message: `Resource not found: ${uri ?? ""}` },
        };
      }
      return {
        jsonrpc: "2.0",
        id,
        result: {
          contents: [
            {
              uri: entry.uri,
              mimeType: entry.mimeType,
              text: readFileSync(entry.filePath, "utf-8"),
            },
          ],
        },
      };
    }

    if (method === "tools/list") {
      if (!this.config.isPrimary) {
        return {
          jsonrpc: "2.0",
          id,
          result: { tools: [] },
        };
      }
      return {
        jsonrpc: "2.0",
        id,
        result: { tools: MCP_TOOLS },
      };
    }

    if (method === "tools/call") {
      if (!this.config.isPrimary) {
        return {
          jsonrpc: "2.0",
          id,
          error: { code: -32601, message: "Tools not available on non-primary instance" },
        };
      }

      const toolParams = params as { name: string; arguments?: Record<string, unknown> };
      const toolName = toolParams.name;
      const args = toolParams.arguments || {};

      try {
        const result = await withToolDeadline(
          toolName,
          () => this.executeTool(toolName, args),
          this.toolTimeoutMs,
          args
        );
        const isFailure = Boolean(
          result &&
            typeof result === "object" &&
            "success" in result &&
            (result as { success?: unknown }).success === false
        );
        return {
          jsonrpc: "2.0",
          id,
          result: {
            ...(isFailure ? { isError: true } : {}),
            content: [{ type: "text", text: typeof result === "string" ? result : JSON.stringify(result) }],
          },
        };
      } catch (err) {
        return {
          jsonrpc: "2.0",
          id,
          result: {
            isError: true,
            content: [{ type: "text", text: `Error executing ${toolName}: ${String(err)}` }],
          },
        };
      }
    }

    // Claude Code channel permission request notification (notifications/claude/channel/permission_request)
    if (method === "notifications/claude/channel/permission_request") {
      const p = (params || {}) as {
        request_id?: string;
        tool_name?: string;
        description?: string;
        input_preview?: string;
        tool_input?: Record<string, unknown>;
      };
      if (!p.request_id || !p.tool_name) {
        throw new Error("Malformed permission_request notification: missing request_id or tool_name");
      }
      const reqId = p.request_id;
      const toolInput: Record<string, unknown> = p.tool_input || {
        ...(p.description ? { description: p.description } : {}),
        ...(p.input_preview ? { input_preview: p.input_preview } : {}),
      };

      this.permRelay.register(reqId, p.tool_name, toolInput, (decision) => {
        this.emitPermissionDecision(reqId, decision);
      });

      if (this.bot) {
        await this.bot.sendPermissionCard(reqId, p.tool_name, toolInput, p.description, p.input_preview);
      }

      return null;
    }

    return {
      jsonrpc: "2.0",
      id,
      error: { code: -32601, message: `Method not found: ${method}` },
    };
  }

  private loadPrimaryInstructions(): string | undefined {
    const primaryPath = join(this.instructionsDir, "instructions.md");
    if (!existsSync(primaryPath)) return undefined;
    const content = readFileSync(primaryPath, "utf-8").trim();
    return content || undefined;
  }

  private listInstructionResources(): InstructionResource[] {
    if (!existsSync(this.instructionsDir)) return [];
    const results: InstructionResource[] = [];

    const walk = (dir: string) => {
      for (const entry of readdirSync(dir).sort()) {
        const fullPath = join(dir, entry);
        const st = statSync(fullPath);
        if (st.isDirectory()) {
          walk(fullPath);
        } else if (st.isFile() && entry.endsWith(".md")) {
          const rel = relative(this.instructionsDir, fullPath).split(sep).join("/");
          const stemPath = rel.slice(0, -3);
          const uri = `telegram://${stemPath}`;
          const text = readFileSync(fullPath, "utf-8");
          const { name, description } = parseInstructionMetadata(text, stemPath);
          results.push({
            uri,
            name,
            ...(description ? { description } : {}),
            mimeType: "text/markdown",
            filePath: fullPath,
          });
        }
      }
    };

    walk(this.instructionsDir);
    return results;
  }

  private async executeTool(name: string, args: Record<string, unknown>): Promise<unknown> {
    return this.channelCore.handleIpcMessage({ type: name, ...args, _toolName: name });
  }

  public startStdioLoop() {
    let buffer = "";
    process.stdin.setEncoding("utf-8");

    process.stdin.on("data", async (chunk) => {
      buffer += chunk;
      let newlineIdx = buffer.indexOf("\n");
      while (newlineIdx !== -1) {
        const line = buffer.substring(0, newlineIdx).trim();
        buffer = buffer.substring(newlineIdx + 1);
        if (line.length > 0) {
          try {
            const parsed = JSON.parse(line);
            void this.handleMessage(parsed)
              .then((response) => {
                if (response) {
                  process.stdout.write(JSON.stringify(response) + "\n");
                }
              })
              .catch((e) => {
                console.error("Failed to handle JSON-RPC message:", e);
              });
          } catch (e) {
            console.error("Failed to parse JSON-RPC message:", e);
          }
        }
        newlineIdx = buffer.indexOf("\n");
      }
    });
  }
}
