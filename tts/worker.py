"""TTS worker — реальная озвучка через audio.speak()"""

import queue
from PyQt6.QtCore import QThread, pyqtSignal


class TTSWorker(QThread):
    speak_started = pyqtSignal(str)
    speak_finished = pyqtSignal()
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._queue = queue.Queue()
        self._running = True
        self._voice_id = ""
        self._volume = 1.0
        self._rate = 200
        self._muted = False

    def set_voice(self, voice_id: str):
        self._voice_id = voice_id

    def set_volume(self, volume: float):
        self._volume = max(0.0, min(1.0, volume))

    def set_rate(self, rate: int):
        self._rate = rate

    def set_template(self, template: str):
        pass

    def set_muted(self, muted: bool):
        self._muted = muted

    def add_to_queue(self, text: str):
        if not self._muted and text and text.strip():
            self._queue.put(text)

    def run(self):
        while self._running:
            try:
                text = self._queue.get(timeout=1)
                if text and text.strip():
                    self._speak(text)
                self._queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                self.error_occurred.emit(str(e))

    def _speak(self, text: str):
        try:
            self.speak_started.emit(text)
            print(f"🔊 Озвучка: {text[:60]}")
            from parameters.sound.audio import speak as audio_speak
            audio_speak(text, self._voice_id, self._rate, int(self._volume * 100))
            self.speak_finished.emit()
        except Exception as e:
            print(f"❌ TTS ошибка: {e}")
            self.error_occurred.emit(str(e))

    def stop(self):
        self._running = False
        self._queue.put("")
        self.quit()
        self.wait(2000)
