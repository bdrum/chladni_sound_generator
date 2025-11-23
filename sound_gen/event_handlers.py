"""
Модуль для управления элементами интерфейса: перемещение ползунка и нажатие на кнопки
"""


class EventHandlers:
    """Класс для обработки событий пользовательского интерфейса"""
    
    def __init__(self, audio_controller, ui_components):
        self.audio_controller = audio_controller
        self.ui_components = ui_components
        
        # Состояние интерфейса
        self.is_playing = False
        self.selected_button_index = None
        self.slider_dragging = False
        
        # Частоты
        self.min_frequency = 0
        self.max_frequency = 5000
        self.frequency_array = [80, 120, 180, 250, 300]
        
        # Элементы UI (будут установлены позже)
        self.play_button = None
        self.frequency_label = None
        self.slider_canvas = None
        self.thumb_id = None
        self.frequency_buttons = []
        self.dimensions = None
        self.device_label = None
        self.device_dropdown = None
        
    def set_ui_elements(self, play_button, frequency_label, slider_canvas, thumb_id, frequency_buttons):
        """Установить ссылки на элементы UI"""
        self.play_button = play_button
        self.frequency_label = frequency_label
        self.slider_canvas = slider_canvas
        self.thumb_id = thumb_id
        self.frequency_buttons = frequency_buttons
        # Дополнительные элементы будут установлены отдельно (например, выбор устройства)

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
            # Изменить изображение на play
            if self.play_button and self.dimensions:
                width = self.dimensions['play_button']['width']
                height = self.dimensions['play_button']['height']
                photo = self.ui_components.resize_image('play', width, height)
                if photo:
                    self.play_button.config(image=photo)
                    self.play_button.image = photo
        else:
            # Воспроизведение
            started = self.audio_controller.play()
            self.is_playing = bool(started)
            if not started:
                return
            # Изменить изображение на pause
            if self.play_button and self.dimensions:
                width = self.dimensions['play_button']['width']
                height = self.dimensions['play_button']['height']
                photo = self.ui_components.resize_image('pause', width, height)
                if photo:
                    self.play_button.config(image=photo)
                    self.play_button.image = photo
                    
    def on_frequency_button_click(self, index):
        """Обработка нажатия на кнопку выбора частоты"""
        # Обновить выбранную кнопку
        self.selected_button_index = index
        
        # Обновить внешний вид всех кнопок
        self.update_frequency_buttons()
        
        # Установить новую частоту
        frequency = self.frequency_array[index]
        self.audio_controller.set_frequency(frequency)
        
        # Обновить метку частоты
        if self.frequency_label:
            self.ui_components.update_frequency_label(self.frequency_label, frequency)
        
        # Обновить позицию ползунка
        self.update_slider_position(frequency)
        
    def update_frequency_buttons(self):
        """Обновить внешний вид кнопок частоты"""
        if not self.frequency_buttons or not self.dimensions:
            return
            
        width = self.dimensions['freq_button']['width']
        height = self.dimensions['freq_button']['height']
        
        for i, button in enumerate(self.frequency_buttons):
            if i == self.selected_button_index:
                # Выбранная кнопка
                photo = self.ui_components.resize_image('selected', width, height)
                button.config(image=photo, fg='white', font=('Arial', 16, 'bold'))
            else:
                # Невыбранная кнопка
                photo = self.ui_components.resize_image('unselected', width, height)
                button.config(image=photo, fg='red', font=('Arial', 16, 'bold'))
            
            if photo:
                button.image = photo
                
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
        
        # Вычислить позицию
        ratio = (frequency - self.min_frequency) / (self.max_frequency - self.min_frequency)
        x = thumb_width / 2 + ratio * (canvas_width - thumb_width)
        
        # Обновить позицию thumb
        self.update_thumb_position(x)
        
    def update_thumb_position(self, x):
        """Обновить позицию thumb на канвасе"""
        if not self.slider_canvas or not self.thumb_id or not self.dimensions:
            return
            
        slider_height = self.dimensions['slider']['height']
        thumb_height = self.dimensions['thumb']['height']
        
        # Вычислить y (центрировать по вертикали)
        y = slider_height / 2
        
        # Переместить thumb
        self.slider_canvas.coords(self.thumb_id, x, y)
        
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
