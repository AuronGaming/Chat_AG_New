"""Twitch чат worker — парсинг IRC, канал из channel/site/nickname"""

import re
import socket
from ..base import BasePlatformWorker


class TwitchWorker(BasePlatformWorker):

    def __init__(self, config: dict):
        super().__init__("twitch", config)
        self.channel = self._extract_channel(config)
        self.token = self._extract_token(config)
        self._sock = None
        self._buffer = ""

    @staticmethod
    def _extract_channel(cfg: dict) -> str:
        """Ищем имя канала в любом из полей: channel, site, url, nickname, username"""
        for key in ("channel", "site", "url", "nickname", "username"):
            raw = (cfg.get(key) or "").strip()
            if not raw:
                continue
            if "/" in raw or raw.startswith("http"):
                name = raw.rstrip("/").split("/")[-1]
            else:
                name = raw.lstrip("#")
            name = name.strip().lower()
            if name and "." not in name and " " not in name:
                return name
        return ""

    @staticmethod
    def _extract_token(cfg: dict) -> str:
        tok = (cfg.get("token") or "").strip()
        if tok.lower().startswith("oauth:"):
            tok = tok[6:]
        return tok

    def _connect(self):
        if not self.channel:
            msg = "Twitch: канал не определён — заполните URL канала"
            print(f"❌ {msg}")
            self.error_occurred.emit(msg)
            return
        try:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._sock.settimeout(10)
            self._sock.connect(("irc.chat.twitch.tv", 6667))
            self._sock.settimeout(None)

            if self.token:
                self._sock.send(f"PASS oauth:{self.token}\r\n".encode())
            self._sock.send(f"NICK justinfan12345\r\n".encode())
            self._sock.send("CAP REQ :twitch.tv/tags twitch.tv/commands\r\n".encode())
            self._sock.send(f"JOIN #{self.channel}\r\n".encode())

            print(f"✅ Twitch: подключён, канал #{self.channel}")
            self.connected.emit(self.channel)
        except Exception as e:
            print(f"❌ Twitch ошибка подключения: {e}")
            self.error_occurred.emit(str(e))

    def _disconnect(self):
        if self._sock:
            try:
                self._sock.send(f"PART #{self.channel}\r\n".encode())
                self._sock.close()
            except Exception:
                pass
            self._sock = None
        self.disconnected.emit(self.channel)

    def _process_messages(self):
        if not self._sock:
            return
        try:
            self._sock.setblocking(False)
            try:
                data = self._sock.recv(4096).decode("utf-8", errors="ignore")
                if not data:
                    return
                self._buffer += data
                while "\r\n" in self._buffer:
                    line, self._buffer = self._buffer.split("\r\n", 1)
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith("PING"):
                        try:
                            self._sock.send("PONG :tmi.twitch.tv\r\n".encode())
                        except Exception:
                            pass
                    elif "PRIVMSG" in line:
                        self._parse_message(line)
            except BlockingIOError:
                pass
        except Exception as e:
            self.error_occurred.emit(str(e))

    def _parse_message(self, line: str):
        try:
            tags = {}
            if line.startswith("@"):
                tags_str, line = line.split(" ", 1)
                for tag in tags_str[1:].split(";"):
                    if "=" in tag:
                        k, v = tag.split("=", 1)
                        tags[k] = v

            m = re.match(r":(\w+)!\w+@\w+\.tmi\.twitch\.tv\s+PRIVMSG\s+#\w+\s*:(.*)", line)
            if not m:
                return
            username, message = m.group(1), m.group(2)
            if not username or not message:
                return

            color = tags.get("color") or "#C9D1D9"

            emotes = {}
            emotes_str = tags.get("emotes", "")
            if emotes_str:
                for emote in emotes_str.split("/"):
                    parts = emote.split(":")
                    if len(parts) == 2:
                        eid = parts[0]
                        for pos in parts[1].split(","):
                            try:
                                s, e = pos.split("-")
                                emote_text = message[int(s):int(e) + 1]
                                emotes[emote_text] = {
                                    "id": eid,
                                    "url": f"https://static-cdn.jtvnw.net/emoticons/v2/{eid}/default/dark/1.0",
                                }
                            except Exception:
                                pass

            print(f"📩 Twitch <- {username}: {message[:40]}")
            self.message_received.emit(username, message, color, emotes, [])
        except Exception as e:
            print(f"⚠️ Twitch парсинг ошибка: {e}")

    def send_message(self, message: str):
        if not self._sock or not self.token:
            return
        try:
            self._sock.send(f"PRIVMSG #{self.channel} :{message}\r\n".encode())
        except Exception as e:
            self.error_occurred.emit(str(e))
