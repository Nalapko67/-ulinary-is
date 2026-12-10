import sqlite3

DB_FILE = "culinary.db"

SEED_CATEGORIES = [
    ("Сніданки", "Швидкі страви та яйця"),
    ("Перші страви", "Супи та борщі"),
    ("Основні страви", "М'ясо, риба та гарніри"),
    ("Салати", "Свіжі страви"),
]

SEED_DISHES = [
    ("Омлет із сиром Гауда", "Сніданки", 12, 340.0, "яйця, сир Гауда, вершкове масло"),
    ("Яєчня зі шпинатом", "Сніданки", 10, 290.0, "яйця, шпинат, оливкова олія"),
    ("Сирники без борошна", "Сніданки", 20, 380.0, "кисломолочний сир, яйця, масло"),
    ("Авокадо-тост з яйцем", "Сніданки", 12, 360.0, "авокадо, яйця, цільнозерновий хліб"),
    ("Скрембл із лососем", "Сніданки", 10, 410.0, "яйця, слабосолений лосось, вершки"),
    ("Український борщ", "Перші страви", 75, 310.0, "яловичина, буряк, капуста, картопля"),
    ("Курячий бульйон з зеленню", "Перші страви", 50, 190.0, "курка, морква, цибуля, зелень"),
    ("Крем-суп із броколі", "Перші страви", 25, 220.0, "броколі, вершки, цибуля, часник"),
    ("Рибна юшка", "Перші страви", 40, 240.0, "червона риба, картопля, морква, перець"),
    ("Грибний суп", "Перші страви", 35, 210.0, "печериці, цибуля, сметана, зелень"),
    ("Запечена куряча грудка", "Основні страви", 35, 330.0, "куряче філе, оливкова олія, спеції"),
    ("Стейк із яловичини", "Основні страви", 20, 520.0, "яловичина, масло, часник, розмарин"),
    ("Скумбрія на грилі", "Основні страви", 25, 440.0, "скумбрія, лимон, оливкова олія"),
    ("Лосось із броколі", "Основні страви", 22, 470.0, "філе лосося, броколі, лимонний сік"),
    ("Тушкована печінка", "Основні страви", 25, 310.0, "куряча печінка, цибуля, сметана"),
    ("Свинина у спеціях", "Основні страви", 45, 490.0, "свинина, болгарський перець, часник"),
    ("Гречка з грибами", "Основні страви", 30, 350.0, "гречка, печериці, цибуля, масло"),
    ("Запечений хек", "Основні страви", 30, 270.0, "хек, морква, цибуля, лимон"),
    ("Салат з авокадо та тунцем", "Салати", 10, 320.0, "тунець, авокадо, огірок, лимон"),
    ("Грецький салат", "Салати", 15, 280.0, "огірки, томати, сир фета, маслини"),
    ("Салат зі шпинатом і яйцем", "Салати", 10, 250.0, "шпинат, яйця, насіння, оливкова олія"),
    ("Теплий салат з куркою", "Салати", 20, 340.0, "курка, болгарський перець, салат"),
    ("Салат з моцарелою і томатами", "Салати", 8, 295.0, "моцарела, томати, базилік, олія"),
    ("Вінегрет класичний", "Салати", 40, 230.0, "буряк, картопля, огірок, квашена капуста"),
    ("Рол з лососем та авокадо", "Салати", 25, 390.0, "лосось, авокадо, огірок, крем-сир"),
]


