import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

students_list = [
    "Иванов Александр", "Смирнова Анна", "Кузнецов Дмитрий", "Попова Елена",
    "Васильев Иван", "Петрова Мария", "Соколов Максим", "Михайлова Дарья",
    "Новиков Игорь", "Фёдорова Алина", "Морозов Артём", "Волков Дмитрий",
    "Алексеева Ирина", "Лебедева Дарья", "Семёнов Кирилл", "Егоров Максим",
    "Павлова Ольга", "Козлова Екатерина", "Степанов Михаил", "Николаева Наталья",
    "Орлов Даниил", "Андреева Полина", "Макаров Егор", "Никитина Анна",
    "Захаров Кирилл", "Зайцева Мария", "Соловьёв Андрей", "Борисова Елена",
    "Яковлев Александр", "Григорьева Дарья", "Романов Иван", "Воробьёва Алина",
    "Сергеев Артём", "Кузьмина Ирина", "Фролов Михаил", "Александрова Ольга",
    "Дмитриев Даниил", "Королёва Екатерина", "Гусев Егор", "Киселёва Наталья",
    "Ильин Андрей", "Максимова Полина", "Поляков Александр", "Сорокина Анна",
    "Виноградов Максим", "Ковалёва Мария", "Белов Дмитрий", "Медведева Елена",
    "Антонов Иван", "Тарасова Дарья"
]

DAYS_RU = [
    "Понедельник", "Вторник", "Среда", "Четверг",
    "Пятница", "Суббота", "Воскресенье"
]


