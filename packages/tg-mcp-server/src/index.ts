#!/usr/bin/env node
import readline from "node:readline";

export interface McpToolSpec {
  name: string;
  gatewayTool: string;
  description: string;
  inputSchema: Record<string, unknown>;
}

export const MCP_TOOLS: McpToolSpec[] = [
  {
    name: "tg_list_accounts",
    gatewayTool: "list_accounts",
    description:
      "List local Telegram accounts connected in the Telethon sidecar gateway.",
    inputSchema: {
      type: "object",
      properties: {},
    },
  },
  {
    name: "tg_list_groups",
    gatewayTool: "list_groups",
    description:
      "List recent Telegram dialogs (groups, supergroups, channels, or DMs).",
    inputSchema: {
      type: "object",
      properties: {
        account_id: { type: "string", description: "Account ID (optional if 1 account)" },
        limit: { type: "number", description: "Max dialogs to return (default 30)" },
      },
    },
  },
  {
    name: "tg_read_messages",
    gatewayTool: "read_messages",
    description: "Read recent messages from a Telegram group or channel.",
    inputSchema: {
      type: "object",
      properties: {
        chat_id: { type: ["number", "string"], description: "Target chat ID" },
        account_id: { type: "string" },
        limit: { type: "number", description: "Max messages (default 20)" },
      },
      required: ["chat_id"],
    },
  },
  {
    name: "tg_read_dm",
    gatewayTool: "read_dm",
    description: "Read recent direct messages with a Telegram user.",
    inputSchema: {
      type: "object",
      properties: {
        chat_id: { type: ["number", "string"], description: "User or peer ID" },
        account_id: { type: "string" },
        limit: { type: "number" },
      },
      required: ["chat_id"],
    },
  },
  {
    name: "tg_search_messages",
    gatewayTool: "search_messages",
    description: "Search Telegram messages globally or inside a specific chat.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Search keyword" },
        chat_id: { type: ["number", "string"] },
        account_id: { type: "string" },
        limit: { type: "number" },
      },
      required: ["query"],
    },
  },
  {
    name: "tg_send_group_msg",
    gatewayTool: "send_group_msg",
    description: "Send a message to a Telegram group or channel.",
    inputSchema: {
      type: "object",
      properties: {
        chat_id: { type: ["number", "string"], description: "Target chat ID" },
        text: { type: "string", description: "Message text" },
        account_id: { type: "string" },
        reply_to: { type: "number" },
      },
      required: ["chat_id", "text"],
    },
  },
  {
    name: "tg_reply_dm",
    gatewayTool: "reply_dm",
    description: "Send a direct message reply to a Telegram user.",
    inputSchema: {
      type: "object",
      properties: {
        chat_id: { type: ["number", "string"], description: "User peer ID" },
        text: { type: "string", description: "Reply text" },
        account_id: { type: "string" },
      },
      required: ["chat_id", "text"],
    },
  },
  {
    name: "tg_save_draft",
    gatewayTool: "save_draft",
    description: "Save a pending Telegram message draft into the sidecar draft inbox.",
    inputSchema: {
      type: "object",
      properties: {
        chat_id: { type: ["number", "string"] },
        text: { type: "string" },
        account_id: { type: "string" },
      },
      required: ["chat_id", "text"],
    },
  },
  {
    name: "tg_react_emoji",
    gatewayTool: "react_emoji",
    description: "React to a Telegram message with an emoji.",
    inputSchema: {
      type: "object",
      properties: {
        chat_id: { type: ["number", "string"] },
        message_id: { type: "number" },
        emoji: { type: "string" },
        account_id: { type: "string" },
      },
      required: ["chat_id", "message_id", "emoji"],
    },
  },
];

export interface JsonRpcRequest {
  jsonrpc?: string;
  id?: string | number | null;
  method: string;
  params?: Record<string, unknown>;
}

export interface JsonRpcResponse {
  jsonrpc: "2.0";
  id: string | number | null;
  result?: unknown;
  error?: { code: number; message: string };
}

export interface McpRuntimeOptions {
  sidecarUrl?: string;
  gatewayToken?: string;
  fetchImpl?: typeof fetch;
}

