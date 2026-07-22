let currentPage = 1;
const pageSize = 20;
let selectedFiles = new Set();
let selectAllGlobal = false;
let totalFilesCount = 0;

const filesTableBody = document.getElementById('filesTableBody');
const pagination = document.getElementById('pagination');
const selectAllCheckbox = document.getElementById('selectAllCheckbox');
const selectAllBtn = document.getElementById('selectAllBtn');
const selectAllGlobalBtn = document.getElementById('selectAllGlobalBtn');
const calculateBtn = document.getElementById('calculateBtn');
const statsSection = document.getElementById('statsSection');
const totalStatsEl = document.getElementById('totalStats');
const byFileStatsEl = document.getElementById('byFileStats');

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

async function loadFiles(page = 1) {
    currentPage = page;
    
    try {
        const response = await fetch(`/api/files?page=${page}&page_size=${pageSize}`);
        
        if (!response.ok) {
            throw new Error(`Ошибка сервера: ${response.status}`);
        }
        
        const data = await response.json();
        totalFilesCount = data.total;
        
        renderFilesTable(data.items);
        renderPagination(data.total, data.page, data.page_size);
        updateCalculateButton();
    } catch (error) {
        alert(`Ошибка загрузки: ${error.message}`);
    }
}

function renderFilesTable(files) {
    filesTableBody.innerHTML = '';
    
    files.forEach(file => {
        const row = document.createElement('tr');
        const isSelected = selectedFiles.has(file.name);
        
        row.innerHTML = `
            <td class="col-checkbox">
                <input type="checkbox" 
                       class="file-checkbox" 
                       data-name="${file.name}"
                       ${isSelected ? 'checked' : ''}>
            </td>
            <td class="col-name">${file.name}</td>
            <td class="col-date">${toNovosibirskTime(file.downloaded_at)}</td>
        `;
        
        filesTableBody.appendChild(row);
    });
    
    document.querySelectorAll('.file-checkbox').forEach(cb => {
        cb.addEventListener('change', handleFileCheckboxChange);
    });
    
    updateSelectAllCheckbox();
}

function renderPagination(total, page, size) {
    const totalPages = Math.ceil(total / size);
    pagination.innerHTML = '';
    
    if (totalPages <= 1) return;
    
    const prevBtn = document.createElement('button');
    prevBtn.textContent = '← Назад';
    prevBtn.disabled = page === 1;
    prevBtn.addEventListener('click', () => loadFiles(page - 1));
    pagination.appendChild(prevBtn);
    
    const pageInfo = document.createElement('span');
    pageInfo.textContent = `Страница ${page} из ${totalPages}`;
    pageInfo.className = 'page-info';
    pagination.appendChild(pageInfo);
    
    const nextBtn = document.createElement('button');
    nextBtn.textContent = 'Вперед →';
    nextBtn.disabled = page === totalPages;
    nextBtn.addEventListener('click', () => loadFiles(page + 1));
    pagination.appendChild(nextBtn);
}

function handleFileCheckboxChange(event) {
    const name = event.target.dataset.name;
    
    if (event.target.checked) {
        selectedFiles.add(name);
    } else {
        selectedFiles.delete(name);
        selectAllGlobal = false;
    }
    
    updateSelectAllCheckbox();
    updateCalculateButton();
}

function updateSelectAllCheckbox() {
    const checkboxes = document.querySelectorAll('.file-checkbox');
    const checkedCount = document.querySelectorAll('.file-checkbox:checked').length;
    
    selectAllCheckbox.checked = checkboxes.length > 0 && checkedCount === checkboxes.length;
    selectAllCheckbox.indeterminate = checkedCount > 0 && checkedCount < checkboxes.length;
}

function updateCalculateButton() {
    calculateBtn.disabled = selectedFiles.size === 0;
    calculateBtn.textContent = selectAllGlobal 
        ? `Произвести расчет (все ${totalFilesCount} файлов)`
        : `Произвести расчет (${selectedFiles.size} файлов)`;
}

