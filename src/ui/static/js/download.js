/**
 * Логика страницы скачивания.
 * 
 * - Запускает процесс скачивания по клику на кнопку
 * - Поллит /progress/{task_id} каждые 2 секунды
 * - Обновляет прогресс-бар и статус
 */

let currentTaskId = null;
let pollingInterval = null;

const startBtn = document.getElementById('startBtn');
const progressSection = document.getElementById('progressSection');
const startedAtEl = document.getElementById('startedAt');
const statusEl = document.getElementById('status');
const totalFilesEl = document.getElementById('totalFiles');
const downloadedFilesEl = document.getElementById('downloadedFiles');
const progressBar = document.getElementById('progressBar');
const errorMessage = document.getElementById('errorMessage');


/**
 * Конвертирует UTC время в новосибирское (НСК, UTC+7).
 */
function toNovosibirskTime(isoString) {
    if (!isoString) return '—';
    const date = new Date(isoString);
    return date.toLocaleString('ru-RU', {
        timeZone: 'Asia/Novosibirsk',
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
}


/**
 * Запускает процесс скачивания.
 */
async function startDownload() {
    startBtn.disabled = true;
    startBtn.textContent = 'Запуск...';
    progressSection.style.display = 'block';
    errorMessage.style.display = 'none';
    
    try {
        const response = await fetch('/api/start-download', { method: 'POST' });
        
        if (!response.ok) {
            throw new Error(`Ошибка сервера: ${response.status}`);
        }
        
        const data = await response.json();
        currentTaskId = data.task_id;
        
        startBtn.textContent = 'Скачивание запущено';
        startPolling();
    } catch (error) {
        showError(error.message);
        startBtn.disabled = false;
        startBtn.textContent = 'Скачать данные';
    }
}


/**
 * Запускает периодический опрос прогресса.
 */
function startPolling() {
    // Очищаем предыдущий интервал, если был
    if (pollingInterval) {
        clearInterval(pollingInterval);
    }
    
    // Сразу делаем первый запрос
    updateProgress();
    
    // Затем каждые 2 секунды
    pollingInterval = setInterval(updateProgress, 2000);
}


/**
 * Останавливает опрос прогресса.
 */
function stopPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
}


/**
 * Запрашивает текущий прогресс задачи и обновляет UI.
 */
async function updateProgress() {
    if (!currentTaskId) return;
    
    try {
        const response = await fetch(`/api/progress/${currentTaskId}`);
        
        if (!response.ok) {
            throw new Error(`Ошибка сервера: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Обновляем время старта
        startedAtEl.textContent = toNovosibirskTime(data.started_at);
        
        // Обновляем статус
        statusEl.textContent = translateStatus(data.status);
        statusEl.className = `value status-${data.status}`;
        
        // Обновляем счетчики
        totalFilesEl.textContent = data.total_files;
        downloadedFilesEl.textContent = `${data.downloaded_files} из ${data.total_files}`;
        
        // Обновляем прогресс-бар
        const percent = data.total_files > 0 
            ? (data.downloaded_files / data.total_files) * 100 
            : 0;
        progressBar.style.width = `${percent}%`;
        
        // Если задача завершена — останавливаем polling
        if (data.status === 'success' || data.status === 'failed') {
            stopPolling();
            startBtn.disabled = false;
            startBtn.textContent = 'Скачать данные';
            
            if (data.status === 'failed') {
                showError(data.error_message || 'Неизвестная ошибка');
            }
        }
    } catch (error) {
        showError(error.message);
        stopPolling();
        startBtn.disabled = false;
        startBtn.textContent = 'Скачать данные';
    }
}


/**
 * Переводит статус задачи на русский.
 */
function translateStatus(status) {
    const translations = {
        'pending': 'В очереди',
        'downloading': 'Скачивание...',
        'success': 'Завершено',
        'failed': 'Ошибка'
    };
    return translations[status] || status;
}


/**
 * Показывает сообщение об ошибке.
 */
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
}


// Обработчик клика на кнопку
startBtn.addEventListener('click', startDownload);