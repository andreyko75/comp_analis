import base64
import logging
from pathlib import Path
from typing import Dict, Any
from openai import OpenAI
from ..config import OPENAI_API_KEY, OPENAI_MODEL
from .json_guard import ensure_valid_json
from .prompts import TEXT_ANALYSIS_PROMPT, IMAGE_ANALYSIS_PROMPT, SITE_ANALYSIS_PROMPT

logger = logging.getLogger(__name__)
client = OpenAI(api_key=OPENAI_API_KEY)


def encode_image(image_path: str) -> str:
    """Кодирует изображение в base64."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def analyze_text(text: str, context: str = None) -> Dict[str, Any]:
    """Анализирует текст конкурента."""
    user_content = text
    if context:
        user_content = f"Контекст: {context}\n\nТекст для анализа:\n{text}"
    
    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": TEXT_ANALYSIS_PROMPT},
                {"role": "user", "content": user_content}
            ],
            temperature=0.7
        )
        
        raw_response = response.choices[0].message.content
        result = ensure_valid_json(client, "text", raw_response)
        return result
    except Exception as e:
        logger.error(f"Ошибка при анализе текста: {e}")
        raise


def analyze_image(image_path: str) -> Dict[str, Any]:
    """Анализирует изображение."""
    base64_image = encode_image(image_path)
    
    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": IMAGE_ANALYSIS_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.7
        )
        
        raw_response = response.choices[0].message.content
        result = ensure_valid_json(client, "image", raw_response)
        return result
    except Exception as e:
        logger.error(f"Ошибка при анализе изображения: {e}")
        raise


def analyze_site(page_text: str, screenshot_path: str) -> Dict[str, Any]:
    """Анализирует сайт по тексту и скриншоту."""
    base64_image = encode_image(screenshot_path)
    
    user_content = f"Текст страницы:\n\n{page_text[:5000]}\n\nПроанализируй сайт на основе текста и скриншота."
    
    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"{SITE_ANALYSIS_PROMPT}\n\n{user_content}"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.7
        )
        
        raw_response = response.choices[0].message.content
        result = ensure_valid_json(client, "site", raw_response)
        return result
    except Exception as e:
        logger.error(f"Ошибка при анализе сайта: {e}")
        raise