class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Система учёта посещаемости (50 чел.)")
        self.root.geometry("1020x660")
        self.root.configure(padx=15, pady=15)

        self.statuses = ["Присутствует", "Отсутствует", "Уваж. причина", "Опоздал"]
        self.records = [
            {"num": i, "name": name, "status": "Присутствует", "note": ""}
            for i, name in enumerate(students_list, start=1)
        ]

        self.create_widgets()
        self.update_date_info()
        self.refresh_table()

    def create_widgets(self):
        # Верхняя панель: дата, день недели, тип недели и статистика
        top_frame = ttk.LabelFrame(self.root, text="Параметры занятия и сводка", padding=10)
        top_frame.pack(fill="x", pady=(0, 10))

        date_row = ttk.Frame(top_frame)
        date_row.pack(fill="x", pady=(0, 8))

        ttk.Label(date_row, text="Дата (ДД.ММ.ГГГГ):").pack(side="left")
        self.date_var = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        self.date_var.trace_add("write", lambda *args: self.update_date_info())
        ttk.Entry(date_row, textvariable=self.date_var, width=12).pack(side="left", padx=(5, 12))

        self.date_info_label = ttk.Label(
            date_row,
            text="",
            font=("Arial", 10, "bold"),
            foreground="#1a73e8"
        )
        self.date_info_label.pack(side="left")

        info_row = ttk.Frame(top_frame)
        info_row.pack(fill="x")

        ttk.Label(info_row, text="Предмет / Группа:").pack(side="left")
        self.subject_var = tk.StringVar(value="Информатика (Группа 1)")
        ttk.Entry(info_row, textvariable=self.subject_var, width=28).pack(side="left", padx=(5, 20))

        self.stats_label = ttk.Label(info_row, text="", font=("Arial", 10, "bold"))
        self.stats_label.pack(side="right")

        # Панель управления и фильтрации
        ctrl_frame = ttk.Frame(self.root)
        ctrl_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(ctrl_frame, text="Поиск:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh_table())
        ttk.Entry(ctrl_frame, textvariable=self.search_var, width=20).pack(side="left", padx=(5, 15))

        ttk.Label(ctrl_frame, text="Фильтр:").pack(side="left")
        self.filter_var = tk.StringVar(value="Все")
        filter_box = ttk.Combobox(
            ctrl_frame,
            textvariable=self.filter_var,
            values=["Все"] + self.statuses,
            state="readonly",
            width=16
        )
        filter_box.pack(side="left", padx=(5, 15))
        filter_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

        ttk.Button(
            ctrl_frame,
            text="Отметить всех как 'Присутствует'",
            command=self.mark_all_present
        ).pack(side="left", padx=5)

        ttk.Button(
            ctrl_frame,
            text="Сохранить ведомость (.txt)",
            command=self.save_report
        ).pack(side="right")

        # Подсказка пользователю
        hint = ttk.Label(
            self.root,
            text="Подсказка: двойной клик по строке меняет статус ученика. При изменении даты день и тип недели обновляются автоматически.",
            foreground="#555555"
        )
        hint.pack(anchor="w", pady=(0, 5))

        # Таблица
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True)

        columns = ("num", "name", "status", "note")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        self.tree.heading("num", text="№")
        self.tree.heading("name", text="ФИО ученика")
        self.tree.heading("status", text="Статус посещаемости")
        self.tree.heading("note", text="Примечание")

        self.tree.column("num", width=50, anchor="center")
        self.tree.column("name", width=260, anchor="w")
        self.tree.column("status", width=180, anchor="center")
        self.tree.column("note", width=380, anchor="w")

        self.tree.tag_configure("Присутствует", background="#e6f4ea")
        self.tree.tag_configure("Отсутствует", background="#fce8e6")
        self.tree.tag_configure("Уваж. причина", background="#fef7e0")
        self.tree.tag_configure("Опоздал", background="#e8f0fe")

        self.tree.bind("<Double-1>", self.on_double_click)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Нижняя панель быстрого изменения статуса и примечания
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill="x", pady=(10, 0))

        ttk.Label(bottom_frame, text="Для выбранного:").pack(side="left", padx=(0, 5))
        for st in self.statuses:
            ttk.Button(
                bottom_frame,
                text=st,
                command=lambda s=st: self.set_selected_status(s)
            ).pack(side="left", padx=3)

        ttk.Label(bottom_frame, text="   Примечание:").pack(side="left", padx=(10, 5))
        self.note_var = tk.StringVar()
        ttk.Entry(bottom_frame, textvariable=self.note_var, width=25).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="Добавить", command=self.add_note).pack(side="left")

    def update_date_info(self):
        date_str = self.date_var.get().strip()
        try:
            dt = datetime.strptime(date_str, "%d.%m.%Y")
            day_name = DAYS_RU[dt.weekday()]
            week_num = dt.isocalendar()[1]
            week_type = "Чётная (Нижняя)" if week_num % 2 == 0 else "Нечётная (Верхняя)"
            self.date_info_label.config(
                text=f"{day_name}  |  Неделя №{week_num} — {week_type}",
                foreground="#1a73e8"
            )
        except ValueError:
            self.date_info_label.config(
                text="Введите корректную дату в формате ДД.ММ.ГГГГ",
                foreground="#d93025"
            )

    def refresh_table(self):
        query = self.search_var.get().strip().lower()
        status_filter = self.filter_var.get()

        self.tree.delete(*self.tree.get_children())
        for rec in self.records:
            if query in rec["name"].lower() and (status_filter == "Все" or rec["status"] == status_filter):
                self.tree.insert(
                    "",
                    "end",
                    iid=str(rec["num"]),
                    values=(rec["num"], rec["name"], rec["status"], rec["note"]),
                    tags=(rec["status"],)
                )
        self.update_stats()

    def update_stats(self):
        total = len(self.records)
        present = sum(1 for r in self.records if r["status"] == "Присутствует")
        absent = sum(1 for r in self.records if r["status"] == "Отсутствует")
        excused = sum(1 for r in self.records if r["status"] == "Уваж. причина")
        late = sum(1 for r in self.records if r["status"] == "Опоздал")

        self.stats_label.config(
            text=f"Всего: {total} | Присутствует: {present} | Отсутствует: {absent} | Уваж.: {excused} | Опоздал: {late}"
        )

    def on_double_click(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        num = int(selected[0])
        for rec in self.records:
            if rec["num"] == num:
                next_idx = (self.statuses.index(rec["status"]) + 1) % len(self.statuses)
                rec["status"] = self.statuses[next_idx]
                break
        self.refresh_table()

    def set_selected_status(self, status):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Внимание", "Сначала выберите ученика в таблице.")
            return
        for item_id in selected:
            num = int(item_id)
            for rec in self.records:
                if rec["num"] == num:
                    rec["status"] = status
        self.refresh_table()

    def add_note(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Внимание", "Сначала выберите ученика в таблице.")
            return
        note_text = self.note_var.get().strip()
        for item_id in selected:
            num = int(item_id)
            for rec in self.records:
                if rec["num"] == num:
                    rec["note"] = note_text
        self.note_var.set("")
        self.refresh_table()

    def mark_all_present(self):
        for rec in self.records:
            rec["status"] = "Присутствует"
        self.refresh_table()

    def save_report(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовый файл", "*.txt")],
            initialfile=f"Ведомость_{self.date_var.get()}.txt"
        )
        if not file_path:
            return
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"Предмет / Группа: {self.subject_var.get()}\n")
            f.write(f"Дата: {self.date_var.get()} ({self.date_info_label.cget('text')})\n")
            f.write(f"{self.stats_label.cget('text')}\n")
            f.write("-" * 60 + "\n")
            for rec in self.records:
                note = f" ({rec['note']})" if rec["note"] else ""
                f.write(f"{rec['num']}. {rec['name']} — {rec['status']}{note}\n")
        messagebox.showinfo("Готово", "Ведомость успешно сохранена!")


if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceApp(root)
    root.mainloop()
