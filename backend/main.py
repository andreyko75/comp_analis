import os
import time
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .models.requests import TextAnalysisRequest, SiteAnalysisRequest
from .models.responses import AnalysisResponse, HistoryResponse, HistoryItem
from .services.openai_service import analyze_text, analyze_image, analyze_site
from .services.history_service import add_to_history, get_history, clear_history
from .services.site_fetch_service import fetch_site_data
from .config import TMP_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Competitor Analysis API")

# Монтируем frontend статику
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")


@app.get("/")
async def root():
    """Отдаёт frontend/index.html"""
    index_path = frontend_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "Frontend not found"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/analyze/text", response_model=AnalysisResponse)
async def analyze_text_endpoint(request: TextAnalysisRequest):
    """Анализирует текст конкурента."""
    try:
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Текст не может быть пустым")
        
        result = analyze_text(request.text, request.context)
        
        # Сохраняем в историю
        input_summary = request.text[:100] + ("..." if len(request.text) > 100 else "")
        add_to_history("text", input_summary, result)
        
        return AnalysisResponse(result=result)
    except ValueError as e:
        logger.error(f"Ошибка валидации: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Ошибка при анализе текста: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка анализа: {str(e)}")


@app.post("/analyze/image", response_model=AnalysisResponse)
async def analyze_image_endpoint(file: UploadFile = File(...)):
    """Анализирует изображение."""
    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Файл должен быть изображением")
        
        # Сохраняем временный файл
        timestamp = int(time.time())
        temp_path = os.path.join(TMP_DIR, f"upload_{timestamp}_{file.filename}")
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        try:
            result = analyze_image(temp_path)
            
            # Сохраняем в историю
            input_summary = f"Изображение: {file.filename}"
            add_to_history("image", input_summary, result)
            
            return AnalysisResponse(result=result)
        finally:
            # Удаляем временный файл
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
    except ValueError as e:
        logger.error(f"Ошибка валидации: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Ошибка при анализе изображения: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка анализа: {str(e)}")


@app.post("/analyze/site", response_model=AnalysisResponse)
async def analyze_site_endpoint(request: SiteAnalysisRequest):
    """Анализирует сайт конкурента."""
    try:
        if not request.url or not request.url.strip():
            raise HTTPException(status_code=400, detail="URL не может быть пустым")
        
        # Добавляем протокол если его нет
        url = request.url.strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        
        # Получаем данные сайта
        screenshot_path, page_text = fetch_site_data(url)
        
        try:
            result = analyze_site(page_text, screenshot_path)
            
            # Сохраняем в историю
            input_summary = f"URL: {url}"
            add_to_history("site", input_summary, result)
            
            return AnalysisResponse(result=result)
        finally:
            # Удаляем скриншот после анализа
            if os.path.exists(screenshot_path):
                os.remove(screenshot_path)
                
    except ValueError as e:
        logger.error(f"Ошибка валидации: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Ошибка при анализе сайта: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка анализа: {str(e)}")


@app.get("/history", response_model=HistoryResponse)
async def get_history_endpoint():
    """Возвращает историю запросов."""
    items = get_history()
    history_items = [
        HistoryItem(
            timestamp=item["timestamp"],
            type=item["type"],
            input_summary=item["input_summary"],
            result_json=item["result_json"]
        )
        for item in items
    ]
    return HistoryResponse(items=history_items, total=len(history_items))


@app.delete("/history")
async def clear_history_endpoint():
    """Очищает историю запросов."""
    clear_history()
    return {"message": "История очищена"}
