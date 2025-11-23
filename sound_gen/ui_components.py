"""Модуль для создания и отрисовки элементов интерфейса"""

import tkinter as tk
import tkinter.ttk as ttk

from PIL import Image, ImageTk


class UIComponents:
    """Класс для создания компонентов пользовательского интерфейса"""

    # Константы
    PADDING = 30  # Отступы
    INITIAL_WIDTH = 1024  # Начальная ширина окна
    VIDEO_ASPECT_RATIO = 10 / 5  # Соотношение сторон видео
    PLAY_BUTTON_WIDTH_RATIO = 0.146  # Отношение ширины кнопки к общей ширине
    VERTICAL_SPACING = 30  # Вертикальный отступ между элементами
    BUTTON_SPACING = 10  # Горизонтальный отступ между элементами
    COLUMN_SPACING = 20  # Расстояние между видео и изображением-примером
    DEVICE_LABEL_WIDTH_RATIO = 0.12
    DEVICE_DROPDOWN_WIDTH_RATIO = 0.25

    def __init__(self, master):
        self.master = master
        self.images = {}  # Хранение ссылок на изображения
        self.original_images = {}  # Хранение оригинальных изображений

    def load_images(self):
        """Загрузка всех изображений"""
        image_files = {
            "slider": ".imgs/slider.png",
            "thumb": ".imgs/thumb.png",
            "play": ".imgs/button_play.png",
            "pause": ".imgs/button_pause.png",
            "selected": ".imgs/button_selected.png",
            "unselected": ".imgs/button_unselected.png",
            "reference": ".imgs/chadni_examples_light.png",
        }

        for key, path in image_files.items():
            try:
                img = Image.open(path)
                self.original_images[key] = img
            except Exception as e:
                print(f"Ошибка при загрузке изображения {path}: {e}")

    def resize_image(self, image_key, width, height):
        """Изменить размер изображения"""
        if image_key in self.original_images:
            img = self.original_images[image_key].copy()
            img = img.resize((int(width), int(height)), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.images[image_key] = photo
            return photo
        return None

    def create_video_frame(self, parent):
        """Создать фрейм для видео"""
        video_frame = tk.Label(parent, bg="black")
        return video_frame

    def create_reference_image_label(self, parent):
        """Создать фрейм для изображения-примера"""
        label = tk.Label(parent, bg="white", borderwidth=0)
        return label

    def create_frequency_label(self, parent, initial_frequency=256):
        """Создать текстовую метку для отображения частоты"""
        label = tk.Label(parent, text=f"{initial_frequency} Hz", bg="white", fg="black", font=("Arial", 24, "bold"))
        return label

    def create_device_label(self, parent):
        """Создать метку для выбора устройства"""
        label = tk.Label(parent, text="Устройство:", bg="white", fg="black", font=("Arial", 16, "bold"), anchor="w")
        return label

    def create_device_dropdown(self, parent, variable, options):
        """Создать выпадающий список устройств"""
        combo = ttk.Combobox(parent, textvariable=variable, values=options, state="readonly", font=("Arial", 14))
        return combo

    def create_play_button(self, parent):
        """Создать кнопку воспроизведения"""
        button = tk.Button(
            parent,
            borderwidth=0,
            highlightthickness=0,
            relief=tk.FLAT,
            bg="white",
            activebackground="white",
            highlightbackground="white",
            highlightcolor="white",
            bd=0,
            padx=0,
            pady=0,
        )
        return button

    def create_slider_canvas(self, parent):
        """Создать канвас для ползунка"""
        canvas = tk.Canvas(parent, bg="white", highlightthickness=0)
        return canvas

    def create_frequency_button(self, parent, frequency_text):
        """Создать кнопку выбора частоты"""
        button = tk.Button(
            parent,
            text=frequency_text,
            borderwidth=0,
            highlightthickness=0,
            relief=tk.FLAT,
            bg="white",
            activebackground="white",
            highlightbackground="white",
            highlightcolor="white",
            bd=0,
            padx=0,
            pady=0,
            compound="center",
        )
        return button

    def calculate_dimensions(self, window_width):
        """Рассчитать размеры всех элементов на основе ширины окна"""
        dimensions = {}

        content_width = max(window_width - 2 * self.PADDING, 0)
        column_spacing = self.COLUMN_SPACING

        # Размеры video_frame и изображения с примерами
        video_width = max((content_width - column_spacing) / 2, 0)
        video_height = (video_width / self.VIDEO_ASPECT_RATIO * 2) if video_width else 0
        dimensions["video"] = {"width": video_width, "height": video_height}
        dimensions["reference"] = {"width": video_width, "height": video_height}
        dimensions["content_width"] = content_width
        dimensions["column_spacing"] = column_spacing

        # Размеры play_button
        play_button_width = content_width * self.PLAY_BUTTON_WIDTH_RATIO
        if "play" in self.original_images:
            orig = self.original_images["play"]
            aspect = orig.width / orig.height
            play_button_height = play_button_width / aspect if aspect else play_button_width
        else:
            play_button_height = play_button_width / 2  # Значение по умолчанию
        dimensions["play_button"] = {"width": play_button_width, "height": play_button_height}

        # Размеры меток и выпадающего списка устройств
        device_label_width = max(content_width * self.DEVICE_LABEL_WIDTH_RATIO, 90)
        device_dropdown_width = max(content_width * self.DEVICE_DROPDOWN_WIDTH_RATIO, 180)
        dimensions["device_label"] = {"width": device_label_width, "height": play_button_height}
        dimensions["device_dropdown"] = {"width": device_dropdown_width, "height": play_button_height}

        # Размеры frequency_label
        label_width = max(
            content_width - play_button_width - device_label_width - device_dropdown_width - 2 * self.BUTTON_SPACING, 0
        )
        dimensions["freq_label"] = {"width": label_width, "height": play_button_height}

        # Размеры slider
        slider_width = content_width
        if "slider" in self.original_images:
            orig = self.original_images["slider"]
            aspect = orig.width / orig.height
            slider_height = slider_width / aspect if aspect else slider_width
        else:
            slider_height = 50  # Значение по умолчанию
        dimensions["slider"] = {"width": slider_width, "height": slider_height}

        # Размеры thumb
        if "thumb" in self.original_images and "slider" in self.original_images:
            thumb_orig = self.original_images["thumb"]
            slider_orig = self.original_images["slider"]
            thumb_height = slider_height * (thumb_orig.height / slider_orig.height)
            thumb_aspect = thumb_orig.width / thumb_orig.height if thumb_orig.height else 1
            thumb_width = thumb_height * thumb_aspect
        else:
            thumb_width = 40
            thumb_height = 60
        dimensions["thumb"] = {"width": thumb_width, "height": thumb_height}

        # Размеры frequency buttons
        num_buttons = 5
        total_spacing = self.BUTTON_SPACING * (num_buttons - 1)
        button_width = (content_width - total_spacing) / num_buttons if num_buttons else 0

        if "selected" in self.original_images:
            orig = self.original_images["selected"]
            aspect = orig.width / orig.height
            button_height = button_width / aspect if aspect else button_width
        else:
            button_height = button_width / 3  # Значение по умолчанию
        dimensions["freq_button"] = {"width": button_width, "height": button_height}

        # Вычисление общей высоты окна
        top_block_height = max(video_height, dimensions["reference"]["height"])
        total_height = (
            self.PADDING
            + top_block_height
            + self.VERTICAL_SPACING
            + play_button_height
            + self.VERTICAL_SPACING
            + slider_height
            + self.VERTICAL_SPACING
            + button_height
            + self.PADDING
        )
        dimensions["window_height"] = total_height

        return dimensions

    def update_frequency_label(self, label, frequency):
        """Обновить текст метки частоты"""
        label.config(text=f"{int(frequency)} Hz")

    def update_reference_image(self, label, width, height):
        """Обновить изображение-пример"""
        photo = self.resize_image("reference", width, height)
        if photo:
            label.config(image=photo, text="")
            label.image = photo
        else:
            label.config(text="Нет изображения", fg="red", bg="white", image="")
            label.image = None
