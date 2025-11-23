"""Главный модуль приложения для управления частотой звука"""

import json
from pathlib import Path
import tkinter as tk

from sound_gen.audio_controller import AudioController
from sound_gen.event_handlers import EventHandlers
from sound_gen.ui_components import UIComponents


class FrequencyControlApp:
    """Главный класс приложения"""

    def __init__(self):
        # Создание главного окна
        self.root = tk.Tk()
        self.root.title("Генератор частоты звука")
        self.root.configure(bg="white")

        # Инициализация контроллеров
        self.audio_controller = AudioController()
        self.ui_components = UIComponents(self.root)
        self.event_handlers = EventHandlers(self.audio_controller, self.ui_components)
        self.device_var = tk.StringVar()
        self.device_option_map = {}

        # Пресеты частоты/громкости
        self.presets = self.load_presets()
        self.event_handlers.set_presets(self.presets)

        # Создание элементов UI
        self.create_widgets()

        # Установка начального размера окна
        self.setup_window()

        # Привязка событий изменения размера окна
        self.root.bind("<Configure>", self.on_window_resize)

        # Флаг для предотвращения множественных вызовов resize
        self.resize_after_id = None

        # Меню выбора устройства
        self.create_menu()

    def create_widgets(self):
        """Создание всех виджетов"""
        # Создание play_button
        self.play_button = self.ui_components.create_play_button(self.root)
        self.play_button.config(command=self.event_handlers.on_play_pause_click)

        # Создание frequency_label
        initial_freq = self.audio_controller.get_frequency()
        self.frequency_label = self.ui_components.create_frequency_label(self.root, initial_freq)

        # Создание slider_canvas
        self.slider_canvas = self.ui_components.create_slider_canvas(self.root)

        # Слайдер громкости
        self.volume_label = self.ui_components.create_volume_label(self.root)
        self.volume_slider = self.ui_components.create_volume_slider(self.root, command=self.on_volume_change)
        self.volume_slider.set(int(self.audio_controller.amplitude * 100))
        self.event_handlers.set_volume_callback(self.update_volume_slider_from_preset)

        # Создание кнопок частоты
        self.frequency_buttons = []
        for i, freq in enumerate(self.event_handlers.frequency_array):
            btn = self.ui_components.create_frequency_button(self.root, f"{int(freq)} Hz")
            btn.config(command=lambda idx=i: self.event_handlers.on_frequency_button_click(idx))
            self.frequency_buttons.append(btn)

        # Передать элементы UI обработчику событий
        self.event_handlers.set_ui_elements(
            self.play_button,
            self.frequency_label,
            self.slider_canvas,
            None,  # thumb_id будет установлен после отрисовки
            self.frequency_buttons,
        )

    def setup_window(self):
        """Настройка начального размера окна"""
        initial_width = self.ui_components.INITIAL_WIDTH

        # Вычислить размеры
        dimensions = self.ui_components.calculate_dimensions(initial_width)
        window_height = dimensions["window_height"]

        # Установить размер окна
        self.root.geometry(f"{initial_width}x{int(window_height)}")

        # Разместить элементы
        self.layout_widgets(dimensions)

    def layout_widgets(self, dimensions):
        """Размещение виджетов на окне"""
        padding = self.ui_components.PADDING
        vertical_spacing = self.ui_components.VERTICAL_SPACING
        button_spacing = self.ui_components.BUTTON_SPACING

        play_y = padding
        play_width = int(dimensions["play_button"]["width"])
        play_height = int(dimensions["play_button"]["height"])
        self.play_button.place(x=padding, y=play_y, width=play_width, height=play_height)

        # Размещение frequency_label
        label_x = padding + play_width + button_spacing
        label_width = int(dimensions["freq_label"]["width"])
        self.frequency_label.place(x=label_x, y=play_y, width=label_width, height=play_height)

        # Размещение slider_canvas
        slider_y = play_y + play_height + vertical_spacing
        slider_width = int(dimensions["slider"]["width"])
        slider_height = int(dimensions["slider"]["height"])
        self.slider_canvas.place(x=padding, y=slider_y, width=slider_width, height=slider_height)

        # Отрисовка slider
        self.draw_slider(dimensions)

        # Размещение громкости
        volume_y = slider_y + slider_height + vertical_spacing
        volume_label_width = int(dimensions["volume_label"]["width"])
        volume_label_height = int(dimensions["volume_label"]["height"])
        volume_slider_width = int(dimensions["volume_slider"]["width"])
        volume_slider_height = int(dimensions["volume_slider"]["height"])

        self.volume_label.place(x=padding, y=volume_y, width=volume_label_width, height=volume_label_height)
        volume_slider_x = padding + volume_label_width + button_spacing
        self.volume_slider.place(x=volume_slider_x, y=volume_y, width=volume_slider_width, height=volume_slider_height)
        self.volume_slider.config(length=volume_slider_width - 10)

        # Размещение frequency buttons
        buttons_y = volume_y + volume_slider_height + vertical_spacing
        button_width = int(dimensions["freq_button"]["width"])
        button_height = int(dimensions["freq_button"]["height"])

        for i, button in enumerate(self.frequency_buttons):
            button_x = padding + i * (button_width + button_spacing)
            button.place(x=button_x, y=buttons_y, width=button_width, height=button_height)

        # Обновить внешний вид кнопок
        self.event_handlers.set_dimensions(dimensions)
        self.event_handlers.update_frequency_buttons()

    def load_presets(self):
        """Загрузить пресеты частота/громкость из freq_vol.json"""
        default_presets = [
            {"freq": 0, "volume": 0.0},
            {"freq": 250, "volume": 0.25},
            {"freq": 500, "volume": 0.5},
            {"freq": 1000, "volume": 0.75},
            {"freq": 1500, "volume": 1.0},
        ]
        presets_path = Path(__file__).resolve().parent.parent / "freq_vol.json"
        try:
            with presets_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("freq_vol.json должен содержать список")
            cleaned = []
            for item in data:
                if isinstance(item, dict):
                    cleaned.append({"freq": item.get("freq", 0), "volume": item.get("volume", 0)})
                if len(cleaned) >= 5:
                    break
            if not cleaned:
                return default_presets
            while len(cleaned) < 5:
                cleaned.append(default_presets[len(cleaned) % len(default_presets)])
            return cleaned[:5]
        except Exception as err:
            print(f"Не удалось загрузить freq_vol.json: {err}")
            return default_presets

    def create_menu(self):
        """Создать меню для выбора устройств"""
        self.menu_bar = tk.Menu(self.root)
        self.device_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Устройства", menu=self.device_menu)
        self.root.config(menu=self.menu_bar)
        self.refresh_device_menu()

    def build_device_options(self):
        """Сформировать список опций для выпадающего списка устройств"""
        devices = self.audio_controller.list_output_devices()
        self.device_option_map = {"Авто": None}
        options = ["Авто"]
        for device in devices:
            label = device["label"]
            self.device_option_map[label] = device["id"]
            options.append(label)

        # Установить текущее значение, если оно ещё не выбрано
        if not self.device_var.get() or self.device_var.get() not in self.device_option_map:
            self.device_var.set(options[0])

        return options

    def refresh_device_menu(self):
        """Обновить меню устройств"""
        options = self.build_device_options()
        self.device_menu.delete(0, "end")
        self.device_menu.add_command(label="Обновить список", command=self.refresh_device_menu)
        self.device_menu.add_separator()
        for label in options:
            self.device_menu.add_radiobutton(label=label, variable=self.device_var, value=label, command=self.on_device_selected)

    def draw_slider(self, dimensions):
        """Отрисовка ползунка на канвасе"""
        # Очистить канвас
        self.slider_canvas.delete("all")

        slider_width = int(dimensions["slider"]["width"])
        slider_height = int(dimensions["slider"]["height"])
        thumb_width = int(dimensions["thumb"]["width"])
        thumb_height = int(dimensions["thumb"]["height"])
        available_width = max(slider_width - thumb_width, 1)
        center_y = slider_height / 2

        # Полоса с делениями
        track_start = thumb_width / 2
        track_end = track_start + available_width
        self.slider_canvas.create_line(track_start, center_y, track_end, center_y, width=6, fill="#222222")
        self.slider_canvas.create_line(track_start, center_y, track_end, center_y, width=2, fill="#b3b3b3")

        # Метки на шкале
        ticks = [
            (0.0, "0 Гц", "w"),
            (0.5, "1000 Гц", "center"),
            (1.0, "2000 Гц", "e"),
        ]
        tick_height = 10
        label_offset = thumb_height / 2 + 12
        for ratio_tick, label, anchor in ticks:
            tx = track_start + ratio_tick * available_width
            self.slider_canvas.create_line(tx, center_y - tick_height / 2, tx, center_y + tick_height / 2, width=2, fill="#222222")
            self.slider_canvas.create_text(
                tx,
                center_y + label_offset,
                text=label,
                fill="#000000",
                font=("Arial", 9),
                anchor=anchor,
            )

        # Текущее положение ползунка
        frequency = self.audio_controller.get_frequency()
        ratio = (frequency - self.event_handlers.min_frequency) / (
            self.event_handlers.max_frequency - self.event_handlers.min_frequency
        )
        ratio = max(0, min(ratio, 1))
        x = track_start + ratio * available_width
        y = center_y

        thumb_id = self.slider_canvas.create_oval(
            x - thumb_width / 2,
            y - thumb_height / 2,
            x + thumb_width / 2,
            y + thumb_height / 2,
            fill="#d32f2f",
            outline="#9a1f1f",
            width=2,
        )

        # Обновить thumb_id в event_handlers
        self.event_handlers.thumb_id = thumb_id

        # Привязать события мыши к канвасу
        self.slider_canvas.bind("<Button-1>", self.event_handlers.on_slider_press)
        self.slider_canvas.bind("<B1-Motion>", self.event_handlers.on_slider_drag)
        self.slider_canvas.bind("<ButtonRelease-1>", self.event_handlers.on_slider_release)

    def on_window_resize(self, event):
        """Обработка изменения размера окна"""
        # Проверить, что событие от главного окна
        if event.widget != self.root:
            return

        # Отменить предыдущий запланированный вызов
        if self.resize_after_id:
            self.root.after_cancel(self.resize_after_id)

        # Запланировать новый вызов с задержкой
        self.resize_after_id = self.root.after(100, self.perform_resize)

    def perform_resize(self):
        """Выполнить изменение размера элементов"""
        # Получить текущую ширину окна
        window_width = self.root.winfo_width()

        # Вычислить новые размеры
        dimensions = self.ui_components.calculate_dimensions(window_width)

        # Обновить высоту окна
        window_height = int(dimensions["window_height"])
        self.root.geometry(f"{window_width}x{window_height}")

        # Разместить элементы заново
        self.layout_widgets(dimensions)

        self.resize_after_id = None

    def on_device_selected(self, event=None):
        """Обработчик выбора аудиоустройства"""
        label = self.device_var.get()
        device_id = self.device_option_map.get(label)
        self.event_handlers.on_device_change(device_id)

    def on_volume_change(self, value):
        """Обработчик изменения громкости (0-100)"""
        try:
            volume = float(value) / 100.0
        except (TypeError, ValueError):
            return
        volume = max(0.0, min(volume, 1.0))
        self.audio_controller.amplitude = volume

    def update_volume_slider_from_preset(self, volume):
        """Синхронизировать слайдер громкости при выборе пресета"""
        try:
            value = int(volume * 100)
        except Exception:
            return
        self.volume_slider.set(value)

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()

    def cleanup(self):
        """Очистка ресурсов"""
        self.audio_controller.pause()


def main():
    """Точка входа в приложение"""
    app = FrequencyControlApp()
    try:
        app.run()
    finally:
        app.cleanup()


if __name__ == "__main__":
    main()
