"""Open-source single-account FastAPI + Telethon gateway for @teletele/tg-mcp."""

from __future__ import annotations

import hmac
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from telethon import TelegramClient
from telethon.sessions import StringSession

from .media_utils import extract_message_media_meta
from .vault import SessionVault


class ImportSessionReq(BaseModel):
    account_id: str = "primary"
    phone: str = ""
    session_string: str
    api_id: Optional[int] = None
    api_hash: Optional[str] = None


class ToolCallReq(BaseModel):
    arguments: Dict[str, Any] = Field(default_factory=dict)


class OssSidecarState:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.vault = SessionVault(self.data_dir / "vault")
        self.config_file = self.data_dir / "account.json"
        self.drafts_file = self.data_dir / "drafts.json"
        self.client: Optional[TelegramClient] = None
        self.account_meta: Optional[Dict[str, Any]] = self._load_meta()

    def _load_meta(self) -> Optional[Dict[str, Any]]:
        if not self.config_file.is_file():
            return None
        try:
            return json.loads(self.config_file.read_text(encoding="utf-8"))
        except Exception:
            return None

    def save_account(
        self,
        account_id: str,
        phone: str,
        session_string: str,
        api_id: int,
        api_hash: str,
    ) -> Dict[str, Any]:
        if self.account_meta and self.account_meta.get("account_id") != account_id:
            raise HTTPException(
                status_code=403,
                detail="OSS edition supports only 1 local Telegram account.",
            )
        encrypted_session = self.vault.encrypt_str(session_string)
        encrypted_hash = self.vault.encrypt_str(api_hash)
        meta = {
            "account_id": account_id,
            "phone": phone,
            "api_id": api_id,
            "encrypted_session": encrypted_session,
            "encrypted_hash": encrypted_hash,
        }
        self.config_file.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        self.account_meta = meta
        return {"account_id": account_id, "phone": phone, "edition": "oss"}

    async def get_client(self) -> TelegramClient:
        if not self.account_meta:
            raise HTTPException(
                status_code=404,
                detail="No local Telegram account configured yet.",
            )
        if self.client is None:
            session_str = self.vault.decrypt_str(self.account_meta["encrypted_session"])
            api_hash = self.vault.decrypt_str(self.account_meta["encrypted_hash"])
            api_id = int(self.account_meta["api_id"])
            self.client = TelegramClient(StringSession(session_str), api_id, api_hash)
        if not self.client.is_connected():
            await self.client.connect()
        return self.client

    def save_local_draft(self, chat_id: Any, text: str) -> Dict[str, Any]:
        drafts: List[Dict[str, Any]] = []
        if self.drafts_file.is_file():
            try:
                drafts = json.loads(self.drafts_file.read_text(encoding="utf-8"))
            except Exception:
                drafts = []
        item = {
            "id": f"draft_{len(drafts) + 1}",
            "chat_id": chat_id,
            "text": text,
            "status": "pending",
        }
        drafts.append(item)
        self.drafts_file.write_text(json.dumps(drafts, indent=2), encoding="utf-8")
        return item


