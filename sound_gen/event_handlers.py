"""
Модуль для управления элементами интерфейса: перемещение ползунка и нажатие на кнопки
"""
import tkinter as tk


class EventHandlers:
    """Класс для обработки событий пользовательского интерфейса"""
    
    def __init__(self, audio_controller, ui_components):
        self.audio_controller = audio_controller
        self.ui_components = ui_components
        
        # Состояние интерфейса
        self.is_playing = False
        self.selected_button_index = None
        self.slider_dragging = False
        
        # Частоты и громкости пресетов
        self.min_frequency = 0
        self.max_frequency = 2000
        self.frequency_array = []
        self.volume_array = []
        self.volume_change_callback = None
        
        # Элементы UI (будут установлены позже)
        self.play_button = None
        self.frequency_label = None
        self.slider_canvas = None
        self.thumb_id = None
        self.frequency_buttons = []
        self.dimensions = None
        self.device_label = None
        self.device_dropdown = None
        self.default_button_bg = "#f5f5f5"
        self.default_button_fg = "#d32f2f"
        self.selected_button_bg = "#d32f2f"
        self.selected_button_fg = "#ffffff"
        self.play_bg_idle = "#f5f5f5"
        self.play_fg_idle = "#d32f2f"
        self.play_bg_active = "#d32f2f"
        self.play_fg_active = "#ffffff"
        
    def set_ui_elements(self, play_button, frequency_label, slider_canvas, thumb_id, frequency_buttons):
        """Установить ссылки на элементы UI"""
        self.play_button = play_button
        self.frequency_label = frequency_label
        self.slider_canvas = slider_canvas
        self.thumb_id = thumb_id
        self.frequency_buttons = frequency_buttons
        # Дополнительные элементы будут установлены отдельно (например, выбор устройства)
        self.update_play_button_state()

    def set_presets(self, presets):
        """Установить список пресетов частота/громкость"""
        self.frequency_array = []
        self.volume_array = []
        self.selected_button_index = None
        for item in presets:
            try:
                freq_value = float(item.get("freq", 0))
            except Exception:
                freq_value = 0
            try:
                volume_value = float(item.get("volume", 0.5))
            except Exception:
                volume_value = 0.5
            self.frequency_array.append(freq_value)
            self.volume_array.append(volume_value)

    def set_volume_callback(self, callback):
        """Установить callback для обновления UI громкости"""
        self.volume_change_callback = callback

    def set_dimensions(self, dimensions):
        """Установить размеры элементов"""
        self.dimensions = dimensions

    def on_device_change(self, device_id):
        """Обработка смены аудиоустройства"""
        self.audio_controller.set_output_device(device_id)
        if self.is_playing:
            # Остановить текущее воспроизведение; пользователь может запустить снова уже с новым устройством
            self.on_play_pause_click()
        
    def on_play_pause_click(self):
        """Обработка нажатия кнопки play/pause"""
        if self.is_playing:
            # Пауза
            self.audio_controller.pause()
            self.is_playing = False
        else:
            # Воспроизведение
            started = self.audio_controller.play()
            self.is_playing = bool(started)
            if not started:
                self.update_play_button_state()
                return
        self.update_play_button_state()
                    
    def on_frequency_button_click(self, index):
        """Обработка нажатия на кнопку выбора частоты"""
        # Обновить выбранную кнопку
        self.selected_button_index = index
        
        # Обновить внешний вид всех кнопок
        self.update_frequency_buttons()
        
        # Установить новую частоту
        frequency = self.frequency_array[index]
        self.audio_controller.set_frequency(frequency)
        if index < len(self.volume_array):
            volume = max(0.0, min(float(self.volume_array[index]), 1.0))
            self.audio_controller.amplitude = volume
            if self.volume_change_callback:
                self.volume_change_callback(volume)
        
        # Обновить метку частоты
        if self.frequency_label:
            self.ui_components.update_frequency_label(self.frequency_label, frequency)
        
        # Обновить позицию ползунка
        self.update_slider_position(frequency)
        
    def update_frequency_buttons(self):
        """Обновить внешний вид кнопок частоты"""
        if not self.frequency_buttons or not self.dimensions:
            return

        for i, button in enumerate(self.frequency_buttons):
            if i == self.selected_button_index:
                button.config(
                    bg=self.selected_button_bg,
                    fg=self.selected_button_fg,
                    relief=tk.SUNKEN,
                    activebackground=self.selected_button_bg,
                    activeforeground=self.selected_button_fg,
                )
            else:
                button.config(
                    bg=self.default_button_bg,
                    fg=self.default_button_fg,
                    relief=tk.RAISED,
                    activebackground=self.default_button_bg,
                    activeforeground=self.default_button_fg,
                )
                
    def on_slider_press(self, event):
        """Обработка нажатия на ползунок"""
        self.slider_dragging = True
        self.on_slider_drag(event)
        
    def on_slider_drag(self, event):
        """Обработка перетаскивания ползунка"""
        if not self.slider_dragging or not self.slider_canvas or not self.dimensions:
            return
            
        # Получить координаты
        canvas_width = self.dimensions['slider']['width']
        thumb_width = self.dimensions['thumb']['width']
        if canvas_width <= thumb_width:
            return
        
        # Ограничить позицию x
        x = event.x
        x = max(thumb_width / 2, min(x, canvas_width - thumb_width / 2))
        
        # Вычислить частоту на основе позиции
        ratio = (x - thumb_width / 2) / (canvas_width - thumb_width)
        frequency = self.min_frequency + ratio * (self.max_frequency - self.min_frequency)
        frequency = max(self.min_frequency, min(frequency, self.max_frequency))
        
        # Установить частоту
        self.audio_controller.set_frequency(frequency)
        
        # Обновить метку
        if self.frequency_label:
            self.ui_components.update_frequency_label(self.frequency_label, frequency)
        
        # Обновить позицию thumb
        self.update_thumb_position(x)
        
        # Сбросить выбранную кнопку, если частота не совпадает
        self.check_frequency_match(frequency)
        
    def on_slider_release(self, event):
        """Обработка отпускания ползунка"""
        self.slider_dragging = False
        
    def update_slider_position(self, frequency):
        """Обновить позицию ползунка на основе частоты"""
        if not self.slider_canvas or not self.dimensions:
            return
            
        canvas_width = self.dimensions['slider']['width']
        thumb_width = self.dimensions['thumb']['width']
        if canvas_width <= thumb_width:
            return
        
        # Вычислить позицию
        ratio = (frequency - self.min_frequency) / (self.max_frequency - self.min_frequency)
        ratio = max(0, min(ratio, 1))
        x = thumb_width / 2 + ratio * (canvas_width - thumb_width)
        
        # Обновить позицию thumb
        self.update_thumb_position(x)
        
    def update_thumb_position(self, x):
        """Обновить позицию thumb на канвасе"""
        if not self.slider_canvas or not self.thumb_id or not self.dimensions:
            return
            
        slider_height = self.dimensions['slider']['height']
        thumb_height = self.dimensions['thumb']['height']
        thumb_width = self.dimensions['thumb']['width']
        
        # Вычислить y (центрировать по вертикали)
        y = slider_height / 2
        
        thumb_type = self.slider_canvas.type(self.thumb_id)
        if thumb_type == "image":
            self.slider_canvas.coords(self.thumb_id, x, y)
        else:
            self.slider_canvas.coords(
                self.thumb_id,
                x - thumb_width / 2,
                y - thumb_height / 2,
                x + thumb_width / 2,
                y + thumb_height / 2,
            )
        
    def check_frequency_match(self, frequency):
        """Проверить, совпадает ли частота с одной из предустановленных"""
        tolerance = 5  # Допуск в Hz
        
        for i, freq in enumerate(self.frequency_array):
            if abs(frequency - freq) < tolerance:
                if self.selected_button_index != i:
                    self.selected_button_index = i
                    self.update_frequency_buttons()
                return
        
        # Если не совпадает ни с одной
        if self.selected_button_index is not None:
            self.selected_button_index = None
            self.update_frequency_buttons()

    def update_play_button_state(self):
        """Обновить внешний вид кнопки play/pause"""
        if not self.play_button:
            return
        if self.is_playing:
            self.play_button.config(
                text="Стоп",
                bg=self.play_bg_active,
                fg=self.play_fg_active,
                activebackground=self.play_bg_active,
                activeforeground=self.play_fg_active,
                relief=tk.RAISED,
            )
        else:
            self.play_button.config(
                text="Старт",
                bg=self.play_bg_idle,
                fg=self.play_fg_idle,
                activebackground=self.play_bg_idle,
                activeforeground=self.play_fg_idle,
                relief=tk.FLAT,
            )
