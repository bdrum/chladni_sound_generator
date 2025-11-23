"""Модуль для создания и отрисовки элементов интерфейса"""

import tkinter as tk


class UIComponents:
    """Класс для создания компонентов пользовательского интерфейса"""

    # Константы
    PADDING = 24  # Отступы
    INITIAL_WIDTH = 720  # Начальная ширина окна, оптимизировано под 1366px
    PLAY_BUTTON_WIDTH_RATIO = 0.18  # Отношение ширины кнопки к общей ширине
    VERTICAL_SPACING = 18  # Вертикальный отступ между элементами
    BUTTON_SPACING = 12  # Горизонтальный отступ между элементами
    SLIDER_HEIGHT = 90
    VOLUME_HEIGHT = 72
    THUMB_SIZE = 24

    def __init__(self, master):
        self.master = master

    def create_frequency_label(self, parent, initial_frequency=256):
        """Создать текстовую метку для отображения частоты"""
        label = tk.Label(parent, text=f"{initial_frequency} Hz", bg="white", fg="black", font=("Arial", 20, "bold"))
        return label

    def create_play_button(self, parent):
        """Создать кнопку воспроизведения"""
        button = tk.Button(
            parent,
            text="Старт",
            borderwidth=0,
            highlightthickness=0,
            relief=tk.FLAT,
            bg="#f5f5f5",
            fg="#d32f2f",
            activebackground="#f5f5f5",
            activeforeground="#d32f2f",
            bd=0,
            padx=0,
            pady=0,
            font=("Arial", 14, "bold"),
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
            borderwidth=1,
            highlightthickness=0,
            relief=tk.RAISED,
            bg="#f5f5f5",
            fg="#d32f2f",
            activebackground="#f5f5f5",
            activeforeground="#d32f2f",
            bd=1,
            padx=8,
            pady=6,
            compound="center",
            font=("Arial", 14, "bold"),
        )
        return button

    def create_volume_label(self, parent):
        """Создать метку для громкости"""
        return tk.Label(parent, text="Громкость", bg="white", fg="black", font=("Arial", 11, "bold"), anchor="w")

    def create_volume_slider(self, parent, command=None):
        """Создать слайдер громкости"""
        slider = tk.Scale(
            parent,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            resolution=1,
            showvalue=True,
            bg="white",
            highlightthickness=0,
            troughcolor="#f5f5f5",
            fg="#000000",
            command=command,
        )
        return slider

    def calculate_dimensions(self, window_width):
        """Рассчитать размеры всех элементов на основе ширины окна"""
        dimensions = {}

        content_width = max(window_width - 2 * self.PADDING, 0)
        dimensions["content_width"] = content_width

        # Размеры play_button
        play_button_width = max(content_width * self.PLAY_BUTTON_WIDTH_RATIO, 120)
        play_button_height = 50
        dimensions["play_button"] = {"width": play_button_width, "height": play_button_height}

        # Размеры frequency_label
        label_width = max(content_width - play_button_width - self.BUTTON_SPACING, 120)
        dimensions["freq_label"] = {"width": label_width, "height": play_button_height}

        # Размеры slider
        slider_width = content_width
        slider_height = self.SLIDER_HEIGHT
        dimensions["slider"] = {"width": slider_width, "height": slider_height}

        # Размеры слайдера громкости
        volume_label_width = 150
        volume_label_height = 40
        volume_slider_width = max(content_width - volume_label_width - self.BUTTON_SPACING, 200)
        volume_slider_height = self.VOLUME_HEIGHT
        dimensions["volume_label"] = {"width": volume_label_width, "height": volume_label_height}
        dimensions["volume_slider"] = {"width": volume_slider_width, "height": volume_slider_height}

        thumb_width = self.THUMB_SIZE
        thumb_height = self.THUMB_SIZE + 6
        dimensions["thumb"] = {"width": thumb_width, "height": thumb_height}

        # Размеры frequency buttons
        num_buttons = 5
        total_spacing = self.BUTTON_SPACING * (num_buttons - 1)
        button_width = (content_width - total_spacing) / num_buttons if num_buttons else 0
        button_height = 48
        dimensions["freq_button"] = {"width": button_width, "height": button_height}

        # Вычисление общей высоты окна
        total_height = (
            self.PADDING
            + play_button_height
            + self.VERTICAL_SPACING
            + slider_height
            + self.VERTICAL_SPACING
            + volume_slider_height
            + self.VERTICAL_SPACING
            + button_height
            + self.PADDING
        )
        dimensions["window_height"] = total_height

        return dimensions

    def update_frequency_label(self, label, frequency):
        """Обновить текст метки частоты"""
        label.config(text=f"{int(frequency)} Hz")
