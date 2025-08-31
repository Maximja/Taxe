import pandas as pd
from openpyxl import load_workbook
from utils.google_sheets import GoogleSheetsLoader


class DataProcessor:
    @staticmethod
    def format_date(date):
        """Форматирует дату в строку."""
        if pd.isna(date) or date is None:
            return "не указана"
        elif isinstance(date, str):
            return date
        else:
            try:
                return date.strftime('%d.%m.%Y')
            except:
                return "не указана"

    @staticmethod
    def load_excel_data(file_path):
        """Загружает данные из Excel файла."""
        try:
            wb = load_workbook(file_path)
            ws_source = wb.worksheets[0]
            data = []

            for row in ws_source.iter_rows(min_row=3, values_only=True):
                if row and row[7]:  # Если есть ФИО (столбец H)
                    data.append({
                        'ФИО': row[7],
                        'Нарушение': row[3] if row[3] else 'Не указано',
                        'Сумма': float(row[5]) if row[5] else 0.0,
                        'Оплачено': float(row[10]) if row[10] else 0.0,
                        'Дата нарушения': row[0],
                        'Дата оплаты': row[6]
                    })

            df = pd.DataFrame(data)
            return df

        except Exception as e:
            raise Exception(f"Ошибка загрузки файла: {str(e)}")

    @staticmethod
    def prepare_data_for_session(df):
        """Подготавливает данные для сохранения в сессии Flask."""
        # Конвертируем даты в строки
        df_copy = df.copy()
        df_copy['Дата нарушения'] = df_copy['Дата нарушения'].apply(DataProcessor.format_date)
        df_copy['Дата оплаты'] = df_copy['Дата оплаты'].apply(DataProcessor.format_date)
        return df_copy

    @staticmethod
    def load_google_sheets(url, sheet_name=None, gid=None):
        """Загружает данные из Google Sheets через CSV экспорт"""
        try:
            print(f"=== НАЧАЛО ЗАГРУЗКИ GOOGLE SHEETS ===")
            print(f"URL: {url}")

            loader = GoogleSheetsLoader()
            df = loader.load_sheet_data(url, sheet_name, gid)

            if df is None:
                raise ValueError("DataFrame is None после загрузки")

            print(f"DataFrame тип: {type(df)}")
            print(f"DataFrame размер: {df.shape if hasattr(df, 'shape') else 'N/A'}")

            if df.empty:
                print("DataFrame пуст")
                return pd.DataFrame()  # Возвращаем пустой DataFrame вместо None

            print(f"Столбцы: {df.columns.tolist()}")
            print(f"Первые 2 строки:")
            print(df.head(2))

            # Преобразуем данные в нужный формат
            processed_data = []

            for index, row in df.iterrows():
                try:
                    # Пропускаем заголовки и пустые строки
                    if index == 0:  # Пропускаем первую строку (заголовки)
                        continue

                    # Безопасное извлечение данных
                    def safe_extract(row, index, default):
                        try:
                            if len(row) > index and not pd.isna(row.iloc[index]):
                                return str(row.iloc[index]).strip()
                            return default
                        except:
                            return default

                    def safe_float(row, index, default=0.0):
                        try:
                            if len(row) > index and not pd.isna(row.iloc[index]):
                                return float(row.iloc[index])
                            return default
                        except:
                            return default

                    # Извлекаем данные
                    fio = safe_extract(row, 4, '')
                    if not fio or fio == '':  # Пропускаем пустые ФИО
                        continue

                    violation_data = {
                        'ФИО': fio,
                        'Нарушение': f"{safe_extract(row, 1, '')} - {safe_extract(row, 2, '')}",
                        'Сумма': safe_float(row, 5, 0.0),
                        'Оплачено': safe_float(row, 7, 0.0),
                        'Дата нарушения': safe_extract(row, 0, None),
                        'Дата оплаты': safe_extract(row, 6, None)
                    }

                    processed_data.append(violation_data)

                except Exception as e:
                    print(f"Ошибка в строке {index}: {e}")
                    continue

            result_df = pd.DataFrame(processed_data)
            print(f"Успешно обработано записей: {len(result_df)}")

            if not result_df.empty:
                print("Пример данных:")
                for i, row in result_df.head(3).iterrows():
                    print(f"  {i}: {row.to_dict()}")

            print("=== ЗАВЕРШЕНИЕ ЗАГРУЗКИ GOOGLE SHEETS ===")
            return result_df

        except Exception as e:
            print(f"!!! КРИТИЧЕСКАЯ ОШИБКА: {str(e)}")
            print(f"Тип ошибки: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Ошибка загрузки из Google Sheets: {str(e)}")
    @staticmethod
    def load_google_sheets_csv(url, sheet_name=None, gid=None):
        """Резервный метод через CSV"""
        # ... предыдущий код загрузки CSV ...
    @staticmethod
    def auto_detect_columns(df):
        """Автоматически определяет соответствие столбцов"""
        column_mapping = {}
        column_names = [str(col).lower() for col in df.columns]

        # Поиск по ключевым словам в названиях столбцов
        for i, col_name in enumerate(column_names):
            col_name_lower = col_name.lower()

            if any(keyword in col_name_lower for keyword in ['фио', 'фам', 'name', 'нарушитель', 'водитель']):
                column_mapping['ФИО'] = i
            elif any(keyword in col_name_lower for keyword in ['нарушен', 'violation', 'причина']):
                column_mapping['Нарушение'] = i
            elif any(keyword in col_name_lower for keyword in ['сумм', 'amount', 'штраф']):
                column_mapping['Сумма'] = i
            elif any(keyword in col_name_lower for keyword in ['оплач', 'paid', 'payment']):
                column_mapping['Оплачено'] = i
            elif any(keyword in col_name_lower for keyword in ['дата наруш', 'date violation', 'дата']):
                column_mapping['Дата нарушения'] = i
            elif any(keyword in col_name_lower for keyword in ['дата оплат', 'date payment', 'оплата']):
                column_mapping['Дата оплаты'] = i

        # Если не нашли автоматически, используем предположительные индексы
        if not column_mapping:
            column_mapping = {
                'ФИО': 7,
                'Нарушение': 3,
                'Сумма': 5,
                'Оплачено': 10,
                'Дата нарушения': 0,
                'Дата оплаты': 6
            }

        return column_mapping

    @staticmethod
    def group_by_violator(df, fio_filter="Все"):
        """Группирует данные по нарушителю."""
        if fio_filter == "Все":
            filtered_df = df.groupby('ФИО').agg({
                'Сумма': 'sum',
                'Оплачено': 'sum'
            }).reset_index()
        else:
            filtered_df = df[df['ФИО'] == fio_filter].groupby('ФИО').agg({
                'Сумма': 'sum',
                'Оплачено': 'sum'
            }).reset_index()

        filtered_df['Остаток'] = filtered_df['Сумма'] - filtered_df['Оплачено']
        return filtered_df