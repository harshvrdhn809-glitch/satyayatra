"""One-click launcher: relay + Cloudflare tunnel + agent, then shows a QR code for the phone."""
import asyncio
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
SECRET_FILE = HERE / "secret.txt"
PORT = 8765
CF_URL = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"

if not SECRET_FILE.exists():
    SECRET_FILE.write_text(secrets.token_urlsafe(18))
os.environ["RD_SECRET"] = SECRET_FILE.read_text().strip()

from aiohttp import web  # noqa: E402
import agent  # noqa: E402
import server  # noqa: E402


def find_cloudflared() -> str:
    exe = os.environ.get("RD_CLOUDFLARED") or shutil.which("cloudflared")
    if exe:
        return exe
    local = HERE / "cloudflared.exe"
    if not local.exists():
        if sys.platform != "win32":
            raise SystemExit("Install cloudflared first.")
        print("Downloading cloudflared (one time, ~60 MB)...")
        urllib.request.urlretrieve(CF_URL, local)
    return str(local)


def start_tunnel(on_url):
    proc = subprocess.Popen(
        [find_cloudflared(), "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{PORT}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )

    def read():
        found = False
        for line in proc.stderr:
            m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
            if m and not found:
                found = True
                on_url(m.group(0))
        print("Tunnel stopped.")

    threading.Thread(target=read, daemon=True).start()
    return proc


def show_link(url: str):
    link = f"{url}/#k={os.environ['RD_SECRET']}"
    print("\n" + "=" * 60)
    print(" READY! Scan the QR code with your phone camera, or open:")
    print(" " + link)
    print("=" * 60 + "\n Keep this window open. Close it to stop.\n")
    try:
        import qrcode
        png = HERE / "phone-qr.png"
        qrcode.make(link).save(png)
        if sys.platform == "win32":
            os.startfile(png)  # noqa: S606
    except Exception as e:  # QR is a convenience only
        print("(QR not shown:", e, ")")


async def main():
    runner = web.AppRunner(server.make_app())
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", PORT).start()
    print("Relay running. Starting tunnel (takes ~10 s)...")
    tunnel = start_tunnel(show_link)
    try:
        await agent.main(f"ws://127.0.0.1:{PORT}/ws/agent")
    finally:
        tunnel.terminate()
        await runner.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
