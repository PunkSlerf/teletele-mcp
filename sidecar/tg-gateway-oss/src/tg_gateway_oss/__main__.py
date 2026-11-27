"""Module entrypoint supporting both `python -m tg_gateway_oss` and PyInstaller --onefile."""

from __future__ import annotations

from tg_gateway_oss.cli import main

if __name__ == "__main__":
    main()
