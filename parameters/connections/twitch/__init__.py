"""Настройки подключения Twitch — без поля Никнейм"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox,
    QLineEdit, QPushButton
)
from PyQt6.QtCore import Qt
from main_screen.theme_config import COLORS
from main_screen.checkbox_style import checkbox_style, input_style


class TwitchSettings(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(15, 15, 15, 10)
        lay.setSpacing(12)

        title = QLabel("🟣 Twitch")
        title.setStyleSheet(f"font-size: 20px; color: #9146FF; font-weight: bold;")
        lay.addWidget(title)

        # Кнопки подключения
        btn_row = QHBoxLayout()
        self.btn_connect = QPushButton("🔗 Подключить")
        self.btn_connect.setStyleSheet("""
            QPushButton {
                background-color: #9146FF; color: white;
                border: none; border-radius: 4px;
                padding: 10px; font-size: 13px; font-weight: bold;
            }
            QPushButton:hover { background-color: #772CE8; }
        """)
        btn_row.addWidget(self.btn_connect)

        self.btn_token = QPushButton("🔑 Получить токен")
        self.btn_token.setStyleSheet("""
            QPushButton {
                background-color: #9146FF; color: white;
                border: none; border-radius: 4px;
                padding: 10px; font-size: 13px; font-weight: bold;
            }
            QPushButton:hover { background-color: #772CE8; }
        """)
        btn_row.addWidget(self.btn_token)
        lay.addLayout(btn_row)

        # Чекбокс "Включить Twitch"
        self.cb_enabled = QCheckBox("Включить Twitch")
        self.cb_enabled.setStyleSheet(checkbox_style())
        lay.addWidget(self.cb_enabled)

        # URL канала (без поля Никнейм!)
        url_row = QHBoxLayout()
        lbl_url = QLabel("URL канала:")
        lbl_url.setFixedWidth(120)
        lbl_url.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 12px;")
        url_row.addWidget(lbl_url)

        self.input_url = QLineEdit()
        self.input_url.setPlaceholderText("https://www.twitch.tv/auron_gaming")
        self.input_url.setStyleSheet(input_style())
        url_row.addWidget(self.input_url, stretch=1)
        lay.addLayout(url_row)

        # Токен
        token_row = QHBoxLayout()
        lbl_token = QLabel("Токен (OAuth):")
        lbl_token.setFixedWidth(120)
        lbl_token.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 12px;")
        token_row.addWidget(lbl_token)

        self.input_token = QLineEdit()
        self.input_token.setPlaceholderText("oauth:xxxxxxxxxxxxxxxxxxxxxxxx")
        self.input_token.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_token.setStyleSheet(input_style())
        token_row.addWidget(self.input_token, stretch=1)

        self.cb_show_token = QCheckBox("👁")
        self.cb_show_token.setStyleSheet(checkbox_style())
        self.cb_show_token.toggled.connect(lambda c: self.input_token.setEchoMode(
            QLineEdit.EchoMode.Normal if c else QLineEdit.EchoMode.Password))
        token_row.addWidget(self.cb_show_token)
        lay.addLayout(token_row)

        # Кнопка Разлогиниться
        self.btn_logout = QPushButton("🗑 Разлогиниться")
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #DC3545; color: white;
                border: none; border-radius: 4px;
                padding: 8px 16px; font-size: 12px; font-weight: bold;
            }
            QPushButton:hover { background-color: #C82333; }
        """)
        lay.addWidget(self.btn_logout)

        # Подсказка
        hint = QLabel("💡 Нажмите 'Подключить' чтобы открыть Twitch. Или 'Получить токен' для авторизации.")
        hint.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 10px; font-style: italic;")
        lay.addWidget(hint)

        lay.addStretch()

    def load_data(self, config: dict):
        self.cb_enabled.setChecked(config.get('enabled', False))
        self.input_url.setText(config.get('channel', ''))
        self.input_token.setText(config.get('token', ''))

    def save_data(self) -> dict:
        return {
            'enabled': self.cb_enabled.isChecked(),
            'channel': self.input_url.text().strip(),
            'token': self.input_token.text().strip(),
        }