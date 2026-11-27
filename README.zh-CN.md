<p align="right">
  <a href="./README.md">English</a> | <strong>简体中文</strong>
</p>

<div align="center">
  <a href="https://bot.teletele.lol/open-source">
    <img src="./docs/assets/logo-bot.svg" alt="Teletele MCP 图标" width="88" height="88" />
  </a>

  <h1>Teletele MCP 与插件开发 SDK</h1>

  <p>
    <strong>零信任、本地优先的 Telegram MCP 工具网关与全栈插件 SDK，支持 Claude Desktop、Cursor、Codex CLI 及自研 AI Agent。</strong><br />
    将你的 Telegram MTProto 会话牢牢锁在本地 <strong>AES-256-GCM</strong> 加密保险库中 —— 无云端中转，绝不上传 Session。
  </p>

  <p>
    <a href="https://github.com/PunkSlerf/teletele-mcp/releases/latest"><img src="https://img.shields.io/github/v/release/PunkSlerf/teletele-mcp?style=flat-square&label=release&color=10b981" alt="最新正式版 Release" /></a>
    <a href="https://github.com/PunkSlerf/teletele-mcp/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/PunkSlerf/teletele-mcp/ci.yml?branch=main&style=flat-square&label=CI" alt="CI 构建状态" /></a>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-31cf76?style=flat-square" alt="MIT 开源协议" /></a>
    <img src="https://img.shields.io/badge/MCP-JSON--RPC%202.0-38bdf8?style=flat-square" alt="MCP JSON-RPC 2.0" />
    <img src="https://img.shields.io/badge/Node.js-%3E%3D22-5B4BE7?style=flat-square&logo=node.js&logoColor=white" alt="Node >= 22" />
    <img src="https://img.shields.io/badge/Python-%3E%3D3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python >= 3.11" />
    <img src="https://img.shields.io/badge/Vault-AES--256--GCM-a855f7?style=flat-square" alt="AES-256-GCM 加密库" />
  </p>

  <p>
    <a href="#5-分钟快速上手">快速上手</a> ·
    <a href="#9-个-mcp-工具完整参考">9 个 MCP 工具</a> ·
    <a href="#teleteleplugin-sdk-插件开发指南">插件 SDK</a> ·
    <a href="#零信任本地安全架构">安全模型</a> ·
    <a href="#开源版-vs-teletele-bot-商业桌面端">Teletele Bot 桌面端</a>
  </p>
</div>

<br />

<p align="center">
  <img src="./docs/assets/mcp-claude-demo.png" alt="Claude Desktop 通过 @teletele/tg-mcp 调用 tg_search_messages 与 tg_save_draft，并展示本地 AES-256-GCM 保险库锁定状态" width="100%" />
</p>

---

## 为什么选择 Teletele MCP？

市面上大多数 Telegram Agent 方案要么要求把明文 `.session` 文件托管到第三方云端服务器，要么直接把凭证暴露给大模型进程。**Teletele MCP** 通过严格的本机回环隔离边界，将不可信的 AI 客户端与你的 Telegram 账号凭证彻底解耦：

- **零依赖 Stdio MCP 服务（`@teletele/tg-mcp`）** —— 基于原生 Node.js（`>= 22`）实现 MCP JSON-RPC 2.0（协议版本 `2024-11-05`），内置 9 个白名单 Telegram 工具，运行时零第三方依赖。
- **本地 AES-256-GCM 加密网关（`tg-gateway-oss`）** —— 单账号 Python FastAPI + Telethon Sidecar，仅监听 `127.0.0.1:18421`，落盘时使用 `0600` 权限主密钥加密 `StringSession` 与 `api_hash`。
- **人工复核优先的草稿箱机制** —— `tg_save_draft` 会将待发送回复写入本地 `~/.teletele-oss/drafts.json`（状态为 `pending`），绝不越权自动发出，适合高敏感客服、商务报价与群公告场景。
- **富媒体上下文自动识别** —— `tg_read_messages` 与 `tg_read_dm` 内置 `extract_message_media_meta`，自动将图片、语音、视频、GIF、贴纸、投票、名片、位置与文件转化为结构化占位文本，避免 AI 丢失非文本消息上下文。
- **强类型全栈插件 SDK（`@teletele/plugin-sdk`）** —— 使用 `defineFeaturePlugin` 快速声明并校验可在 Teletele Bot Studio 商业桌面端热插拔的功能模块（`teletele-feature-v1`）与业务规则包（`teletele-plugin-v1`）。

