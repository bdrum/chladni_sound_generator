"""Модуль для работы с динамиком и генерации звука заданной частоты"""

import os

import numpy as np
import sounddevice as sd


class AudioController:
    """Класс для управления воспроизведением звука"""

    def __init__(self):
        self.frequency = 256  # Начальная частота в Hz
        self.is_playing = False
        self.sample_rate = 44100  # Частота дискретизации
        self.stream = None
        self.phase = 0.0  # Фаза в радианах для непрерывного синуса
        self.amplitude = 0.5
        self.output_device = None  # Индекс/имя выбранного устройства

    def _select_output_device(self):
        """Подобрать доступное аудиоустройство (PipeWire/ALSA), можно переопределить переменной окружения"""
        if self.output_device is not None:
            return self.output_device

        device_override = os.getenv("SOUND_GEN_OUTPUT_DEVICE")
        if device_override:
            return device_override

        try:
            hostapis = sd.query_hostapis()
            devices = sd.query_devices()
        except Exception as err:
            print(f"Не удалось получить список аудиоустройств: {err}")
            return None

        preferred_hosts = ("pipewire", "pulse", "pulseaudio", "alsa")
        host_indices = []
        for idx, api in enumerate(hostapis):
            name = api.get("name", "").lower()
            if any(tag in name for tag in preferred_hosts):
                host_indices.append(idx)

        if not host_indices:
            host_indices = list(range(len(hostapis)))

        for host_idx in host_indices:
            api = hostapis[host_idx]
            for dev_idx in api.get("devices", []):
                device_info = devices[dev_idx]
                if device_info.get("max_output_channels", 0) > 0:
                    return dev_idx

        print("Нет подходящих выходных аудиоустройств.")
        return None

    def list_output_devices(self):
        """Получить список доступных выходных устройств"""
        try:
            devices = sd.query_devices()
            hostapis = sd.query_hostapis()
        except Exception as err:
            print(f"Не удалось получить список аудиоустройств: {err}")
            return []

        result = []
        for idx, info in enumerate(devices):
            if info.get("max_output_channels", 0) > 0:
                host_name = hostapis[info["hostapi"]]["name"]
                label = f"{idx}: {info['name']} ({host_name})"
                result.append({"id": idx, "label": label})

        return result

    def set_output_device(self, device_id):
        """Установить конкретное аудиоустройство или None для автоматического выбора"""
        self.output_device = device_id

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
            omega = 2 * np.pi * self.frequency / self.sample_rate  # приращение фазы на сэмпл
            phase_values = self.phase + omega * np.arange(frames)
            wave = self.amplitude * np.sin(phase_values, dtype=np.float64)
            outdata[:, 0] = wave.astype(np.float32)
            # Сохраняем фазу, чтобы синус не рвался между блоками
            self.phase = float((self.phase + omega * frames) % (2 * np.pi))

    def play(self):
        """Начать воспроизведение звука. Возвращает True, если поток запущен."""
        if self.is_playing:
            return True

        device = self._select_output_device()

        try:
            if device is not None:
                try:
                    device_info = sd.query_devices(device)
                    host_name = sd.query_hostapis()[device_info["hostapi"]]["name"]
                    print(f"Используем аудио: {device_info['name']} (host: {host_name})")
                except Exception:
                    pass

            self.stream = sd.OutputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32",
                device=device,
                callback=self._audio_callback,
            )
            self.stream.start()
            self.is_playing = True
            return True
        except sd.PortAudioError as err:
            device_hint = f" (устройство: {device})" if device is not None else ""
            print(f"Не удалось открыть аудиопоток{device_hint}: {err}")
        except Exception as err:
            print(f"Ошибка при запуске аудио: {err}")

        self.is_playing = False
        self.stream = None
        return False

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
