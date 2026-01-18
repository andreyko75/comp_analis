from datetime import datetime
from typing import List, Dict, Any
from ..config import HISTORY_LIMIT

# Простое in-memory хранилище (для MVP)
_history: List[Dict[str, Any]] = []


def add_to_history(item_type: str, input_summary: str, result_json: Dict[str, Any]):
    """Добавляет запись в историю."""
    item = {
        "timestamp": datetime.now(),
        "type": item_type,
        "input_summary": input_summary,
        "result_json": result_json
    }
    _history.append(item)
    
    # Ограничиваем размер истории
    if len(_history) > HISTORY_LIMIT:
        _history.pop(0)


def get_history() -> List[Dict[str, Any]]:
    """Возвращает историю запросов."""
    return _history.copy()


def clear_history():
    """Очищает историю."""
    _history.clear()
