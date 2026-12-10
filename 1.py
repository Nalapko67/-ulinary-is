import csv
import io
import os
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

DB_FILE = "culinary.db"

INITIAL_CATEGORIES = [
    ("Сніданки", "Швидкі страви та яйця"),
    ("Перші страви", "Супи та борщі"),
    ("Основні страви", "М'ясо, риба та гарніри"),
    ("Салати", "Свіжі овочеві та білкові страви"),
]

INITIAL_DISHES = [
    ("Омлет із сиром Гауда", "Сніданки", 12, 340.0, "яйця, сир Гауда, вершкове масло", None),
    ("Яєчня зі шпинатом", "Сніданки", 10, 290.0, "яйця, шпинат, оливкова олія", None),
    ("Сирники без борошна", "Сніданки", 20, 380.0, "кисломолочний сир, яйця, масло", None),
    ("Авокадо-тост з яйцем", "Сніданки", 12, 360.0, "авокадо, яйця, цільнозерновий хліб", None),
    ("Скрембл із лососем", "Сніданки", 10, 410.0, "яйця, слабосолений лосось, вершки", None),
    ("Український борщ", "Перші страви", 75, 310.0, "яловичина, буряк, капуста, картопля", None),
    ("Курячий бульйон з зеленню", "Перші страви", 50, 190.0, "курка, морква, цибуля, зелень", None),
    ("Крем-суп із броколі", "Перші страви", 25, 220.0, "броколі, вершки, цибуля, часник", None),
    ("Рибна юшка", "Перші страви", 40, 240.0, "червона риба, картопля, морква, перець", None),
    ("Грибний суп", "Перші страви", 35, 210.0, "печериці, цибуля, сметана, зелень", None),
    ("Запечена куряча грудка", "Основні страви", 35, 330.0, "куряче філе, оливкова олія, спеції", None),
    ("Стейк із яловичини", "Основні страви", 20, 520.0, "яловичина, масло, часник, розмарин", None),
    ("Скумбрія на грилі", "Основні страви", 25, 440.0, "скумбрія, лимон, оливкова олія", None),
    ("Лосось із броколі", "Основні страви", 22, 470.0, "філе лосося, броколі, лимонний сік", None),
    ("Тушкована печінка", "Основні страви", 25, 310.0, "куряча печінка, цибуля, сметана", None),
    ("Свинина у спеціях", "Основні страви", 45, 490.0, "свинина, болгарський перець, часник", None),
    ("Гречка з грибами", "Основні страви", 30, 350.0, "гречка, печериці, цибуля, масло", None),
    ("Запечений хек", "Основні страви", 30, 270.0, "хек, морква, цибуля, лимон", None),
    ("Салат з авокадо та тунцем", "Салати", 10, 320.0, "тунець, авокадо, огірок, лимон", None),
    ("Грецький салат", "Салати", 15, 280.0, "огірки, томати, сир фета, маслини", None),
    ("Салат зі шпинатом і яйцем", "Салати", 10, 250.0, "шпинат, яйця, насіння, оливкова олія", None),
    ("Теплий салат з куркою", "Салати", 20, 340.0, "курка, болгарський перець, салат", None),
    ("Салат з моцарелою і томатами", "Салати", 8, 295.0, "моцарела, томати, базилік, олія", None),
    ("Вінегрет класичний", "Салати", 40, 230.0, "буряк, картопля, огірок, квашена капуста", None),
    ("Рол з лососем та авокадо", "Салати", 25, 390.0, "лосось, авокадо, огірок, крем-сир", None),
]


