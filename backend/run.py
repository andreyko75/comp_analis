import sys
import os
from pathlib import Path

# Добавляем корневую директорию проекта в PYTHONPATH
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import uvicorn

if __name__ == "__main__":
    # Запускаем из корня проекта, чтобы относительные импорты работали
    os.chdir(project_root)
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
