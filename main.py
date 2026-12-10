import tkinter as tk
from tkinter import messagebox, ttk
from db_module import CulinaryDB


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ІС «Кулінарія» — ПЗ №14")
        self.root.geometry("1120x640")
        self.db = CulinaryDB()

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=24, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        nb = ttk.Notebook(root)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tab_crud = ttk.Frame(nb, padding=8)
        self.tab_sql = ttk.Frame(nb, padding=8)
        nb.add(self.tab_crud, text="Дані, сортування і фільтр")
        nb.add(self.tab_sql, text="SQL-запити")

        self._build_crud()
        self._build_sql()
        self.reload_dishes()
        self.exec_sql(
            "SELECT Категорія, COUNT(*) AS Страв, ROUND(AVG(Калорії), 1) AS Сер_ккал, ROUND(MAX(Калорії), 1) AS Макс_ккал FROM Страви GROUP BY Категорія ORDER BY Сер_ккал DESC"
        )

    def _build_crud(self):
        top = tk.Frame(self.tab_crud, pady=4)
        top.pack(fill=tk.X)

        self.q_var = tk.StringVar()
        self.q_var.trace_add("write", lambda *_: self.reload_dishes())
        tk.Label(top, text="Пошук:").pack(side=tk.LEFT)
        tk.Entry(top, textvariable=self.q_var, width=18).pack(side=tk.LEFT, padx=(4, 10))

        self.cat_var = tk.StringVar(value="Усі")
        self.cat_box = ttk.Combobox(top, textvariable=self.cat_var, state="readonly", width=15)
        tk.Label(top, text="Категорія:").pack(side=tk.LEFT)
        self.cat_box.pack(side=tk.LEFT, padx=(4, 10))
        self.cat_box.bind("<<ComboboxSelected>>", lambda *_: self.reload_dishes())

        self.kcal_var = tk.StringVar()
        self.kcal_var.trace_add("write", lambda *_: self.reload_dishes())
        tk.Label(top, text="Макс. ккал:").pack(side=tk.LEFT)
        tk.Entry(top, textvariable=self.kcal_var, width=7).pack(side=tk.LEFT, padx=(4, 10))

        self.sort_var = tk.StringVar(value="Код")
        tk.Label(top, text="Сорт:").pack(side=tk.LEFT)
        sort_box = ttk.Combobox(
            top,
            textvariable=self.sort_var,
            state="readonly",
            width=11,
            values=("Код", "Назва", "Категорія", "Час_хв", "Калорії"),
        )
        sort_box.pack(side=tk.LEFT, padx=(4, 8))
        sort_box.bind("<<ComboboxSelected>>", lambda *_: self.reload_dishes())

        self.desc_var = tk.BooleanVar()
        tk.Checkbutton(top, text="Спадання", variable=self.desc_var, command=self.reload_dishes).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        tk.Button(top, text="Скинути", command=self.reset_filters).pack(side=tk.LEFT)

        self.lbl_total = tk.Label(top, text="", font=("Segoe UI", 9, "bold"))
        self.lbl_total.pack(side=tk.RIGHT)

        body = tk.Frame(self.tab_crud)
        body.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        table_wrap = tk.Frame(body)
        table_wrap.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        cols = ("id", "name", "cat", "mins", "kcal", "calc", "ing")
        titles = ("Код", "Назва", "Категорія", "Хв", "Ккал", "Тип (обчисл.)", "Інгредієнти")
        widths = {"id": 50, "name": 175, "cat": 115, "mins": 55, "kcal": 65, "calc": 100, "ing": 210}

        self.tree = ttk.Treeview(table_wrap, columns=cols, show="headings", height=16)
        for c, t in zip(cols, titles):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=widths[c], anchor=tk.CENTER if c in ("id", "mins", "kcal") else tk.W)

        scroll_y = ttk.Scrollbar(table_wrap, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        form = tk.LabelFrame(body, text="Редактор запису", padx=10, pady=8)
        form.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        self.inputs = {}
        for label, key in [
            ("Назва:", "name"),
            ("Категорія:", "cat"),
            ("Хвилини:", "mins"),
            ("Калорії:", "kcal"),
            ("Інгредієнти:", "ing"),
        ]:
            tk.Label(form, text=label).pack(anchor=tk.W)
            e = tk.Entry(form, width=28)
            e.pack(fill=tk.X, pady=(0, 6))
            self.inputs[key] = e

        for text, cmd in [
            ("Додати", self.add_row),
            ("Зберегти зміни", self.edit_row),
            ("Видалити", self.del_row),
            ("Скасувати", self.clear_form),
        ]:
            tk.Button(form, text=text, command=cmd, pady=3).pack(fill=tk.X, pady=2)

    def _build_sql(self):
        bar = tk.Frame(self.tab_sql, pady=4)
        bar.pack(fill=tk.X)
        tk.Button(bar, text="Виконати SQL", command=self.run_sql_click).pack(side=tk.LEFT)
        tk.Button(
            bar,
            text="Категорії (GROUP BY)",
            command=lambda: self.exec_sql(
                "SELECT Категорія, COUNT(*) AS Страв, ROUND(AVG(Калорії), 1) AS Сер_ккал, ROUND(MAX(Калорії), 1) AS Макс_ккал FROM Страви GROUP BY Категорія ORDER BY Сер_ккал DESC"
            ),
        ).pack(side=tk.LEFT, padx=4)
        tk.Button(
            bar,
            text="Швидкі та легкі (<=20 хв, <=320 ккал)",
            command=lambda: self.exec_sql(
                "SELECT Назва, Категорія, Час_хв, Калорії FROM Страви WHERE Час_хв <= 20 AND Калорії <= 320 ORDER BY Калорії"
            ),
        ).pack(side=tk.LEFT)
        tk.Button(
            bar,
            text="Порції (JOIN)",
            command=lambda: self.exec_sql(
                "SELECT s.Назва, p.Кількість_порцій, ROUND(s.Калорії * p.Кількість_порцій, 1) AS Разом_ккал, p.Примітка FROM Порції p JOIN Страви s ON p.Код_страви = s.Код"
            ),
        ).pack(side=tk.LEFT, padx=4)

        self.sql_status = tk.Label(bar, text="Готово", fg="#1f5c3e", font=("Segoe UI", 9, "bold"))
        self.sql_status.pack(side=tk.RIGHT)

        self.sql_text = tk.Text(self.tab_sql, height=5, font=("Consolas", 10), padx=6, pady=6)
        self.sql_text.pack(fill=tk.X, pady=(0, 8))

        sql_wrap = tk.Frame(self.tab_sql)
        sql_wrap.pack(fill=tk.BOTH, expand=True)

        self.sql_grid = ttk.Treeview(sql_wrap, show="headings", height=13)
        sql_scroll = ttk.Scrollbar(sql_wrap, orient=tk.VERTICAL, command=self.sql_grid.yview)
        self.sql_grid.configure(yscrollcommand=sql_scroll.set)
        self.sql_grid.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sql_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _refresh_cats(self):
        vals = ["Усі"] + self.db.categories()
        self.cat_box["values"] = vals
        if self.cat_var.get() not in vals:
            self.cat_var.set("Усі")

    def reset_filters(self):
        self.q_var.set("")
        self.cat_var.set("Усі")
        self.kcal_var.set("")
        self.sort_var.set("Код")
        self.desc_var.set(False)
        self.reload_dishes()

    def reload_dishes(self):
        self._refresh_cats()
        max_k = None
        if self.kcal_var.get().strip():
            try:
                max_k = float(self.kcal_var.get().replace(",", "."))
            except ValueError:
                pass
        rows = self.db.fetch_dishes(
            self.q_var.get(), self.cat_var.get(), max_k, self.sort_var.get(), self.desc_var.get()
        )
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            calc = "Легка" if r[4] < 300 else ("Середня" if r[4] <= 420 else "Висока")
            self.tree.insert("", tk.END, values=(r[0], r[1], r[2], r[3], r[4], calc, r[5]))
        self.lbl_total.config(text=f"Записів: {len(rows)}")

    def on_select(self, _e=None):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        for key, idx in [("name", 1), ("cat", 2), ("mins", 3), ("kcal", 4), ("ing", 6)]:
            self.inputs[key].delete(0, tk.END)
            self.inputs[key].insert(0, vals[idx])

    def _read_form(self):
        name = self.inputs["name"].get().strip()
        cat = self.inputs["cat"].get().strip() or "Основні страви"
        ing = self.inputs["ing"].get().strip()
        if not name or not ing:
            messagebox.showwarning("Увага", "Заповніть назву та інгредієнти.")
            return None
        try:
            mins = int(float((self.inputs["mins"].get() or "15").replace(",", ".")))
            kcal = float((self.inputs["kcal"].get() or "250").replace(",", "."))
        except ValueError:
            messagebox.showwarning("Увага", "Невірний формат чисел.")
            return None
        return name, cat, mins, kcal, ing

    def add_row(self):
        data = self._read_form()
        if data:
            self.db.add_dish(*data)
            self.reload_dishes()
            self.clear_form()

    def edit_row(self):
        sel = self.tree.selection()
        if not sel:
            return
        data = self._read_form()
        if data:
            dish_id = int(self.tree.item(sel[0], "values")[0])
            self.db.update_dish(dish_id, *data)
            self.reload_dishes()

    def del_row(self):
        sel = self.tree.selection()
        if not sel:
            return
        dish_id = int(self.tree.item(sel[0], "values")[0])
        if messagebox.askyesno("Підтвердження", "Видалити запис?"):
            self.db.delete_dish(dish_id)
            self.reload_dishes()
            self.clear_form()

    def clear_form(self):
        for e in self.inputs.values():
            e.delete(0, tk.END)
        self.tree.selection_remove(*self.tree.selection())

    def exec_sql(self, query: str):
        self.sql_text.delete("1.0", tk.END)
        self.sql_text.insert("1.0", query)
        self.run_sql_click()

    def run_sql_click(self):
        query = self.sql_text.get("1.0", tk.END)
        try:
            cols, rows = self.db.run_sql(query)
        except Exception as err:
            self.sql_status.config(text=f"Помилка: {err}", fg="red")
            return
        self.sql_grid.delete(*self.sql_grid.get_children())
        self.sql_grid["columns"] = cols
        for c in cols:
            self.sql_grid.heading(c, text=c)
            self.sql_grid.column(c, width=180)
        for r in rows:
            self.sql_grid.insert("", tk.END, values=r)
        self.sql_status.config(text=f"Виконано. Рядків: {len(rows)}", fg="#1f5c3e")
        self.reload_dishes()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()