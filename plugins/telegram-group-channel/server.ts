#!/usr/bin/env bun
import { loadConfig, type GroupChannelConfig } from "./src/config.js";
import { OffsetStore } from "./src/offset.js";
import { GroupPoller } from "./src/poller.js";
import { GroupMcpServer } from "./src/server.js";

function main() {
  let config: GroupChannelConfig;
  try {
    config = loadConfig(process.env);
  } catch (err) {
    console.error(`[telegram-group-channel] Configuration error: ${err instanceof Error ? err.message : String(err)}`);
    process.exit(1);
  }

  const offsetStore = new OffsetStore(config.stateDir);
  const mcpServer = new GroupMcpServer(config);
  const poller = new GroupPoller(config, offsetStore, (event) => {
    mcpServer.emitChannelNotification(event.content, event.meta);
  });

  const shutdown = () => {
    poller.stop();
    process.exit(0);
  };

  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);

  poller.startPolling((err) => {
    console.error(`[telegram-group-channel] Fatal polling error: ${err.message}`);
    process.exit(1);
  });

  mcpServer.startStdioLoop();
}

main();
