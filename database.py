import sqlite3
import pandas as pd
import os
import shutil

class Database:
    def __init__(self, db_path="warehouse.db"):
        self.db_path = db_path
        if not os.path.exists(self.db_path):
            self.create_tables()
            self.import_all_data()
        else:
            print("База данных уже существует. Данные не перезаписаны.")

    def create_tables(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    login TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS manufacturers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS suppliers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    article TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    unit TEXT NOT NULL,
                    price REAL NOT NULL CHECK(price >= 0),
                    supplier_id INTEGER,
                    manufacturer_id INTEGER,
                    category_id INTEGER,
                    discount REAL NOT NULL DEFAULT 0 CHECK(discount >= 0 AND discount <= 100),
                    stock INTEGER NOT NULL CHECK(stock >= 0),
                    description TEXT,
                    photo_path TEXT,
                    FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
                    FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id),
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pickup_points (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    address TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_article TEXT NOT NULL UNIQUE,
                    order_date TEXT NOT NULL,
                    delivery_date TEXT,
                    pickup_point_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    pickup_code TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('Новый', 'Завершен')),
                    FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id),
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            ''')
            print("✅ Таблицы созданы.")

    def import_all_data(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM users")
            if cursor.fetchone()[0] > 0:
                print("Данные уже импортированы, пропускаем.")
                return

            print("📥 Начинаем импорт данных...")

            # 1. Пользователи
            try:
                df = pd.read_excel('data/user_import.xlsx')
                for _, row in df.iterrows():
                    cursor.execute('INSERT INTO users (role, full_name, login, password) VALUES (?, ?, ?, ?)',
                                   (row['Роль сотрудника'], row['ФИО'], row['Логин'], row['Пароль']))
                print("✅ Пользователи импортированы.")
            except Exception as e:
                print(f"⚠️ Ошибка при импорте пользователей: {e}")

            # 2. Товары
            try:
                df = pd.read_excel('data/Tovar.xlsx')
                for cat in df['Категория товара'].unique():
                    cursor.execute('INSERT OR IGNORE INTO categories (name) VALUES (?)', (cat,))
                for m in df['Производитель'].unique():
                    cursor.execute('INSERT OR IGNORE INTO manufacturers (name) VALUES (?)', (m,))
                for s in df['Поставщик'].unique():
                    cursor.execute('INSERT OR IGNORE INTO suppliers (name) VALUES (?)', (s,))

                for _, row in df.iterrows():
                    cat_id = cursor.execute('SELECT id FROM categories WHERE name = ?', (row['Категория товара'],)).fetchone()[0]
                    man_id = cursor.execute('SELECT id FROM manufacturers WHERE name = ?', (row['Производитель'],)).fetchone()[0]
                    sup_id = cursor.execute('SELECT id FROM suppliers WHERE name = ?', (row['Поставщик'],)).fetchone()[0]
                    
                    # Сохраняем фото в папку images/
                    photo_name = row['Фото']
                    if photo_name and not pd.isna(photo_name):
                        photo_path = f"images/{photo_name}"
                    else:
                        photo_path = None
                    
                    cursor.execute('''
                        INSERT INTO products (article, name, unit, price, supplier_id, manufacturer_id, category_id, discount, stock, description, photo_path)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (row['Артикул'], row['Наименование товара'], row['Единица измерения'],
                          row['Цена'], sup_id, man_id, cat_id,
                          row['Действующая скидка'], row['Кол-во на складе'],
                          row['Описание товара'], photo_path))
                print("✅ Товары импортированы.")
            except Exception as e:
                print(f"⚠️ Ошибка при импорте товаров: {e}")

            # 3. Пункты выдачи
            try:
                df = pd.read_excel('data/Пункты выдачи_import.xlsx', header=None)
                for _, row in df.iterrows():
                    cursor.execute('INSERT OR IGNORE INTO pickup_points (address) VALUES (?)', (row[0],))
                print("✅ Пункты выдачи импортированы.")
            except Exception as e:
                print(f"⚠️ Ошибка при импорте пунктов выдачи: {e}")

            # 4. Заказы
            try:
                df = pd.read_excel('data/orders_import.xlsx')
                print(f"📦 Найдено заказов: {len(df)}")

                imported_count = 0
                for _, row in df.iterrows():
                    user_full_name = row['ФИО авторизированного клиента']
                    cursor.execute('SELECT id FROM users WHERE full_name = ?', (user_full_name,))
                    user_result = cursor.fetchone()
                    if not user_result:
                        print(f"  Пропуск: пользователь не найден - {user_full_name}")
                        continue
                    user_id = user_result[0]

                    pickup_value = row['Адрес пункта выдачи']
                    if isinstance(pickup_value, (int, float)):
                        pickup_id = int(pickup_value)
                        if not cursor.execute('SELECT id FROM pickup_points WHERE id = ?', (pickup_id,)).fetchone():
                            cursor.execute('INSERT INTO pickup_points (address) VALUES (?)', (f'Пункт #{pickup_id}',))
                            pickup_id = cursor.lastrowid
                    else:
                        address_text = str(pickup_value).strip()
                        res = cursor.execute('SELECT id FROM pickup_points WHERE address = ?', (address_text,)).fetchone()
                        if res:
                            pickup_id = res[0]
                        else:
                            cursor.execute('INSERT INTO pickup_points (address) VALUES (?)', (address_text,))
                            pickup_id = cursor.lastrowid

                    order_date = row['Дата заказа']
                    if hasattr(order_date, 'strftime'):
                        order_date = order_date.strftime('%Y-%m-%d %H:%M:%S')
                    else:
                        order_date = str(order_date)

                    delivery_date = row['Дата доставки']
                    if hasattr(delivery_date, 'strftime'):
                        delivery_date = delivery_date.strftime('%Y-%m-%d %H:%M:%S')
                    else:
                        delivery_date = str(delivery_date)

                    order_article = str(row['Артикул заказа']).strip()
                    cursor.execute('SELECT id FROM orders WHERE order_article = ?', (order_article,))
                    if cursor.fetchone():
                        print(f"  Пропуск: артикул уже существует - {order_article}")
                        continue

                    cursor.execute('''
                        INSERT INTO orders (order_article, order_date, delivery_date, pickup_point_id, user_id, pickup_code, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        order_article,
                        order_date,
                        delivery_date,
                        pickup_id,
                        user_id,
                        str(row['Код для получения']).strip(),
                        str(row['Статус заказа']).strip()
                    ))
                    order_id = cursor.lastrowid
                    imported_count += 1

                    items_str = str(row['Номер заказа'])
                    items = items_str.split(', ')
                    for i in range(0, len(items), 2):
                        if i + 1 < len(items):
                            article = items[i].strip()
                            try:
                                qty = int(items[i + 1].strip())
                            except ValueError:
                                qty = 0
                            if qty > 0:
                                cursor.execute('SELECT id FROM products WHERE article = ?', (article,))
                                prod = cursor.fetchone()
                                if prod:
                                    cursor.execute('INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)',
                                                   (order_id, prod[0], qty))
                conn.commit()
                print(f"✅ Импортировано заказов: {imported_count} из {len(df)}")
            except Exception as e:
                print(f"⚠️ Ошибка при импорте заказов: {e}")

            conn.commit()
            print("✅ Импорт завершён.")