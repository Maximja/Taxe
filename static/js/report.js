let violatorsTable;

$(document).ready(function() {
    initializeTable();
    loadData();
});

function initializeTable() {
    violatorsTable = $('#violatorsTable').DataTable({
        language: {
            url: '//cdn.datatables.net/plug-ins/1.13.1/i18n/ru.json'
        },
        pageLength: 10,
        ordering: true
    });
}

async function loadData() {
    try {
        showLoading(true);

        const response = await fetch('/filter', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ fio_filter: 'Все' })
        });

        const data = await response.json();

        if (data.success) {
            populateTable(data.violators);
            populateFilter(data.violators);
        } else {
            showError('Ошибка загрузки данных: ' + data.error);
        }
    } catch (error) {
        showError('Ошибка загрузки данных: ' + error.message);
    } finally {
        showLoading(false);
    }
}

function populateTable(violators) {
    violatorsTable.clear();

    violators.forEach(violator => {
        violatorsTable.row.add([
            violator.ФИО,
            violator.Сумма.toFixed(2),
            violator.Оплачено.toFixed(2),
            violator.Остаток.toFixed(2),
            `<button class="btn btn-sm btn-info" onclick="showDetails('${violator.ФИО}')">
                <i class="fas fa-eye"></i> Подробнее
            </button>`
        ]);
    });

    violatorsTable.draw();
}

function populateFilter(violators) {
    const filterSelect = document.getElementById('fioFilter');
    filterSelect.innerHTML = '<option value="Все">Все нарушители</option>';

    violators.forEach(violator => {
        const option = document.createElement('option');
        option.value = violator.ФИО;
        option.textContent = violator.ФИО;
        filterSelect.appendChild(option);
    });
}

async function applyFilter() {
    const filterValue = document.getElementById('fioFilter').value;

    try {
        showLoading(true);

        const response = await fetch('/filter', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ fio_filter: filterValue })
        });

        const data = await response.json();

        if (data.success) {
            populateTable(data.violators);
        } else {
            showError('Ошибка фильтрации: ' + data.error);
        }
    } catch (error) {
        showError('Ошибка применения фильтра: ' + error.message);
    } finally {
        showLoading(false);
    }
}

async function showDetails(fio) {
    try {
        showLoading(true);

        const response = await fetch(`/details/${encodeURIComponent(fio)}`);
        const data = await response.json();

        if (data.success) {
            showModal(data);
        } else {
            showError('Ошибка загрузки деталей: ' + data.error);
        }
    } catch (error) {
        showError('Ошибка загрузки деталей: ' + error.message);
    } finally {
        showLoading(false);
    }
}

function showModal(data) {
    const modalTitle = document.querySelector('#detailsModal .modal-title');
    const modalTotals = document.getElementById('modalTotals');
    const tableBody = document.getElementById('modalTableBody');

    modalTitle.textContent = `Нарушения: ${data.fio}`;
    modalTotals.innerHTML = `
        <strong>Общая статистика:</strong><br>
        Сумма штрафов: <strong>${data.totals.sum.toFixed(2)} руб.</strong><br>
        Оплачено: <strong>${data.totals.paid.toFixed(2)} руб.</strong><br>
        Остаток: <strong>${data.totals.balance.toFixed(2)} руб.</strong>
    `;

    tableBody.innerHTML = '';
    data.details.forEach(item => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${item.number}</td>
            <td>${item.violation}</td>
            <td>${item.amount.toFixed(2)}</td>
            <td>${item.paid.toFixed(2)}</td>
            <td>${item.violation_date}</td>
            <td>${item.payment_date}</td>
            <td class="${item.status === 'Оплачено' ? 'status-paid' : 'status-unpaid'}">
                ${item.status}
            </td>
        `;
        tableBody.appendChild(row);
    });

    new bootstrap.Modal(document.getElementById('detailsModal')).show();
}

function showLoading(show) {
    // Можно добавить индикатор загрузки если нужно
    if (show) {
        // Показать загрузку
    } else {
        // Скрыть загрузку
    }
}

function showError(message) {
    alert(message); // Или создать красивый toast/alert
}