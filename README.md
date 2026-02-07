# 🔍 Мультимодальный ассистент для анализа конкурентов

Мультимодальный ассистент для анализа конкурентов с использованием GPT-4o. Поддерживает анализ текста, изображений и веб-сайтов через веб-интерфейс и нативное macOS приложение.

**Репозиторий:** [https://github.com/andreyko75/comp_analis](https://github.com/andreyko75/comp_analis)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?logo=openai&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-43B02A?logo=selenium&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-41CD52?logo=qt&logoColor=white)
![PyInstaller](https://img.shields.io/badge/PyInstaller-404040?logo=pyinstaller&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?logo=pydantic&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?logo=json&logoColor=white)

---

## 🎯 Описание

Мультимодальный ассистент для анализа конкурентов позволяет получать структурированный анализ конкурентов из различных источников:

- **Текст** — анализ текстовой информации о конкуренте
- **Изображения** — анализ баннеров, скриншотов, упаковки, маркетинговых материалов
- **Веб-сайты** — автоматический скриншот и анализ веб-страниц через Selenium

Все результаты возвращаются в структурированном JSON формате и сохраняются в истории запросов.

---

## 🚀 Функционал

### Анализ текста
- Определение сильных и слабых сторон конкурента
- Выявление уникальных предложений
- Конкретные рекомендации по улучшению позиции

### Анализ изображений
- Оценка визуального качества (0-10)
- Маркетинговые инсайты
- Выявление проблем UX
- Рекомендации по улучшению дизайна

### Анализ сайтов
- Анализ позиционирования
- Оценка понятности предложения (0-10)
- Выявление сигналов доверия
- Обнаружение утечек конверсии
- Quick wins (быстрые улучшения на 1-2 дня)
- Детальные рекомендации по оптимизации

### Интерфейсы
- **Веб-интерфейс** — простой HTML/CSS/JS без фреймворков
- **Desktop приложение** — нативное macOS приложение (PyQt6)
- **REST API** — для интеграции с другими системами

---

## ⚙️ Установка и настройка

### Требования

- Python 3.9+
- Google Chrome или Chromium (для анализа сайтов)
- OpenAI API ключ с доступом к GPT-4o

### Шаг 1: Клонирование репозитория

```bash
git clone https://github.com/andreyko75/comp_analis.git
cd comp_analis
```

### Шаг 2: Виртуальное окружение и зависимости

```bash
python3 -m venv venv
source venv/bin/activate
cd backend
pip install -r requirements.txt
```

### Шаг 3: Настройка .env

Создайте файл `.env` в корне проекта:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o
HISTORY_LIMIT=30
```

---

## 💻 Использование

### Запуск сервера

```bash
source venv/bin/activate
cd backend
python run.py
```

Сервер запустится на `http://127.0.0.1:8000`

### Веб-интерфейс

Откройте браузер: **http://127.0.0.1:8000**

### REST API

- `POST /analyze/text` — анализ текста
- `POST /analyze/image` — анализ изображения
- `POST /analyze/site` — анализ сайта по URL
- `GET /history` — история запросов

---

## 🛠 Технологии

- Python 3.9+, FastAPI, OpenAI API (GPT-4o, Vision)
- Selenium, PyQt6, PyInstaller
- Pydantic, JSON-валидация

---

_Создано с ❤️ для автоматизации анализа конкурентов_
