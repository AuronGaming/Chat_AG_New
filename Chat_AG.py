"""Точка входа Chat_AG"""

import sys
import os
import traceback

from activation import ActivationManager

from PyQt6.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout, QGroupBox

def check_activation_and_show_ui(app):
    """Проверяет активацию. Если нужно — показывает диалог."""
    am = ActivationManager()
    status = am.check()

    if status['status'] in ('admin', 'activated'):
        print(f"✅ Активация: {status['type']}")
        return am

    if status['status'] == 'trial':
        print(f"⚠️ Пробный период: осталось {status['days_left']} дн.")
        return am

    if status['status'] in ('expired', 'hwid_mismatch', 'invalid_key'):
        dlg = ActivationDialog(am, status, app)
        result = dlg.exec()
        if result != QDialog.DialogCode.Accepted:
            sys.exit(0)
        return am

    return am


class ActivationDialog(QDialog):
    def __init__(self, am, status, app):
        super().__init__()
        self.am = am
        self.setWindowTitle("Активация Chat_AG")
        self.setMinimumWidth(520)
        lay = QVBoxLayout(self)

        # --- статус ---
        st = QLabel(self._status_text(status))
        st.setStyleSheet("font-size:14px; font-weight:bold; color:#00BFFF;")
        lay.addWidget(st)
        lay.addWidget(QLabel(f"Ваш HWID: <b>{am.get_hwid()}</b>"))

        # --- блок 1: платная ---
        g1 = QGroupBox("💳 Платная лицензия (привязка к ПК)")
        l1 = QVBoxLayout(g1)
        self.key_std = QLineEdit(); self.key_std.setPlaceholderText("LIC-STD-XXXX-XXXXXXXX")
        l1.addWidget(self.key_std)
        b1 = QPushButton("Активировать платную"); b1.clicked.connect(self._try_std)
        l1.addWidget(b1)
        lay.addWidget(g1)

        # --- блок 2: админ/бесплатка ---
        g2 = QGroupBox("🔑 Админ / бесплатная лицензия (по нику)")
        l2 = QVBoxLayout(g2)
        row = QHBoxLayout()
        self.nick_in = QLineEdit(); self.nick_in.setPlaceholderText("Ник (например AuronGaming)")
        row.addWidget(self.nick_in)
        self.key_nick = QLineEdit(); self.key_nick.setPlaceholderText("LIC-НИК-XXXX-XXXXXXXX")
        row.addWidget(self.key_nick)
        l2.addLayout(row)
        b2 = QPushButton("Активировать по нику"); b2.clicked.connect(self._try_nick)
        l2.addWidget(b2)
        lay.addWidget(g2)

        self.err = QLabel(""); self.err.setStyleSheet("color:#ff6b6b;")
        lay.addWidget(self.err)

        br = QHBoxLayout()
        bb = QPushButton("💳 Купить"); bb.setStyleSheet("background:#00BFFF;color:white;padding:8px;border:none;border-radius:4px;")
        bb.clicked.connect(lambda: __import__('webbrowser').open("https://t.me/ТВОЙ_БОТ"))
        br.addWidget(bb)
        bc = QPushButton("Выйти"); bc.clicked.connect(self.reject); br.addWidget(bc)
        lay.addLayout(br)

    def _status_text(self, s):
        if s['status'] == 'activated':
            d = s.get('date','')[:10]
            return f"✅ Активировано ({s['type']}) · дата: {d}"
        if s['status'] == 'trial':
            return f"⚠️ Пробный период · осталось {s['days_left']} дн."
        return "⏰ Пробный период истёк — введите ключ"

    def _try_std(self):
        r = self.am.activate_std(self.key_std.text())
        if r['ok']:
            QMessageBox.information(self, "Успех", f"✅ Активировано: {r['type']}")
            self.accept()
        else:
            self.err.setText("❌ " + r['error'])

    def _try_nick(self):
        r = self.am.activate_nick(self.nick_in.text(), self.key_nick.text())
        if r['ok']:
            QMessageBox.information(self, "Успех", f"✅ Активировано: {r['type']}")
            self.accept()
        else:
            self.err.setText("❌ " + r['error'])

    def _open_buy(self):
        import webbrowser
        webbrowser.open("https://t.me/ТВОЙ_БОТ")


try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QIcon
    from main_screen.main_window import MainWindow

    def main():
        app = QApplication(sys.argv)
        from main_screen.checkbox_style import _ensure_check_png
        _ensure_check_png()
        from main_screen.checkbox_style import checkbox_style
        app.setStyleSheet(checkbox_style())
        app.setApplicationName("Chat_AG")
        app.setApplicationVersion("1.0.3")

        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(__file__)

        icon_path = os.path.join(base_path, 'chat_ag_icon.ico')

        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
            print(f"✅ Иконка приложения установлена: {icon_path}")
        else:
            print(f"⚠️ Иконка не найдена: {icon_path}")

        # === ПРОВЕРКА АКТИВАЦИИ ===
        check_activation_and_show_ui(app)
        # ============================

        window = MainWindow()
        try:
            from core.settings_manager import SettingsManager
            _obs_cfg = SettingsManager().settings.get("obs_overlay", {})
            if _obs_cfg.get("enabled") or _obs_cfg.get("autostart_server"):
                from core.overlay_server import start_server
                start_server(_obs_cfg.get("port", 8383))
        except Exception as e:
            print(f"⚠️ Сервер оверлея не запущен: {e}")
        window.setWindowIcon(QIcon(icon_path) if os.path.exists(icon_path) else QIcon())
        window.show()
        import atexit

        def cleanup():
            try:
                from parameters.sound.audio import _tts_thread, _tts_queue
                if _tts_thread and _tts_thread.is_alive():
                    _tts_queue.put(None)
                    _tts_thread.join(timeout=2)
            except:
                pass

        atexit.register(cleanup)

        sys.exit(app.exec())

    if __name__ == "__main__":
        main()

except Exception as e:
    print("=" * 60)
    print(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
    print("=" * 60)
    traceback.print_exc()
    input("\nНажмите Enter для выхода...")
    sys.exit(1)