export async function handleMcpJsonRpcRequest(
  req: JsonRpcRequest,
  opts: McpRuntimeOptions = {}
): Promise<JsonRpcResponse | null> {
  if (req.method === "notifications/initialized") {
    return null;
  }

  const id = req.id !== undefined ? req.id : null;
  const sidecarUrl = (
    opts.sidecarUrl ||
    process.env.TELETELE_SIDECAR_URL ||
    "http://127.0.0.1:18421"
  ).replace(/\/+$/, "");
  const gatewayToken = (
    opts.gatewayToken ||
    process.env.TELETELE_GATEWAY_TOKEN ||
    ""
  ).trim();
  const doFetch = opts.fetchImpl || fetch;

  if (req.method === "initialize") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: "2024-11-05",
        capabilities: {
          tools: {},
        },
        serverInfo: {
          name: "@teletele/tg-mcp",
          version: "0.1.0",
        },
      },
    };
  }

  if (req.method === "ping") {
    return {
      jsonrpc: "2.0",
      id,
      result: {},
    };
  }

  if (req.method === "tools/list") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        tools: MCP_TOOLS.map((t) => ({
          name: t.name,
          description: t.description,
          inputSchema: t.inputSchema,
        })),
      },
    };
  }

  if (req.method === "tools/call") {
    const params = (req.params || {}) as {
      name?: string;
      arguments?: Record<string, unknown>;
    };
    const requestedName = String(params.name || "").trim();
    const spec = MCP_TOOLS.find(
      (t) => t.name === requestedName || t.gatewayTool === requestedName
    );
    if (!spec) {
      return {
        jsonrpc: "2.0",
        id,
        error: {
          code: -32601,
          message: `Unknown MCP tool: ${requestedName}`,
        },
      };
    }

    const headers: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (gatewayToken) {
      headers["X-Agent-Token"] = gatewayToken;
      headers["Authorization"] = `Bearer ${gatewayToken}`;
    }

    try {
      const resp = await doFetch(
        `${sidecarUrl}/agent/v1/tools/${encodeURIComponent(spec.gatewayTool)}`,
        {
          method: "POST",
          headers,
          body: JSON.stringify({ arguments: params.arguments || {} }),
        }
      );
      const data = await resp.json().catch(async () => ({
        ok: false,
        error: await resp.text(),
      }));
      return {
        jsonrpc: "2.0",
        id,
        result: {
          content: [
            {
              type: "text",
              text: JSON.stringify(data, null, 2),
            },
          ],
          isError: !resp.ok,
        },
      };
    } catch (err) {
      return {
        jsonrpc: "2.0",
        id,
        result: {
          content: [
            {
              type: "text",
              text: JSON.stringify({
                ok: false,
                error: err instanceof Error ? err.message : String(err),
              }),
            },
          ],
          isError: true,
        },
      };
    }
  }

  return {
    jsonrpc: "2.0",
    id,
    error: {
      code: -32601,
      message: `Method not found: ${req.method}`,
    },
  };
}

export function startStdioMcpServer(opts: McpRuntimeOptions = {}): void {
  const rl = readline.createInterface({
    input: process.stdin,
    crlfDelay: Infinity,
  });

  rl.on("line", (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    let parsed: JsonRpcRequest;
    try {
      parsed = JSON.parse(trimmed) as JsonRpcRequest;
    } catch {
      process.stdout.write(
        JSON.stringify({
          jsonrpc: "2.0",
          id: null,
          error: { code: -32700, message: "Parse error" },
        }) + "\n"
      );
      return;
    }

    void handleMcpJsonRpcRequest(parsed, opts).then((resp) => {
      if (resp) {
        process.stdout.write(JSON.stringify(resp) + "\n");
      }
    });
  });
}

const isEntry =
  process.argv[1] &&
  (process.argv[1].endsWith("/tg-mcp-server/dist/index.js") ||
    process.argv[1].endsWith("/tg-mcp-server/src/index.ts") ||
    process.argv[1].endsWith("teletele-tg-mcp"));

if (isEntry) {
  startStdioMcpServer();
}