class CulinaryDB:
    def __init__(self, db_path: str = DB_FILE):
        self.conn = sqlite3.connect(db_path)
        self._init_db()

    def _init_db(self):
        with self.conn:
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS Категорії (
                    Код_категорії INTEGER PRIMARY KEY AUTOINCREMENT,
                    Назва TEXT NOT NULL UNIQUE,
                    Опис TEXT
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS Страви (
                    Код INTEGER PRIMARY KEY AUTOINCREMENT,
                    Назва TEXT NOT NULL,
                    Категорія TEXT NOT NULL REFERENCES Категорії(Назва),
                    Час_хв INTEGER NOT NULL,
                    Калорії REAL NOT NULL,
                    Інгредієнти TEXT NOT NULL
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS Порції (
                    Код_запису INTEGER PRIMARY KEY AUTOINCREMENT,
                    Код_страви INTEGER NOT NULL REFERENCES Страви(Код) ON DELETE CASCADE,
                    Кількість_порцій INTEGER NOT NULL,
                    Примітка TEXT
                )
            """)
            if self.conn.execute("SELECT COUNT(*) FROM Категорії").fetchone()[0] == 0:
                self.conn.executemany(
                    "INSERT INTO Категорії (Назва, Опис) VALUES (?, ?)", SEED_CATEGORIES
                )
            if self.conn.execute("SELECT COUNT(*) FROM Страви").fetchone()[0] == 0:
                self.conn.executemany(
                    "INSERT INTO Страви (Назва, Категорія, Час_хв, Калорії, Інгредієнти) VALUES (?, ?, ?, ?, ?)",
                    SEED_DISHES,
                )
                self.conn.executemany(
                    "INSERT INTO Порції (Код_страви, Кількість_порцій, Примітка) VALUES (?, ?, ?)",
                    [(1, 2, "Сніданок"), (6, 4, "Обід"), (11, 1, "Після тренування")],
                )

    def fetch_dishes(self, search="", category="Усі", max_kcal=None, sort_by="Код", desc=False):
        sort_map = {
            "Код": "Код",
            "Назва": "Назва",
            "Категорія": "Категорія",
            "Час_хв": "Час_хв",
            "Калорії": "Калорії",
        }
        col = sort_map.get(sort_by, "Код")
        direction = "DESC" if desc else "ASC"
        sql = "SELECT Код, Назва, Категорія, Час_хв, Калорії, Інгредієнти FROM Страви WHERE 1=1"
        params = []
        if search.strip():
            like = f"%{search.strip()}%"
            sql += " AND (Назва LIKE ? OR Інгредієнти LIKE ?)"
            params.extend([like, like])
        if category and category != "Усі":
            sql += " AND Категорія = ?"
            params.append(category)
        if max_kcal is not None:
            sql += " AND Калорії <= ?"
            params.append(max_kcal)
        sql += f" ORDER BY {col} {direction}, Код ASC"
        return self.conn.execute(sql, params).fetchall()

    def categories(self):
        return [r[0] for r in self.conn.execute("SELECT Назва FROM Категорії ORDER BY Код_категорії")]

    def add_dish(self, title, category, mins, kcal, ingredients):
        with self.conn:
            self.conn.execute(
                "INSERT OR IGNORE INTO Категорії (Назва, Опис) VALUES (?, 'Користувацька')",
                (category,),
            )
            self.conn.execute(
                "INSERT INTO Страви (Назва, Категорія, Час_хв, Калорії, Інгредієнти) VALUES (?, ?, ?, ?, ?)",
                (title, category, mins, kcal, ingredients),
            )

    def update_dish(self, dish_id, title, category, mins, kcal, ingredients):
        with self.conn:
            self.conn.execute(
                "INSERT OR IGNORE INTO Категорії (Назва, Опис) VALUES (?, 'Користувацька')",
                (category,),
            )
            self.conn.execute(
                "UPDATE Страви SET Назва=?, Категорія=?, Час_хв=?, Калорії=?, Інгредієнти=? WHERE Код=?",
                (title, category, mins, kcal, ingredients, dish_id),
            )

    def delete_dish(self, dish_id):
        with self.conn:
            self.conn.execute("DELETE FROM Страви WHERE Код=?", (dish_id,))

    def run_sql(self, sql: str):
        query = sql.strip().rstrip(";")
        if not query:
            raise ValueError("Порожній SQL-запит.")
        cur = self.conn.execute(query)
        if cur.description:
            cols = [d[0] for d in cur.description]
            return cols, cur.fetchall()
        self.conn.commit()
        return ["Результат"], [(f"Оброблено рядків: {cur.rowcount}",)]