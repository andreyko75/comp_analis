import json
import logging
from typing import Dict, Any
from openai import OpenAI
from .prompts import TEXT_ANALYSIS_PROMPT, IMAGE_ANALYSIS_PROMPT, SITE_ANALYSIS_PROMPT
from ..config import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """Пытается извлечь JSON из текста."""
    text = text.strip()
    
    # Пытаемся найти JSON в тексте (может быть обёрнут в markdown code blocks)
    if "```json" in text:
        start = text.find("```json") + 7
        end = text.find("```", start)
        if end != -1:
            text = text[start:end].strip()
    elif "```" in text:
        start = text.find("```") + 3
        end = text.find("```", start)
        if end != -1:
            text = text[start:end].strip()
    
    # Пытаемся найти JSON объект в фигурных скобках
    start_brace = text.find("{")
    end_brace = text.rfind("}")
    if start_brace != -1 and end_brace != -1 and end_brace > start_brace:
        text = text[start_brace:end_brace + 1]
    
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("Не удалось распарсить JSON из ответа")


def ensure_valid_json(client: OpenAI, prompt_type: str, raw_response: str, retry_count: int = 1) -> Dict[str, Any]:
    """
    Гарантирует валидный JSON ответ.
    Если не получается распарсить, делает повторный запрос к модели.
    """
    try:
        return extract_json_from_text(raw_response)
    except ValueError as e:
        logger.warning(f"Не удалось распарсить JSON: {e}. Попытка повторного запроса...")
        
        if retry_count > 0:
            # Выбираем соответствующий промпт
            if prompt_type == "text":
                system_prompt = TEXT_ANALYSIS_PROMPT
            elif prompt_type == "image":
                system_prompt = IMAGE_ANALYSIS_PROMPT
            elif prompt_type == "site":
                system_prompt = SITE_ANALYSIS_PROMPT
            else:
                raise ValueError(f"Неизвестный тип промпта: {prompt_type}")
            
            retry_prompt = f"{system_prompt}\n\nВАЖНО: Верни ТОЛЬКО валидный JSON без дополнительного текста, комментариев или markdown разметки."
            
            try:
                response = client.chat.completions.create(
                    model=OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": retry_prompt},
                        {"role": "user", "content": "Верни строго JSON без текста вокруг."}
                    ],
                    temperature=0.3
                )
                retry_response = response.choices[0].message.content
                return extract_json_from_text(retry_response)
            except Exception as retry_error:
                logger.error(f"Ошибка при повторном запросе: {retry_error}")
                raise ValueError(f"Не удалось получить валидный JSON после повторной попытки: {retry_error}")
        else:
            raise ValueError(f"Не удалось получить валидный JSON: {e}")