def create_oss_app(data_dir: Optional[Path] = None) -> FastAPI:
    resolved_dir = data_dir or Path(
        os.getenv("TELETELE_OSS_DATA_DIR")
        or os.getenv("TELETELE_DATA_DIR")
        or "~/.teletele-oss"
    ).expanduser()
    state = OssSidecarState(resolved_dir)
    gateway_token = os.getenv("TELETELE_GATEWAY_TOKEN", "").strip()
    admin_token = os.getenv("TELETELE_ADMIN_TOKEN", gateway_token).strip()

    app = FastAPI(title="Teletele OSS Telegram Gateway", version="0.1.0")

    def require_token(
        x_agent_token: Optional[str] = Header(default=None, alias="X-Agent-Token"),
        x_teletele_admin_token: Optional[str] = Header(
            default=None, alias="X-Teletele-Admin-Token"
        ),
        authorization: Optional[str] = Header(default=None, alias="Authorization"),
    ) -> None:
        expected = gateway_token or admin_token
        if not expected:
            return
        provided = (x_agent_token or x_teletele_admin_token or "").strip()
        if not provided and authorization and authorization.lower().startswith("bearer "):
            provided = authorization[7:].strip()
        if not provided or not hmac.compare_digest(provided, expected):
            raise HTTPException(status_code=401, detail="Invalid gateway token")

    @app.get("/health")
    async def health() -> Dict[str, Any]:
        return {
            "ok": True,
            "edition": "oss",
            "max_accounts": 1,
            "account_configured": state.account_meta is not None,
        }

    @app.post("/admin/v1/import-session", dependencies=[Depends(require_token)])
    async def import_session(req: ImportSessionReq) -> Dict[str, Any]:
        api_id = int(req.api_id or os.getenv("TG_API_ID", "2040"))
        api_hash = str(
            req.api_hash or os.getenv("TG_API_HASH", "b18441a1ff607e10a989891a5462e627")
        )
        summary = state.save_account(
            req.account_id, req.phone, req.session_string, api_id, api_hash
        )
        return {"ok": True, "account": summary}

    @app.post("/agent/v1/tools/{tool_name}", dependencies=[Depends(require_token)])
    async def call_tool(tool_name: str, req: ToolCallReq) -> Dict[str, Any]:
        args = req.arguments or {}
        if tool_name == "list_accounts":
            if not state.account_meta:
                return {"ok": True, "accounts": []}
            return {
                "ok": True,
                "accounts": [
                    {
                        "account_id": state.account_meta["account_id"],
                        "phone": state.account_meta["phone"],
                        "edition": "oss",
                    }
                ],
            }

        if tool_name == "save_draft":
            draft = state.save_local_draft(args["chat_id"], str(args["text"]))
            return {"ok": True, "draft": draft}

        client = await state.get_client()
        if tool_name == "list_groups":
            limit = int(args.get("limit", 30))
            dialogs = []
            async for d in client.iter_dialogs(limit=limit):
                dialogs.append({"chat_id": d.id, "title": d.title, "is_group": d.is_group})
            return {"ok": True, "dialogs": dialogs}

        if tool_name in ("read_messages", "read_dm"):
            chat_id = int(args["chat_id"])
            limit = int(args.get("limit", 20))
            msgs = []
            async for m in client.iter_messages(chat_id, limit=limit):
                meta = extract_message_media_meta(m)
                msgs.append(
                    {
                        "id": m.id,
                        "text": m.raw_text or meta["fallback_text"],
                        "sender_id": m.sender_id,
                        "date": m.date.isoformat() if m.date else None,
                    }
                )
            return {"ok": True, "messages": msgs}

        if tool_name == "search_messages":
            query = str(args["query"])
            chat_id = args.get("chat_id")
            limit = int(args.get("limit", 20))
            entity = int(chat_id) if chat_id is not None else None
            msgs = []
            async for m in client.iter_messages(entity, search=query, limit=limit):
                msgs.append({"id": m.id, "chat_id": m.chat_id, "text": m.raw_text or ""})
            return {"ok": True, "messages": msgs}

        if tool_name in ("send_group_msg", "reply_dm"):
            chat_id = int(args["chat_id"])
            sent = await client.send_message(
                chat_id,
                str(args["text"]),
                reply_to=args.get("reply_to"),
            )
            return {"ok": True, "message_id": sent.id}

        if tool_name == "react_emoji":
            from telethon.tl.functions.messages import SendReactionRequest
            from telethon.tl.types import ReactionEmoji

            await client(
                SendReactionRequest(
                    peer=int(args["chat_id"]),
                    msg_id=int(args["message_id"]),
                    reaction=[ReactionEmoji(emoticon=str(args["emoji"]))],
                )
            )
            return {"ok": True}

        raise HTTPException(status_code=404, detail=f"Unsupported OSS tool: {tool_name}")

    return app


app = create_oss_app()
