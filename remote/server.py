"""Relay server: pairs ONE laptop agent with ONE phone viewer.

Run:  RD_SECRET='long-random-passphrase' python server.py
Put it behind HTTPS (Caddy / nginx / Cloudflare Tunnel) so the phone uses wss://.
"""
import asyncio
import hmac
import json
import os
import time
from pathlib import Path

from aiohttp import WSMsgType, web

SECRET = os.environ.get("RD_SECRET", "")
WEB = Path(__file__).parent / "web"
AUTH_TIMEOUT = 10
MAX_FAILS, FAIL_WINDOW = 5, 300  # per-IP lockout

fails: dict[str, list[float]] = {}


def locked(ip: str) -> bool:
    now = time.time()
    fails[ip] = [t for t in fails.get(ip, []) if now - t < FAIL_WINDOW]
    return len(fails[ip]) >= MAX_FAILS


def ok_secret(given: str) -> bool:
    return bool(SECRET) and hmac.compare_digest(given.encode(), SECRET.encode())


SEND_TIMEOUT = 10  # a phone that can't take data for this long is treated as gone


class Room:
    agent: web.WebSocketResponse | None = None
    viewer: web.WebSocketResponse | None = None
    frame: bytes | None = None          # only the newest frame is kept; older ones are dropped
    frame_ready = asyncio.Event()


room = Room()


async def authenticate(ws: web.WebSocketResponse, ip: str) -> bool:
    if locked(ip):
        await ws.close(code=4429, message=b"too many attempts")
        return False
    try:
        msg = await ws.receive(timeout=AUTH_TIMEOUT)
        data = json.loads(msg.data) if msg.type == WSMsgType.TEXT else {}
    except (asyncio.TimeoutError, ValueError):
        data = {}
    if data.get("t") == "auth" and ok_secret(str(data.get("secret", ""))):
        return True
    fails.setdefault(ip, []).append(time.time())
    await ws.close(code=4401, message=b"bad secret")
    return False


async def safe_send(ws, *, text=None, data=None):
    """Send without ever stalling the caller for long; drop the peer if it is stuck."""
    if ws is None or ws.closed:
        return
    try:
        coro = ws.send_str(text) if text is not None else ws.send_bytes(data)
        await asyncio.wait_for(coro, SEND_TIMEOUT)
    except (ConnectionError, asyncio.TimeoutError, RuntimeError):
        asyncio.ensure_future(ws.close())


async def frame_pump(ws: web.WebSocketResponse):
    """Per-viewer sender: delivers the latest frame, skipping any it was too slow for."""
    while not ws.closed:
        await room.frame_ready.wait()
        room.frame_ready.clear()
        data, room.frame = room.frame, None
        if data is not None:
            await safe_send(ws, data=data)


async def agent_ws(request: web.Request):
    ws = web.WebSocketResponse(max_msg_size=8 * 1024 * 1024, heartbeat=20)
    await ws.prepare(request)
    if not await authenticate(ws, request.remote or "?"):
        return ws
    if room.agent and not room.agent.closed:
        await room.agent.close()  # newest agent wins
    room.agent = ws
    await safe_send(ws, text=json.dumps({"t": "viewer", "on": bool(room.viewer and not room.viewer.closed)}))
    await safe_send(room.viewer, text=json.dumps({"t": "agent", "on": True}))
    try:
        async for msg in ws:
            if msg.type == WSMsgType.BINARY:
                room.frame = msg.data          # hand off; never wait on the phone here
                room.frame_ready.set()
            elif msg.type == WSMsgType.TEXT:
                asyncio.ensure_future(safe_send(room.viewer, text=msg.data))
    finally:
        if room.agent is ws:
            room.agent = None
            await safe_send(room.viewer, text=json.dumps({"t": "agent", "on": False}))
    return ws


async def viewer_ws(request: web.Request):
    ws = web.WebSocketResponse(max_msg_size=64 * 1024, heartbeat=10)
    await ws.prepare(request)
    if not await authenticate(ws, request.remote or "?"):
        return ws
    if room.viewer and not room.viewer.closed:
        await room.viewer.close()
    room.viewer = ws
    room.frame = None
    pump = asyncio.create_task(frame_pump(ws))
    await safe_send(ws, text=json.dumps({"t": "agent", "on": bool(room.agent and not room.agent.closed)}))
    await safe_send(room.agent, text=json.dumps({"t": "viewer", "on": True}))
    try:
        async for msg in ws:
            if msg.type == WSMsgType.TEXT:
                await safe_send(room.agent, text=msg.data)
    finally:
        pump.cancel()
        if room.viewer is ws:
            room.viewer = None
            await safe_send(room.agent, text=json.dumps({"t": "viewer", "on": False}))
    return ws


async def index(_):
    return web.FileResponse(WEB / "index.html")


def make_app() -> web.Application:
    app = web.Application()
    app.add_routes([
        web.get("/", index),
        web.get("/ws/agent", agent_ws),
        web.get("/ws/viewer", viewer_ws),
        web.get("/manifest.webmanifest", lambda r: web.FileResponse(WEB / "manifest.webmanifest")),
    ])
    return app


if __name__ == "__main__":
    if len(SECRET) < 12:
        raise SystemExit("Set RD_SECRET to a random passphrase of 12+ characters.")
    web.run_app(make_app(), host=os.environ.get("RD_HOST", "0.0.0.0"), port=int(os.environ.get("RD_PORT", "8765")))
