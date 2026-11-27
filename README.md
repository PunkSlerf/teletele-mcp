# Teletele Open-Source MCP & Plugin SDK (`PunkSlerf/teletele-mcp`)

MIT-licensed developer core for connecting **Claude Desktop**, **Cursor**, **Codex**, or custom AI agents to a local AES-256-GCM encrypted Telegram userbot gateway via **Model Context Protocol (MCP)**, plus the official SDK for building hot-swappable Teletele Feature Plugins.

## Architecture

```
Claude / Cursor / Custom Agent
        │  (stdio JSON-RPC 2.0)
        ▼
  @teletele/tg-mcp
        │  (Scoped Agent Token, HTTP /agent/v1/tools/*)
        ▼
  tg-gateway-oss (FastAPI + Telethon + AES-256-GCM Vault, 1 local account)
```

## Packages Included

- `packages/tg-mcp-server` (`@teletele/tg-mcp`): Zero-dependency Node.js stdio MCP server exposing `tg_list_accounts`, `tg_list_groups`, `tg_read_messages`, `tg_read_dm`, `tg_search_messages`, `tg_send_group_msg`, `tg_reply_dm`, `tg_save_draft`, and `tg_react_emoji`.
- `packages/plugin-sdk` (`@teletele/plugin-sdk`): Strongly typed manifest builder (`defineFeaturePlugin`, `validateFeaturePluginManifest`) for third-party full-stack Teletele plugins.
- `sidecar/tg-gateway-oss`: Standalone single-account Python FastAPI + Telethon gateway with AES-256-GCM encrypted session vault.

## Quickstart (Claude Desktop / Cursor)

1. Build TypeScript packages:
   ```bash
   pnpm install && pnpm build
   ```
2. Start the single-account sidecar:
   ```bash
   cd sidecar/tg-gateway-oss
   uv venv && uv run uvicorn tg_gateway_oss.server:app --host 127.0.0.1 --port 18421
   ```
3. Register `@teletele/tg-mcp` in your MCP client config:
   ```json
   {
     "mcpServers": {
       "teletele-tg": {
         "command": "node",
         "args": ["./packages/tg-mcp-server/dist/index.js"],
         "env": {
           "TELETELE_SIDECAR_URL": "http://127.0.0.1:18421",
           "TELETELE_GATEWAY_TOKEN": "<your-agent-token>"
         }
       }
     }
   }
   ```

## Open-Source Edition vs Commercial Desktop (Pro / Studio)

| Capability | Open-Source (`tg-mcp`) | Commercial Desktop Pro | Commercial Desktop Studio |
| --- | :---: | :---: | :---: |
| Telegram Accounts | 1 local account | Up to 5 accounts | Up to 30+ accounts |
| Stdio MCP Server & Plugin SDK | ✅ | ✅ | ✅ |
| AES-256-GCM Encrypted Session Vault | ✅ | ✅ | ✅ |
| Desktop Workspace UI & Multi-Agent Kanban | — | ✅ | ✅ |
| CRM Sales Funnel & Draft Approval Inbox | — | ✅ | ✅ |
| Multi-Account Auto-Rotation & Anti-Ban Guardrails | — | ✅ | ✅ |
| BYOK Custom Providers & Custom Full-Stack Plugins | — | — | ✅ |
