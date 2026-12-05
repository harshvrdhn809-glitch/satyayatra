"""Laptop agent: streams the screen to the relay and applies phone input.

Run:  RD_SECRET='same-passphrase' python agent.py wss://your-host/ws/agent
(local test: python agent.py ws://localhost:8765/ws/agent)
"""
import asyncio
import io
import json
import os
import sys
import time

import aiohttp
import mss
from PIL import Image
from pynput.keyboard import Controller as Keyboard, Key
from pynput.mouse import Button, Controller as Mouse

if sys.platform == "win32":  # real pixel coordinates on HiDPI screens
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)

SECRET = os.environ.get("RD_SECRET", "")
MAX_W = int(os.environ.get("RD_MAX_W", "1280"))
FPS = int(os.environ.get("RD_FPS", "10"))
QUALITY = int(os.environ.get("RD_QUALITY", "55"))
MAX_INFLIGHT = 2  # never queue more than this many frames ahead of the phone

mouse, keyboard = Mouse(), Keyboard()
BUTTONS = {"left": Button.left, "right": Button.right, "middle": Button.middle}
KEYS = {
    "enter": Key.enter, "backspace": Key.backspace, "tab": Key.tab, "esc": Key.esc,
    "up": Key.up, "down": Key.down, "left": Key.left, "right": Key.right,
    "home": Key.home, "end": Key.end, "pageup": Key.page_up, "pagedown": Key.page_down,
    "delete": Key.delete, "space": Key.space, "ctrl": Key.ctrl, "alt": Key.alt,
    "shift": Key.shift, "win": Key.cmd, "cmd": Key.cmd,
}


class Screen:
    def __init__(self):
        self.sct = mss.mss()
        self.mon = self.sct.monitors[1]  # primary monitor

    def grab(self, quality: int, max_w: int):
        shot = self.sct.grab(self.mon)
        img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
        if img.width > max_w:
            img = img.resize((max_w, round(img.height * max_w / img.width)), Image.BILINEAR)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality)
        return buf.getvalue()

    def to_px(self, x: float, y: float):
        return (self.mon["left"] + int(x * self.mon["width"]), self.mon["top"] + int(y * self.mon["height"]))


def handle_input(screen: Screen, m: dict):
    t = m.get("t")
    if t in ("move", "down", "up", "click", "dblclick"):
        mouse.position = screen.to_px(float(m["x"]), float(m["y"]))
        btn = BUTTONS.get(m.get("b", "left"), Button.left)
        if t == "down":
            mouse.press(btn)
        elif t == "up":
            mouse.release(btn)
        elif t == "click":
            mouse.click(btn)
        elif t == "dblclick":
            mouse.click(btn, 2)
    elif t == "scroll":
        mouse.scroll(0, int(m.get("dy", 0)))
        mouse.scroll(int(m.get("dx", 0)), 0)
    elif t == "text":
        keyboard.type(str(m.get("s", ""))[:500])
    elif t == "key":
        mods = [KEYS[k] for k in m.get("mods", []) if k in KEYS]
        key = KEYS.get(m.get("key", "")) or (m["key"] if len(m.get("key", "")) == 1 else None)
        if key is None:
            return
        for k in mods:
            keyboard.press(k)
        keyboard.press(key)
        keyboard.release(key)
        for k in reversed(mods):
            keyboard.release(k)


async def run(url: str):
    screen = Screen()
    loop = asyncio.get_running_loop()
    async with aiohttp.ClientSession() as http:
        async with http.ws_connect(url, max_msg_size=64 * 1024, heartbeat=20) as ws:
            await ws.send_json({"t": "auth", "secret": SECRET})
            print("connected; waiting for phone")
            watching, quality, max_w = False, QUALITY, MAX_W
            last, interval = b"", 1 / FPS
            inflight, last_ack = 0, time.time()  # frames sent but not yet shown on the phone

            async def pump():
                nonlocal last, inflight
                while True:
                    start = time.time()
                    if inflight and time.time() - last_ack > 5:
                        inflight = 0  # phone asleep or an ack was lost: allow a probe frame
                    if watching and inflight < MAX_INFLIGHT:
                        data = await loop.run_in_executor(None, screen.grab, quality, max_w)
                        if data != last:
                            last = data
                            inflight += 1
                            await ws.send_bytes(data)
                    await asyncio.sleep(max(0.01, interval - (time.time() - start)))

            task = asyncio.create_task(pump())
            try:
                async for msg in ws:
                    if msg.type != aiohttp.WSMsgType.TEXT:
                        continue
                    m = json.loads(msg.data)
                    if m.get("t") == "ack":
                        inflight, last_ack = max(0, inflight - 1), time.time()
                    elif m.get("t") == "viewer":
                        watching, last, inflight, last_ack = bool(m["on"]), b"", 0, time.time()
                        print("phone", "connected" if watching else "left")
                    elif m.get("t") == "quality":
                        quality = max(20, min(90, int(m.get("q", quality))))
                        max_w = max(480, min(1920, int(m.get("w", max_w))))
                        last = b""
                    elif watching:
                        await loop.run_in_executor(None, handle_input, screen, m)
            finally:
                task.cancel()
        print("disconnected from relay")


async def main(url: str | None = None):
    if not SECRET:
        raise SystemExit("Set RD_SECRET (same value as the server).")
    url = url or (sys.argv[1] if len(sys.argv) > 1 else "ws://localhost:8765/ws/agent")
    while True:  # reconnect forever
        try:
            await run(url)
        except Exception as e:
            print("disconnected:", e)
        await asyncio.sleep(3)


if __name__ == "__main__":
    asyncio.run(main())
