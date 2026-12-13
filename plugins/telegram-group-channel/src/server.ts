import type { GroupChannelConfig } from "./config.js";
import { sanitizeChannelMeta } from "./inbound.js";

const MCP_TOOLS = [
  {
    name: "send_group_message",
    description: "Send a text message to a configured Telegram group.",
    inputSchema: {
      type: "object",
      properties: {
        text: { type: "string", description: "Message text to post to the group." },
        chat_id: {
          type: "number",
          description: "Target group chat ID (must be in TELEGRAM_GROUP_IDS; optional when only one group is configured).",
        },
        thread_id: {
          type: "number",
          description: "Optional forum topic message_thread_id (defaults to TELEGRAM_THREAD_ID when set).",
        },
      },
      required: ["text"],
    },
  },
];

interface SendMessageResponse {
  ok: boolean;
  description?: string;
  result?: { message_id: number };
}

export class GroupMcpServer {
  constructor(
    private readonly config: GroupChannelConfig,
    private readonly writeLine: (line: string) => void = (line) => process.stdout.write(line + "\n")
  ) {}

  public emitChannelNotification(content: string, meta: Record<string, unknown>): void {
    const frame = {
      jsonrpc: "2.0",
      method: "notifications/claude/channel",
      params: {
        content: String(content),
        meta: sanitizeChannelMeta(meta),
      },
    };
    this.writeLine(JSON.stringify(frame));
  }

  public async handleMessage(msg: Record<string, unknown>): Promise<Record<string, unknown> | null> {
    const { id, method, params } = msg;

    if (method === "initialize") {
      return {
        jsonrpc: "2.0",
        id,
        result: {
          protocolVersion: "2024-11-05",
          capabilities: {
            tools: {},
            experimental: {
              "claude/channel": {},
            },
          },
          serverInfo: {
            name: "telegram-group-channel",
            version: "0.1.0",
          },
        },
      };
    }

    if (method === "notifications/initialized") {
      return null;
    }

    if (method === "tools/list") {
      return {
        jsonrpc: "2.0",
        id,
        result: { tools: MCP_TOOLS },
      };
    }

    if (method === "tools/call") {
      const toolParams = params as { name: string; arguments?: Record<string, unknown> };
      const toolName = toolParams.name;
      const args = toolParams.arguments || {};

      try {
        const result = await this.executeTool(toolName, args);
        return {
          jsonrpc: "2.0",
          id,
          result: {
            content: [{ type: "text", text: JSON.stringify(result) }],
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

    return {
      jsonrpc: "2.0",
      id,
      error: { code: -32601, message: `Method not found: ${String(method)}` },
    };
  }

  private async executeTool(name: string, args: Record<string, unknown>): Promise<unknown> {
    if (name !== "send_group_message") {
      throw new Error(`Unknown tool: ${name}`);
    }

    const text = typeof args.text === "string" ? args.text.trim() : "";
    if (!text) {
      throw new Error("send_group_message requires non-empty text");
    }

    let chatId: number;
    if (args.chat_id !== undefined) {
      if (typeof args.chat_id !== "number" || !Number.isInteger(args.chat_id)) {
        throw new Error("chat_id must be an integer");
      }
      chatId = args.chat_id;
    } else if (this.config.groupIds.length === 1) {
      chatId = this.config.groupIds[0]!;
    } else {
      throw new Error("chat_id is required when multiple TELEGRAM_GROUP_IDS are configured");
    }

    if (!this.config.groupIds.includes(chatId)) {
      throw new Error(`Target chat_id ${chatId} is not in TELEGRAM_GROUP_IDS`);
    }

    const payload: Record<string, unknown> = {
      chat_id: chatId,
      text,
    };

    const threadId = args.thread_id !== undefined ? args.thread_id : this.config.threadId;
    if (threadId !== undefined) {
      if (typeof threadId !== "number" || !Number.isInteger(threadId)) {
        throw new Error("thread_id must be an integer");
      }
      payload.message_thread_id = threadId;
    }

    const res = await fetch(`${this.config.apiBaseUrl}/bot${this.config.botToken}/sendMessage`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(payload),
    });
    const body = (await res.json()) as SendMessageResponse;
    if (!res.ok || !body.ok || !body.result) {
      throw new Error(`Telegram sendMessage failed (${res.status}): ${body.description || "unknown error"}`);
    }

    return { message_id: body.result.message_id };
  }

  public startStdioLoop(): void {
    let buffer = "";
    process.stdin.setEncoding("utf-8");
    process.stdin.on("data", async (chunk: string) => {
      buffer += chunk;
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";
      for (const rawLine of lines) {
        const line = rawLine.trim();
        if (!line) continue;
        try {
          const msg = JSON.parse(line) as Record<string, unknown>;
          const response = await this.handleMessage(msg);
          if (response) {
            this.writeLine(JSON.stringify(response));
          }
        } catch (err) {
          console.error("[telegram-group-channel] Invalid JSON-RPC message:", err);
        }
      }
    });
  }
}
