"""Rich Telegram message media classification & metadata extraction helpers."""

from __future__ import annotations

import mimetypes
from typing import Any, Dict, Optional

from telethon.tl.types import (
    DocumentAttributeAnimated,
    DocumentAttributeAudio,
    DocumentAttributeFilename,
    DocumentAttributeSticker,
    DocumentAttributeVideo,
    MessageMediaContact,
    MessageMediaGeo,
    MessageMediaGeoLive,
    MessageMediaPhoto,
    MessageMediaPoll,
    MessageMediaWebPage,
)


def _poll_question_text(poll_obj: Any) -> str:
    q = getattr(poll_obj, "question", None)
    if isinstance(q, str):
        return q
    if q is not None and hasattr(q, "text"):
        return str(getattr(q, "text") or "")
    return str(q or "")


def extract_message_media_meta(msg: Any) -> Dict[str, Any]:
    """Classify a Telethon Message into structured media metadata and non-empty fallback text."""
    action = getattr(msg, "action", None)
    media = getattr(msg, "media", None)

    if action is not None and media is None:
        return {
            "has_media": False,
            "is_voice": False,
            "media_kind": "service",
            "media_mime": None,
            "media_filename": None,
            "media_size": None,
            "media_emoji": None,
            "fallback_text": "[系统消息]",
        }

    # WebPage previews alone are link unfurls, not downloadable attachments
    if media is None or isinstance(media, MessageMediaWebPage):
        return {
            "has_media": False,
            "is_voice": False,
            "media_kind": None,
            "media_mime": None,
            "media_filename": None,
            "media_size": None,
            "media_emoji": None,
            "fallback_text": "",
        }

    if isinstance(media, MessageMediaPoll):
        poll = getattr(media, "poll", None)
        q_txt = _poll_question_text(poll).strip()
        return {
            "has_media": False,
            "is_voice": False,
            "media_kind": "poll",
            "media_mime": None,
            "media_filename": None,
            "media_size": None,
            "media_emoji": None,
            "fallback_text": f"[📊 投票: {q_txt[:80]}]" if q_txt else "[📊 投票]",
        }

    if isinstance(media, MessageMediaContact):
        parts = [
            p
            for p in (
                getattr(media, "first_name", None),
                getattr(media, "last_name", None),
            )
            if p
        ]
        name = " ".join(parts) or getattr(media, "phone_number", "") or "联系人"
        phone = getattr(media, "phone_number", "") or ""
        label = f"{name} ({phone})".strip() if phone else name
        return {
            "has_media": False,
            "is_voice": False,
            "media_kind": "contact",
            "media_mime": None,
            "media_filename": None,
            "media_size": None,
            "media_emoji": None,
            "fallback_text": f"[👤 名片: {label}]",
        }

    if isinstance(media, (MessageMediaGeo, MessageMediaGeoLive)):
        return {
            "has_media": False,
            "is_voice": False,
            "media_kind": "location",
            "media_mime": None,
            "media_filename": None,
            "media_size": None,
            "media_emoji": None,
            "fallback_text": "[📍 位置信息]",
        }

    file_obj = getattr(msg, "file", None)
    mime = getattr(file_obj, "mime_type", None)
    filename = getattr(file_obj, "name", None)
    size = getattr(file_obj, "size", None)
    if size is not None:
        try:
            size = int(size)
        except Exception:
            size = None

    # 1) Photos
    if isinstance(media, MessageMediaPhoto) or getattr(msg, "photo", None) is not None:
        return {
            "has_media": True,
            "is_voice": False,
            "media_kind": "photo",
            "media_mime": str(mime or "image/jpeg"),
            "media_filename": str(filename) if filename else None,
            "media_size": size,
            "media_emoji": None,
            "fallback_text": "[🖼️ 图片]",
        }

    # 2) Documents: inspect Document attributes cleanly before generic fallback
    doc = getattr(msg, "document", None) or getattr(media, "document", None)
    attrs = list(getattr(doc, "attributes", None) or []) if doc is not None else []
    doc_mime = mime or getattr(doc, "mime_type", None)
    doc_size = size if size is not None else getattr(doc, "size", None)
    if doc_size is not None:
        try:
            doc_size = int(doc_size)
        except Exception:
            doc_size = None

    sticker_attr = next(
        (a for a in attrs if isinstance(a, DocumentAttributeSticker)), None
    )
    audio_attr = next((a for a in attrs if isinstance(a, DocumentAttributeAudio)), None)
    video_attr = next((a for a in attrs if isinstance(a, DocumentAttributeVideo)), None)
    is_animated = any(isinstance(a, DocumentAttributeAnimated) for a in attrs)
    fn_attr = next(
        (a for a in attrs if isinstance(a, DocumentAttributeFilename)), None
    )
    if not filename and fn_attr is not None:
        filename = getattr(fn_attr, "file_name", None)

    is_sticker = bool(getattr(msg, "sticker", None)) or sticker_attr is not None
    if is_sticker:
        emoji = (
            getattr(sticker_attr, "alt", None)
            or getattr(file_obj, "emoji", None)
            or ""
        )
        st_mime = str(doc_mime or "image/webp")
        return {
            "has_media": True,
            "is_voice": False,
            "media_kind": "sticker",
            "media_mime": st_mime,
            "media_filename": str(filename) if filename else None,
            "media_size": doc_size,
            "media_emoji": str(emoji) if emoji else None,
            "fallback_text": f"[😀 贴纸 {emoji}]" if emoji else "[😀 贴纸]",
        }

    is_voice = bool(getattr(msg, "voice", False)) or bool(
        audio_attr is not None and getattr(audio_attr, "voice", False)
    )
    if is_voice:
        return {
            "has_media": True,
            "is_voice": True,
            "media_kind": "voice",
            "media_mime": str(doc_mime or "audio/ogg"),
            "media_filename": str(filename) if filename else None,
            "media_size": doc_size,
            "media_emoji": None,
            "fallback_text": "[🎤 语音消息]",
        }

    is_audio = (
        bool(getattr(msg, "audio", False))
        or audio_attr is not None
        or (isinstance(doc_mime, str) and doc_mime.startswith("audio/"))
    )
    if is_audio:
        return {
            "has_media": True,
            "is_voice": False,
            "media_kind": "audio",
            "media_mime": str(doc_mime or "audio/mpeg"),
            "media_filename": str(filename) if filename else None,
            "media_size": doc_size,
            "media_emoji": None,
            "fallback_text": f"[🎵 音频: {filename}]" if filename else "[🎵 音频]",
        }

    is_gif = (
        bool(getattr(msg, "gif", False))
        or is_animated
        or doc_mime == "image/gif"
    )
    if is_gif:
        return {
            "has_media": True,
            "is_voice": False,
            "media_kind": "gif",
            "media_mime": str(doc_mime or "video/mp4"),
            "media_filename": str(filename) if filename else None,
            "media_size": doc_size,
            "media_emoji": None,
            "fallback_text": "[🎞️ 动图 GIF]",
        }

    is_video = (
        bool(getattr(msg, "video", False))
        or bool(getattr(msg, "video_note", False))
        or video_attr is not None
        or (isinstance(doc_mime, str) and doc_mime.startswith("video/"))
    )
    if is_video:
        return {
            "has_media": True,
            "is_voice": False,
            "media_kind": "video",
            "media_mime": str(doc_mime or "video/mp4"),
            "media_filename": str(filename) if filename else None,
            "media_size": doc_size,
            "media_emoji": None,
            "fallback_text": "[🎬 视频]",
        }

    # Image sent as uncompressed document file (e.g. .png/.webp)
    if isinstance(doc_mime, str) and doc_mime.startswith("image/"):
        return {
            "has_media": True,
            "is_voice": False,
            "media_kind": "photo",
            "media_mime": doc_mime,
            "media_filename": str(filename) if filename else None,
            "media_size": doc_size,
            "media_emoji": None,
            "fallback_text": "[🖼️ 图片]",
        }

    # Generic downloadable document / archive / PDF / etc.
    if doc is not None or file_obj is not None or media is not None:
        guessed_mime = doc_mime
        if not guessed_mime and filename:
            guessed_mime = mimetypes.guess_type(str(filename))[0]
        fname_str = str(filename) if filename else "未命名文件"
        return {
            "has_media": True,
            "is_voice": False,
            "media_kind": "document",
            "media_mime": str(guessed_mime or "application/octet-stream"),
            "media_filename": str(filename) if filename else None,
            "media_size": doc_size,
            "media_emoji": None,
            "fallback_text": f"[📎 文件: {fname_str}]",
        }

    return {
        "has_media": False,
        "is_voice": False,
        "media_kind": None,
        "media_mime": None,
        "media_filename": None,
        "media_size": None,
        "media_emoji": None,
        "fallback_text": "",
    }
