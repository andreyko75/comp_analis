#!/bin/bash
# Скрипт для сборки macOS приложения

set -e

echo "🔨 Начинаю сборку macOS приложения..."

# Очистка предыдущих сборок
echo "🧹 Очистка предыдущих сборок..."
rm -rf build dist

# Сборка через PyInstaller
echo "📦 Сборка через PyInstaller..."
if [ -f "CompetitorAnalysis.spec" ]; then
    echo "Используется spec файл..."
    pyinstaller --clean --noconfirm CompetitorAnalysis.spec
else
    echo "Сборка без spec файла..."
    pyinstaller --name="CompetitorAnalysis" \
        --windowed \
        --onefile \
        --clean \
        --noconfirm \
        --add-data="api_client.py:." \
        main.py
fi

echo "✅ Сборка завершена!"
echo "📱 Приложение находится в: dist/CompetitorAnalysis.app"
echo ""
echo "Для запуска выполните:"
echo "  open dist/CompetitorAnalysis.app"