function handleSelectAllPage() {
    const checkboxes = document.querySelectorAll('.file-checkbox');
    const allChecked = Array.from(checkboxes).every(cb => cb.checked);
    
    checkboxes.forEach(cb => {
        cb.checked = !allChecked;
        const name = cb.dataset.name;
        if (cb.checked) {
            selectedFiles.add(name);
        } else {
            selectedFiles.delete(name);
        }
    });
    
    selectAllGlobal = false;
    updateSelectAllCheckbox();
    updateCalculateButton();
}

async function handleSelectAllGlobal() {
    selectAllGlobal = !selectAllGlobal;
    
    if (selectAllGlobal) {
        try {
            const response = await fetch(`/api/files?page=1&page_size=10000`);
            
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(`Ошибка сервера: ${response.status}. ${errorText}`);
            }
            
            const data = await response.json();
            
            if (!data.items || !Array.isArray(data.items)) {
                throw new Error('Неверный формат ответа от сервера');
            }
            
            data.items.forEach(file => selectedFiles.add(file.name));
            
            document.querySelectorAll('.file-checkbox').forEach(cb => cb.checked = true);
            
            selectAllGlobalBtn.textContent = 'Снять выбор всех';
        } catch (error) {
            alert(`Ошибка: ${error.message}`);
            selectAllGlobal = false;
        }
    } else {
        selectedFiles.clear();
        document.querySelectorAll('.file-checkbox').forEach(cb => cb.checked = false);
        selectAllGlobalBtn.textContent = 'Выбрать все файлы';
    }
    
    updateSelectAllCheckbox();
    updateCalculateButton();
}

async function handleCalculate() {
    if (selectedFiles.size === 0) return;
    
    calculateBtn.disabled = true;
    calculateBtn.textContent = 'Расчет...';
    
    try {
        const response = await fetch('/api/calculate-stats', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ file_names: Array.from(selectedFiles) })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || `Ошибка сервера: ${response.status}`);
        }
        
        const stats = await response.json();
        renderStats(stats);
    } catch (error) {
        alert(`Ошибка расчета: ${error.message}`);
    } finally {
        calculateBtn.disabled = false;
        updateCalculateButton();
    }
}

function renderStats(stats) {
    statsSection.style.display = 'block';
    
    totalStatsEl.innerHTML = '';
    for (let digit = 0; digit <= 9; digit++) {
        const count = stats.total[String(digit)] || 0;
        const item = document.createElement('div');
        item.className = 'stat-item';
        item.innerHTML = `
            <span class="stat-digit">${digit}</span>
            <span class="stat-count">${count}</span>
        `;
        totalStatsEl.appendChild(item);
    }
    
    byFileStatsEl.innerHTML = '';
    for (const [fileName, fileStats] of Object.entries(stats.by_file)) {
        const fileBlock = document.createElement('div');
        fileBlock.className = 'file-stats-block';
        
        let statsHtml = '<div class="stats-grid">';
        for (let digit = 0; digit <= 9; digit++) {
            const count = fileStats[String(digit)] || 0;
            statsHtml += `
                <div class="stat-item">
                    <span class="stat-digit">${digit}</span>
                    <span class="stat-count">${count}</span>
                </div>
            `;
        }
        statsHtml += '</div>';
        
        fileBlock.innerHTML = `
            <h4>${fileName}</h4>
            ${statsHtml}
        `;
        
        byFileStatsEl.appendChild(fileBlock);
    }
    
    statsSection.scrollIntoView({ behavior: 'smooth' });
}

selectAllCheckbox.addEventListener('change', handleSelectAllPage);
selectAllBtn.addEventListener('click', handleSelectAllPage);
selectAllGlobalBtn.addEventListener('click', handleSelectAllGlobal);
calculateBtn.addEventListener('click', handleCalculate);

loadFiles(1);