"""YouTube чат worker — парсинг live_chat страницы, без API Key (как на Rutube)"""

import re
import json
import time
import requests
from ..base import BasePlatformWorker

_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


class YouTubeWorker(BasePlatformWorker):

    def __init__(self, config: dict):
        super().__init__("youtube", config)
        self.handle = self._extract_handle(config)
        self.live_url = (config.get("live_url") or "").strip()
        self.past_url = (config.get("past_url") or "").strip()
        self.video_id = None
        self._continuation = None
        self._innertube_key = ""
        self._client_version = ""
        self._last_poll = 0.0

    @staticmethod
    def _extract_video_id(url: str):
        if not url:
            return None
        m = re.search(r"[?&]v=([\w-]{11})", url)
        if m:
            return m.group(1)
        m = re.search(r"youtu\.be/([\w-]{11})", url)
        if m:
            return m.group(1)
        return None

    @staticmethod
    def _extract_handle(cfg: dict):
        for key in ("channel_id", "site", "url", "channel"):
            raw = (cfg.get(key) or "").strip()
            if not raw:
                continue
            if "@" in raw:
                return "@" + raw.split("@")[-1].split("/")[0].split("?")[0].strip()
            if "/" in raw:
                last = raw.rstrip("/").split("/")[-1].strip()
                if last.startswith("UC") and len(last) >= 20:
                    return last
                return "@" + last
        return ""

    def _resolve_video_id(self):
        if self.past_url:
            return self._extract_video_id(self.past_url)
        if self.live_url:
            return self._extract_video_id(self.live_url)
        if self.handle:
            try:
                r = requests.get(f"https://www.youtube.com/{self.handle}/live",
                                 headers={"User-Agent": _UA}, timeout=15, allow_redirects=True)
                m = re.search(r'"videoId":"([\w-]{11})"', r.text)
                if m:
                    return m.group(1)
            except Exception as e:
                print(f"⚠️ YouTube @handle/live: {e}")
        return None

    def _connect(self):
        vid = self._resolve_video_id()
        if not vid:
            self.error_occurred.emit("YouTube: трансляция не найдена (нет эфира или неверная ссылка)")
            return
        self.video_id = vid
        replay = bool(self.past_url and not self.live_url)
        endpoint = "live_chat_replay" if replay else "live_chat"
        try:
            r = requests.get(
                f"https://www.youtube.com/{endpoint}?is_popout=1&v={vid}",
                headers={"User-Agent": _UA}, timeout=15)
            html = r.text
            m = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html)
            self._innertube_key = m.group(1) if m else ""
            m = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html)
            self._client_version = m.group(1) if m else "2.20240101.00.00"
            m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.DOTALL)
            if not m:
                self.error_occurred.emit("YouTube: не удалось разобрать страницу чата")
                return
            data = json.loads(m.group(1))
            cont = self._find_continuation(data)
            if cont:
                self._continuation = cont
            print(f"✅ YouTube: подключён к чату {vid} ({'запись' if replay else 'эфир'})")
            self.connected.emit(self.handle or vid)
        except Exception as e:
            print(f"❌ YouTube ошибка подключения: {e}")
            self.error_occurred.emit(str(e))

    def _find_continuation(self, node):
        if isinstance(node, dict):
            if "continuationCommand" in node:
                return node["continuationCommand"].get("token")
            for v in node.values():
                r = self._find_continuation(v)
                if r:
                    return r
        elif isinstance(node, list):
            for v in node:
                r = self._find_continuation(v)
                if r:
                    return r
        return None

    def _extract_messages(self, data):
        out = []
        def walk(n):
            if isinstance(n, dict):
                if "liveChatTextMessageRenderer" in n:
                    r = n["liveChatTextMessageRenderer"]
                    name = (r.get("authorName", {}).get("simpleText")
                            or "".join(x.get("text", "") for x in r.get("authorName", {}).get("runs", [])))
                    txt = "".join(x.get("text", "") for x in r.get("message", {}).get("runs", []))
                    color = ""
                    for c in r.get("authorName", {}).get("runs", [{}]):
                        color = c.get("color", "") or color
                    if name and txt:
                        out.append((name, txt, color or "#C9D1D9"))
                if "continuationCommand" in n:
                    self._continuation = n["continuationCommand"].get("token") or self._continuation
                for v in n.values():
                    walk(v)
            elif isinstance(n, list):
                for v in n:
                    walk(v)
        walk(data)
        return out

    def _process_messages(self):
        if not self.video_id or not self._continuation:
            return
        now = time.time()
        if now - self._last_poll < 4:
            return
        self._last_poll = now
        try:
            body = {
                "context": {"client": {"clientName": "WEB", "clientVersion": self._client_version}},
                "continuation": self._continuation,
            }
            url = f"https://www.youtube.com/youtubei/v1/live_chat?key={self._innertube_key}"
            r = requests.post(url, json=body, headers={"User-Agent": _UA}, timeout=15)
            data = r.json()
            for name, txt, color in self._extract_messages(data):
                print(f"📩 YouTube <- {name}: {txt[:40]}")
                self.message_received.emit(name, txt, color, {}, [])
        except Exception as e:
            self.error_occurred.emit(str(e))

    def _disconnect(self):
        self.video_id = None
        self._continuation = None
        self.disconnected.emit(self.handle or "youtube")

    def send_message(self, message: str):
        self.error_occurred.emit("YouTube: отправка сообщений не поддерживается (только чтение)")
