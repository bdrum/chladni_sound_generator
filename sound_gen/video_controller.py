"""
Модуль для работы с вебкамерой и отображения видео
"""
import cv2
from PIL import Image, ImageTk


class VideoController:
    """Класс для управления видео с вебкамеры"""
    
    def __init__(self):
        self.cap = None
        self.is_running = False
        
    def start_camera(self, camera_index=0):
        """Запустить камеру"""
        try:
            self.cap = cv2.VideoCapture(camera_index)
            if self.cap.isOpened():
                self.is_running = True
                return True
        except Exception as e:
            print(f"Ошибка при запуске камеры: {e}")
        return False
        
    def get_frame(self):
        """Получить текущий кадр с камеры"""
        if self.cap and self.is_running:
            ret, frame = self.cap.read()
            if ret:
                # Конвертация BGR в RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                return frame
        return None
        
    def get_photo_image(self, width, height):
        """Получить кадр в формате PhotoImage для tkinter"""
        frame = self.get_frame()
        if frame is not None:
            # Изменение размера кадра
            frame = cv2.resize(frame, (width, height))
            # Конвертация в PIL Image
            image = Image.fromarray(frame)
            # Конвертация в PhotoImage
            photo = ImageTk.PhotoImage(image=image)
            return photo
        return None
        
    def stop_camera(self):
        """Остановить камеру"""
        self.is_running = False
        if self.cap:
            self.cap.release()
            
    def __del__(self):
        """Деструктор"""
        self.stop_camera()