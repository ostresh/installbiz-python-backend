import io
import time
import zipfile
from typing import List, Dict, Optional

import requests

from src.client.endpoints import APIEndpoints


class ExternalAPIClient:
    """
    Клиент внешнего API.
    Автоматически обрабатывает rate limiting 
    при получении 429 или 403 делает паузу согласно заголовку Retry-After и повторяет запрос
    """
    
    def __init__(self, base_url: str, candidate_id: Optional[str] = None):
        """
        Инициализация клиента
        """
        self.base_url = base_url.rstrip("/")
        self.candidate_id = candidate_id
        
        self.session = requests.Session()
        if candidate_id:
            self.session.headers["X-Candidate-Id"] = self.candidate_id
    
    def _request(self, method: str, path: str, max_retries: int = 5, **kwargs) -> requests.Response:
        """
        Выполняет http запрос с обработкой rate limiting
        """
        url = f"{self.base_url}{path}"
        
        for attempt in range(max_retries):
            response = self.session.request(method, url, **kwargs)
            
            
            if response.status_code in (429, 403):
                retry_after = int(response.headers.get("Retry-After", 60))
                print(f"[Attempt {attempt + 1}/{max_retries}] Rate limit (HTTP {response.status_code}). Пауза {retry_after}с...")
                time.sleep(retry_after)
                continue
            
            
            response.raise_for_status()
            return response
        
        raise Exception(f"Превышен лимит повторов ({max_retries}) для {path}")
    
    def get_names(self) -> List[str]:
        """
        Получает список имен файлов которые еще не скачаны
        """
        response = self._request("GET", APIEndpoints.NAMES)
        data = response.json()
        return data.get("file_names", [])
    
    def download_files(self, names: List[str]) -> Dict[str, str]:
        """
        Скачивает файлы по именам и возвращает их содержимое
        разделяя на батчи
        """
        result = {}
        batch_size = 3
        
        for i in range(0, len(names), batch_size):
            batch = names[i:i + batch_size]
            response = self._request(
                "POST",
                APIEndpoints.DOWNLOAD,
                json={"file_names": batch}
            )
            
            with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
                for file_info in zf.infolist():
                    content = zf.read(file_info.filename).decode("utf-8")
                    result[file_info.filename] = content
        
        return result
    
    def mark_downloaded(self, names: List[str]) -> None:
        """
        Отмечает файлы как скачанные
        """
        self._request(
            "POST",
            APIEndpoints.DOWNLOADED,
            json={"file_names": names}
        )