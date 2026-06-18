import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
from PIL import Image, ImageTk
from database import Database


def get_product_display_price(price, discount):
    if discount > 0:
        return round(price * (1 - discount / 100), 2), True
    return price, False


def get_row_bg_color(discount, stock):
    if stock == 0:
        return '#E0E0E0'
    if discount > 15:
        return '#008080'
    return 'white'


class LoginWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Авторизация")
        self.window.geometry("450x420")
        self.window.resizable(False, False)
        self.window.configure(bg='#FFFFFF')

        try:
            if os.path.exists("assets/icon.png"):
                img = Image.open("assets/icon.png")
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                tk.Label(self.window, image=self.logo_img, bg='#FFFFFF').pack(pady=(10, 0))
        except:
            pass

        tk.Label(self.window, text="Добро пожаловать!", font=('Calibri', 18, 'bold'), bg='#FFFFFF').pack(pady=5)
        tk.Label(self.window, text="Войдите в систему", font=('Calibri', 12), bg='#FFFFFF').pack(pady=(0, 10))

        frame = tk.Frame(self.window, bg='#FFFFFF')
        frame.pack(pady=10)

        tk.Label(frame, text="Логин:", font=('Calibri', 12), bg='#FFFFFF').grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.login_entry = tk.Entry(frame, width=25, font=('Calibri', 12))
        self.login_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame, text="Пароль:", font=('Calibri', 12), bg='#FFFFFF').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.password_entry = tk.Entry(frame, width=25, font=('Calibri', 12), show='*')
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(self.window, bg='#FFFFFF')
        btn_frame.pack(pady=15)

        tk.Button(btn_frame, text="Войти", font=('Calibri', 12), bg='#0000FF', fg='white',
                  command=self.login, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Войти как гость", font=('Calibri', 12), bg='#00FFFF',
                  command=self.guest_login, width=15).pack(side=tk.LEFT, padx=5)

        self.window.bind('<Return>', lambda e: self.login())
        self.window.mainloop()

    def login(self):
        login = self.login_entry.get()
        password = self.password_entry.get()
        if not login or not password:
            messagebox.showwarning("Ошибка", "Введите логин и пароль")
            return
        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id, role, full_name FROM users WHERE login = ? AND password = ?', (login, password))
            row = cursor.fetchone()
            if row:
                self.window.destroy()
                MainApp({'id': row[0], 'role': row[1], 'full_name': row[2]})
            else:
                messagebox.showerror("Ошибка", "Неверный логин или пароль")

    def guest_login(self):
        self.window.destroy()
        MainApp({'id': 0, 'role': 'Гость', 'full_name': 'Гость'})


