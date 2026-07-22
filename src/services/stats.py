from typing import List, Dict
from sqlalchemy.orm import Session

from src.database import File


def calculate_statistics(session: Session, file_names: List[str]) -> Dict:
    """
    Считает статистику по цифрам в содержимом выбранных файлов
    """
    if not file_names:
        raise ValueError("Список имен файлов не может быть пустым")
    
    
    files = session.query(File).filter(File.name.in_(file_names)).all()
    
    
    found_names = {f.name for f in files}
    missing_names = set(file_names) - found_names
    if missing_names:
        raise ValueError(f"Файлы не найдены: {missing_names}")
    
    total_stats = {str(d): 0 for d in range(10)}
    by_file_stats = {}
    
    for file in files:
        file_stats = {str(d): 0 for d in range(10)}
        
        
        for char in file.content:
            if char.isdigit():
                file_stats[char] += 1
                total_stats[char] += 1
        
        by_file_stats[file.name] = file_stats
    
    return {
        "total": total_stats,
        "by_file": by_file_stats
    }