from flask import Flask, render_template, request, jsonify, session, redirect
import pandas as pd
import os
import json
from werkzeug.utils import secure_filename
from models.data_processor import DataProcessor
import uuid

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-this-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Создаем папку для загрузок если её нет
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


# Вместо хранения в сессии будем использовать временные файлы
def save_to_temp_file(data, filename):
    """Сохраняет данные во временный файл"""
    temp_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'temp')
    os.makedirs(temp_dir, exist_ok=True)
    filepath = os.path.join(temp_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    return filepath


def load_from_temp_file(filename):
    """Загружает данные из временного файла"""
    temp_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'temp')
    filepath = os.path.join(temp_dir, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


@app.route('/')
def index():
    # Очищаем временные файлы при загрузке главной страницы
    clear_temp_files()
    return render_template('index.html')


@app.route('/report')
def report():
    """Страница с отчетом"""
    if 'data_file' not in session:
        return redirect('/')
    return render_template('report.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        # Проверяем Content-Type для определения формата данных
        if request.content_type == 'application/json':
            return handle_json_upload(request)
        else:
            return handle_form_upload(request)

    except Exception as e:
        return jsonify({'error': str(e)})


def handle_json_upload(request):
    """Обработка JSON запросов (для Google Sheets)"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Нет данных в запросе'})

    source_type = data.get('source_type')
    sheet_url = data.get('sheet_url', '').strip()

    print(f"Обработка Google Sheets: {sheet_url}")

    if source_type == 'google_sheets' and sheet_url:
        try:
            # Загружаем из Google Sheets
            df = DataProcessor.load_google_sheets(sheet_url)

            # Проверяем что DataFrame не None и не пустой
            if df is None:
                return jsonify({'error': 'Загрузка вернула None'})

            if df.empty:
                return jsonify({'error': 'Таблица пуста или не содержит данных о нарушениях'})

            return process_and_respond(df, 'google_sheets')
        except Exception as e:
            error_msg = f'Ошибка загрузки из Google Sheets: {str(e)}'
            print(error_msg)
            return jsonify({'error': error_msg})
    else:
        return jsonify({'error': 'Неверные параметры запроса'})


def handle_form_upload(request):
    """Обработка form-data запросов (для файлов)"""
    if 'file' not in request.files:
        return jsonify({'error': 'Файл не выбран'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Файл не выбран'})

    if file and file.filename.endswith('.xlsx'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        df = DataProcessor.load_excel_data(filepath)
        return process_and_respond(df, 'file')
    else:
        return jsonify({'error': 'Разрешены только файлы .xlsx'})


def process_and_respond(df, source_type):
    """Обрабатывает DataFrame и возвращает ответ"""
    processed_data = DataProcessor.prepare_data_for_session(df)

    # Сохраняем во временный файл
    data_id = str(uuid.uuid4())
    data_filename = f"{data_id}.json"
    save_to_temp_file(processed_data.to_dict('records'), data_filename)

    # Сохраняем только имя файла в сессии
    session['data_file'] = data_filename
    session['fio_list'] = sorted(df['ФИО'].unique().tolist())
    session['last_source'] = source_type

    # Получаем группированные данные
    grouped_df = DataProcessor.group_by_violator(df, "Все")

    return jsonify({
        'success': True,
        'violators': grouped_df.to_dict('records'),
        'fio_list': session['fio_list'],
        'source_type': source_type
    })

@app.route('/filter', methods=['POST'])
def filter_data():
    try:
        fio_filter = request.json.get('fio_filter', 'Все')

        if 'data_file' not in session:
            return jsonify({'error': 'Данные не загружены'})

        # Загружаем данные из временного файла
        data = load_from_temp_file(session['data_file'])
        if not data:
            return jsonify({'error': 'Данные не найдены'})

        df = pd.DataFrame(data)
        grouped_df = DataProcessor.group_by_violator(df, fio_filter)

        return jsonify({
            'success': True,
            'violators': grouped_df.to_dict('records')
        })

    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/details/<fio>')
def get_details(fio):
    try:
        if 'data_file' not in session:
            return jsonify({'error': 'Данные не загружены'})

        # Загружаем данные из временного файла
        data = load_from_temp_file(session['data_file'])
        if not data:
            return jsonify({'error': 'Данные не найдены'})

        violations = [item for item in data if item['ФИО'] == fio]

        if not violations:
            return jsonify({'error': 'Данные не найдены'})

        details_data = []
        for i, violation in enumerate(violations, 1):
            status = "Оплачено" if violation['Оплачено'] >= violation['Сумма'] else "Не оплачено"
            details_data.append({
                'number': i,
                'violation': violation['Нарушение'],
                'amount': float(violation['Сумма']),
                'paid': float(violation['Оплачено']),
                'violation_date': violation['Дата нарушения'],
                'payment_date': violation['Дата оплаты'],
                'status': status
            })

        total_sum = sum(v['Сумма'] for v in violations)
        total_paid = sum(v['Оплачено'] for v in violations)
        total_balance = total_sum - total_paid

        return jsonify({
            'success': True,
            'fio': fio,
            'details': details_data,
            'totals': {
                'sum': total_sum,
                'paid': total_paid,
                'balance': total_balance
            }
        })

    except Exception as e:
        return jsonify({'error': str(e)})


def clear_temp_files():
    """Очищает временные файлы"""
    temp_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'temp')
    if os.path.exists(temp_dir):
        for file in os.listdir(temp_dir):
            if file.endswith('.json'):
                os.remove(os.path.join(temp_dir, file))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)