class MainApp:
    def __init__(self, user):
        self.user = user
        self.db = Database()
        self.edit_window_open = False
        self.selected_article = None

        self.window = tk.Tk()
        self.window.title("Учет товаров")
        self.window.geometry("1200x700")
        self.window.configure(bg='#FFFFFF')

        header = tk.Frame(self.window, bg='#00FFFF', height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        try:
            if os.path.exists("assets/icon.png"):
                img = Image.open("assets/icon.png")
                img = img.resize((120, 50), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                tk.Label(header, image=self.logo_img, bg='#00FFFF').pack(side=tk.LEFT, padx=10, pady=5)
        except:
            pass

        tk.Label(header, text=f"Пользователь: {user['full_name']} ({user['role']})",
                 font=('Calibri', 12), bg='#00FFFF').pack(side=tk.RIGHT, padx=20, pady=10)

        tk.Button(header, text="Выход", font=('Calibri', 10), bg='#0000FF', fg='white',
                  command=self.logout).pack(side=tk.RIGHT, padx=10, pady=5)

        self.toolbar = tk.Frame(self.window, bg='#FFFFFF')
        self.toolbar.pack(fill=tk.X, padx=10, pady=5)
        if user['role'] in ['Менеджер', 'Администратор']:
            self.create_toolbar()

        self.canvas_frame = tk.Frame(self.window, bg='#FFFFFF')
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.canvas = tk.Canvas(self.canvas_frame, bg='#FFFFFF')
        self.scrollbar = tk.Scrollbar(self.canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='#FFFFFF')

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.scrollable_frame.bind("<Configure>", self.on_frame_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        if user['role'] == 'Администратор':
            self.create_admin_buttons()

        if user['role'] in ['Менеджер', 'Администратор']:
            tk.Button(self.window, text="Заказы", font=('Calibri', 12), bg='#0000FF', fg='white',
                      command=self.show_orders).pack(side=tk.BOTTOM, padx=10, pady=10)

        self.load_products()
        self.window.mainloop()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def create_toolbar(self):
        tk.Label(self.toolbar, text="Поиск:", font=('Calibri', 10), bg='#FFFFFF').pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self.load_products())
        tk.Entry(self.toolbar, textvariable=self.search_var, width=30).pack(side=tk.LEFT, padx=5)

        tk.Label(self.toolbar, text="Сортировка:", font=('Calibri', 10), bg='#FFFFFF').pack(side=tk.LEFT, padx=20)
        self.sort_var = tk.StringVar(value="Без сортировки")
        sort_menu = ttk.Combobox(self.toolbar, textvariable=self.sort_var,
                                 values=["Без сортировки", "Цена ↑", "Цена ↓", "Остаток ↑", "Остаток ↓"], width=20)
        sort_menu.pack(side=tk.LEFT, padx=5)
        sort_menu.bind('<<ComboboxSelected>>', lambda e: self.load_products())

        tk.Label(self.toolbar, text="Фильтр:", font=('Calibri', 10), bg='#FFFFFF').pack(side=tk.LEFT, padx=20)
        self.filter_var = tk.StringVar(value="Все диапазоны")
        filter_menu = ttk.Combobox(self.toolbar, textvariable=self.filter_var,
                                   values=["Все диапазоны", "0-10.99%", "11-14.99%", "15% и более"], width=15)
        filter_menu.pack(side=tk.LEFT, padx=5)
        filter_menu.bind('<<ComboboxSelected>>', lambda e: self.load_products())

    def create_admin_buttons(self):
        btn_frame = tk.Frame(self.window, bg='#FFFFFF')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(btn_frame, text="Добавить товар", font=('Calibri', 11), bg='#0000FF', fg='white',
                  command=self.add_product).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Редактировать", font=('Calibri', 11), bg='#00FFFF',
                  command=self.open_edit_dialog).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Удалить товар", font=('Calibri', 11), bg='#FF0000', fg='white',
                  command=self.open_delete_dialog).pack(side=tk.LEFT, padx=5)

    def load_products(self):
        self.selected_article = None
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            query = '''
                SELECT p.article, p.name, c.name, m.name, s.name, p.price, p.discount, p.stock, p.unit, p.description, p.photo_path
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE 1=1
            '''
            params = []

            if self.user['role'] in ['Менеджер', 'Администратор']:
                search = self.search_var.get().strip()
                if search:
                    query += ' AND (p.name LIKE ? OR p.article LIKE ? OR c.name LIKE ? OR m.name LIKE ? OR s.name LIKE ?)'
                    params.extend([f'%{search}%'] * 5)

                filter_val = self.filter_var.get()
                if filter_val == '0-10.99%':
                    query += ' AND p.discount >= 0 AND p.discount <= 10.99'
                elif filter_val == '11-14.99%':
                    query += ' AND p.discount >= 11 AND p.discount <= 14.99'
                elif filter_val == '15% и более':
                    query += ' AND p.discount >= 15'

                sort = self.sort_var.get()
                if sort == 'Цена ↑':
                    query += ' ORDER BY p.price ASC'
                elif sort == 'Цена ↓':
                    query += ' ORDER BY p.price DESC'
                elif sort == 'Остаток ↑':
                    query += ' ORDER BY p.stock ASC'
                elif sort == 'Остаток ↓':
                    query += ' ORDER BY p.stock DESC'

            cursor.execute(query, params)
            products = cursor.fetchall()

            for p in products:
                self.create_product_card(p)

    def create_product_card(self, product_data):
        article, name, category, manufacturer, supplier, price, discount, stock, unit, description, photo_path = product_data

        card = tk.Frame(self.scrollable_frame, bg='#FFFFFF', relief=tk.GROOVE, bd=2, padx=10, pady=10)
        card.pack(fill=tk.X, pady=5, ipady=5)

        def select_card(event=None):
            self.selected_article = article
            for child in self.scrollable_frame.winfo_children():
                try:
                    child.configure(relief=tk.GROOVE, bd=2, highlightthickness=0)
                except:
                    pass
            card.configure(relief=tk.SOLID, bd=3, highlightbackground="#0000FF", highlightthickness=2)

        def bind_recursive(widget):
            widget.bind('<Button-1>', select_card)
            for child in widget.winfo_children():
                bind_recursive(child)

        bind_recursive(card)

        photo_frame = tk.Frame(card, bg='#FFFFFF')
        photo_frame.pack(side=tk.LEFT, padx=10, pady=5)

        photo_label = tk.Label(photo_frame, bg='#FFFFFF', width=150, height=150)
        photo_label.pack()

        if photo_path and os.path.exists(os.path.join('images', photo_path)):
            try:
                img = Image.open(os.path.join('images', photo_path))
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                photo_img = ImageTk.PhotoImage(img)
                photo_label.config(image=photo_img)
                photo_label.image = photo_img
            except:
                pass

        info_frame = tk.Frame(card, bg='#FFFFFF')
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        header_frame = tk.Frame(info_frame, bg='#FFFFFF')
        header_frame.pack(fill=tk.X)

        tk.Label(header_frame, text=f"Категория: {category or '—'}",
                 font=('Calibri', 10, 'bold'), bg='#FFFFFF').pack(side=tk.LEFT, padx=5)
        tk.Label(header_frame, text=f"|  Наименование: {name}",
                 font=('Calibri', 10, 'bold'), bg='#FFFFFF').pack(side=tk.LEFT, padx=5)

        tk.Label(info_frame, text=f"Описание товара: {description or '—'}",
                 font=('Calibri', 10), bg='#FFFFFF', wraplength=400, justify=tk.LEFT).pack(anchor=tk.W, padx=5, pady=2)

        tk.Label(info_frame, text=f"Производитель: {manufacturer or '—'}",
                 font=('Calibri', 10), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        tk.Label(info_frame, text=f"Поставщик: {supplier or '—'}",
                 font=('Calibri', 10), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        price_frame = tk.Frame(info_frame, bg='#FFFFFF')
        price_frame.pack(anchor=tk.W, padx=5, pady=2)

        final_price, crossed = get_product_display_price(price, discount)
        if crossed:
            tk.Label(price_frame, text=f"Цена: {price} руб.",
                     font=('Calibri', 10), fg='red', bg='#FFFFFF').pack(side=tk.LEFT)
            tk.Label(price_frame, text=f" → {final_price} руб.",
                     font=('Calibri', 10), fg='black', bg='#FFFFFF').pack(side=tk.LEFT)
        else:
            tk.Label(price_frame, text=f"Цена: {price} руб.",
                     font=('Calibri', 10), bg='#FFFFFF').pack(side=tk.LEFT)

        tk.Label(info_frame, text=f"Единица измерения: {unit or '—'}",
                 font=('Calibri', 10), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        tk.Label(info_frame, text=f"Кол-во на складе: {stock}",
                 font=('Calibri', 10), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        discount_frame = tk.Frame(card, bg='#FFFFFF')
        discount_frame.pack(side=tk.RIGHT, padx=10, pady=5, ipadx=10)

        tk.Label(discount_frame, text="Действующая скидка",
                 font=('Calibri', 10, 'bold'), bg='#FFFFFF').pack()
        tk.Label(discount_frame, text=f"{discount}%",
                 font=('Calibri', 14, 'bold'), fg='#0000FF', bg='#FFFFFF').pack()

        bg_color = get_row_bg_color(discount, stock)
        if bg_color != 'white':
            discount_frame.configure(bg=bg_color)
            for child in discount_frame.winfo_children():
                child.configure(bg=bg_color)

        if self.user['role'] == 'Администратор':
            def edit_card(e=None):
                self.edit_product_by_article(article)
            def bind_double(widget):
                widget.bind('<Double-1>', edit_card)
                for child in widget.winfo_children():
                    bind_double(child)
            bind_double(card)

    def edit_product_by_article(self, article):
        if self.edit_window_open:
            messagebox.showwarning("Ошибка", "Окно редактирования уже открыто")
            return

        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM products WHERE article = ?', (article,))
            product_id = cursor.fetchone()[0]

        self.edit_window_open = True
        ProductForm(self.db, self.load_products, self.close_edit_window, product_id)

    def add_product(self):
        if self.edit_window_open:
            messagebox.showwarning("Ошибка", "Окно редактирования уже открыто")
            return
        ProductForm(self.db, self.load_products, self.close_edit_window)

    def open_edit_dialog(self):
        if not self.selected_article:
            messagebox.showwarning("Нет выбора", "Кликните на карточку товара для выбора")
            return
        self.edit_product_by_article(self.selected_article)

    def open_delete_dialog(self):
        if not self.selected_article:
            messagebox.showwarning("Нет выбора", "Кликните на карточку товара для выбора")
            return

        article = self.selected_article

        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM order_items oi JOIN products p ON oi.product_id = p.id WHERE p.article = ?', (article,))
            if cursor.fetchone()[0] > 0:
                messagebox.showerror("Ошибка", "Товар присутствует в заказах. Удалить нельзя.")
                return

        if messagebox.askyesno("Подтверждение", f"Удалить товар {article}?"):
            with sqlite3.connect('warehouse.db') as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT photo_path FROM products WHERE article = ?', (article,))
                photo = cursor.fetchone()
                if photo and photo[0]:
                    photo_path = os.path.join('images', photo[0])
                    if os.path.exists(photo_path):
                        try:
                            os.remove(photo_path)
                        except:
                            pass
                cursor.execute('DELETE FROM products WHERE article = ?', (article,))
                conn.commit()
            self.load_products()
            messagebox.showinfo("Успех", "Товар удален")

    def close_edit_window(self):
        self.edit_window_open = False

    def show_orders(self):
        OrderWindow(self.db, self)

    def logout(self):
        self.window.destroy()
        LoginWindow()


class ProductForm:
    def __init__(self, db, refresh_callback, close_callback, product_id=None):
        self.db = db
        self.refresh = refresh_callback
        self.close_callback = close_callback
        self.product_id = product_id
        self.photo_path = None
        self.new_photo_path = None

        self.window = tk.Toplevel()
        self.window.title("Редактирование товара" if product_id else "Добавление товара")
        self.window.geometry("550x800")
        self.window.configure(bg='#FFFFFF')
        self.window.grab_set()
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self.create_form()
        if product_id:
            self.load_data()

    def on_close(self):
        self.close_callback()
        self.window.destroy()

    def create_form(self):
        row = 0
        fields = [
            ('Артикул:', 'article'),
            ('Наименование:', 'name'),
            ('Единица измерения:', 'unit'),
            ('Цена:', 'price'),
            ('Количество на складе:', 'stock'),
            ('Скидка (%):', 'discount'),
        ]

        self.entries = {}
        for label, key in fields:
            tk.Label(self.window, text=label, bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
            entry = tk.Entry(self.window, width=30)
            entry.grid(row=row, column=1, padx=10, pady=5)
            self.entries[key] = entry
            row += 1

        for label, table, var_name in [
            ('Категория:', 'categories', 'category'),
            ('Производитель:', 'manufacturers', 'manufacturer'),
            ('Поставщик:', 'suppliers', 'supplier')
        ]:
            tk.Label(self.window, text=label, bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
            var = tk.StringVar()
            setattr(self, f'{var_name}_var', var)
            combo = ttk.Combobox(self.window, textvariable=var, width=27)
            combo.grid(row=row, column=1, padx=10, pady=5)
            with sqlite3.connect('warehouse.db') as conn:
                cursor = conn.cursor()
                cursor.execute(f'SELECT name FROM {table}')
                combo['values'] = [row[0] for row in cursor.fetchall()]
            setattr(self, f'{var_name}_combo', combo)
            row += 1

        tk.Label(self.window, text="Описание:", bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
        self.description_text = tk.Text(self.window, width=30, height=4)
        self.description_text.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        tk.Button(self.window, text="Загрузить фото", font=('Calibri', 11), bg='#00FFFF',
                  command=self.load_photo).grid(row=row, column=0, columnspan=2, pady=5)
        row += 1

        tk.Button(self.window, text="Сохранить", font=('Calibri', 12), bg='#0000FF', fg='white',
                  command=self.save).grid(row=row, column=0, columnspan=2, pady=20)

        if self.product_id:
            self.entries['article'].config(state='readonly')
            with sqlite3.connect('warehouse.db') as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT photo_path FROM products WHERE id = ?', (self.product_id,))
                row = cursor.fetchone()
                if row and row[0]:
                    self.photo_path = row[0]
                    self.new_photo_path = self.photo_path

    def load_photo(self):
        file_path = filedialog.askopenfilename(
            title="Выберите фото",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        if not file_path:
            return

        try:
            img = Image.open(file_path)
            img = img.resize((300, 200), Image.Resampling.LANCZOS)

            os.makedirs('images', exist_ok=True)
            filename = os.path.basename(file_path)
            save_path = os.path.join('images', filename)

            if os.path.exists(save_path):
                name, ext = os.path.splitext(filename)
                counter = 1
                while os.path.exists(os.path.join('images', f'{name}_{counter}{ext}')):
                    counter += 1
                filename = f'{name}_{counter}{ext}'
                save_path = os.path.join('images', filename)

            img.save(save_path)
            self.new_photo_path = filename
            messagebox.showinfo("Успех", f"Фото загружено как {filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить фото: {e}")

    def load_data(self):
        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT p.article, p.name, p.unit, p.price, p.stock, p.discount,
                       c.name, m.name, s.name, p.description
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.id = ?
            ''', (self.product_id,))
            row = cursor.fetchone()
            if row:
                self.entries['article'].insert(0, row[0])
                self.entries['name'].insert(0, row[1])
                self.entries['unit'].insert(0, row[2])
                self.entries['price'].insert(0, row[3])
                self.entries['stock'].insert(0, row[4])
                self.entries['discount'].insert(0, row[5])
                self.category_var.set(row[6] or '')
                self.manufacturer_var.set(row[7] or '')
                self.supplier_var.set(row[8] or '')
                self.description_text.insert('1.0', row[9] or '')

    def save(self):
        try:
            article = self.entries['article'].get().strip()
            name = self.entries['name'].get().strip()
            unit = self.entries['unit'].get().strip()
            price = float(self.entries['price'].get())
            stock = int(self.entries['stock'].get())
            discount = float(self.entries['discount'].get() or 0)

            if price < 0 or stock < 0 or discount < 0 or discount > 100:
                raise ValueError("Цена, остаток и скидка не могут быть отрицательными. Скидка не может превышать 100%.")

            with sqlite3.connect('warehouse.db') as conn:
                cursor = conn.cursor()

                ids = {}
                for table, var_name in [('categories', 'category'), ('manufacturers', 'manufacturer'), ('suppliers', 'supplier')]:
                    name_val = getattr(self, f'{var_name}_var').get()
                    cursor.execute(f'SELECT id FROM {table} WHERE name = ?', (name_val,))
                    res = cursor.fetchone()
                    if not res:
                        cursor.execute(f'INSERT INTO {table} (name) VALUES (?)', (name_val,))
                        ids[var_name] = cursor.lastrowid
                    else:
                        ids[var_name] = res[0]

                if self.new_photo_path and self.photo_path and self.photo_path != self.new_photo_path:
                    old_path = os.path.join('images', self.photo_path)
                    if os.path.exists(old_path):
                        try:
                            os.remove(old_path)
                        except:
                            pass

                if self.product_id:
                    cursor.execute('''
                        UPDATE products SET article=?, name=?, unit=?, price=?, stock=?, discount=?,
                        category_id=?, manufacturer_id=?, supplier_id=?, description=?, photo_path=?
                        WHERE id=?
                    ''', (article, name, unit, price, stock, discount, ids['category'],
                          ids['manufacturer'], ids['supplier'],
                          self.description_text.get('1.0', tk.END).strip(),
                          self.new_photo_path or self.photo_path, self.product_id))
                else:
                    cursor.execute('''
                        INSERT INTO products (article, name, unit, price, stock, discount, category_id, manufacturer_id, supplier_id, description, photo_path)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (article, name, unit, price, stock, discount, ids['category'],
                          ids['manufacturer'], ids['supplier'],
                          self.description_text.get('1.0', tk.END).strip(),
                          self.new_photo_path))
                conn.commit()

            self.refresh()
            self.close_callback()
            self.window.destroy()
            messagebox.showinfo("Успех", "Товар сохранен")
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при сохранении: {e}")


class OrderWindow:
    def __init__(self, db, parent_app):
        self.db = db
        self.parent_app = parent_app
        self.selected_order_id = None
        self.edit_window_open = False

        self.window = tk.Toplevel()
        self.window.title("Управление заказами")
        self.window.geometry("1200x800")
        self.window.configure(bg='#FFFFFF')
        self.window.grab_set()

        header = tk.Frame(self.window, bg='#00FFFF', height=40)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text="Список заказов", font=('Calibri', 18, 'bold'), bg='#00FFFF').pack(pady=5)

        btn_frame = tk.Frame(self.window, bg='#FFFFFF')
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        if parent_app.user['role'] == 'Администратор':
            tk.Button(btn_frame, text="Добавить заказ", font=('Calibri', 11), bg='#0000FF', fg='white',
                      command=self.add_order).pack(side=tk.LEFT, padx=5)
            tk.Button(btn_frame, text="Редактировать", font=('Calibri', 11), bg='#00FFFF',
                      command=self.open_edit_dialog).pack(side=tk.LEFT, padx=5)
            tk.Button(btn_frame, text="Удалить заказ", font=('Calibri', 11), bg='#FF0000', fg='white',
                      command=self.open_delete_dialog).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="Назад", font=('Calibri', 12), bg='#0000FF', fg='white',
                  command=self.window.destroy).pack(side=tk.RIGHT, padx=5)

        self.canvas_frame = tk.Frame(self.window, bg='#FFFFFF')
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.canvas = tk.Canvas(self.canvas_frame, bg='#FFFFFF')
        self.scrollbar = tk.Scrollbar(self.canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='#FFFFFF')

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.scrollable_frame.bind("<Configure>", self.on_frame_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.load_orders()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def create_order_card(self, order_data):
        order_id, order_article, order_date, delivery_date, address, user, status, pickup_code = order_data

        card = tk.Frame(self.scrollable_frame, bg='#FFFFFF', relief=tk.GROOVE, bd=2, padx=10, pady=10)
        card.pack(fill=tk.X, pady=5, ipady=5)

        def select_card(event=None):
            self.selected_order_id = order_id
            for child in self.scrollable_frame.winfo_children():
                try:
                    child.configure(relief=tk.GROOVE, bd=2, highlightthickness=0)
                except:
                    pass
            card.configure(relief=tk.SOLID, bd=3, highlightbackground="#0000FF", highlightthickness=2)

        def bind_recursive(widget):
            widget.bind('<Button-1>', select_card)
            for child in widget.winfo_children():
                bind_recursive(child)

        bind_recursive(card)

        left_frame = tk.Frame(card, bg='#FFFFFF')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        tk.Label(left_frame, text=f"Артикул: {order_article}",
                 font=('Calibri', 11, 'bold'), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        tk.Label(left_frame, text=f"Статус: {status}",
                 font=('Calibri', 10), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        tk.Label(left_frame, text=f"Адрес ПВЗ: {address}",
                 font=('Calibri', 10), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        tk.Label(left_frame, text=f"Дата заказа: {order_date}",
                 font=('Calibri', 10), bg='#FFFFFF').pack(anchor=tk.W, padx=5, pady=2)

        right_frame = tk.Frame(card, bg='#FFFFFF', width=200)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=5)
        right_frame.pack_propagate(False)

        if status == 'Новый':
            status_color = '#008080'
            status_bg = '#E0F7FA'
        else:
            status_color = '#006400'
            status_bg = '#E8F5E9'

        status_frame = tk.Frame(right_frame, bg=status_bg, relief=tk.GROOVE, bd=2)
        status_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        tk.Label(status_frame, text="СТАТУС",
                 font=('Calibri', 10, 'bold'), bg=status_bg).pack(anchor=tk.CENTER, pady=(5, 0))
        tk.Label(status_frame, text=status,
                 font=('Calibri', 16, 'bold'), fg=status_color, bg=status_bg).pack(anchor=tk.CENTER, pady=(0, 5))

        if self.parent_app.user['role'] == 'Администратор':
            def edit_card(e=None):
                self.edit_order_by_id(order_id)
            def bind_double(widget):
                widget.bind('<Double-1>', edit_card)
                for child in widget.winfo_children():
                    bind_double(child)
            bind_double(card)

    def edit_order_by_id(self, order_id):
        if self.edit_window_open:
            messagebox.showwarning("Ошибка", "Окно редактирования уже открыто")
            return

        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM orders WHERE id = ?', (order_id,))
            order_id = cursor.fetchone()[0]

        self.edit_window_open = True
        OrderForm(self.db, self.load_orders, self.close_edit_window, order_id)

    def close_edit_window(self):
        self.edit_window_open = False

    def load_orders(self):
        self.selected_order_id = None
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT o.id, o.order_article, o.order_date, o.delivery_date, p.address, u.full_name, o.status, o.pickup_code
                FROM orders o
                JOIN pickup_points p ON o.pickup_point_id = p.id
                JOIN users u ON o.user_id = u.id
                ORDER BY o.id
            ''')
            for row in cursor.fetchall():
                self.create_order_card(row)

    def open_edit_dialog(self):
        if not self.selected_order_id:
            messagebox.showwarning("Нет выбора", "Кликните на карточку заказа для выбора")
            return
        self.edit_order_by_id(self.selected_order_id)

    def open_delete_dialog(self):
        if not self.selected_order_id:
            messagebox.showwarning("Нет выбора", "Кликните на карточку заказа для выбора")
            return

        order_id = self.selected_order_id

        if messagebox.askyesno("Подтверждение", "Удалить заказ? Это действие необратимо."):
            with sqlite3.connect('warehouse.db') as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM order_items WHERE order_id = ?', (order_id,))
                cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))
                conn.commit()
            self.load_orders()
            messagebox.showinfo("Успех", "Заказ удален")

    def add_order(self):
        if self.edit_window_open:
            messagebox.showwarning("Ошибка", "Окно редактирования уже открыто")
            return
        self.edit_window_open = True
        OrderForm(self.db, self.load_orders, self.close_edit_window)


class OrderForm:
    def __init__(self, db, refresh_callback, close_callback, order_id=None):
        self.db = db
        self.refresh = refresh_callback
        self.close_callback = close_callback
        self.order_id = order_id

        self.window = tk.Toplevel()
        self.window.title("Редактирование заказа" if order_id else "Добавление заказа")
        self.window.geometry("500x500")
        self.window.configure(bg='#FFFFFF')
        self.window.grab_set()
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self.create_form()
        if order_id:
            self.load_data()

    def on_close(self):
        self.close_callback()
        self.window.destroy()

    def create_form(self):
        row = 0
        fields = [
            ('Артикул заказа:', 'order_article'),
            ('Код получения:', 'pickup_code'),
        ]

        self.entries = {}
        for label, key in fields:
            tk.Label(self.window, text=label, bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
            entry = tk.Entry(self.window, width=30)
            entry.grid(row=row, column=1, padx=10, pady=5)
            self.entries[key] = entry
            row += 1

        tk.Label(self.window, text="Статус:", bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
        self.status_var = tk.StringVar()
        self.status_combo = ttk.Combobox(self.window, textvariable=self.status_var, width=27)
        self.status_combo['values'] = ['Новый', 'Завершен']
        self.status_combo.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        tk.Label(self.window, text="Дата заказа (ГГГГ-ММ-ДД):", bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
        self.order_date_entry = tk.Entry(self.window, width=30)
        self.order_date_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        tk.Label(self.window, text="Дата доставки (ГГГГ-ММ-ДД):", bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
        self.delivery_date_entry = tk.Entry(self.window, width=30)
        self.delivery_date_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        tk.Label(self.window, text="Адрес выдачи:", bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
        self.address_var = tk.StringVar()
        self.address_combo = ttk.Combobox(self.window, textvariable=self.address_var, width=27)
        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT address FROM pickup_points')
            self.address_combo['values'] = [row[0] for row in cursor.fetchall()]
        self.address_combo.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        tk.Label(self.window, text="Клиент:", bg='#FFFFFF').grid(row=row, column=0, padx=10, pady=5, sticky='e')
        self.user_var = tk.StringVar()
        self.user_combo = ttk.Combobox(self.window, textvariable=self.user_var, width=27)
        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT full_name FROM users WHERE role = 'Авторизированный клиент'")
            self.user_combo['values'] = [row[0] for row in cursor.fetchall()]
        self.user_combo.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        tk.Button(self.window, text="Сохранить", font=('Calibri', 12), bg='#0000FF', fg='white',
                  command=self.save).grid(row=row, column=0, columnspan=2, pady=20)

    def load_data(self):
        with sqlite3.connect('warehouse.db') as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT o.order_article, o.pickup_code, o.status, o.order_date, o.delivery_date,
                       p.address, u.full_name
                FROM orders o
                JOIN pickup_points p ON o.pickup_point_id = p.id
                JOIN users u ON o.user_id = u.id
                WHERE o.id = ?
            ''', (self.order_id,))
            row = cursor.fetchone()
            if row:
                self.entries['order_article'].insert(0, row[0])
                self.entries['pickup_code'].insert(0, row[1])
                self.status_var.set(row[2])
                self.order_date_entry.insert(0, row[3].split(' ')[0] if row[3] else '')
                self.delivery_date_entry.insert(0, row[4].split(' ')[0] if row[4] else '')
                self.address_var.set(row[5])
                self.user_var.set(row[6])

    def save(self):
        try:
            order_article = self.entries['order_article'].get().strip()
            pickup_code = self.entries['pickup_code'].get().strip()
            status = self.status_var.get()
            order_date = self.order_date_entry.get().strip()
            delivery_date = self.delivery_date_entry.get().strip()
            address = self.address_var.get()
            user_name = self.user_var.get()

            if not all([order_article, pickup_code, status, order_date, address, user_name]):
                messagebox.showerror("Ошибка", "Заполните все поля")
                return

            with sqlite3.connect('warehouse.db') as conn:
                cursor = conn.cursor()
                pickup_id = cursor.execute('SELECT id FROM pickup_points WHERE address = ?', (address,)).fetchone()[0]
                user_id = cursor.execute('SELECT id FROM users WHERE full_name = ?', (user_name,)).fetchone()[0]

                if self.order_id:
                    cursor.execute('''
                        UPDATE orders SET order_article=?, pickup_code=?, status=?, order_date=?,
                        delivery_date=?, pickup_point_id=?, user_id=? WHERE id=?
                    ''', (order_article, pickup_code, status, order_date, delivery_date, pickup_id, user_id, self.order_id))
                else:
                    cursor.execute('''
                        INSERT INTO orders (order_article, pickup_code, status, order_date, delivery_date, pickup_point_id, user_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (order_article, pickup_code, status, order_date, delivery_date, pickup_id, user_id))
                conn.commit()

            self.refresh()
            self.close_callback()
            self.window.destroy()
            messagebox.showinfo("Успех", "Заказ сохранен")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {e}")


if __name__ == "__main__":
    if not os.path.exists('warehouse.db'):
        db = Database()
    app = LoginWindow()