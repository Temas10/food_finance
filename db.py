import sqlite3
import pandas as pd

DB_NAME = 'my_meal.db'

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.executescript('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                calories REAL,
                proteins REAL,
                fats REAL,
                carbs REAL,
                unit TEXT DEFAULT 'г',
                weight REAL
            );

            CREATE TABLE IF NOT EXISTS recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                servings_count INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS recipe_ingredients (
                recipe_id INTEGER,
                product_id INTEGER,
                quantity REAL NOT NULL,
                FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
                PRIMARY KEY (recipe_id, product_id)
            );

            CREATE TABLE IF NOT EXISTS meal_plan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                recipe_id INTEGER NOT NULL,
                servings REAL NOT NULL,
                FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
            );
        ''')
        conn.commit()

# ----- ПРОДУКТЫ -----
def add_product(name, price, calories, proteins, fats, carbs, unit, weight=None):
    if calories is not None:
        calories = calories / 100.0
    if proteins is not None:
        proteins = proteins / 100.0
    if fats is not None:
        fats = fats / 100.0
    if carbs is not None:
        carbs = carbs / 100.0

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (name, price, calories, proteins, fats, carbs, unit, weight)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, price, calories, proteins, fats, carbs, unit, weight))
        conn.commit()

def get_all_products():
    with get_connection() as conn:
        query = '''
            SELECT id, name, price, unit,
                   calories * 100 AS calories,
                   proteins * 100 AS proteins,
                   fats * 100 AS fats,
                   carbs * 100 AS carbs,
                   weight
            FROM products
            ORDER BY name
        '''
        return pd.read_sql_query(query, conn)

def delete_product(product_id):
    """Удаляет продукт по его ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        return cursor.rowcount > 0

def add_recipe(name, description, servings_count, ingredients):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO recipes (name, description, servings_count)
            VALUES (?, ?, ?)
        ''', (name, description, servings_count))
        recipe_id = cursor.lastrowid

        for product_id, quantity in ingredients:
            cursor.execute('''
                INSERT INTO recipe_ingredients (recipe_id, product_id, quantity)
                VALUES (?, ?, ?)
            ''', (recipe_id, product_id, quantity))

        conn.commit()
        return recipe_id

def get_all_recipes():
    with get_connection() as conn:
        return pd.read_sql_query('SELECT id, name, description, servings_count FROM recipes ORDER BY name', conn)

def get_recipe_nutrition(recipe_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                r.servings_count,
                SUM(ri.quantity * p.calories) AS total_cal,
                SUM(ri.quantity * p.proteins) AS total_prot,
                SUM(ri.quantity * p.fats) AS total_fat,
                SUM(ri.quantity * p.carbs) AS total_carb
            FROM recipes r
            JOIN recipe_ingredients ri ON r.id = ri.recipe_id
            JOIN products p ON ri.product_id = p.id
            WHERE r.id = ?
            GROUP BY r.id
        ''', (recipe_id,))
        row = cursor.fetchone()
        if row and row[0] > 0:
            servings = row[0]
            return {
                'calories': row[1] / servings,
                'proteins': row[2] / servings,
                'fats': row[3] / servings,
                'carbs': row[4] / servings
            }
        else:
            return None

def get_daily_cost(start_date=None, end_date=None):
    """
    Возвращает DataFrame с расходами по дням.
    Если даты не указаны – все дни.
    """
    query = '''
        SELECT
            mp.date,
            SUM(ri.quantity * p.price * mp.servings) AS daily_cost
        FROM meal_plan mp
        JOIN recipe_ingredients ri ON mp.recipe_id = ri.recipe_id
        JOIN products p ON ri.product_id = p.id
    '''
    params = []
    if start_date and end_date:
        query += " WHERE mp.date BETWEEN ? AND ?"
        params = [start_date, end_date]
    query += " GROUP BY mp.date ORDER BY mp.date;"
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)