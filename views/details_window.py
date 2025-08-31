import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
from ttkbootstrap.tableview import Tableview
from models.data_processor import DataProcessor

class DetailsWindow:
    def __init__(self, parent, violations_df):
        self.violations_df = violations_df
        self.parent = parent
        self.create_window()

    def create_window(self):
        """Создает окно детализации."""
        self.window = ttkb.Toplevel(self.parent)
        self.window.title(f"Детализация нарушений: {self.violations_df['ФИО'].iloc[0]}")
        self.window.geometry("1200x600")

        self.setup_header()
        self.setup_table()

    def setup_header(self):
        """Настраивает заголовок с суммами."""
        total_sum = self.violations_df['Сумма'].sum()
        total_paid = self.violations_df['Оплачено'].sum()
        total_balance = total_sum - total_paid

        frame_header = ttkb.Frame(self.window)
        frame_header.pack(pady=10, padx=10, fill="x")

        ttkb.Label(
            frame_header,
            text=f"Общая сумма штрафов: {total_sum:.2f} руб. | Оплачено: {total_paid:.2f} руб. | Остаток: {total_balance:.2f} руб.",
            font=("Segoe UI", 12, "bold"),
            bootstyle="info"
        ).pack()

    def setup_table(self):
        """Настраивает таблицу с детализацией."""
        frame_table = ttkb.Frame(self.window)
        frame_table.pack(fill="both", expand=True, padx=10, pady=5)

        coldata = [
            {"text": "№", "stretch": False, "width": 50},
            {"text": "Нарушение", "stretch": True},
            {"text": "Сумма (руб.)", "stretch": False},
            {"text": "Оплачено (руб.)", "stretch": False},
            {"text": "Дата нарушения", "stretch": False},
            {"text": "Дата оплаты", "stretch": False},
            {"text": "Статус", "stretch": False}
        ]

        rowdata = []
        for i, (_, row) in enumerate(self.violations_df.iterrows(), 1):
            status = "Оплачено" if row['Оплачено'] >= row['Сумма'] else "Не оплачено"
            rowdata.append((
                i,
                row['Нарушение'],
                f"{row['Сумма']:.2f}",
                f"{row['Оплачено']:.2f}",
                DataProcessor.format_date(row['Дата нарушения']),
                DataProcessor.format_date(row['Дата оплаты']),
                status
            ))

        table = Tableview(
            frame_table,
            coldata=coldata,
            rowdata=rowdata,
            paginated=True,
            searchable=True,
            bootstyle=PRIMARY,
        )
        table.pack(fill="both", expand=True)

        # Подсветка неоплаченных штрафов
        for row in table.view.get_children():
            if table.view.item(row)['values'][-1] == "Не оплачено":
                table.view.tag_configure(row, background='#ffdddd')