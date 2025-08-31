import pandas as pd
import requests
import re
from io import StringIO
from io import StringIO, BytesIO

class GoogleSheetsLoader:
    def __init__(self):
        pass

    def extract_sheet_id(self, url):
        """Извлекает ID таблицы из URL Google Sheets"""
        try:
            patterns = [
                r'/spreadsheets/d/([a-zA-Z0-9-_]+)',
                r'id=([a-zA-Z0-9-_]+)',
                r'key=([a-zA-Z0-9-_]+)'
            ]

            for pattern in patterns:
                match = re.search(pattern, url)
                if match:
                    return match.group(1)

            # Если не нашли паттерн, пробуем извлечь из URL
            if '/d/' in url:
                return url.split('/d/')[1].split('/')[0]

            return url
        except Exception as e:
            print(f"Ошибка извлечения ID: {e}")
            return url

    def load_public_sheet(self, url, sheet_name=None, gid=None):
        """Загружает публичную Google Таблицу в формате CSV"""
        try:
            sheet_id = self.extract_sheet_id(url)
            print(f"Извлеченный sheet_id: {sheet_id}")

            if not sheet_id:
                raise ValueError("Не удалось извлечь ID таблицы из URL")

            # Формируем URL для экспорта в CSV
            base_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv'

            if gid:
                csv_url = f'{base_url}&gid={gid}'
            elif sheet_name:
                csv_url = f'{base_url}&sheet={sheet_name}'
            else:
                csv_url = base_url

            print(f"Загрузка CSV по URL: {csv_url}")

            # Загружаем CSV данные
            response = requests.get(csv_url, timeout=30)
            response.raise_for_status()

            # Пробуем разные кодировки
            encodings_to_try = ['utf-8', 'cp1251', 'windows-1251', 'iso-8859-5', 'koi8-r']

            for encoding in encodings_to_try:
                try:
                    content = response.content.decode(encoding)
                    df = pd.read_csv(StringIO(content))

                    if df is not None and not df.empty:
                        print(f"Успешно загружено с кодировкой {encoding}: {len(df)} строк, {len(df.columns)} столбцов")
                        return df

                except UnicodeDecodeError:
                    continue
                except Exception as e:
                    print(f"Ошибка с кодировкой {encoding}: {e}")
                    continue

            # Последняя попытка - пусть pandas сам разберется
            try:
                df = pd.read_csv(BytesIO(response.content))
                if df is not None:
                    print(f"Загружено с автоопределением: {len(df)} строк")
                    return df
            except Exception as e:
                print(f"Ошибка автоопределения: {e}")

            raise Exception("Не удалось загрузить данные ни с одной кодировкой")

        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка HTTP при загрузке: {str(e)}")
        except pd.errors.EmptyDataError:
            raise Exception("Таблица пуста или не содержит данных")
        except Exception as e:
            raise Exception(f"Ошибка загрузки Google Таблицы: {str(e)}")

    def load_sheet_data(self, url, sheet_name=None, gid=None):
        """Основной метод загрузки"""
        result = self.load_public_sheet(url, sheet_name, gid)
        if result is None:
            raise ValueError("Загрузка вернула None")
        return result

    def load_public_sheet(self, url, sheet_name=None, gid=None):
        """Загружает публичную Google Таблицу в формате CSV"""
        try:
            sheet_id = self.extract_sheet_id(url)

            # Формируем URL для экспорта в CSV
            if gid:
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}'
            elif sheet_name:
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&sheet={sheet_name}'
            else:
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv'

            print(f"Загрузка CSV по URL: {csv_url}")

            # Загружаем CSV данные как бинарные
            response = requests.get(csv_url)
            response.raise_for_status()

            # Пробуем разные кодировки
            encodings_to_try = ['utf-8', 'cp1251', 'windows-1251', 'iso-8859-5', 'koi8-r']

            for encoding in encodings_to_try:
                try:
                    # Декодируем бинарные данные
                    content = response.content.decode(encoding)
                    csv_data = StringIO(content)
                    df = pd.read_csv(csv_data)

                    if not df.empty:
                        print(f"Успешно загружено с кодировкой {encoding}: {len(df)} строк")
                        return df

                except UnicodeDecodeError:
                    continue
                except Exception as e:
                    print(f"Ошибка с кодировкой {encoding}: {e}")
                    continue

            # Если ни одна кодировка не подошла, пробуем pandas autodetect
            try:
                df = pd.read_csv(BytesIO(response.content))
                print(f"Загружено с автоопределением кодировки: {len(df)} строк")
                return df
            except Exception as e:
                raise Exception(f"Не удалось определить кодировку: {str(e)}")

        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка HTTP при загрузке: {str(e)}")
        except pd.errors.EmptyDataError:
            raise Exception("Таблица пуста или не содержит данных")
        except Exception as e:
            raise Exception(f"Ошибка загрузки Google Таблицы: {str(e)}")

    def load_sheet_data(self, url, sheet_name=None, gid=None):
        """Основной метод загрузки"""
        return self.load_public_sheet(url, sheet_name, gid)

    def load_public_sheet(self, url, sheet_name=None, gid=None):
        """Загружает публичную Google Таблицу в формате CSV"""
        try:
            sheet_id = self.extract_sheet_id(url)

            # Формируем URL для экспорта в CSV
            if gid:
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}'
            elif sheet_name:
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&sheet={sheet_name}'
            else:
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv'

            print(f"Загрузка CSV по URL: {csv_url}")

            # Загружаем CSV данные с указанием кодировки
            response = requests.get(csv_url)
            response.raise_for_status()

            # Пробуем разные кодировки
            encodings_to_try = ['utf-8', 'cp1251', 'windows-1251', 'iso-8859-1']

            for encoding in encodings_to_try:
                try:
                    csv_data = StringIO(response.text.encode('utf-8').decode(encoding))
                    df = pd.read_csv(csv_data)
                    print(f"Успешно загружено с кодировкой {encoding}: {len(df)} строк")
                    return df
                except UnicodeDecodeError:
                    continue
                except Exception as e:
                    print(f"Ошибка с кодировкой {encoding}: {e}")
                    continue

            # Если ни одна кодировка не подошла, пробуем без указания
            csv_data = StringIO(response.text)
            df = pd.read_csv(csv_data)
            return df

        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка HTTP при загрузке: {str(e)}")
        except pd.errors.EmptyDataError:
            raise Exception("Таблица пуста или не содержит данных")
        except Exception as e:
            raise Exception(f"Ошибка загрузки Google Таблицы: {str(e)}")

    def load_sheet_data(self, url, sheet_name=None, gid=None):
        """Основной метод загрузки"""
        return self.load_public_sheet(url, sheet_name, gid)

        return url  # Если не нашли, возможно это уже ID

    def load_public_sheet(self, url, sheet_name=None, gid=None):
        """Загружает публичную Google Таблицу в формате CSV"""
        try:
            sheet_id = self.extract_sheet_id(url)

            # Формируем URL для экспорта в CSV
            if gid:
                # Конкретный лист по ID
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}'
            elif sheet_name:
                # По имени листа (менее надежно)
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&sheet={sheet_name}'
            else:
                # Первый лист
                csv_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv'

            print(f"Загрузка CSV по URL: {csv_url}")

            # Загружаем CSV данные
            response = requests.get(csv_url)
            response.raise_for_status()  # Проверяем статус ответа

            # Используем StringIO из io вместо pandas.compat
            csv_data = StringIO(response.text)

            # Читаем CSV в DataFrame
            df = pd.read_csv(csv_data)
            print(f"Успешно загружено: {len(df)} строк")
            return df

        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка HTTP при загрузке: {str(e)}")
        except pd.errors.EmptyDataError:
            raise Exception("Таблица пуста или не содержит данных")
        except Exception as e:
            raise Exception(f"Ошибка загрузки Google Таблицы: {str(e)}")

    def load_sheet_data(self, url, sheet_name=None, gid=None):
        """Основной метод загрузки"""
        return self.load_public_sheet(url, sheet_name, gid)