import type { GroupChannelConfig } from "./config.js";

export interface TelegramUser {
  id: number;
  is_bot: boolean;
  first_name: string;
  username?: string;
}

export interface TelegramChat {
  id: number;
  type: "private" | "group" | "supergroup" | "channel";
}

export interface TelegramMessage {
  message_id: number;
  date: number;
  chat: TelegramChat;
  from?: TelegramUser;
  message_thread_id?: number;
  text?: string;
  caption?: string;
}

export interface TelegramUpdate {
  update_id: number;
  message?: TelegramMessage;
}

export interface GroupChannelEvent {
  content: string;
  meta: Record<string, string>;
}

export function sanitizeChannelMeta(raw: Record<string, unknown>): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [key, value] of Object.entries(raw)) {
    if (value === undefined || value === null) continue;
    const replaced = key.replace(/[^a-zA-Z0-9_]/g, "_");
    if (!replaced) continue;
    const cleanKey = /^[0-9]/.test(replaced) ? `_${replaced}` : replaced;
    out[cleanKey] = typeof value === "string" ? value : String(value);
  }
  return out;
}

export function parseGroupUpdate(
  update: TelegramUpdate,
  config: GroupChannelConfig
): GroupChannelEvent | null {
  const msg = update.message;
  if (!msg) return null;

  if (!config.groupIds.includes(msg.chat.id)) {
    return null;
  }

  const sender = msg.from;
  if (!sender) return null;

  if (sender.is_bot && !config.allowBots) {
    return null;
  }

  if (!config.allowAllSenders && !config.allowedSenderIds.includes(sender.id)) {
    return null;
  }

  if (config.threadId !== undefined && msg.message_thread_id !== config.threadId) {
    return null;
  }

  const content = (msg.text ?? msg.caption ?? "").trim();
  if (!content) return null;

  const meta = sanitizeChannelMeta({
    event: "message",
    chat_id: msg.chat.id,
    message_id: msg.message_id,
    sender_id: sender.id,
    sender_name: sender.first_name || sender.username || String(sender.id),
    is_bot: sender.is_bot,
    thread_id: msg.message_thread_id,
  });

  return { content, meta };
}
