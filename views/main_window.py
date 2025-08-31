import tkinter as tk
from tkinter import filedialog
import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from models.data_processor import DataProcessor
from views.report_window import ReportWindow


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.geometry("400x200")
        self.setup_ui()

    def setup_ui(self):
        """Настраивает пользовательский интерфейс."""
        frame_main = ttkb.Frame(self.root)
        frame_main.pack(pady=40, padx=20, fill="both", expand=True)

        ttkb.Label(
            frame_main,
            text="Выберите файл Excel для анализа нарушений",
            font=("Segoe UI", 12, "bold"),
            bootstyle="primary"
        ).pack(pady=10)

        btn_select = ttkb.Button(
            frame_main,
            text="Выбрать файл",
            command=self.select_file,
            bootstyle=SUCCESS,
            width=20
        )
        btn_select.pack(pady=5)

        btn_exit = ttkb.Button(
            frame_main,
            text="Выход",
            command=self.root.quit,
            bootstyle=DANGER,
            width=20
        )
        btn_exit.pack(pady=5)

    def select_file(self):
        """Обрабатывает выбор файла."""
        file_path = filedialog.askopenfilename(
            title="Выберите файл Excel",
            filetypes=[("Excel files", "*.xlsx")]
        )

        if file_path:
            try:
                df = DataProcessor.load_excel_data(file_path)
                ReportWindow(self.root, df)
            except Exception as e:
                Messagebox.show_error(f"Ошибка: {str(e)}", title="Ошибка")