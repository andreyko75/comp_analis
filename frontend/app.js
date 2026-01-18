const API_BASE = 'http://127.0.0.1:8000';

// Управление вкладками
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        // Убираем активность со всех вкладок
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        
        // Активируем выбранную
        btn.classList.add('active');
        document.getElementById(`tab-${tabName}`).classList.add('active');
        
        // Если открыли историю, загружаем её
        if (tabName === 'history') {
            loadHistory();
        }
    });
});

// Превью изображения
document.getElementById('image-input').addEventListener('change', (e) => {
    const file = e.target.files[0];
    const preview = document.getElementById('image-preview');
    
    if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            preview.innerHTML = `<img src="${e.target.result}" alt="Preview">`;
        };
        reader.readAsDataURL(file);
    } else {
        preview.innerHTML = '';
    }
});

function showLoading(message = "Анализирую...") {
    const loading = document.getElementById('loading');
    const loadingText = document.getElementById('loading-text');
    loadingText.textContent = message;
    loading.classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

function showError(elementId, message) {
    const element = document.getElementById(elementId);
    element.innerHTML = `<div class="error">Ошибка: ${message}</div>`;
}

function showResult(elementId, data) {
    const element = document.getElementById(elementId);
    element.innerHTML = `<pre><code>${JSON.stringify(data, null, 2)}</code></pre>`;
}

async function analyzeText() {
    const text = document.getElementById('text-input').value.trim();
    const context = document.getElementById('text-context').value.trim();
    
    if (!text) {
        alert('Введите текст для анализа');
        return;
    }
    
    showLoading("Анализ текста...");
    
    try {
        const response = await fetch(`${API_BASE}/analyze/text`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text, context: context || null }),
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка при анализе');
        }
        
        const data = await response.json();
        showResult('text-result', data.result);
    } catch (error) {
        showError('text-result', error.message);
    } finally {
        hideLoading();
    }
}

async function analyzeImage() {
    const fileInput = document.getElementById('image-input');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('Выберите изображение');
        return;
    }
    
    showLoading("Анализ изображения...");
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${API_BASE}/analyze/image`, {
            method: 'POST',
            body: formData,
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка при анализе');
        }
        
        const data = await response.json();
        showResult('image-result', data.result);
    } catch (error) {
        showError('image-result', error.message);
    } finally {
        hideLoading();
    }
}

async function analyzeSite() {
    const url = document.getElementById('site-url').value.trim();
    
    if (!url) {
        alert('Введите URL сайта');
        return;
    }
    
    showLoading("Анализ сайта (может занять до 60 секунд)...");
    
    try {
        const response = await fetch(`${API_BASE}/analyze/site`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url }),
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка при анализе');
        }
        
        const data = await response.json();
        showResult('site-result', data.result);
    } catch (error) {
        showError('site-result', error.message);
    } finally {
        hideLoading();
    }
}

async function loadHistory() {
    const historyList = document.getElementById('history-list');
    historyList.innerHTML = '<p>Загрузка...</p>';
    
    try {
        const response = await fetch(`${API_BASE}/history`);
        
        if (!response.ok) {
            throw new Error('Ошибка при загрузке истории');
        }
        
        const data = await response.json();
        
        if (data.items.length === 0) {
            historyList.innerHTML = '<p style="text-align: center; color: #888; padding: 40px;">История пуста</p>';
            return;
        }
        
        historyList.innerHTML = data.items.map(item => {
            const date = new Date(item.timestamp);
            const typeLabels = {
                'text': '📝 Текст',
                'image': '🖼️ Изображение',
                'site': '🌐 Сайт'
            };
            
            return `
                <div class="history-item">
                    <div class="history-item-header">
                        <span class="history-item-type">${typeLabels[item.type] || item.type}</span>
                        <span class="history-item-time">${date.toLocaleString('ru-RU')}</span>
                    </div>
                    <div class="history-item-input">${item.input_summary}</div>
                    <pre><code>${JSON.stringify(item.result_json, null, 2)}</code></pre>
                </div>
            `;
        }).join('');
    } catch (error) {
        historyList.innerHTML = `<div class="error">Ошибка: ${error.message}</div>`;
    }
}

async function clearHistory() {
    if (!confirm('Вы уверены, что хотите очистить историю?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/history`, {
            method: 'DELETE',
        });
        
        if (!response.ok) {
            throw new Error('Ошибка при очистке истории');
        }
        
        loadHistory();
    } catch (error) {
        alert(`Ошибка: ${error.message}`);
    }
}
