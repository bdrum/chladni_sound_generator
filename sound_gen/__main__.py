"""Главный модуль приложения для управления частотой звука"""

import tkinter as tk

from sound_gen.audio_controller import AudioController
from sound_gen.event_handlers import EventHandlers
from sound_gen.ui_components import UIComponents
from sound_gen.video_controller import VideoController


class FrequencyControlApp:
    """Главный класс приложения"""

    def __init__(self):
        # Создание главного окна
        self.root = tk.Tk()
        self.root.title("Frequency Control")
        self.root.configure(bg="white")

        # Инициализация контроллеров
        self.audio_controller = AudioController()
        self.video_controller = VideoController()
        self.ui_components = UIComponents(self.root)
        self.event_handlers = EventHandlers(self.audio_controller, self.ui_components)

        # Загрузка изображений
        self.ui_components.load_images()

        # Создание элементов UI
        self.create_widgets()

        # Установка начального размера окна
        self.setup_window()

        # Запуск камеры
        # self.video_controller.start_camera()

        # Привязка событий изменения размера окна
        self.root.bind("<Configure>", self.on_window_resize)

        # Запуск обновления видео
        self.update_video()

        # Флаг для предотвращения множественных вызовов resize
        self.resize_after_id = None

    def create_widgets(self):
        """Создание всех виджетов"""
        # Создание video_frame
        self.video_frame = self.ui_components.create_video_frame(self.root)
        self.reference_label = self.ui_components.create_reference_image_label(self.root)

        # Создание play_button
        self.play_button = self.ui_components.create_play_button(self.root)
        self.play_button.config(command=self.event_handlers.on_play_pause_click)

        # Создание frequency_label
        initial_freq = self.audio_controller.get_frequency()
        self.frequency_label = self.ui_components.create_frequency_label(self.root, initial_freq)

        # Список аудиоустройств
        self.device_var = tk.StringVar()
        self.device_option_map = {}
        self.device_label = self.ui_components.create_device_label(self.root)
        self.device_dropdown = self.create_device_dropdown()
        self.device_dropdown.bind("<<ComboboxSelected>>", self.on_device_selected)

        # Создание slider_canvas
        self.slider_canvas = self.ui_components.create_slider_canvas(self.root)

        # Создание кнопок частоты
        self.frequency_buttons = []
        for i, freq in enumerate(self.event_handlers.frequency_array):
            btn = self.ui_components.create_frequency_button(self.root, f"{freq} Hz")
            btn.config(command=lambda idx=i: self.event_handlers.on_frequency_button_click(idx))
            self.frequency_buttons.append(btn)

        # Передать элементы UI обработчику событий
        self.event_handlers.set_ui_elements(
            self.play_button,
            self.frequency_label,
            self.slider_canvas,
            None,  # thumb_id будет установлен позже
            self.frequency_buttons,
        )

    def setup_window(self):
        """Настройка начального размера окна"""
        initial_width = self.ui_components.INITIAL_WIDTH

        # Вычислить размеры
        dimensions = self.ui_components.calculate_dimensions(initial_width)
        window_height = dimensions["window_height"] * 2

        # Установить размер окна
        self.root.geometry(f"{initial_width}x{int(window_height)}")

        # Разместить элементы
        self.layout_widgets(dimensions)

    def layout_widgets(self, dimensions):
        """Размещение виджетов на окне"""
        padding = self.ui_components.PADDING
        vertical_spacing = self.ui_components.VERTICAL_SPACING
        button_spacing = self.ui_components.BUTTON_SPACING
        column_spacing = dimensions.get("column_spacing", self.ui_components.COLUMN_SPACING)

        # Размещение video_frame
        video_width = int(dimensions["video"]["width"])
        video_height = int(dimensions["video"]["height"])
        self.video_frame.place(x=padding, y=padding, width=video_width, height=video_height)

        # Размещение изображения-примера
        reference_width = int(dimensions["reference"]["width"])
        reference_height = int(dimensions["reference"]["height"])
        reference_x = padding + video_width + column_spacing
        self.reference_label.place(x=reference_x, y=padding, width=reference_width, height=reference_height)
        self.ui_components.update_reference_image(self.reference_label, reference_width, reference_height)

        top_block_height = max(video_height, reference_height)

        # Размещение play_button
        control_offset = top_block_height  # сохраняем исходную высоту для размеров, но сдвигаем ниже
        play_y = padding + control_offset + vertical_spacing
        play_width = int(dimensions["play_button"]["width"])
        play_height = int(dimensions["play_button"]["height"])
        self.play_button.place(x=padding, y=play_y, width=play_width, height=play_height)

        # Обновить изображение play_button
        photo = self.ui_components.resize_image("play", play_width, play_height)
        if photo:
            self.play_button.config(image=photo)
            self.play_button.image = photo

        # Размещение frequency_label
        label_x = padding + play_width + button_spacing
        label_width = int(dimensions["freq_label"]["width"])
        self.frequency_label.place(x=label_x, y=play_y, width=label_width, height=play_height)

        # Размещение выбора устройства
        device_label_width = int(dimensions["device_label"]["width"])
        device_dropdown_width = int(dimensions["device_dropdown"]["width"])
        device_label_x = label_x + label_width + button_spacing
        self.device_label.place(x=device_label_x, y=play_y, width=device_label_width, height=play_height)

        device_dropdown_x = device_label_x + device_label_width + button_spacing
        self.device_dropdown.place(x=device_dropdown_x, y=play_y, width=device_dropdown_width, height=play_height)

        # Размещение slider_canvas
        slider_y = padding + control_offset + play_height + 2 * vertical_spacing
        slider_width = int(dimensions["slider"]["width"])
        slider_height = int(dimensions["slider"]["height"])
        self.slider_canvas.place(x=padding, y=slider_y, width=slider_width, height=slider_height)

        # Отрисовка slider
        self.draw_slider(dimensions)

        # Размещение frequency buttons
        buttons_y = slider_y + slider_height + vertical_spacing
        button_width = int(dimensions["freq_button"]["width"])
        button_height = int(dimensions["freq_button"]["height"])

        for i, button in enumerate(self.frequency_buttons):
            button_x = padding + i * (button_width + button_spacing)
            button.place(x=button_x, y=buttons_y, width=button_width, height=button_height)

        # Обновить внешний вид кнопок
        self.event_handlers.set_dimensions(dimensions)
        self.event_handlers.update_frequency_buttons()

    def create_device_dropdown(self):
        """Создать выпадающий список устройств и заполнить опции"""
        options = self.build_device_options()
        dropdown = self.ui_components.create_device_dropdown(self.root, self.device_var, options)
        return dropdown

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

    def refresh_device_dropdown(self):
        """Обновить список доступных устройств"""
        options = self.build_device_options()
        self.device_dropdown["values"] = options

    def draw_slider(self, dimensions):
        """Отрисовка ползунка на канвасе"""
        # Очистить канвас
        self.slider_canvas.delete("all")

        slider_width = int(dimensions["slider"]["width"])
        slider_height = int(dimensions["slider"]["height"])

        # Отрисовать изображение slider
        photo = self.ui_components.resize_image("slider", slider_width, slider_height)
        if photo:
            self.slider_canvas.create_image(slider_width / 2, slider_height / 2, image=photo, anchor="center")
            self.slider_canvas.slider_image = photo

        # Отрисовать thumb
        thumb_width = int(dimensions["thumb"]["width"])
        thumb_height = int(dimensions["thumb"]["height"])
        photo_thumb = self.ui_components.resize_image("thumb", thumb_width, thumb_height)

        if photo_thumb:
            # Вычислить начальную позицию thumb (центр)
            frequency = self.audio_controller.get_frequency()
            ratio = (frequency - self.event_handlers.min_frequency) / (
                self.event_handlers.max_frequency - self.event_handlers.min_frequency
            )
            x = thumb_width / 2 + ratio * (slider_width - thumb_width)
            y = slider_height / 2

            thumb_id = self.slider_canvas.create_image(x, y, image=photo_thumb, anchor="center", tags="thumb")
            self.slider_canvas.thumb_image = photo_thumb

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
        window_height = int(dimensions["window_height"] * 2)
        self.root.geometry(f"{window_width}x{window_height}")

        # Разместить элементы заново
        self.layout_widgets(dimensions)

        self.resize_after_id = None

    def update_video(self):
        """Обновление видео из камеры"""
        if self.video_frame.winfo_width() > 1 and self.video_frame.winfo_height() > 1:
            width = self.video_frame.winfo_width()
            height = self.video_frame.winfo_height()

            photo = self.video_controller.get_photo_image(width, height)
            if photo:
                self.video_frame.config(image=photo)
                self.video_frame.image = photo

        # Запланировать следующее обновление
        self.root.after(30, self.update_video)

    def on_device_selected(self, event=None):
        """Обработчик выбора аудиоустройства"""
        label = self.device_var.get()
        device_id = self.device_option_map.get(label)
        self.event_handlers.on_device_change(device_id)

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()

    def cleanup(self):
        """Очистка ресурсов"""
        self.audio_controller.pause()
        self.video_controller.stop_camera()


def main():
    """Точка входа в приложение"""
    app = FrequencyControlApp()
    try:
        app.run()
    finally:
        app.cleanup()


if __name__ == "__main__":
    main()
