from __future__ import annotations

import os
import socket
import sys
import threading
import time
from pathlib import Path

from dotenv import dotenv_values, load_dotenv


APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
load_dotenv(APP_DIR / ".env")
os.environ.setdefault("WEB_HOST", "127.0.0.1")
os.environ.setdefault("WEB_PORT", "8765")


def start_web() -> None:
    try:
        from web.server import main as web_main

        web_main()
    except Exception as exc:
        print(f"Playerok site stopped: {exc}")


def start_bot() -> None:
    try:
        from bot.main import main as bot_main

        bot_main()
    except SystemExit as exc:
        print(f"Telegram bot stopped: {exc}")
    except Exception as exc:
        print(f"Telegram bot error: {exc}")


def config_ready() -> bool:
    values = dotenv_values(APP_DIR / ".env")
    return all(str(values.get(name) or "").strip() for name in (
        "TELEGRAM_BOT_TOKEN", "TELEGRAM_ADMIN_ID", "PLAYEROK_COOKIES", "WEB_ACCESS_PASSWORD"
    ))


def wait_for_website(port: int, timeout: float = 15) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=.5):
                return True
        except OSError:
            time.sleep(.25)
    return False


def main() -> None:
    port = int(os.getenv("WEB_PORT", "8765"))
    website_thread = threading.Thread(target=start_web, name="playerok-site", daemon=True)
    website_thread.start()
    if not wait_for_website(port):
        print(f"Playerok site did not start. Check whether port {port} is already in use.")
        input("Press Enter to close.")
        return

    print(f"Playerok site: http://127.0.0.1:{port}")

    if config_ready():
        threading.Thread(target=start_bot, name="playerok-telegram-bot", daemon=True).start()
        print("Telegram notification service is starting. Open the site in your browser.")
    else:
        print("Set Telegram, Playerok and WEB_ACCESS_PASSWORD settings in .env, then restart this app.")

    try:
        while website_thread.is_alive():
            website_thread.join(timeout=1)
    except KeyboardInterrupt:
        print("Closing Playerok Studio…")


if __name__ == "__main__":
    main()
