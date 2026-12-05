"""One-click launcher: relay + Cloudflare tunnel + agent, then shows a QR code for the phone."""
import asyncio
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import json
import urllib.request
import webbrowser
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


def find_tailscale() -> str | None:
    exe = shutil.which("tailscale")
    for p in (r"C:\Program Files\Tailscale\tailscale.exe", r"C:\Program Files (x86)\Tailscale\tailscale.exe"):
        if not exe and Path(p).exists():
            exe = p
    return exe


def run(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:  # `serve` waits forever when HTTPS isn't enabled yet
        out = e.stdout or b""
        out += e.stderr or b""
        return -1, out.decode(errors="replace") if isinstance(out, bytes) else out


def setup_tailscale():
    """Returns (permanent_url, extra_bind_ip) or None to fall back to the Cloudflare quick tunnel."""
    ts = find_tailscale()
    if not ts or os.environ.get("RD_NO_TAILSCALE"):
        return None
    code, out = run([ts, "status", "--json"])
    try:
        st = json.loads(out[out.index("{"):])
    except ValueError:
        st = {}
    if st.get("BackendState") != "Running":
        print("Tailscale is installed but not logged in/connected. Open the Tailscale app and log in.")
        print("Using a temporary Cloudflare link this time.")
        return None
    me = st.get("Self", {})
    dns = (me.get("DNSName") or "").rstrip(".")
    ip = next((a for a in me.get("TailscaleIPs", []) if "." in a), None)
    if dns:
        code, out = run([ts, "serve", "--bg", str(PORT)], timeout=int(os.environ.get("RD_TS_TIMEOUT", "20")))
        if code == 0:
            return f"https://{dns}", None
        m = re.search(r"https://login\.tailscale\.com/\S+", out)
        if m:
            print("\n>>> One-time step: allow HTTPS for your Tailscale network in the page that just opened,")
            print(">>> then close this window and start again. Using the plain address for now.\n")
            webbrowser.open(m.group(0))
        else:
            print("tailscale serve failed:", out.strip()[:300])
    if ip:
        return f"http://{ip}:{PORT}", ip
    return None


def show_link(url: str, permanent=False):
    link = f"{url}/#k={os.environ['RD_SECRET']}"
    (HERE / "phone-link.txt").write_text(link)
    print("\n" + "=" * 60)
    if permanent:
        print(" READY (Tailscale, permanent link). Phone needs the Tailscale app ON.")
        print(" First time: scan the QR, then Add to Home Screen. After that just tap the icon.")
    else:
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
    tunnel = None
    ts = await asyncio.to_thread(setup_tailscale)
    if ts:
        url, bind_ip = ts
        if bind_ip:  # no HTTPS yet: listen on the private Tailscale address only
            await web.TCPSite(runner, bind_ip, PORT).start()
        show_link(url, permanent=True)
    else:
        print("Relay running. Starting temporary Cloudflare tunnel (takes ~10 s)...")
        tunnel = start_tunnel(show_link)
    try:
        await agent.main(f"ws://127.0.0.1:{PORT}/ws/agent")
    finally:
        if tunnel:
            tunnel.terminate()
        await runner.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
