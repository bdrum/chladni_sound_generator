"""
Модуль для работы с динамиком и генерации звука заданной частоты
"""
import numpy as np
import sounddevice as sd


class AudioController:
    """Класс для управления воспроизведением звука"""

    def __init__(self):
        self.frequency = 256  # Начальная частота в Hz
        self.is_playing = False
        self.sample_rate = 44100  # Частота дискретизации
        self.stream = None
        self.phase = 0  # Сохранение фазы для плавных переходов
        self.amplitude = 0.5

    def set_frequency(self, frequency):
        """Установить новую частоту звука"""
        self.frequency = frequency

    def get_frequency(self):
        """Получить текущую частоту"""
        return self.frequency

    def _audio_callback(self, outdata, frames, time_info, status):
        """Callback, который генерирует непрерывный сигнал"""
        if status:
            print(f"Audio callback status: {status}")

        if self.frequency <= 0:
            outdata.fill(0)
        else:
            t = (np.arange(frames) + self.phase) / self.sample_rate
            wave = self.amplitude * np.sin(2 * np.pi * self.frequency * t)
            outdata[:, 0] = wave.astype(np.float32)

        self.phase = (self.phase + frames) % self.sample_rate

    def play(self):
        """Начать воспроизведение звука"""
        if self.is_playing:
            return

        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            callback=self._audio_callback,
        )
        self.stream.start()
        self.is_playing = True

    def pause(self):
        """Приостановить воспроизведение звука"""
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None

        self.is_playing = False
        self.phase = 0

    def is_playing_audio(self):
        """Проверить, воспроизводится ли звук"""
        return self.is_playing
