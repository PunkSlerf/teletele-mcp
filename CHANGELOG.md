# Changelog

All notable changes to **Teletele MCP & Plugin SDK** (`PunkSlerf/teletele-mcp`) are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [0.1.0] - 2026-11-27

### English

Initial MIT-licensed open-source release of the local-first Telegram MCP server, TypeScript Plugin SDK, and AES-256-GCM encrypted Telethon sidecar gateway.

#### Added
- **`@teletele/tg-mcp` (`packages/tg-mcp-server`)**:
  - Zero-dependency Node.js (`>= 22`) stdio JSON-RPC 2.0 MCP server (`protocolVersion: "2024-11-05"`).
  - Exposes 9 allowlisted Telegram tools: `tg_list_accounts`, `tg_list_groups`, `tg_read_messages`, `tg_read_dm`, `tg_search_messages`, `tg_save_draft`, `tg_send_group_msg`, `tg_reply_dm`, and `tg_react_emoji`.
  - Scoped `X-Agent-Token` and `Authorization: Bearer` forwarding over local loopback HTTP (`127.0.0.1:18421`).
- **`@teletele/plugin-sdk` (`packages/plugin-sdk`)**:
  - Strongly typed manifest builders (`defineFeaturePlugin`, `validateFeaturePluginManifest`) for full-stack Feature Plugins (`teletele-feature-v1`) and Business Rule Packs (`teletele-plugin-v1`).
  - Automatic `table_crud` tool and REST CRUD route derivation for Teletele Bot Desktop Studio.
- **`tg-gateway-oss` (`sidecar/tg-gateway-oss`)**:
  - Single-account Python (`>= 3.11`) FastAPI + Telethon loopback gateway.
  - Local `SessionVault` encrypting Telegram `StringSession` and `api_hash` at rest with AES-256-GCM (256-bit key, 96-bit CSPRNG nonce per secret, `0700`/`0600` POSIX permissions, optional `TELETELE_VAULT_SECRET` / `TELETELE_VAULT_KEY`).
  - Constant-time `hmac.compare_digest` token verification, rich media fallback classification (`extract_message_media_meta`), and local draft staging (`~/.teletele-oss/drafts.json`).
  - Standalone CLI entrypoint (`tg-gateway-oss` / `python -m tg_gateway_oss`) supporting `--version`, `--help`, `--host`, and `--port`.
- **Pre-Built Multi-Platform Release Artifacts & CI**:
  - Automated GitHub Actions CI (`ci.yml`) and multi-platform Release pipeline (`release.yml`).
  - Zero-build quickstart bundles (`teletele-mcp-v0.1.0-quickstart.tar.gz` / `.zip`), packable npm tarballs (`teletele-tg-mcp-0.1.0.tgz`, `teletele-plugin-sdk-0.1.0.tgz`), standalone `tg-gateway-oss` binaries for `macos-arm64`, `linux-x64`, and `windows-x64`, plus `SHA256SUMS.txt`.
- **Bilingual Documentation & Visual Showcases**:
  - Flagship English (`README.md`) and Simplified Chinese (`README.zh-CN.md`) guides with 2x Retina showcases and zero-trust architecture diagrams.

---

### 简体中文

Teletele MCP、TypeScript 插件开发 SDK 与本地 AES-256-GCM 加密 Telethon 网关的首次 MIT 开源正式版发布。

#### 新增特性
- **`@teletele/tg-mcp`（`packages/tg-mcp-server`）**：
  - 零第三方运行时依赖的 Node.js（`>= 22`）Stdio JSON-RPC 2.0 MCP 服务（协议版本 `2024-11-05`）。
  - 暴露 9 个白名单 Telegram 工具：`tg_list_accounts`、`tg_list_groups`、`tg_read_messages`、`tg_read_dm`、`tg_search_messages`、`tg_save_draft`、`tg_send_group_msg`、`tg_reply_dm`、`tg_react_emoji`。
  - 通过本机回环 HTTP（`127.0.0.1:18421`）携带 `X-Agent-Token` 与 `Authorization: Bearer` 安全转发调用。
- **`@teletele/plugin-sdk`（`packages/plugin-sdk`）**：
  - 提供强类型清单构建与校验工具（`defineFeaturePlugin`、`validateFeaturePluginManifest`），支持全栈功能插件（`teletele-feature-v1`）与业务规则包（`teletele-plugin-v1`）。
  - 为 `table_crud` 插件自动推导 Agent 读写工具与本地 REST 路由，可热安装至 Teletele Bot Desktop Studio。
- **`tg-gateway-oss`（`sidecar/tg-gateway-oss`）**：
  - 单账号 Python（`>= 3.11`）FastAPI + Telethon 本地回环 Sidecar 网关。
  - 内置 `SessionVault`，采用 AES-256-GCM（256 位主密钥 + 每次加密独立 96 位随机 Nonce + `0700`/`0600` 目录与密钥权限）本地加密 `StringSession` 与 `api_hash`。
  - 支持 `hmac.compare_digest` 常量时间令牌校验、富媒体消息结构化占位解析与本地草稿箱暂存（`~/.teletele-oss/drafts.json`）。
  - 新增独立命令行入口（`tg-gateway-oss` / `python -m tg_gateway_oss`），支持 `--version`、`--help`、`--host` 与 `--port`。
- **多平台预编译发布包与自动化流水线**：
  - 新增 GitHub Actions 持续集成（`ci.yml`）与多平台自动发版流水线（`release.yml`）。
  - 提供开箱即用 Quickstart 预编译包（`.tar.gz` / `.zip`）、npm 离线包（`.tgz`）、macOS arm64 / Linux x64 / Windows x64 独立 `tg-gateway-oss` 二进制及 `SHA256SUMS.txt` 校验清单。
- **双语旗舰文档与高清视觉架构图**：
  - 提供英文（`README.md`）与简体中文（`README.zh-CN.md`）完整接入文档、2x Retina 演示截图与零信任安全架构图。
