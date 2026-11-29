"""Страница 'Как подключить' — справка по подключению платформ"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit
from PyQt6.QtCore import Qt

# Константы для справки (на уровне модуля)
THEME_HELP = """
<h3 style="color: #00BFFF;">Темы оформления</h3>
<p>1. Откройте <b>Настройки → Тема оформления → Каталог тем</b></p>
<p>2. Выберите тему из списка</p>
<p>3. Нажмите <b>✅ Выбрать эту тему</b></p>
<p>4. Для настройки параметров нажмите <b>⚙️ Настройка</b></p>
"""

CONNECTIONS_HELP = """
<h3 style="color: #00BFFF;">Соединения</h3>

<h4 style="color: #9146FF;">🟣 Twitch</h4>
<p>1. Откройте <b>twitchapps.com/tmi</b> → нажмите «Connect with Twitch»</p>
<p>2. Разрешите доступ → скопируйте строку <b>oauth:xxxxx</b> (Ctrl+C)</p>
<p>3. В программе: поле «Токен (OAuth)» → вставьте (Ctrl+V)</p>
<p>4. Поле «URL канала» → вставьте ссылку <b>twitch.tv/ваш_ник</b></p>
<p>5. Нажмите «Подключить» → сообщения появятся в чате</p>

<h4 style="color: #FF0000;">🔴 YouTube</h4>
<p>1. Откройте свой канал → «О канале» → скопируйте ссылку <b>youtube.com/@ник</b></p>
<p>2. Начните или откройте трансляцию на YouTube</p>
<p>3. Скопируйте ссылку из браузера (формат <b>youtube.com/live/xxxxx</b>)</p>
<p>4. В программе: поле «@ник или ссылка на канал» → вставьте ссылку на канал</p>
<p>5. Поле «Ссылка на текущую трансляцию» → вставьте ссылку из п.3</p>
<p>6. Нажмите «Подключить» → чат озвучивается</p>

<h4 style="color: #0077FF;">🔵 VK Live</h4>
<p>1. Откройте <b>vk.live</b> → свой канал → скопируйте ссылку <b>vk.live/ник</b></p>
<p>2. В программе: поле «Ссылка на канал» → вставьте</p>
<p>3. Логин/пароль — только для приватных чатов (можно оставить пусто)</p>
<p>4. Нажмите «Подключить»</p>

<h4 style="color: #FFD700;">🟡 DonationAlerts</h4>
<p>1. Откройте <b>donationalerts.com</b> → Настройки → Интеграции</p>
<p>2. Найдите раздел «WebSocket» → скопируйте токен</p>
<p>3. В программе: поле «WebSocket Token» → вставьте → «Подключить»</p>

<h4 style="color: #888;">⏳ В разработке</h4>
<p><b>Goodgame, Kick, Rutube, TikTok, Telegram</b> — поддержка чата добавляется в следующих версиях. Формы готовы, но worker'ы пишутся.</p>
"""


class HelpSection(QWidget):
    def __init__(self, title: str = "Как подключить", icon: str = "📖", help_text: str = "", parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel(f"{icon} {title}")
        title_label.setStyleSheet("color: #00BFFF; font-size: 18px; font-weight: bold;")
        lay.addWidget(title_label)
        
        text = QTextEdit()
        text.setReadOnly(True)
        text.setStyleSheet("""
            QTextEdit {
                background-color: #0D1117;
                color: #C9D1D9;
                border: 1px solid #30363D;
                border-radius: 6px;
                padding: 10px;
                font-size: 13px;
            }
        """)
        text.setHtml(help_text)
        text.setMinimumHeight(800)
        text.setMinimumHeight(800)
        lay.addWidget(text)