---

## 仓库包含模块

| 目录 | 包名 | 运行环境 | 核心职责 |
| --- | --- | --- | --- |
| [`packages/tg-mcp-server`](./packages/tg-mcp-server) | `@teletele/tg-mcp` | Node.js `>= 22` | 零依赖 Stdio JSON-RPC 2.0 MCP 服务（提供 `teletele-tg-mcp` 命令），将 9 个白名单工具转发至本地 Sidecar。 |
| [`packages/plugin-sdk`](./packages/plugin-sdk) | `@teletele/plugin-sdk` | TypeScript / ESM | 强类型插件清单构建器（`defineFeaturePlugin`、`validateFeaturePluginManifest`），用于构建全栈功能插件与风控规则包。 |
| [`sidecar/tg-gateway-oss`](./sidecar/tg-gateway-oss) | `teletele-tg-gateway-oss` | Python `>= 3.11` | 单账号 FastAPI + Telethon 本地网关，内置 AES-256-GCM `SessionVault`、常量时间 Token 校验与本地草稿存储。 |

---

## 5 分钟快速上手

### 直接下载 Release 预编译包（免环境编译）

不想在本机安装 `pnpm` 或配置 Python 编译环境？直接前往 **[GitHub Releases（最新版）](https://github.com/PunkSlerf/teletele-mcp/releases/latest)** 下载开箱即用产物：

- **预编译 Quickstart 整合包**：`teletele-mcp-v0.1.0-quickstart.tar.gz`（macOS / Linux）或 `teletele-mcp-v0.1.0-quickstart.zip`（Windows），内置已编译好的 `packages/tg-mcp-server/dist/index.js`，解压即可接入 Claude Desktop / Cursor。
- **跨平台独立 Sidecar 可执行文件**（无需安装 Python）：
  - `tg-gateway-oss-macos-arm64.tar.gz`（macOS Apple Silicon）
  - `tg-gateway-oss-linux-x64.tar.gz`（Linux x86_64）
  - `tg-gateway-oss-windows-x64.zip`（Windows x64 `.exe`）
- **npm 离线包与完整校验清单**：`teletele-tg-mcp-0.1.0.tgz`、`teletele-plugin-sdk-0.1.0.tgz` 及 `SHA256SUMS.txt`。

```bash
# 示例（macOS Apple Silicon）：免 Python 直接启动本地加密 Sidecar
tar -xzf tg-gateway-oss-macos-arm64.tar.gz
export TELETELE_GATEWAY_TOKEN="$(openssl rand -hex 32)"
./tg-gateway-oss-macos-arm64   # 默认监听 127.0.0.1:18421
```

### 从源码构建 — 环境要求

- **Node.js `>= 22`** 与 **`pnpm`**（`pnpm@10.x`）
- **Python `>= 3.11`** 与 **`uv`**（或标准 `pip` + `venv`）
- 1 个本地 Telegram 账号（可选在 [my.telegram.org](https://my.telegram.org) 申请自定义 `TG_API_ID` / `TG_API_HASH`）

### 第 1 步 — 克隆仓库并构建 TypeScript 包

```bash
git clone https://github.com/PunkSlerf/teletele-mcp.git
cd teletele-mcp
pnpm install && pnpm build
```

执行完成后会生成 `packages/tg-mcp-server/dist/index.js` 与 `packages/plugin-sdk/dist/index.js`。

### 第 2 步 — 启动本地加密 Sidecar（`tg-gateway-oss`）

生成高强度本地访问令牌，并仅在回环地址 `127.0.0.1` 启动 Sidecar：

```bash
cd sidecar/tg-gateway-oss
uv venv && uv sync

export TELETELE_GATEWAY_TOKEN="$(openssl rand -hex 32)"
echo "请妥善保存以下本地令牌用于配置 MCP 客户端: $TELETELE_GATEWAY_TOKEN"

uv run uvicorn tg_gateway_oss.server:app --host 127.0.0.1 --port 18421
```

> [!TIP]
> 你可以通过 `TELETELE_OSS_DATA_DIR` 自定义数据目录（默认 `~/.teletele-oss`），并通过 `TELETELE_VAULT_KEY` 注入 32 字节 URL-safe Base64 主密钥（未设置时会自动生成 `~/.teletele-oss/vault/.vault.key` 并设为 `0600` 权限）。

### 第 3 步 — 导入你的本地 Telegram 会话（一次性登录）

在本机交互式生成 Telethon `StringSession`，并通过受令牌保护的本地接口加密导入保险库：

```bash
# 1) 在本机通过手机号验证码生成一次性 StringSession（全程直连 Telegram）
uv run python -c '
import asyncio, os
from telethon import TelegramClient
from telethon.sessions import StringSession

async def main():
    api_id = int(os.getenv("TG_API_ID", "2040"))
    api_hash = os.getenv("TG_API_HASH", "b18441a1ff607e10a989891a5462e627")
    async with TelegramClient(StringSession(), api_id, api_hash) as client:
        print("\nSESSION_STRING=" + client.session.save())

asyncio.run(main())
'
```

将生成的 `SESSION_STRING` 导入 `tg-gateway-oss`（写入磁盘前自动通过 AES-256-GCM 加密）：

```bash
curl -sS -X POST http://127.0.0.1:18421/admin/v1/import-session \
  -H "Content-Type: application/json" \
  -H "X-Agent-Token: $TELETELE_GATEWAY_TOKEN" \
  -d '{
    "account_id": "primary",
    "phone": "+15550100000",
    "session_string": "<粘贴上一步生成的 StringSession>"
  }'
```

检查健康状态，确认本地账号已安全配置完成：

```bash
curl -sS http://127.0.0.1:18421/health
# {"ok":true,"edition":"oss","max_accounts":1,"account_configured":true}
```

### 第 4 步 — 接入你的 AI 客户端

将配置中的 `/path/to/teletele-mcp` 替换为你的本地仓库路径，并填入第 2 步生成的 `TELETELE_GATEWAY_TOKEN`。

<details open>
<summary><strong>Claude Desktop</strong> —— <code>~/Library/Application Support/Claude/claude_desktop_config.json</code>（macOS）/ <code>%APPDATA%\Claude\claude_desktop_config.json</code>（Windows）</summary>

```json
{
  "mcpServers": {
    "teletele-tg": {
      "command": "node",
      "args": ["/path/to/teletele-mcp/packages/tg-mcp-server/dist/index.js"],
      "env": {
        "TELETELE_SIDECAR_URL": "http://127.0.0.1:18421",
        "TELETELE_GATEWAY_TOKEN": "<你的本地网关令牌>"
      }
    }
  }
}
```

</details>

<details>
<summary><strong>Cursor IDE</strong> —— 项目级 <code>.cursor/mcp.json</code> 或全局 <code>~/.cursor/mcp.json</code></summary>

```json
{
  "mcpServers": {
    "teletele-tg": {
      "command": "node",
      "args": ["/path/to/teletele-mcp/packages/tg-mcp-server/dist/index.js"],
      "env": {
        "TELETELE_SIDECAR_URL": "http://127.0.0.1:18421",
        "TELETELE_GATEWAY_TOKEN": "<你的本地网关令牌>"
      }
    }
  }
}
```

</details>

<details>
<summary><strong>OpenAI Codex CLI</strong> —— <code>~/.codex/config.toml</code></summary>

```toml
[mcp_servers.teletele-tg]
command = "node"
args = ["/path/to/teletele-mcp/packages/tg-mcp-server/dist/index.js"]

[mcp_servers.teletele-tg.env]
TELETELE_SIDECAR_URL = "http://127.0.0.1:18421"
TELETELE_GATEWAY_TOKEN = "<你的本地网关令牌>"
```

</details>

---

## 9 个 MCP 工具完整参考

`@teletele/tg-mcp` 通过标准 MCP JSON-RPC 2.0（`protocolVersion: "2024-11-05"`）对外暴露 9 个强类型工具，并在本地回环转发至 `POST /agent/v1/tools/<gateway_tool>`。

| MCP 工具名 | Sidecar 路由名 | 参数（`*` 表示必填） | 权限级别与安全说明 |
| --- | --- | --- | --- |
| `tg_list_accounts` | `list_accounts` | *（无参数）* | **只读。** 列出已连接的本地 Telegram 账号摘要（`account_id`、`phone`、`edition: "oss"`），永不返回 Session 或 API 密钥。 |
| `tg_list_groups` | `list_groups` | `account_id?: string`, `limit?: number` *（默认 `30`）* | **只读。** 获取最近的 Telegram 会话列表（群组、超级群、频道与私聊），返回 `chat_id`、`title`、`is_group`。 |
| `tg_read_messages` | `read_messages` | `chat_id*: number \| string`, `account_id?: string`, `limit?: number` *（默认 `20`）* | **只读。** 读取指定群组或频道的最近消息；图片、语音、投票、文件等非文本消息会自动附带结构化描述标签。 |
| `tg_read_dm` | `read_dm` | `chat_id*: number \| string`, `account_id?: string`, `limit?: number` *（默认 `20`）* | **只读。** 读取与指定 Telegram 用户或私聊对象（Peer ID）的近期私信记录。 |
| `tg_search_messages` | `search_messages` | `query*: string`, `chat_id?: number \| string`, `account_id?: string`, `limit?: number` *（默认 `20`）* | **只读。** 全局搜索 Telegram 历史消息（不传 `chat_id`）或在指定会话内按关键词精准检索。 |
| `tg_save_draft` | `save_draft` | `chat_id*: number \| string`, `text*: string`, `account_id?: string` | **安全草稿（强烈推荐）。** 将待审核消息写入本地 `~/.teletele-oss/drafts.json`（`status: "pending"`），绝不触发真实发送。 |
| `tg_send_group_msg` | `send_group_msg` | `chat_id*: number \| string`, `text*: string`, `account_id?: string`, `reply_to?: number` | **实时写入。** 立即向指定群组或频道发送消息（支持 `reply_to` 引用回复）；敏感内容建议优先改用 `tg_save_draft`。 |
| `tg_reply_dm` | `reply_dm` | `chat_id*: number \| string`, `text*: string`, `account_id?: string` | **实时写入。** 立即向指定 Telegram 用户发送私信回复。 |
| `tg_react_emoji` | `react_emoji` | `chat_id*: number \| string`, `message_id*: number`, `emoji*: string`, `account_id?: string` | **表情互动。** 对指定 `message_id` 发送 Telegram 表情回应（`SendReactionRequest`）。 |

> [!NOTE]
> 如需多号并发池与自动轮换、防封随机抖动与冷却护栏、手机 Telegram 草稿箱同步批阅、或 `join_group` / `download_media` 等生产级高级能力，请查看 [Teletele Bot 商业桌面端（Pro / Studio）](https://bot.teletele.lol/pricing)。

---

## `@teletele/plugin-sdk` 插件开发指南

`@teletele/plugin-sdk` 提供了用于扩展 **Teletele Bot 桌面端 Studio** 的开源 TypeScript 清单规范与校验工具，支持开发**全栈功能插件（`teletele-feature-v1`）**和**业务风控规则包（`teletele-plugin-v1`）**。

使用 `defineFeaturePlugin` 定义 `table_crud` 类型插件后，SDK 会自动推导并注册以下能力：

- **自动生成 Agent 读写工具**：`feature_<id>_list_records`、`feature_<id>_upsert_record`、`feature_<id>_delete_record`
- **自动生成本地数据路由**：`GET /api/feature-plugins/<id>/records`、`POST /api/feature-plugins/<id>/records`、`DELETE /api/feature-plugins/<id>/records/:id`
- **支持的界面形态（`uiKind`）**：`"table_crud"`（自动生成 SQLite 表格增删改查面板）、`"custom_html"`（自定义交互式面板）、`"builtin_view"` 与 `"right_pane"`。

### 示例：合作伙伴授权货仓插件

```ts
import {
  defineFeaturePlugin,
  validateFeaturePluginManifest,
  type FeaturePluginManifest,
} from "@teletele/plugin-sdk";

export const partnerLicensesPlugin: FeaturePluginManifest = defineFeaturePlugin({
  id: "partner-licenses",
  name: "合作伙伴授权货仓",
  version: "1.0.0",
  category: "运营资产",
  iconEmoji: "🔑",
  accentColor: "#38bdf8",
  description:
    "在 Teletele Bot Studio 侧边栏管理合作伙伴激活码、席位配额与发放状态，并开放给 AI 数字员工按需检索。",
  uiKind: "table_crud",
  navSlot: {
    section: "operations",
    label: "授权货仓",
    iconName: "Package",
    order: 20,
  },
  statusColumnKey: "status",
  tableColumns: [
    { key: "partner", label: "合作方名称", type: "text", required: true, placeholder: "Acme Cloud" },
    { key: "seats", label: "授权席位", type: "number", required: true, placeholder: "10" },
    {
      key: "status",
      label: "状态",
      type: "select",
      options: ["available", "reserved", "issued", "revoked"],
      required: true,
    },
    { key: "license_key", label: "激活卡密", type: "secret", required: true },
  ],
  agentPromptGuide:
    "向 VIP 客户发放激活码前，先调用 feature_partner-licenses_list_records 筛选 status=available 的记录，并使用 tg_save_draft 提交人工复核草稿。",
});

const check = validateFeaturePluginManifest(partnerLicensesPlugin);
if (!check.valid) {
  throw new Error(`插件清单校验失败: ${check.errors.join("; ")}`);
}

// 导出 JSON 后即可在 Teletele Bot Studio 中一键热安装
console.log(JSON.stringify(partnerLicensesPlugin, null, 2));
```

---

## 零信任本地安全架构

<p align="center">
  <img src="./docs/assets/architecture-security.png" alt="零信任本地安全架构图：展示 AI 客户端、@teletele/tg-mcp、Loopback HTTP X-Agent-Token 防火墙、tg-gateway-oss 与 AES-256-GCM 加密会话库" width="100%" />
</p>

### 四大核心安全边界

1. **大模型零凭证接触** —— AI 宿主进程仅通过 `stdin`/`stdout` 与 `@teletele/tg-mcp` 交换 JSON-RPC 2.0 报文，完全无法读取 `.vault.key`、`StringSession` 或 `api_hash`。
2. **仅本机回环通信与常量时间鉴权** —— `tg-gateway-oss` 仅绑定 `127.0.0.1:18421`，所有 `/admin/v1/*` 与 `/agent/v1/tools/*` 接口均通过 `hmac.compare_digest` 常量时间比对 `X-Agent-Token`、`X-Teletele-Admin-Token` 或 `Authorization: Bearer`。
3. **AEAD 认证加密落盘** —— `SessionVault` 采用 Python `cryptography` 库的 `AESGCM`（256 位密钥 + 每次加密独立生成 12 字节 `os.urandom(12)` 随机 Nonce）加密 `session_string` 与 `api_hash`。保险库目录权限锁定 `0700`，密钥文件 `.vault.key` 权限锁定 `0600`（也支持外部环境变量 `TELETELE_VAULT_KEY` 或桌面端 Electron `safeStorage` 注入）。
4. **人类在环草稿拦截** —— `tg_save_draft` 仅将草稿写入本地 `~/.teletele-oss/drafts.json`，在不触碰 Telegram 发信接口的前提下完成 AI 起草与人工把关。

### 环境变量参考

| 环境变量 | 适用组件 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `TELETELE_SIDECAR_URL` | `@teletele/tg-mcp` | `http://127.0.0.1:18421` | `tg-gateway-oss` 本机回环服务地址。 |
| `TELETELE_GATEWAY_TOKEN` | 两者共用 | *（空）* | 访问 `/agent/v1/tools/*` 与 `/admin/v1/*` 的共享令牌，生产使用务必配置。 |
| `TELETELE_ADMIN_TOKEN` | `tg-gateway-oss` | 回退至 `TELETELE_GATEWAY_TOKEN` | 可选的独立管理令牌，用于隔离会话导入权限。 |
| `TELETELE_OSS_DATA_DIR` | `tg-gateway-oss` | `~/.teletele-oss` | 存放 `account.json`、`drafts.json` 与 `vault/` 的数据目录。 |
| `TELETELE_VAULT_KEY` | `tg-gateway-oss` | 自动生成 `.vault.key`（`0600`） | 可选的 32 字节 URL-safe Base64 主密钥（或任意口令经 SHA-256 派生）。 |
| `TG_API_ID` / `TG_API_HASH` | `tg-gateway-oss` | 内置默认值 | 可选的自定义 Telegram API 凭证（来自 `my.telegram.org`）。 |

---

## 开源版 vs Teletele Bot 商业桌面端

本仓库开源核心（`PunkSlerf/teletele-mcp`，MIT 协议）专注服务独立开发者将 **1 个本地 Telegram 账号** 快速接入各类 MCP 客户端。如果你需要开箱即用的 macOS / Windows 可视化工作站、多号防封矩阵、CRM 销售漏斗与手机远程批阅草稿，欢迎升级 **[Teletele Bot 桌面端](https://bot.teletele.lol)**。

<p align="center">
  <img src="./docs/assets/desktop-workspace-preview.png" alt="Teletele Bot 商业桌面端 Studio 实景预览：多 AI 数字员工协同工作台与 OPSEC 草稿审核卡片" width="100%" />
</p>

| 核心能力 | 开源版（`teletele-mcp` · MIT） | 桌面端免费 Trial | 桌面端 Pro | 桌面端 Studio |
| --- | :---: | :---: | :---: | :---: |
| **授权方式** | 永久免费开源（MIT） | 本机免费试用 | [查看 Pro 定价](https://bot.teletele.lol/pricing) | [查看 Studio 定价](https://bot.teletele.lol/pricing) |
| **Telegram 账号容量** | 1 个本地账号 | 1 个本地账号 | 最多 5 个账号并发 | 最多 30+ 账号矩阵 |
| **Stdio MCP（9 工具）与插件 SDK** | ✅ | ✅ | ✅ | ✅ |
| **AES-256-GCM 本地会话保险库** | ✅（`.vault.key` `0600`） | ✅（+ 系统 `safeStorage`） | ✅（+ 系统 `safeStorage`） | ✅（+ 系统 `safeStorage`） |
| **可视化工作站与 AI 数字员工** | 无界面 MCP 服务 | 1 名 AI 数字员工 | 最多 3 名 AI 数字员工 | 无限名额（`999+`） |
| **草稿审核箱（同步手机 TG 草稿箱）** | 本地 `drafts.json` | ✅ | ✅ | ✅ |
| **5 阶段 CRM 客户漏斗 + 任务看板** | — | — | ✅ | ✅ |
| **多号自动轮换与指纹防封护栏** | — | — | ✅ | ✅ |
| **自动巡检路由 / 风控雷达 / 内置浏览器** | — | — | ✅ | ✅ |
| **Teletele Cloud 官方算力点数** | 自备 MCP 客户端模型 | — | 附赠 500 点官方算力 | 附赠 2,000 点官方算力 |
| **BYOK 自带模型 Key 与自定义全栈插件** | 支持 SDK 开发 | — | — | ✅ |
| **多 Bot 协作频道 & 手机 / 局域网远程协同** | — | — | — | ✅ |

<p align="center">
  <a href="https://bot.teletele.lol/open-source">
    <img src="./docs/assets/bot-site-opensource.png" alt="Teletele Bot 开源门户网站 bot.teletele.lol/open-source" width="100%" />
  </a>
</p>

<p align="center">
  <a href="https://bot.teletele.lol"><strong>了解 Teletele Bot 桌面端 →</strong></a> &nbsp;·&nbsp;
  <a href="https://bot.teletele.lol/open-source"><strong>访问开源生态页面 →</strong></a> &nbsp;·&nbsp;
  <a href="https://bot.teletele.lol/pricing"><strong>对比 Pro / Studio 版本与定价 →</strong></a>
</p>

---

## 本地开发与校验

```bash
# 安装工作区依赖
pnpm install

# 编译 @teletele/tg-mcp 与 @teletele/plugin-sdk
pnpm build

# 执行全量 TypeScript 严格类型检查
pnpm typecheck
```

### Stdio JSON-RPC 2.0 冒烟测试

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | node ./packages/tg-mcp-server/dist/index.js
```

---

## 开源协议

基于 [MIT License](./LICENSE) 开源发布。由 Teletele 团队倾力维护 —— [bot.teletele.lol](https://bot.teletele.lol)。
