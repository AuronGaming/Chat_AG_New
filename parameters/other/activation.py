"""Панель активации v4 — обратный отсчёт + блокировка платформ"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox,
    QLineEdit, QPushButton, QGroupBox, QFrame
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from main_screen.theme_config import COLORS, checkbox_style, input_style, green_button_style
from core.settings_manager import SettingsManager
from activation import ActivationManager


class ActivationPanel(QWidget):
    """Настройки активации: статус + платная лицензия + админ/бесплатка"""

    activation_requested = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.am = ActivationManager()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_timer)
        self._build_ui()
        self._refresh_status()
        self._timer.start(1000)

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(15, 15, 15, 10)
        lay.setSpacing(12)

        title = QLabel("🔑 Активация")
        title.setStyleSheet(f"font-size: 20px; color: {COLORS['accent']}; font-weight: bold;")
        lay.addWidget(title)

        # --- Статус активации ---
        self.status_frame = QFrame()
        self.status_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_input']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 12px;
            }}
        """)
        self.status_lay = QVBoxLayout(self.status_frame)
        self.status_lay.setContentsMargins(12, 12, 12, 12)

        self.lbl_status_type = QLabel("Тип: —")
        self.lbl_status_type.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 14px; font-weight: bold;")
        self.status_lay.addWidget(self.lbl_status_type)

        self.lbl_status_date = QLabel("Дата: —")
        self.lbl_status_date.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        self.status_lay.addWidget(self.lbl_status_date)

        self.lbl_timer = QLabel("⏱ 00:00:00:00")
        self.lbl_timer.setStyleSheet(f"color: {COLORS['accent']}; font-size: 18px; font-weight: bold; font-family: monospace;")
        self.status_lay.addWidget(self.lbl_timer)

        self.lbl_hwid = QLabel(f"HWID: {self.am.get_hwid()}")
        self.lbl_hwid.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 10px;")
        self.lbl_hwid.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.status_lay.addWidget(self.lbl_hwid)

        lay.addWidget(self.status_frame)

        # --- Блок 1: Платная лицензия ---
        g1 = QGroupBox("💳 Платная лицензия (привязка к ПК)")
        g1.setStyleSheet(f"""
            QGroupBox {{
                color: {COLORS['accent']}; font-weight: bold;
                border: 1px solid {COLORS['border']}; border-radius: 6px;
                margin-top: 10px; padding-top: 14px;
            }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; }}
        """)
        l1 = QVBoxLayout(g1)
        l1.setSpacing(8)

        hint1 = QLabel("Ключ привязан к HWID вашего компьютера. Работает только на этом ПК.")
        hint1.setWordWrap(True)
        hint1.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
        l1.addWidget(hint1)

        key_row1 = QHBoxLayout()
        self.input_key_std = QLineEdit()
        self.input_key_std.setPlaceholderText("LIC-STD-XXXX-XXXXXXXX")
        self.input_key_std.setMaxLength(30)
        self.input_key_std.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_key_std.setStyleSheet(input_style())
        key_row1.addWidget(self.input_key_std, stretch=1)

        self.cb_show_std = QCheckBox("👁")
        self.cb_show_std.setStyleSheet(checkbox_style())
        self.cb_show_std.toggled.connect(lambda c: self.input_key_std.setEchoMode(
            QLineEdit.EchoMode.Normal if c else QLineEdit.EchoMode.Password))
        key_row1.addWidget(self.cb_show_std)
        l1.addLayout(key_row1)

        btn_std = QPushButton("💳 Активировать платную лицензию")
        btn_std.setFixedHeight(36)
        btn_std.setStyleSheet(green_button_style(height=36))
        btn_std.clicked.connect(self._try_std)
        l1.addWidget(btn_std)

        btn_buy = QPushButton("🛒 Купить платную лицензию")
        btn_buy.setFixedHeight(32)
        btn_buy.setStyleSheet(f"""
            QPushButton {{
                background-color: #00BFFF; color: white;
                border: none; border-radius: 4px;
                padding: 6px 12px; font-size: 12px; font-weight: bold;
            }}
            QPushButton:hover {{ background-color: #0099CC; }}
        """)
        btn_buy.clicked.connect(self._open_buy)
        l1.addWidget(btn_buy)

        lay.addWidget(g1)

        # --- Блок 2: Админ / бесплатка по нику ---
        g2 = QGroupBox("🔑 Админ / бесплатная лицензия (по нику)")
        g2.setStyleSheet(f"""
            QGroupBox {{
                color: {COLORS['accent']}; font-weight: bold;
                border: 1px solid {COLORS['border']}; border-radius: 6px;
                margin-top: 10px; padding-top: 14px;
            }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; }}
        """)
        l2 = QVBoxLayout(g2)
        l2.setSpacing(8)

        hint2 = QLabel("Ник + ключ. Ключ привязан к нику. Для админа: AuronGaming + ADMIN-ключ.")
        hint2.setWordWrap(True)
        hint2.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
        l2.addWidget(hint2)

        nick_row = QHBoxLayout()
        lbl_nick = QLabel("Ник:")
        lbl_nick.setFixedWidth(50)
        lbl_nick.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 12px;")
        nick_row.addWidget(lbl_nick)

        self.input_nick = QLineEdit()
        self.input_nick.setPlaceholderText("Ник (например AuronGaming)")
        self.input_nick.setStyleSheet(input_style())
        nick_row.addWidget(self.input_nick, stretch=1)
        l2.addLayout(nick_row)

        key_row2 = QHBoxLayout()
        lbl_key = QLabel("Ключ:")
        lbl_key.setFixedWidth(50)
        lbl_key.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 12px;")
        key_row2.addWidget(lbl_key)

        self.input_key_nick = QLineEdit()
        self.input_key_nick.setPlaceholderText("LIC-НИК-XXXX-XXXXXXXX")
        self.input_key_nick.setMaxLength(30)
        self.input_key_nick.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_key_nick.setStyleSheet(input_style())
        key_row2.addWidget(self.input_key_nick, stretch=1)

        self.cb_show_nick = QCheckBox("👁")
        self.cb_show_nick.setStyleSheet(checkbox_style())
        self.cb_show_nick.toggled.connect(lambda c: self.input_key_nick.setEchoMode(
            QLineEdit.EchoMode.Normal if c else QLineEdit.EchoMode.Password))
        key_row2.addWidget(self.cb_show_nick)
        l2.addLayout(key_row2)

        btn_nick = QPushButton("🔑 Активировать по нику")
        btn_nick.setFixedHeight(36)
        btn_nick.setStyleSheet(green_button_style(height=36))
        btn_nick.clicked.connect(self._try_nick)
        l2.addWidget(btn_nick)

        lay.addWidget(g2)

        # Сообщение об ошибке/успехе
        self.lbl_msg = QLabel("")
        self.lbl_msg.setWordWrap(True)
        self.lbl_msg.setStyleSheet(f"font-size: 12px;")
        lay.addWidget(self.lbl_msg)

        lay.addStretch()

    def _refresh_status(self):
        """Обновить отображение статуса"""
        status = self.am.check()
        t = status.get('type', '—')
        d = status.get('date', '')[:19].replace('T', ' ') if status.get('date') else '—'
        s = status.get('status', '—')

        type_colors = {
            'ADMIN': '#FFD700',
            'FREE': '#00FF00',
            'STANDARD': '#00BFFF',
            'TRIAL': '#FFA500',
            'EXPIRED': '#FF6B6B',
        }
        color = type_colors.get(t, COLORS['text_primary'])

        if s == 'activated':
            self.lbl_status_type.setText(f"✅ Активировано: {t}")
            self.lbl_status_type.setStyleSheet(f"color: {color}; font-size: 14px; font-weight: bold;")
            self.lbl_status_date.setText(f"Дата активации: {d}")
            self.lbl_timer.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; font-family: monospace;")
        elif s == 'trial':
            self.lbl_status_type.setText(f"⚠️ Пробный период")
            self.lbl_status_type.setStyleSheet(f"color: {color}; font-size: 14px; font-weight: bold;")
            self.lbl_status_date.setText(f"Начало: {d} · осталось {status.get('days_left', 0)} дн.")
            self.lbl_timer.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; font-family: monospace;")
        else:
            self.lbl_status_type.setText(f"⏰ Пробный период истёк")
            self.lbl_status_type.setStyleSheet(f"color: {color}; font-size: 14px; font-weight: bold;")
            self.lbl_status_date.setText(f"Начало: {d}")
            self.lbl_timer.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; font-family: monospace;")

        self._status = status

    def _update_timer(self):
        """Обновить таймер каждую секунду"""
        status = getattr(self, '_status', None)
        if not status:
            return

        d_str = status.get('date', '')
        if not d_str:
            self.lbl_timer.setText("⏱ —")
            return

        try:
            from datetime import datetime, timedelta
            dt = datetime.fromisoformat(d_str[:19])
            s = status.get('status', '')

            if s == 'activated':
                # Активировано — показываем сколько ПРОШЛО
                delta = datetime.now() - dt
                total = int(delta.total_seconds())
                if total < 0:
                    total = 0
                days = total // 86400
                hours = (total % 86400) // 3600
                mins = (total % 3600) // 60
                secs = total % 60
                self.lbl_timer.setText(f"⏱ {days:02d}:{hours:02d}:{mins:02d}:{secs:02d}")
            else:
                # Trial/expired — показываем сколько ОСТАЛОСЬ (обратный отсчёт)
                end_dt = dt + timedelta(days=7)
                delta = end_dt - datetime.now()
                total = int(delta.total_seconds())
                if total <= 0:
                    self.lbl_timer.setText("⏱ 00:00:00:00")
                    self.lbl_timer.setStyleSheet(f"color: #FF6B6B; font-size: 18px; font-weight: bold; font-family: monospace;")
                else:
                    days = total // 86400
                    hours = (total % 86400) // 3600
                    mins = (total % 3600) // 60
                    secs = total % 60
                    self.lbl_timer.setText(f"⏱ {days:02d}:{hours:02d}:{mins:02d}:{secs:02d}")
        except Exception:
            self.lbl_timer.setText("⏱ —")

    def _try_std(self):
        key = self.input_key_std.text().strip()
        if not key:
            self.lbl_msg.setText("❌ Введите ключ платной лицензии")
            self.lbl_msg.setStyleSheet("color: #ff6b6b; font-size: 12px;")
            return
        r = self.am.activate_std(key)
        if r['ok']:
            self.lbl_msg.setText(f"✅ Активировано: {r['type']}")
            self.lbl_msg.setStyleSheet("color: #00FF00; font-size: 12px;")
            self._refresh_status()
            self.activation_requested.emit("STD", key)
        else:
            self.lbl_msg.setText(f"❌ {r['error']}")
            self.lbl_msg.setStyleSheet("color: #ff6b6b; font-size: 12px;")

    def _try_nick(self):
        nick = self.input_nick.text().strip()
        key = self.input_key_nick.text().strip()
        if not nick or not key:
            self.lbl_msg.setText("❌ Заполните ник и ключ")
            self.lbl_msg.setStyleSheet("color: #ff6b6b; font-size: 12px;")
            return
        r = self.am.activate_nick(nick, key)
        if r['ok']:
            self.lbl_msg.setText(f"✅ Активировано: {r['type']} (ник: {nick})")
            self.lbl_msg.setStyleSheet("color: #00FF00; font-size: 12px;")
            self._refresh_status()
            self.activation_requested.emit(nick, key)
        else:
            self.lbl_msg.setText(f"❌ {r['error']}")
            self.lbl_msg.setStyleSheet("color: #ff6b6b; font-size: 12px;")

    def _open_buy(self):
        import webbrowser
        webbrowser.open("https://t.me/ТВОЙ_БОТ")

    def load_data(self, config: dict):
        self.input_key_std.setText(config.get("activation_key_std", ""))
        self.input_nick.setText(config.get("activation_nick", ""))
        self.input_key_nick.setText(config.get("activation_key_nick", ""))

    def save_data(self) -> dict:
        return {
            "activation_key_std": self.input_key_std.text(),
            "activation_nick": self.input_nick.text(),
            "activation_key_nick": self.input_key_nick.text(),
        }
