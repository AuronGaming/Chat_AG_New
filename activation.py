"""Chat_AG активация v3: платная (HWID) + админ/бесплатка (ник)"""
import hashlib, hmac, json, os, platform, uuid
from datetime import datetime
from pathlib import Path

SECRET_KEY = "ЗАМЕНИ_НА_СВОЙ_64_СИМВОЛА"  # одинаковый в activation.py и keygen.py
ADMIN_NICK = "AURONGAMING"


class ActivationManager:
    def __init__(self):
        self.dir = Path(os.environ.get('APPDATA', '.')) / 'Chat_AG'
        self.dir.mkdir(exist_ok=True)
        self.file = self.dir / 'activation.json'
        self.hwid = self._hwid()

    def _hwid(self):
        mac = uuid.getnode()
        s = f"{mac}|{platform.node()}|{platform.processor()}|{platform.machine()}"
        return hashlib.sha256(s.encode()).hexdigest()[:32].upper()

    def get_hwid(self):
        return self.hwid

    def _load(self):
        if self.file.exists():
            try:
                return json.loads(self.file.read_text(encoding='utf-8'))
            except Exception:
                return {}
        return {}

    def _save(self, d):
        self.file.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding='utf-8')

    # ---- подписи ----
    def _sig_std(self, rand):
        return hmac.new(SECRET_KEY.encode(), f"STD|{rand}|{self.hwid}".encode(), hashlib.sha256).hexdigest()[:8].upper()

    def _sig_nick(self, nick, rand):
        return hmac.new(SECRET_KEY.encode(), f"LIC|{nick}|{rand}".encode(), hashlib.sha256).hexdigest()[:8].upper()

    # ---- проверка при запуске ----
    def check(self):
        d = self._load()
        # 1. платная (HWID)
        if d.get('std_key') and d.get('hwid') == self.hwid:
            parts = d['std_key'].split('-')
            if len(parts) == 4 and parts[0] == 'LIC' and parts[1] == 'STD':
                if parts[3] == self._sig_std(parts[2]):
                    return {'status': 'activated', 'type': 'STANDARD', 'hwid': self.hwid,
                            'date': d.get('std_date', ''), 'days_left': 9999}
        # 2. админ/бесплатка (ник)
        if d.get('nick') and d.get('nick_key'):
            parts = d['nick_key'].split('-')
            if len(parts) == 4 and parts[0] == 'LIC' and parts[1].upper() == d['nick'].upper():
                if parts[3] == self._sig_nick(d['nick'].upper(), parts[2]):
                    t = 'ADMIN' if d['nick'].upper() == ADMIN_NICK else 'FREE'
                    return {'status': 'activated', 'type': t, 'hwid': self.hwid,
                            'nick': d['nick'], 'date': d.get('nick_date', ''), 'days_left': 9999}
        # 3. trial
        if 'first_run' not in d:
            d['first_run'] = datetime.now().isoformat()
            d['hwid'] = self.hwid
            self._save(d)
            return {'status': 'trial', 'type': 'TRIAL', 'hwid': self.hwid, 'date': d['first_run'], 'days_left': 7}
        fr = datetime.fromisoformat(d['first_run'])
        left = 7 - (datetime.now() - fr).days
        return {'status': 'expired' if left <= 0 else 'trial', 'type': 'TRIAL',
                'hwid': self.hwid, 'date': d['first_run'], 'days_left': max(0, left)}

    # ---- активация платным ключом ----
    def activate_std(self, key):
        key = key.strip().upper()
        p = key.split('-')
        if len(p) != 4 or p[0] != 'LIC' or p[1] != 'STD':
            return {'ok': False, 'error': 'Неверный формат платного ключа'}
        if p[3] != self._sig_std(p[2]):
            return {'ok': False, 'error': 'Ключ не привязан к этому компьютеру'}
        d = self._load()
        d['std_key'] = key; d['hwid'] = self.hwid; d['std_date'] = datetime.now().isoformat()
        self._save(d)
        return {'ok': True, 'type': 'STANDARD'}

    # ---- активация ник-ключом (админ/бесплатка) ----
    def activate_nick(self, nick, key):
        nick = nick.strip().upper()
        key = key.strip().upper()
        p = key.split('-')
        if len(p) != 4 or p[0] != 'LIC':
            return {'ok': False, 'error': 'Неверный формат ключа лицензии'}
        if p[1] != nick:
            return {'ok': False, 'error': 'Ключ не совпадает с введённым ником'}
        if p[3] != self._sig_nick(nick, p[2]):
            return {'ok': False, 'error': 'Ключ недействителен'}
        d = self._load()
        d['nick'] = nick; d['nick_key'] = key; d['nick_date'] = datetime.now().isoformat()
        self._save(d)
        t = 'ADMIN' if nick == ADMIN_NICK else 'FREE'
        return {'ok': True, 'type': t}

    def reset(self):
        if self.file.exists():
            self.file.unlink()
