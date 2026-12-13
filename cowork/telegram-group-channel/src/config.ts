export interface GroupChannelConfig {
  botToken: string;
  groupIds: number[];
  allowAllSenders: boolean;
  allowedSenderIds: number[];
  allowBots: boolean;
  stateDir: string;
  apiBaseUrl: string;
  threadId?: number;
}

function requireEnv(env: NodeJS.ProcessEnv, key: string): string {
  const value = (env[key] || "").trim();
  if (!value) {
    throw new Error(`Missing required environment variable: ${key}`);
  }
  return value;
}

function parseIntList(raw: string, key: string): number[] {
  const tokens = raw.split(/[\s,]+/).filter(Boolean);
  if (tokens.length === 0) {
    throw new Error(`Environment variable ${key} must contain at least one integer ID`);
  }
  const parsed: number[] = [];
  for (const token of tokens) {
    if (!/^-?\d+$/.test(token)) {
      throw new Error(`Invalid integer ID "${token}" in ${key}`);
    }
    parsed.push(Number.parseInt(token, 10));
  }
  return parsed;
}

function parseStrictBoolean(raw: string, key: string): boolean {
  const normalized = raw.toLowerCase();
  if (normalized === "true") return true;
  if (normalized === "false") return false;
  throw new Error(`Environment variable ${key} must be "true" or "false", got "${raw}"`);
}

export function loadConfig(env: NodeJS.ProcessEnv = process.env): GroupChannelConfig {
  const botToken = requireEnv(env, "TELEGRAM_BOT_TOKEN");
  const groupIds = parseIntList(requireEnv(env, "TELEGRAM_GROUP_IDS"), "TELEGRAM_GROUP_IDS");

  const rawSenders = requireEnv(env, "TELEGRAM_ALLOWED_SENDER_IDS");
  const allowAllSenders = rawSenders === "*";
  const allowedSenderIds = allowAllSenders ? [] : parseIntList(rawSenders, "TELEGRAM_ALLOWED_SENDER_IDS");

  const allowBots = parseStrictBoolean(requireEnv(env, "TELEGRAM_ALLOW_BOTS"), "TELEGRAM_ALLOW_BOTS");
  const stateDir = requireEnv(env, "STATE_DIR");
  const apiBaseUrl = requireEnv(env, "TELEGRAM_API_BASE_URL").replace(/\/+$/, "");

  let threadId: number | undefined;
  const rawThreadId = (env.TELEGRAM_THREAD_ID || "").trim();
  if (rawThreadId) {
    if (!/^\d+$/.test(rawThreadId)) {
      throw new Error(`Environment variable TELEGRAM_THREAD_ID must be a positive integer, got "${rawThreadId}"`);
    }
    threadId = Number.parseInt(rawThreadId, 10);
  }

  return {
    botToken,
    groupIds,
    allowAllSenders,
    allowedSenderIds,
    allowBots,
    stateDir,
    apiBaseUrl,
    threadId,
  };
}
