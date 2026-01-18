"""
HTTP клиент для работы с FastAPI backend
"""

import requests
from typing import Dict, Any, Optional
from pathlib import Path
import mimetypes


class APIClient:
    """Клиент для работы с API backend"""
    
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip('/')
        self.timeout = 30
    
    def check_health(self) -> bool:
        """Проверка доступности backend"""
        try:
            response = requests.get(
                f"{self.base_url}/health",
                timeout=5
            )
            return response.status_code == 200 and response.json().get("status") == "ok"
        except Exception:
            return False
    
    def analyze_text(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Анализ текста"""
        if not self.check_health():
            raise ConnectionError("Backend сервер недоступен. Проверьте подключение.")
        
        payload = {"text": text}
        if context:
            payload["context"] = context
        
        response = requests.post(
            f"{self.base_url}/analyze/text",
            json=payload,
            timeout=self.timeout
        )
        response.raise_for_status()
        try:
            return response.json()
        except ValueError as e:
            raise ValueError(f"Невалидный JSON ответ от сервера: {str(e)}")
    
    def analyze_image(self, file_path: str) -> Dict[str, Any]:
        """Анализ изображения"""
        if not self.check_health():
            raise ConnectionError("Backend сервер недоступен. Проверьте подключение.")
        
        # Определяем MIME тип
        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type or not mime_type.startswith('image/'):
            mime_type = 'image/png'  # Fallback
        
        with open(file_path, 'rb') as f:
            files = {'file': (Path(file_path).name, f, mime_type)}
            response = requests.post(
                f"{self.base_url}/analyze/image",
                files=files,
                timeout=self.timeout
            )
        
        response.raise_for_status()
        try:
            return response.json()
        except ValueError as e:
            raise ValueError(f"Невалидный JSON ответ от сервера: {str(e)}")
    
    def analyze_site(self, url: str) -> Dict[str, Any]:
        """Анализ сайта"""
        if not self.check_health():
            raise ConnectionError("Backend сервер недоступен. Проверьте подключение.")
        
        payload = {"url": url}
        response = requests.post(
            f"{self.base_url}/analyze/site",
            json=payload,
            timeout=self.timeout * 2  # Для сайтов больше таймаут
        )
        response.raise_for_status()
        try:
            return response.json()
        except ValueError as e:
            raise ValueError(f"Невалидный JSON ответ от сервера: {str(e)}")
    
    def get_history(self) -> Dict[str, Any]:
        """Получить историю запросов"""
        if not self.check_health():
            raise ConnectionError("Backend сервер недоступен. Проверьте подключение.")
        
        response = requests.get(
            f"{self.base_url}/history",
            timeout=10
        )
        response.raise_for_status()
        try:
            return response.json()
        except ValueError as e:
            raise ValueError(f"Невалидный JSON ответ от сервера: {str(e)}")
    
    def clear_history(self) -> None:
        """Очистить историю"""
        if not self.check_health():
            raise ConnectionError("Backend сервер недоступен. Проверьте подключение.")
        
        response = requests.delete(
            f"{self.base_url}/history",
            timeout=10
        )
        response.raise_for_status()
