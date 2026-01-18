import os
import time
import logging
from typing import Tuple
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from ..config import TMP_DIR

logger = logging.getLogger(__name__)


def fetch_site_data(url: str) -> Tuple[str, str]:
    """
    Открывает сайт через Selenium, делает скриншот и извлекает текст.
    Возвращает (путь_к_скриншоту, текст_страницы).
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    driver = None
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        
        logger.info(f"Открываю URL: {url}")
        driver.get(url)
        
        # Ждём загрузки body
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
        except TimeoutException:
            logger.warning("Таймаут ожидания body, продолжаю...")
        
        # Дополнительная пауза для загрузки динамического контента
        time.sleep(2)
        
        # Извлекаем видимый текст
        try:
            body = driver.find_element(By.TAG_NAME, "body")
            page_text = body.text
        except Exception as e:
            logger.warning(f"Не удалось извлечь текст: {e}")
            page_text = driver.page_source[:5000]  # Fallback на HTML
        
        # Делаем скриншот
        timestamp = int(time.time())
        screenshot_path = os.path.join(TMP_DIR, f"screenshot_{timestamp}.png")
        driver.save_screenshot(screenshot_path)
        logger.info(f"Скриншот сохранён: {screenshot_path}")
        
        return screenshot_path, page_text
        
    except WebDriverException as e:
        logger.error(f"Ошибка Selenium: {e}")
        raise Exception(f"Не удалось загрузить сайт: {e}")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при работе с сайтом: {e}")
        raise
    finally:
        if driver:
            driver.quit()
