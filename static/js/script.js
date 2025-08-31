let currentFile = null;
let currentSheetUrl = '';
let currentSource = 'file';

// Выбор источника данных
function selectSource(source) {
    currentSource = source;

    // Обновляем активные кнопки
    document.querySelectorAll('.source-btn').forEach(btn => {
        btn.classList.remove('active', 'btn-primary', 'btn-success');
        btn.classList.add('btn-outline-primary', 'btn-outline-success');
    });

    if (source === 'file') {
        document.getElementById('fileBtn').classList.add('active', 'btn-primary');
        document.getElementById('fileSource').style.display = 'block';
        document.getElementById('googleSource').style.display = 'none';
    } else {
        document.getElementById('googleBtn').classList.add('active', 'btn-success');
        document.getElementById('fileSource').style.display = 'none';
        document.getElementById('googleSource').style.display = 'block';
    }

    updateProcessButton();
}

// Drag and Drop для файлов
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.remove('dragover');
}

function handleFileDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.remove('dragover');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files);
    }
}

function handleFileSelect(files) {
    const file = files[0];
    if (file && file.name.endsWith('.xlsx')) {
        currentFile = file;
        currentSheetUrl = '';

        const fileNameElement = document.getElementById('fileName');
        fileNameElement.textContent = `✓ ${file.name}`;
        fileNameElement.classList.add('text-success');

        // Показываем превью файла
        const dropZone = document.getElementById('fileDropZone');
        dropZone.style.background = '#d4edda';

        updateProcessButton();
    } else {
        showError('Пожалуйста, выберите файл Excel (.xlsx)');
    }
}

// Валидация Google URL
function validateGoogleUrl() {
    const url = document.getElementById('sheetUrl').value;
    currentSheetUrl = url;

    const preview = document.getElementById('googlePreview');
    const googleRegex = /docs\.google\.com\/spreadsheets\/d\/([a-zA-Z0-9-_]+)/;

    if (url && googleRegex.test(url)) {
        preview.style.display = 'block';
        currentSheetUrl = url;
    } else {
        preview.style.display = 'none';
        currentSheetUrl = '';
    }

    updateProcessButton();
}

// Имитация выбора из Google Диска (заглушка)
function openGooglePicker() {
    alert('Для выбора файла из Google Диска:\n\n1. Откройте вашу Google Таблицу\n2. Скопируйте ссылку из адресной строки\n3. Вставьте в поле выше');

    // Можно реализовать Google Picker API позже
    // showGooglePicker();
}

// Обновление состояния кнопки
function updateProcessButton() {
    const processBtn = document.getElementById('processBtn');

    if (currentSource === 'file') {
        processBtn.disabled = !currentFile;
    } else {
        processBtn.disabled = !currentSheetUrl;
    }
}

// Обработка данных
async function processData() {
    const loading = document.getElementById('loading');
    const errorAlert = document.getElementById('errorAlert');
    const processBtn = document.getElementById('processBtn');

    loading.style.display = 'block';
    errorAlert.style.display = 'none';
    processBtn.disabled = true;

    try {
        let formData = new FormData();
        let url = '/upload';

        if (currentSource === 'file' && currentFile) {
            formData.append('source_type', 'file');
            formData.append('file', currentFile);
        } else if (currentSource === 'google' && currentSheetUrl) {
            // Для Google Sheets отправляем как JSON, а не FormData
            const payload = {
                source_type: 'google_sheets',
                sheet_url: currentSheetUrl
            };

            const response = await fetch('/upload', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();
            handleResponse(data);
            return;
        } else {
            showError('Выберите источник данных');
            loading.style.display = 'none';
            processBtn.disabled = false;
            return;
        }

        const response = await fetch(url, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        handleResponse(data);

    } catch (error) {
        showError('Ошибка при обработке данных: ' + error.message);
    } finally {
        loading.style.display = 'none';
        processBtn.disabled = false;
    }
}


function handleResponse(data) {
    if (data.success) {
        window.violatorsData = data.violators;
        window.fioList = data.fio_list;
        window.location.href = '/report';
    } else {
        showError(data.error);
    }
}

function showError(message) {
    const errorAlert = document.getElementById('errorAlert');
    errorAlert.innerHTML = `
        <i class="fas fa-exclamation-triangle"></i>
        <strong>Ошибка:</strong> ${message}
        <button type="button" class="btn-close float-end" onclick="this.parentElement.style.display='none'"></button>
    `;
    errorAlert.style.display = 'block';
    errorAlert.scrollIntoView({ behavior: 'smooth' });
}

// Инициализация
document.addEventListener('DOMContentLoaded', function() {
    // Добавляем обработчики drag and drop
    const dropZone = document.getElementById('fileDropZone');
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleFileDrop);

    // Следим за изменением URL Google Таблицы
    document.getElementById('sheetUrl').addEventListener('input', validateGoogleUrl);
});