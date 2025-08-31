import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
from ttkbootstrap.tableview import Tableview
from models.data_processor import DataProcessor
from views.details_window import DetailsWindow


class ReportWindow:
    def __init__(self, parent, df):
        self.df = df
        self.parent = parent
        self.create_window()

    def create_window(self):
        """Создает окно отчета."""
        self.window = ttkb.Toplevel(self.parent)
        self.window.title("Отчет по нарушителям")
        self.window.geometry("1200x700")

        self.setup_header()
        self.setup_filter()
        self.setup_table()
        self.update_table("Все")

    def setup_header(self):
        """Настраивает заголовок окна."""
        frame_header = ttkb.Frame(self.window)
        frame_header.pack(pady=10, padx=10, fill="x")

        ttkb.Label(
            frame_header,
            text="Отчет по нарушителям",
            font=("Segoe UI", 12, "bold"),
            bootstyle="primary"
        ).pack(side="left")

    def setup_filter(self):
        """Настраивает панель фильтрации."""
        frame_filter = ttkb.Frame(self.window)
        frame_filter.pack(pady=10, padx=10, fill="x")

        ttkb.Label(frame_filter, text="Фильтр:", font=("Segoe UI", 10)).pack(side="left", padx=5)

        self.combo_fio = ttkb.Combobox(frame_filter, values=sorted(self.df['ФИО'].unique()))
        self.combo_fio.pack(side="left", padx=5, expand=True, fill="x")
        self.combo_fio.set("Все")

        btn_filter = ttkb.Button(
            frame_filter,
            text="Показать",
            command=lambda: self.update_table(self.combo_fio.get()),
            bootstyle=SUCCESS
        )
        btn_filter.pack(side="left", padx=5)

    def setup_table(self):
        """Настраивает таблицу."""
        frame_table = ttkb.Frame(self.window)
        frame_table.pack(fill="both", expand=True, padx=10, pady=5)

        coldata = [
            {"text": "ФИО", "stretch": True},
            {"text": "Сумма штрафов (руб.)", "stretch": False},
            {"text": "Оплачено (руб.)", "stretch": False},
            {"text": "Остаток (руб.)", "stretch": False},
            {"text": "Действия", "stretch": False}
        ]

        self.table = Tableview(
            frame_table,
            coldata=coldata,
            rowdata=[],
            paginated=True,
            searchable=True,
            bootstyle=PRIMARY,
        )
        self.table.pack(fill="both", expand=True)
        self.table.view.bind("<Double-1>", self.on_row_select)

    def update_table(self, fio_filter):
        """Обновляет таблицу данных."""
        filtered_df = DataProcessor.group_by_violator(self.df, fio_filter)

        table_data = []
        for _, row in filtered_df.iterrows():
            table_data.append((
                row['ФИО'],
                f"{row['Сумма']:.2f}",
                f"{row['Оплачено']:.2f}",
                f"{row['Остаток']:.2f}",
                "Показать нарушения"
            ))

        coldata = [
            {"text": "ФИО", "stretch": True},
            {"text": "Сумма штрафов (руб.)", "stretch": False},
            {"text": "Оплачено (руб.)", "stretch": False},
            {"text": "Остаток (руб.)", "stretch": False},
            {"text": "Действия", "stretch": False}
        ]

        self.table.build_table_data(coldata=coldata, rowdata=table_data)

    def on_row_select(self, event):
        """Обрабатывает выбор строки."""
        selected = self.table.view.selection()
        if selected:
            fio = self.table.view.item(selected[0])['values'][0]
            violations = self.df[self.df['ФИО'] == fio]
            DetailsWindow(self.window, violations)