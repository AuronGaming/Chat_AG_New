"""VK Play чат worker — одна ссылка на канал, без логина/пароля"""

import re
import time
import requests
from ..base import BasePlatformWorker

_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0"


class VKPlayWorker(BasePlatformWorker):

    def __init__(self, config: dict):
        super().__init__("vk_play", config)
        self.channel = self._extract_channel(config)
        self.token = (config.get("token") or "").strip()
        self.login = (config.get("login") or "").strip()
        self.password = (config.get("password") or "").strip()
        self._cursor = None
        self._last_poll = 0.0

    @staticmethod
    def _extract_channel(cfg: dict) -> str:
        """Извлекаем имя канала из URL или берём как есть"""
        for key in ("channel", "site", "url", "channel_id", "username"):
            raw = (cfg.get(key) or "").strip()
            if not raw:
                continue
            if "/" in raw or raw.startswith("http"):
                name = raw.rstrip("/").split("/")[-1].split("?")[0].strip()
            else:
                name = raw
            if name:
                return name.lower()
        return ""

    def _connect(self):
        if not self.channel:
            self.error_occurred.emit("VK Play: не указан канал (вставьте ссылку)")
            return
        try:
            # Если есть логин/пароль — сначала авторизуемся (для приватных чатов)
            if self.login and self.password and not self.token:
                try:
                    auth = requests.post("https://api.vkplay.live/v1/auth",
                                         json={"login": self.login, "password": self.password},
                                         headers={"User-Agent": _UA}, timeout=10)
                    if auth.status_code == 200:
                        self.token = auth.json().get("access_token", "")
                        print("🔑 VK Live: авторизация по логину/паролю успешна")
                except Exception as e:
                    print(f"⚠️ VK Live: авторизация не удалась ({e}), пробуем публично")

            # Пробуем публичный доступ без токена
            url = f"https://api.vkplay.live/v1/chat/{self.channel}/messages"
            headers = {"User-Agent": _UA}
            if self.token:
                headers["Authorization"] = f"Bearer {self.token}"
            r = requests.get(url, headers=headers, params={"limit": 1}, timeout=10)
            if r.status_code == 401 or r.status_code == 403:
                msg = f"VK Play: канал {self.channel} требует авторизацию (403)"
                print(f"❌ {msg}")
                self.error_occurred.emit(msg)
                return
            if r.status_code == 404:
                msg = f"VK Play: канал {self.channel} не найден"
                print(f"❌ {msg}")
                self.error_occurred.emit(msg)
                return
            r.raise_for_status()
            print(f"✅ VK Play: подключён к каналу {self.channel}")
            self.connected.emit(self.channel)
        except Exception as e:
            print(f"❌ VK Play ошибка подключения: {e}")
            self.error_occurred.emit(str(e))

    def _disconnect(self):
        self.disconnected.emit(self.channel)

    def _process_messages(self):
        if not self.channel:
            return
        now = time.time()
        if now - self._last_poll < 3:
            return
        self._last_poll = now
        try:
            url = f"https://api.vkplay.live/v1/chat/{self.channel}/messages"
            headers = {"User-Agent": _UA}
            if self.token:
                headers["Authorization"] = f"Bearer {self.token}"
            params = {"limit": 50}
            if self._cursor:
                params["cursor"] = self._cursor
            r = requests.get(url, headers=headers, params=params, timeout=10)
            if r.status_code != 200:
                return
            data = r.json()
            items = data.get("items", [])
            for item in items:
                user = item.get("user", {})
                username = user.get("name", "") or user.get("username", "")
                message = item.get("message", "") or item.get("text", "")
                color = user.get("color", "#C9D1D9") or "#C9D1D9"
                if not username or not message:
                    continue
                print(f"📩 VK Play <- {username}: {message[:40]}")
                self.message_received.emit(username, message, color, {}, [])
            self._cursor = data.get("nextCursor") or data.get("cursor")
        except Exception as e:
            self.error_occurred.emit(str(e))

    def send_message(self, message: str):
        if not self.channel or not self.token:
            self.error_occurred.emit("VK Play: для отправки нужен токен")
            return
        try:
            url = f"https://api.vkplay.live/v1/chat/{self.channel}/messages"
            headers = {"User-Agent": _UA, "Authorization": f"Bearer {self.token}"}
            requests.post(url, headers=headers, json={"message": message}, timeout=10)
        except Exception as e:
            self.error_occurred.emit(str(e))
