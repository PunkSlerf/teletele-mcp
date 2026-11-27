"""Standalone CLI entrypoint for teletele-tg-gateway-oss."""

from __future__ import annotations

import argparse
import os
import sys
from typing import Optional, Sequence

import uvicorn

from tg_gateway_oss.server import create_oss_app

__version__ = "0.1.0"
PROG_NAME = "teletele-tg-gateway-oss"

ENV_EPILOG = """Environment variables:
  TELETELE_HOST            Bind address (default: 127.0.0.1)
  TELETELE_PORT            Bind port (default: 18421)
  TELETELE_GATEWAY_TOKEN   Shared bearer/X-Agent-Token required on tool & admin routes
  TELETELE_VAULT_SECRET    Optional master secret for AES-256-GCM vault (alias: TELETELE_VAULT_KEY)
  TELETELE_DATA_DIR        Local data directory for encrypted vault & drafts (alias: TELETELE_OSS_DATA_DIR, default: ~/.teletele-oss)
  TELETELE_LOG_LEVEL       Uvicorn log level (default: info)
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tg-gateway-oss",
        description="Open-source single-account FastAPI + Telethon gateway with AES-256-GCM local vault.",
        epilog=ENV_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"{PROG_NAME} {__version__}",
    )
    parser.add_argument(
        "--host",
        default=None,
        help="Override bind address (defaults to TELETELE_HOST or 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Override bind port (defaults to TELETELE_PORT or 18421)",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Bridge documented standalone env var names to internal server/vault env vars.
    if os.environ.get("TELETELE_DATA_DIR") and not os.environ.get("TELETELE_OSS_DATA_DIR"):
        os.environ["TELETELE_OSS_DATA_DIR"] = os.environ["TELETELE_DATA_DIR"]
    if os.environ.get("TELETELE_VAULT_SECRET") and not os.environ.get("TELETELE_VAULT_KEY"):
        os.environ["TELETELE_VAULT_KEY"] = os.environ["TELETELE_VAULT_SECRET"]

    host = args.host or os.environ.get("TELETELE_HOST", "127.0.0.1")
    port = args.port if args.port is not None else int(os.environ.get("TELETELE_PORT", "18421"))
    log_level = os.environ.get("TELETELE_LOG_LEVEL", "info")

    app = create_oss_app()
    uvicorn.run(app, host=host, port=port, log_level=log_level)


if __name__ == "__main__":
    main(sys.argv[1:])
