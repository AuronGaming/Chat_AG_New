"""Генератор ключей Chat_AG — ТОЛЬКО для продавца, НЕ в сборку"""
import hashlib, hmac, secrets, sys, platform, uuid

SECRET_KEY = "ЗАМЕНИ_НА_СВОЙ_64_СИМВОЛА"  # тот же что в activation.py
ADMIN_NICK = "AURONGAMING"

def hwid():
    mac = uuid.getnode()
    s = f"{mac}|{platform.node()}|{platform.processor()}|{platform.machine()}"
    return hashlib.sha256(s.encode()).hexdigest()[:32].upper()

def sig_std(rand, h):
    return hmac.new(SECRET_KEY.encode(), f"STD|{rand}|{h}".encode(), hashlib.sha256).hexdigest()[:8].upper()

def sig_nick(nick, rand):
    return hmac.new(SECRET_KEY.encode(), f"LIC|{nick}|{rand}".encode(), hashlib.sha256).hexdigest()[:8].upper()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Команды:")
        print("  hwid            — HWID этого ПК")
        print("  std             — платный ключ для этого ПК")
        print("  admin           — админ-ключ для AURONGAMING")
        print("  free <ник>      — бесплатный ключ для ника")
        sys.exit(0)
    cmd = sys.argv[1].upper()
    if cmd == 'HWID':
        print(f"HWID: {hwid()}")
    elif cmd == 'STD':
        r = secrets.token_hex(2).upper()
        print(f"Платный ключ (для этого ПК):\nLIC-STD-{r}-{sig_std(r, hwid())}")
    elif cmd == 'ADMIN':
        r = secrets.token_hex(2).upper()
        print(f"Админ-ключ (AURONGAMING):\nLIC-{ADMIN_NICK}-{r}-{sig_nick(ADMIN_NICK, r)}")
    elif cmd == 'FREE':
        nick = sys.argv[2].upper()
        r = secrets.token_hex(2).upper()
        print(f"Бесплатный ключ для {nick}:\nLIC-{nick}-{r}-{sig_nick(nick, r)}")
    else:
        print("Неизвестная команда")
