#!/usr/bin/env python3
"""
Desktop клиент для анализа конкурентов (macOS)
Клиент к FastAPI backend
"""

import sys
import json
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QTextEdit, QPushButton, QLineEdit, QLabel, QFileDialog,
    QMessageBox, QProgressBar, QGroupBox, QScrollArea
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QTextCursor
from api_client import APIClient


class AnalysisThread(QThread):
    """Поток для выполнения анализа без блокировки UI"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, api_client, analysis_type, data):
        super().__init__()
        self.api_client = api_client
        self.analysis_type = analysis_type
        self.data = data
    
    def run(self):
        try:
            if self.analysis_type == "text":
                result = self.api_client.analyze_text(
                    self.data.get("text"),
                    self.data.get("context")
                )
            elif self.analysis_type == "image":
                result = self.api_client.analyze_image(self.data.get("file_path"))
            elif self.analysis_type == "site":
                result = self.api_client.analyze_site(self.data.get("url"))
            else:
                raise ValueError(f"Unknown analysis type: {self.analysis_type}")
            
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.api_client = APIClient()
        self.active_threads = []  # Список активных потоков
        self.init_ui()
        self.check_backend_connection()
    
    def init_ui(self):
        self.setWindowTitle("Анализ конкурентов - Desktop")
        self.setGeometry(100, 100, 1000, 700)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Главный layout
        main_layout = QVBoxLayout(central_widget)
        
        # Настройки подключения
        connection_group = QGroupBox("Настройки подключения")
        connection_layout = QHBoxLayout()
        
        self.url_input = QLineEdit("http://127.0.0.1:8000")
        self.url_input.setPlaceholderText("URL backend сервера")
        self.check_btn = QPushButton("Проверить")
        self.check_btn.clicked.connect(self.check_backend_connection)
        self.status_label = QLabel("Не проверено")
        
        connection_layout.addWidget(QLabel("Backend URL:"))
        connection_layout.addWidget(self.url_input)
        connection_layout.addWidget(self.check_btn)
        connection_layout.addWidget(self.status_label)
        connection_group.setLayout(connection_layout)
        main_layout.addWidget(connection_group)
        
        # Вкладки
        self.tabs = QTabWidget()
        
        # Вкладка: Текст
        self.text_tab = self.create_text_tab()
        self.tabs.addTab(self.text_tab, "📝 Текст")
        
        # Вкладка: Изображение
        self.image_tab = self.create_image_tab()
        self.tabs.addTab(self.image_tab, "🖼️ Изображение")
        
        # Вкладка: Сайт
        self.site_tab = self.create_site_tab()
        self.tabs.addTab(self.site_tab, "🌐 Сайт")
        
        # Вкладка: История
        self.history_tab = self.create_history_tab()
        self.tabs.addTab(self.history_tab, "📚 История")
        
        main_layout.addWidget(self.tabs)
        
        # Прогресс бар
        progress_group = QGroupBox()
        progress_layout = QVBoxLayout()
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setMinimum(0)
        self.progress.setMaximum(0)  # Indeterminate mode
        self.progress.setFormat("Анализ выполняется... %p%")
        self.progress_label = QLabel("")
        self.progress_label.setVisible(False)
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.progress)
        progress_layout.addWidget(self.progress_label)
        progress_group.setLayout(progress_layout)
        main_layout.addWidget(progress_group)
    
    def create_text_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Контекст (опционально)
        context_group = QGroupBox("Контекст (опционально)")
        context_layout = QVBoxLayout()
        self.context_input = QLineEdit()
        self.context_input.setPlaceholderText("Дополнительный контекст для анализа...")
        context_layout.addWidget(self.context_input)
        context_group.setLayout(context_layout)
        layout.addWidget(context_group)
        
        # Текст для анализа
        text_group = QGroupBox("Текст для анализа")
        text_layout = QVBoxLayout()
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Введите текст о конкуренте для анализа...")
        text_layout.addWidget(self.text_input)
        text_group.setLayout(text_layout)
        layout.addWidget(text_group)
        
        # Кнопка анализа
        self.analyze_text_btn = QPushButton("Анализировать")
        self.analyze_text_btn.clicked.connect(self.analyze_text)
        layout.addWidget(self.analyze_text_btn)
        
        # Результат
        result_group = QGroupBox("Результат")
        result_layout = QVBoxLayout()
        self.text_result = QTextEdit()
        self.text_result.setReadOnly(True)
        self.text_result.setFont(QFont("Monaco", 10))
        result_layout.addWidget(self.text_result)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        return widget
    
    def create_image_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Выбор файла
        file_group = QGroupBox("Выбор изображения")
        file_layout = QVBoxLayout()
        
        file_btn_layout = QHBoxLayout()
        self.image_path_label = QLabel("Файл не выбран")
        self.select_image_btn = QPushButton("Выбрать изображение")
        self.select_image_btn.clicked.connect(self.select_image)
        file_btn_layout.addWidget(self.image_path_label)
        file_btn_layout.addWidget(self.select_image_btn)
        file_layout.addLayout(file_btn_layout)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        self.selected_image_path = None
        
        # Кнопка анализа
        self.analyze_image_btn = QPushButton("Анализировать")
        self.analyze_image_btn.clicked.connect(self.analyze_image)
        layout.addWidget(self.analyze_image_btn)
        
        # Результат
        result_group = QGroupBox("Результат")
        result_layout = QVBoxLayout()
        self.image_result = QTextEdit()
        self.image_result.setReadOnly(True)
        self.image_result.setFont(QFont("Monaco", 10))
        result_layout.addWidget(self.image_result)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        return widget
    
    def create_site_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # URL
        url_group = QGroupBox("URL сайта")
        url_layout = QVBoxLayout()
        self.site_url_input = QLineEdit()
        self.site_url_input.setPlaceholderText("https://example.com")
        url_layout.addWidget(self.site_url_input)
        url_group.setLayout(url_layout)
        layout.addWidget(url_group)
        
        # Кнопка анализа
        self.analyze_site_btn = QPushButton("Анализировать")
        self.analyze_site_btn.clicked.connect(self.analyze_site)
        layout.addWidget(self.analyze_site_btn)
        
        # Результат
        result_group = QGroupBox("Результат")
        result_layout = QVBoxLayout()
        self.site_result = QTextEdit()
        self.site_result.setReadOnly(True)
        self.site_result.setFont(QFont("Monaco", 10))
        result_layout.addWidget(self.site_result)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        return widget
    
    def create_history_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Кнопки управления
        buttons_layout = QHBoxLayout()
        self.refresh_history_btn = QPushButton("Обновить")
        self.refresh_history_btn.clicked.connect(self.load_history)
        self.clear_history_btn = QPushButton("Очистить историю")
        self.clear_history_btn.clicked.connect(self.clear_history)
        buttons_layout.addWidget(self.refresh_history_btn)
        buttons_layout.addWidget(self.clear_history_btn)
        buttons_layout.addStretch()
        layout.addLayout(buttons_layout)
        
        # История
        history_group = QGroupBox("История запросов")
        history_layout = QVBoxLayout()
        self.history_result = QTextEdit()
        self.history_result.setReadOnly(True)
        self.history_result.setFont(QFont("Monaco", 10))
        history_layout.addWidget(self.history_result)
        history_group.setLayout(history_layout)
        layout.addWidget(history_group)
        
        return widget
    
    def check_backend_connection(self):
        """Проверка подключения к backend"""
        url = self.url_input.text().strip()
        if not url:
            self.status_label.setText("❌ URL не указан")
            self.status_label.setStyleSheet("color: red;")
            return
        
        self.api_client.base_url = url.rstrip('/')
        
        try:
            if self.api_client.check_health():
                self.status_label.setText("✅ Подключено")
                self.status_label.setStyleSheet("color: green;")
            else:
                self.status_label.setText("❌ Сервер не отвечает")
                self.status_label.setStyleSheet("color: red;")
        except Exception as e:
            self.status_label.setText(f"❌ Ошибка: {str(e)[:50]}")
            self.status_label.setStyleSheet("color: red;")
    
    def set_loading(self, loading=True, message=""):
        """Управление состоянием загрузки"""
        self.progress.setVisible(loading)
        self.progress_label.setVisible(loading)
        
        if loading:
            self.progress.setRange(0, 0)  # Indeterminate mode
            self.progress_label.setText(message or "Выполняется анализ...")
        else:
            self.progress_label.setText("")
        
        # Отключаем кнопки
        self.analyze_text_btn.setEnabled(not loading)
        self.analyze_image_btn.setEnabled(not loading)
        self.analyze_site_btn.setEnabled(not loading)
    
    def show_result(self, text_widget, result):
        """Отображение результата в формате JSON"""
        try:
            formatted = json.dumps(result, ensure_ascii=False, indent=2)
            text_widget.setPlainText(formatted)
            text_widget.moveCursor(QTextCursor.MoveOperation.Start)
        except Exception as e:
            text_widget.setPlainText(f"Ошибка форматирования: {str(e)}\n\n{result}")
    
    def show_error(self, message):
        """Показ ошибки"""
        QMessageBox.critical(self, "Ошибка", message)
    
    def _remove_thread(self, thread):
        """Удаление потока из списка активных"""
        if thread in self.active_threads:
            self.active_threads.remove(thread)
    
    def analyze_text(self):
        text = self.text_input.toPlainText().strip()
        if not text:
            self.show_error("Введите текст для анализа")
            return
        
        self.set_loading(True, "Анализ текста...")
        self.text_result.clear()
        
        thread = AnalysisThread(
            self.api_client,
            "text",
            {
                "text": text,
                "context": self.context_input.text().strip() or None
            }
        )
        thread.finished.connect(lambda r: self.on_text_analysis_done(r))
        thread.error.connect(lambda e: self.on_analysis_error(e, "text"))
        thread.finished.connect(lambda: self._remove_thread(thread))
        thread.error.connect(lambda: self._remove_thread(thread))
        self.active_threads.append(thread)
        thread.start()
    
    def on_text_analysis_done(self, result):
        self.set_loading(False)
        self.show_result(self.text_result, result.get("result", result))
        self.load_history()  # Обновляем историю
    
    def select_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Images (*.png *.jpg *.jpeg *.webp);;All Files (*)"
        )
        if file_path:
            self.selected_image_path = file_path
            self.image_path_label.setText(Path(file_path).name)
    
    def analyze_image(self):
        if not self.selected_image_path:
            self.show_error("Выберите изображение")
            return
        
        self.set_loading(True, "Анализ изображения...")
        self.image_result.clear()
        
        thread = AnalysisThread(
            self.api_client,
            "image",
            {"file_path": self.selected_image_path}
        )
        thread.finished.connect(lambda r: self.on_image_analysis_done(r))
        thread.error.connect(lambda e: self.on_analysis_error(e, "image"))
        thread.finished.connect(lambda: self._remove_thread(thread))
        thread.error.connect(lambda: self._remove_thread(thread))
        self.active_threads.append(thread)
        thread.start()
    
    def on_image_analysis_done(self, result):
        self.set_loading(False)
        self.show_result(self.image_result, result.get("result", result))
        self.load_history()  # Обновляем историю
    
    def analyze_site(self):
        url = self.site_url_input.text().strip()
        if not url:
            self.show_error("Введите URL сайта")
            return
        
        self.set_loading(True, "Анализ сайта (может занять до 60 секунд)...")
        self.site_result.clear()
        
        thread = AnalysisThread(
            self.api_client,
            "site",
            {"url": url}
        )
        thread.finished.connect(lambda r: self.on_site_analysis_done(r))
        thread.error.connect(lambda e: self.on_analysis_error(e, "site"))
        thread.finished.connect(lambda: self._remove_thread(thread))
        thread.error.connect(lambda: self._remove_thread(thread))
        self.active_threads.append(thread)
        thread.start()
    
    def on_site_analysis_done(self, result):
        self.set_loading(False)
        self.show_result(self.site_result, result.get("result", result))
        self.load_history()  # Обновляем историю
    
    def on_analysis_error(self, error_msg, analysis_type):
        self.set_loading(False)
        error_str = str(error_msg)
        
        # Улучшенные сообщения об ошибках
        if "Backend сервер недоступен" in error_str or "ConnectionError" in error_str:
            error_display = "❌ Backend сервер недоступен.\n\nПроверьте:\n1. Запущен ли backend сервер\n2. Правильность URL в настройках подключения\n3. Нажмите 'Проверить' для проверки подключения"
        elif "timeout" in error_str.lower():
            error_display = f"⏱️ Превышено время ожидания.\n\n{error_str}\n\nДля анализа сайтов это может занять до 60 секунд."
        elif "404" in error_str or "Not Found" in error_str:
            error_display = f"❌ Эндпоинт не найден.\n\n{error_str}\n\nПроверьте версию backend API."
        elif "401" in error_str or "403" in error_str:
            error_display = f"🔒 Ошибка авторизации.\n\n{error_str}\n\nПроверьте настройки backend."
        elif "500" in error_str or "Internal Server Error" in error_str:
            error_display = f"⚠️ Ошибка на сервере.\n\n{error_str}\n\nПроверьте логи backend сервера."
        else:
            error_display = f"❌ Ошибка: {error_str}"
        
        self.show_error(f"Ошибка при анализе ({analysis_type}):\n\n{error_display}")
        
        # Показываем ошибку в соответствующем поле результата
        if analysis_type == "text":
            self.text_result.setPlainText(error_display)
        elif analysis_type == "image":
            self.image_result.setPlainText(error_display)
        elif analysis_type == "site":
            self.site_result.setPlainText(error_display)
    
    def load_history(self):
        try:
            history = self.api_client.get_history()
            if history and history.get("items"):
                formatted = json.dumps(history, ensure_ascii=False, indent=2)
                self.history_result.setPlainText(formatted)
            else:
                self.history_result.setPlainText("История пуста")
        except ConnectionError as e:
            self.history_result.setPlainText(f"❌ Backend сервер недоступен.\n\n{str(e)}\n\nПроверьте подключение и нажмите 'Проверить' в настройках.")
        except Exception as e:
            self.history_result.setPlainText(f"Ошибка загрузки истории: {str(e)}")
    
    def clear_history(self):
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите очистить историю?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.api_client.clear_history()
                self.history_result.setPlainText("История очищена")
                QMessageBox.information(self, "Успех", "История успешно очищена")
                # Обновляем историю после очистки
                self.load_history()
            except ConnectionError as e:
                self.show_error(f"Backend сервер недоступен.\n\n{str(e)}\n\nПроверьте подключение.")
            except Exception as e:
                self.show_error(f"Ошибка очистки истории: {str(e)}")
    
    def closeEvent(self, event):
        """Обработка закрытия приложения - завершаем все потоки"""
        # Останавливаем все активные потоки
        for thread in self.active_threads[:]:  # Копируем список для безопасной итерации
            if thread.isRunning():
                thread.terminate()
                thread.wait(3000)  # Ждем до 3 секунд
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
