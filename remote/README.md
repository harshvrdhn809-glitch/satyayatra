# My Remote — phone controls laptop (iPhone + Android)

```
 Laptop agent ──outbound wss──▶  Relay server  ◀──wss── Phone browser (PWA)
 (screen + input)               (pairs the two)        (touch + keyboard)
```
No port-forwarding: the laptop only makes an outbound connection.

## One-click (Windows)
Double-click `start.bat`. It installs packages, starts the relay + a Cloudflare tunnel + the agent,
and opens a QR code. Scan it with the phone camera — it connects without typing the secret.
The link changes on every start (free tunnel), so scan the new QR each time.
The secret is stored in `secret.txt` (auto-generated; delete it to make a new one).
Tip: right-click `start.bat` → Send to → Desktop (create shortcut).

## Manual setup
### 1. Relay (any always-on machine with HTTPS)
```
pip install aiohttp
RD_SECRET='a-long-random-passphrase' python server.py     # port 8765
```
Put HTTPS in front (Cloudflare Tunnel / Caddy / nginx) — the phone needs `https://` and `wss://`.
Quick start with no server: run it on the laptop and `cloudflared tunnel --url http://localhost:8765`.

### 2. Laptop agent
```
pip install -r requirements.txt
RD_SECRET='same-passphrase' python agent.py wss://YOUR-HOST/ws/agent
```
Windows: run in PowerShell with `$env:RD_SECRET='...'`. macOS: grant Screen Recording + Accessibility to your terminal.
Linux: X11 only (Wayland blocks capture/input).

### 3. Phone
Open `https://YOUR-HOST/`, enter the passphrase. Add to Home Screen (iOS Share → Add to Home Screen; Android ⋮ → Install).

Gestures (Trackpad mode): drag = move · tap = click · two-finger tap = right-click ·
two-finger drag = scroll · tap then touch-and-hold = drag.
Zoom: pinch with two fingers (or ＋/－ buttons, Fit to reset); when zoomed, two-finger drag pans and the
view follows the cursor. Zooming in switches the laptop to a sharper 1920px stream automatically. "Direct touch" button switches to absolute pointing.

## Security
- Secret is checked with constant-time compare; 5 failures / 5 min lock the IP out. Use 16+ random chars.
- Anyone with the secret fully controls the laptop. Frames are NOT end-to-end encrypted — the relay sees them. Run the relay yourself.
- Only one phone at a time; the agent only captures while a phone is connected.

## Limits / next steps
JPEG-over-WebSocket (about 10 fps) is simple and works through any network. For smoother video: WebRTC (aiortc) with the relay as signaling. Clipboard sync and file transfer are not built yet.