class CulinaryDataModule:
    """Модуль роботи з БД інформаційної системи «Кулінарія»."""

    def __init__(self, db_path: str = DB_FILE):
        self.conn = sqlite3.connect(db_path)
        self._init_schema()

    def _init_schema(self):
        with self.conn:
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS Категорії (
                    Код_категорії INTEGER PRIMARY KEY AUTOINCREMENT,
                    Назва TEXT NOT NULL UNIQUE,
                    Опис TEXT
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS Страви (
                    Код INTEGER PRIMARY KEY AUTOINCREMENT,
                    Назва TEXT NOT NULL,
                    Категорія TEXT NOT NULL REFERENCES Категорії(Назва),
                    Час_хв INTEGER NOT NULL,
                    Калорії REAL NOT NULL,
                    Інгредієнти TEXT NOT NULL,
                    Фотографія BLOB
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS Порції (
                    Код_запису INTEGER PRIMARY KEY AUTOINCREMENT,
                    Код_страви INTEGER NOT NULL REFERENCES Страви(Код) ON DELETE CASCADE,
                    Кількість_порцій INTEGER NOT NULL,
                    Примітка TEXT
                )
                """
            )

            if self.conn.execute("SELECT COUNT(*) FROM Категорії").fetchone()[0] == 0:
                self.conn.executemany(
                    "INSERT INTO Категорії (Назва, Опис) VALUES (?, ?)",
                    INITIAL_CATEGORIES,
                )

            if self.conn.execute("SELECT COUNT(*) FROM Страви").fetchone()[0] == 0:
                self.conn.executemany(
                    """
                    INSERT INTO Страви
                        (Назва, Категорія, Час_хв, Калорії, Інгредієнти, Фотографія)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    INITIAL_DISHES,
                )
                self.conn.executemany(
                    "INSERT INTO Порції (Код_страви, Кількість_порцій, Примітка) VALUES (?, ?, ?)",
                    [
                        (1, 2, "Сніданок на двох"),
                        (6, 4, "Каструля на родину"),
                        (11, 1, "Після тренування"),
                    ],
                )

    def get_dishes(self, query: str = ""):
        q = f"%{query.strip()}%"
        sql = """
            SELECT Код, Назва, Категорія, Час_хв, Калорії, Інгредієнти,
                   CASE WHEN Фотографія IS NOT NULL THEN 'Є' ELSE '—' END
            FROM Страви
        """
        if query.strip():
            sql += """
                WHERE Назва LIKE ? OR Категорія LIKE ? OR Інгредієнти LIKE ?
            """
            rows = self.conn.execute(sql + " ORDER BY Код", (q, q, q)).fetchall()
        else:
            rows = self.conn.execute(sql + " ORDER BY Код").fetchall()
        return rows

    def get_dish_choices(self):
        return self.conn.execute(
            "SELECT Код, Назва, Калорії FROM Страви ORDER BY Назва, Код"
        ).fetchall()

    def get_dish(self, dish_id: int):
        return self.conn.execute(
            """
            SELECT Назва, Категорія, Час_хв, Калорії, Інгредієнти, Фотографія
            FROM Страви WHERE Код = ?
            """,
            (dish_id,),
        ).fetchone()

    def _ensure_category(self, category_name: str):
        self.conn.execute(
            "INSERT OR IGNORE INTO Категорії (Назва, Опис) VALUES (?, ?)",
            (category_name, "Додано користувачем"),
        )

    def add_dish(self, row):
        with self.conn:
            self._ensure_category(row[1])
            self.conn.execute(
                """
                INSERT INTO Страви
                    (Назва, Категорія, Час_хв, Калорії, Інгредієнти, Фотографія)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                row,
            )

    def update_dish(self, dish_id: int, row):
        with self.conn:
            self._ensure_category(row[1])
            self.conn.execute(
                """
                UPDATE Страви
                SET Назва = ?, Категорія = ?, Час_хв = ?,
                    Калорії = ?, Інгредієнти = ?, Фотографія = ?
                WHERE Код = ?
                """,
                (*row, dish_id),
            )

    def delete_dish(self, dish_id: int):
        with self.conn:
            self.conn.execute("DELETE FROM Страви WHERE Код = ?", (dish_id,))

    def get_categories_and_portions(self):
        categories = self.conn.execute(
            "SELECT Код_категорії, Назва, Опис FROM Категорії ORDER BY Код_категорії"
        ).fetchall()
        portions = self.conn.execute(
            """
            SELECT p.Код_запису, s.Назва, p.Кількість_порцій,
                   ROUND(s.Калорії * p.Кількість_порцій, 1), p.Примітка
            FROM Порції p
            JOIN Страви s ON p.Код_страви = s.Код
            ORDER BY p.Код_запису
            """
        ).fetchall()
        return categories, portions

    def add_portion(self, dish_id: int, portions_count: int, note: str):
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO Порції (Код_страви, Кількість_порцій, Примітка)
                VALUES (?, ?, ?)
                """,
                (dish_id, portions_count, note),
            )

    def delete_portion(self, portion_id: int):
        with self.conn:
            self.conn.execute("DELETE FROM Порції WHERE Код_запису = ?", (portion_id,))


class CulinaryDBApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ІС «Кулінарія» — База даних страв")
        self.root.geometry("1160x660")

        self.dm = CulinaryDataModule(DB_FILE)
        self.current_photo_bytes: bytes | None = None
        self._photo_img = None
        self._dish_choice_map: dict[str, tuple[int, float]] = {}

        self._build_header()
        self._build_tabs()
        self.refresh_dishes()
        self.refresh_related_tables()

    def _build_header(self):
        header = tk.Frame(self.root, bg="#1f5c3e", padx=14, pady=10)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="ІНФОРМАЦІЙНА СИСТЕМА «КУЛІНАРІЯ»",
            bg="#1f5c3e",
            fg="white",
            font=("Arial", 15, "bold"),
        ).pack(anchor=tk.W)
        tk.Label(
            header,
            text="Керування довідником страв, калорійністю, інгредієнтами та фотографіями",
            bg="#1f5c3e",
            fg="#d8efe2",
            font=("Arial", 10),
        ).pack(anchor=tk.W)

    def _build_tabs(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        self.tab_dishes = ttk.Frame(notebook)
        self.tab_tables = ttk.Frame(notebook)
        self.tab_schema = ttk.Frame(notebook)

        notebook.add(self.tab_dishes, text="Страви")
        notebook.add(self.tab_tables, text="Категорії та порції")
        notebook.add(self.tab_schema, text="Схема БД")

        self._build_dishes_tab(self.tab_dishes)
        self._build_tables_tab(self.tab_tables)
        self._build_schema_tab(self.tab_schema)

    def _build_dishes_tab(self, parent):
        top_bar = tk.Frame(parent, pady=6)
        top_bar.pack(fill=tk.X)

        tk.Button(top_bar, text="Експорт CSV", command=self.export_csv).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(top_bar, text="Імпорт CSV", command=self.import_csv).pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(top_bar, text="Пошук (страва / категорія / інгредієнт):").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_dishes())
        tk.Entry(top_bar, textvariable=self.search_var, width=28).pack(side=tk.LEFT, padx=6)
        tk.Button(top_bar, text="Очистити", command=lambda: self.search_var.set("")).pack(side=tk.LEFT)

        self.lbl_count = tk.Label(top_bar, text="", font=("Arial", 10, "bold"))
        self.lbl_count.pack(side=tk.RIGHT)

        content = tk.Frame(parent)
        content.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(content)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        cols = ("id", "title", "category", "time", "kcal", "ingredients", "photo")
        headers = ("Код", "Назва страви", "Категорія", "Час (хв)", "Ккал", "Інгредієнти", "Фото")
        widths = (50, 175, 115, 75, 70, 220, 55)

        self.tree = ttk.Treeview(left, columns=cols, show="headings", height=16)
        for col, title, w in zip(cols, headers, widths):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=w, anchor=tk.CENTER if col in ("id", "time", "kcal", "photo") else tk.W)

        scroll = ttk.Scrollbar(left, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        nav = tk.Frame(parent, pady=6)
        nav.pack(fill=tk.X)
        for text, cmd in [
            ("<<", self.go_first),
            ("<", self.go_prev),
            (">", self.go_next),
            (">>", self.go_last),
            ("Додати", self.add_dish),
            ("Змінити", self.update_dish),
            ("Видалити", self.delete_dish),
            ("Оновити", self.refresh_dishes),
        ]:
            tk.Button(nav, text=text, width=8, command=cmd).pack(side=tk.LEFT, padx=3)

        self.lbl_pos = tk.Label(nav, text="Запис: 0 з 0")
        self.lbl_pos.pack(side=tk.LEFT, padx=12)

        right = tk.Frame(content, padx=12)
        right.pack(side=tk.RIGHT, fill=tk.Y)

        fields = [
            ("Назва страви:", "title"),
            ("Категорія:", "category"),
            ("Час приготування (хв):", "time"),
            ("Калорійність (ккал):", "kcal"),
            ("Інгредієнти:", "ingredients"),
        ]
        self.entries: dict[str, tk.Entry] = {}
        for label_text, key in fields:
            tk.Label(right, text=label_text).pack(anchor=tk.W)
            ent = tk.Entry(right, width=28)
            ent.pack(fill=tk.X, pady=(0, 4))
            self.entries[key] = ent

        self.photo_box = tk.Label(
            right, text="Фото страви відсутнє", width=24, height=7, relief=tk.GROOVE, bg="#f4f4f4"
        )
        self.photo_box.pack(pady=(6, 6))

        tk.Button(right, text="Завантажити фото", command=self.load_photo).pack(fill=tk.X, pady=(0, 4))
        tk.Button(right, text="Зберегти фото", command=self.save_photo_to_db).pack(fill=tk.X, pady=(0, 4))
        tk.Button(right, text="Очистити поля", command=self.clear_fields).pack(fill=tk.X)

    def _build_tables_tab(self, parent):
        tk.Button(parent, text="Оновити вкладку", command=self.refresh_related_tables).pack(anchor=tk.W, pady=6)

        tk.Label(parent, text="Довідник «Категорії»", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.tree_categories = ttk.Treeview(
            parent, columns=("id", "name", "desc"), show="headings", height=5
        )
        for col, h in [("id", "Код"), ("name", "Категорія"), ("desc", "Опис")]:
            self.tree_categories.heading(col, text=h)
        self.tree_categories.pack(fill=tk.X, pady=(0, 8))

        tk.Label(parent, text="Розрахунки «Порції» (зв'язок 1:N зі стравами)", font=("Arial", 10, "bold")).pack(
            anchor=tk.W
        )
        self.tree_portions = ttk.Treeview(
            parent, columns=("id", "dish", "portions", "total_kcal", "note"), show="headings", height=6
        )
        for col, h in [
            ("id", "Код"),
            ("dish", "Страва"),
            ("portions", "Порцій"),
            ("total_kcal", "Разом ккал"),
            ("note", "Примітка"),
        ]:
            self.tree_portions.heading(col, text=h)
        self.tree_portions.pack(fill=tk.X, pady=(0, 8))

        form_box = tk.LabelFrame(parent, text="Керування порціями та автопідрахунок калорій", padx=10, pady=8)
        form_box.pack(fill=tk.X)

        tk.Label(form_box, text="Страва:").grid(row=0, column=0, sticky=tk.W, padx=(0, 6))
        self.portion_dish_var = tk.StringVar()
        self.portion_dish_combo = ttk.Combobox(
            form_box, textvariable=self.portion_dish_var, state="readonly", width=36
        )
        self.portion_dish_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 12))
        self.portion_dish_combo.bind("<<ComboboxSelected>>", lambda *_: self._recalc_portion_kcal())

        tk.Label(form_box, text="Порцій:").grid(row=0, column=2, sticky=tk.W, padx=(0, 6))
        self.portion_count_var = tk.StringVar(value="1")
        self.portion_count_var.trace_add("write", lambda *_: self._recalc_portion_kcal())
        tk.Entry(form_box, textvariable=self.portion_count_var, width=8).grid(row=0, column=3, sticky=tk.W, padx=(0, 12))

        tk.Label(form_box, text="Примітка:").grid(row=0, column=4, sticky=tk.W, padx=(0, 6))
        self.portion_note_entry = tk.Entry(form_box, width=26)
        self.portion_note_entry.grid(row=0, column=5, sticky=tk.W, padx=(0, 12))

        self.lbl_auto_kcal = tk.Label(
            form_box, text="Разом: 0.0 ккал", font=("Arial", 10, "bold"), fg="#1f5c3e"
        )
        self.lbl_auto_kcal.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(8, 0))

        btn_frame = tk.Frame(form_box)
        btn_frame.grid(row=1, column=2, columnspan=4, sticky=tk.E, pady=(8, 0))
        tk.Button(btn_frame, text="Додати запис порції", command=self.add_portion_record).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        tk.Button(btn_frame, text="Видалити вибраний запис", command=self.delete_portion_record).pack(
            side=tk.LEFT
        )

    def _build_schema_tab(self, parent):
        text = tk.Text(parent, font=("Arial", 10), padx=14, pady=12, wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True)
        text.insert(
            tk.END,
            "ОПИС ДІАГРАМИ КЛАСІВ - ІНФОРМАЦІЙНА СИСТЕМА «КУЛІНАРІЯ»\n"
            "На діаграмі класів представлено двошарову архітектуру застосунку "
            "для роботи з базою даних інформаційної системи «Кулінарія»:\n\n"
            "Шар інтерфейсу (UILayer):\n"
            "  - Головний клас CulinaryApp координує роботу програми, ініціалізує "
            "модуль даних та керує візуальними компонентами.\n"
            "  - Сторінки/вкладки DishesPage, TablesPage і SchemaPage відповідають "
            "за відображення страв (з пошуком і вибором запису), додаткових "
            "таблиць та опису схеми БД відповідно.\n"
            "  - Компонент DishDialog збирає введені користувачем дані та передає "
            "їх на збереження.\n\n"
            "Шар даних (DataLayer):\n"
            "  - Клас DataModule об'єднує підключення до бази (Database) та набори "
            "даних (Dataset) для страв, категорій і порцій.\n"
            "  - Клас Dataset інкапсулює роботу з рядками таблиці, список полів "
            "(Field) і базові операції над записами, а Field може містити "
            "механізм підстановки (Lookup) і опрацьовувати помилки через DatasetError.\n\n"
            "Зв'язки між класами:\n"
            "  - Зв'язки композиції об'єднують контейнери зі складовими елементами "
            "(зокрема CulinaryApp із модулем даних, сторінками та діалогом, а "
            "також DataModule і Dataset із підпорядкованими об'єктами).\n"
            "  - Пунктирні зв'язки залежності показують, як сторінки інтерфейсу та "
            "діалог використовують набори даних, а Database може генерувати DatasetError.\n",
        )
        text.config(state=tk.DISABLED)

    def refresh_dishes(self):
        query = self.search_var.get() if hasattr(self, "search_var") else ""
        self.tree.delete(*self.tree.get_children())
        rows = self.dm.get_dishes(query)
        for row in rows:
            self.tree.insert("", tk.END, values=row)
        self.lbl_count.config(text=f"Усього страв: {len(rows)}")
        self._update_pos_label()

    def refresh_related_tables(self):
        categories, portions = self.dm.get_categories_and_portions()
        self.tree_categories.delete(*self.tree_categories.get_children())
        for r in categories:
            self.tree_categories.insert("", tk.END, values=r)

        self.tree_portions.delete(*self.tree_portions.get_children())
        for r in portions:
            self.tree_portions.insert("", tk.END, values=r)

        self._refresh_portion_choices()

    def _refresh_portion_choices(self):
        if not hasattr(self, "portion_dish_combo"):
            return
        dishes = self.dm.get_dish_choices()
        self._dish_choice_map.clear()
        labels = []
        for dish_id, title, kcal in dishes:
            label = f"[{dish_id}] {title} ({kcal} ккал/порц.)"
            self._dish_choice_map[label] = (dish_id, float(kcal))
            labels.append(label)

        current = self.portion_dish_var.get()
        self.portion_dish_combo["values"] = labels
        if current in self._dish_choice_map:
            self.portion_dish_var.set(current)
        elif labels:
            self.portion_dish_var.set(labels[0])
        else:
            self.portion_dish_var.set("")
        self._recalc_portion_kcal()

    def _recalc_portion_kcal(self):
        if not hasattr(self, "lbl_auto_kcal"):
            return
        choice = self._dish_choice_map.get(self.portion_dish_var.get())
        if not choice:
            self.lbl_auto_kcal.config(text="Разом: 0.0 ккал")
            return
        _, base_kcal = choice
        raw_cnt = self.portion_count_var.get().strip().replace(",", ".")
        try:
            cnt = float(raw_cnt)
            if cnt < 0:
                raise ValueError
            total = round(base_kcal * cnt, 1)
            self.lbl_auto_kcal.config(text=f"Разом: {total} ккал")
        except ValueError:
            self.lbl_auto_kcal.config(text="Разом: — (перевірте кількість порцій)")

    def add_portion_record(self):
        choice = self._dish_choice_map.get(self.portion_dish_var.get())
        if not choice:
            messagebox.showwarning("Увага", "Оберіть страву зі списку.")
            return
        dish_id, _ = choice
        raw_cnt = self.portion_count_var.get().strip().replace(",", ".")
        try:
            portions_count = int(float(raw_cnt))
            if portions_count <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Увага", "Кількість порцій має бути додатним числом.")
            return

        note = self.portion_note_entry.get().strip() or "Розрахунок порцій"
        self.dm.add_portion(dish_id, portions_count, note)
        self.portion_note_entry.delete(0, tk.END)
        self.refresh_related_tables()

    def delete_portion_record(self):
        sel = self.tree_portions.selection()
        if not sel:
            messagebox.showinfo("Підказка", "Оберіть запис у таблиці «Порції» для видалення.")
            return
        portion_id = int(self.tree_portions.item(sel[0], "values")[0])
        if messagebox.askyesno("Підтвердження", "Видалити вибраний запис порцій?"):
            self.dm.delete_portion(portion_id)
            self.refresh_related_tables()

    def _update_pos_label(self):
        children = self.tree.get_children()
        total = len(children)
        sel = self.tree.selection()
        idx = (children.index(sel[0]) + 1) if sel else 0
        self.lbl_pos.config(text=f"Запис: {idx} з {total}")

    def _select_index(self, idx: int):
        children = self.tree.get_children()
        if not children:
            return
        idx = max(0, min(idx, len(children) - 1))
        item = children[idx]
        self.tree.selection_set(item)
        self.tree.focus(item)
        self.tree.see(item)
        self.on_select()

    def go_first(self):
        self._select_index(0)

    def go_prev(self):
        children = self.tree.get_children()
        sel = self.tree.selection()
        cur = children.index(sel[0]) if sel else 1
        self._select_index(cur - 1)

    def go_next(self):
        children = self.tree.get_children()
        sel = self.tree.selection()
        cur = children.index(sel[0]) if sel else -1
        self._select_index(cur + 1)

    def go_last(self):
        children = self.tree.get_children()
        if children:
            self._select_index(len(children) - 1)

    def _selected_id(self) -> int | None:
        sel = self.tree.selection()
        if not sel:
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def on_select(self, _event=None):
        self._update_pos_label()
        dish_id = self._selected_id()
        if dish_id is None:
            return
        row = self.dm.get_dish(dish_id)
        if not row:
            return
        title, category, time_min, kcal, ingredients, photo_blob = row
        vals = (title, category, str(time_min), str(kcal), ingredients)
        for key, val in zip(("title", "category", "time", "kcal", "ingredients"), vals):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, val)
        self.current_photo_bytes = photo_blob
        self._render_photo(photo_blob)

    def _render_photo(self, blob: bytes | None):
        if not blob:
            self._photo_img = None
            self.photo_box.config(image="", text="Фото страви відсутнє", width=24, height=7)
            return
        if HAS_PIL:
            img = Image.open(io.BytesIO(blob))
            img.thumbnail((160, 115))
            self._photo_img = ImageTk.PhotoImage(img)
            self.photo_box.config(image=self._photo_img, text="", width=160, height=115)
        else:
            self.photo_box.config(image="", text=f"BLOB ({len(blob)} Б)", width=24, height=7)

    def load_photo(self):
        path = filedialog.askopenfilename(
            title="Оберіть фото страви",
            filetypes=[("Зображення", "*.png *.jpg *.jpeg *.bmp *.gif"), ("Усі файли", "*.*")],
        )
        if path and os.path.exists(path):
            with open(path, "rb") as f:
                self.current_photo_bytes = f.read()
            self._render_photo(self.current_photo_bytes)

    def save_photo_to_db(self):
        if self._selected_id() is not None:
            self.update_dish()
        else:
            messagebox.showinfo("Підказка", "Оберіть страву в таблиці, щоб зберегти фото в БД.")

    def _collect_form(self):
        title = self.entries["title"].get().strip()
        category = self.entries["category"].get().strip() or "Основні страви"
        ingredients = self.entries["ingredients"].get().strip()
        if not title or not ingredients:
            messagebox.showwarning("Увага", "Заповніть назву страви та інгредієнти.")
            return None
        try:
            time_min = int(float(self.entries["time"].get().strip().replace(",", ".") or "15"))
            kcal = float(self.entries["kcal"].get().strip().replace(",", ".") or "250")
            if time_min <= 0 or kcal < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Увага", "Перевірте коректність часу (хв) та калорійності.")
            return None
        return (title, category, time_min, kcal, ingredients)

    def add_dish(self):
        form = self._collect_form()
        if not form:
            return
        self.dm.add_dish((*form, self.current_photo_bytes))
        self.refresh_dishes()
        self.refresh_related_tables()
        self.clear_fields()

    def update_dish(self):
        dish_id = self._selected_id()
        if dish_id is None:
            messagebox.showinfo("Підказка", "Оберіть страву для оновлення.")
            return
        form = self._collect_form()
        if not form:
            return
        self.dm.update_dish(dish_id, (*form, self.current_photo_bytes))
        self.refresh_dishes()
        self.refresh_related_tables()

    def delete_dish(self):
        dish_id = self._selected_id()
        if dish_id is None:
            messagebox.showinfo("Підказка", "Оберіть страву для видалення.")
            return
        if messagebox.askyesno("Підтвердження", "Видалити вибрану страву?"):
            self.dm.delete_dish(dish_id)
            self.refresh_dishes()
            self.refresh_related_tables()
            self.clear_fields()

    def clear_fields(self):
        for ent in self.entries.values():
            ent.delete(0, tk.END)
        self.current_photo_bytes = None
        self._render_photo(None)
        self.tree.selection_remove(*self.tree.selection())
        self._update_pos_label()

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV файл", "*.csv")],
            initialfile="culinary_dishes.csv",
        )
        if not path:
            return
        rows = self.dm.get_dishes(self.search_var.get())
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["Код", "Назва страви", "Категорія", "Час (хв)", "Ккал", "Інгредієнти", "Фото"])
            writer.writerows(rows)
        messagebox.showinfo("Експорт", "Дані страв успішно експортовано у CSV.")

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV файл", "*.csv"), ("Усі файли", "*.*")])
        if not path:
            return
        added = 0
        with open(path, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f, delimiter=";")
            for row in reader:
                if len(row) >= 5 and row[0] != "Код":
                    offset = 1 if row[0].isdigit() and len(row) >= 6 else 0
                    title, category, time_s, kcal_s, ingredients = (
                        row[offset + i].strip() for i in range(5)
                    )
                    if title and ingredients:
                        try:
                            t_val = int(float(time_s.replace(",", ".") or "15"))
                            k_val = float(kcal_s.replace(",", ".") or "250")
                        except ValueError:
                            t_val, k_val = 15, 250.0
                        self.dm.add_dish((title, category or "Основні страви", t_val, k_val, ingredients, None))
                        added += 1
        self.refresh_dishes()
        self.refresh_related_tables()
        messagebox.showinfo("Імпорт", f"Додано страв: {added}")


if __name__ == "__main__":
    root = tk.Tk()
    app = CulinaryDBApp(root)
    root.mainloop()