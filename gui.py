import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import db

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Учёт питания и расходов")
        self.root.geometry("1000x700")

        menubar = tk.Menu(root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Обновить", command=self.refresh_all)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)
        root.config(menu=menubar)

        db.init_db()

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True)

        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="Продукты")
        self.create_products_tab()

        self.recipes_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.recipes_frame, text="Рецепты")
        self.create_recipes_tab()

        self.plan_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.plan_frame, text="Планирование")
        self.create_plan_tab()

        self.stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.stats_frame, text="Статистика")
        self.create_stats_tab()

    def create_products_tab(self):
        form_frame = ttk.LabelFrame(self.products_frame, text="Добавить продукт")
        form_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(form_frame, text="Название:").grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.prod_name = ttk.Entry(form_frame)
        self.prod_name.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(form_frame, text="Цена за ед.:").grid(row=0, column=2, padx=5, pady=2, sticky='w')
        self.prod_price = ttk.Entry(form_frame)
        self.prod_price.grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(form_frame, text="Ед. изм.:").grid(row=0, column=4, padx=5, pady=2, sticky='w')
        self.prod_unit = ttk.Combobox(form_frame, values=['г', 'шт', 'мл'], width=5)
        self.prod_unit.grid(row=0, column=5, padx=5, pady=2)
        self.prod_unit.set('г')

        ttk.Label(form_frame, text="Ккал:").grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.prod_cal = ttk.Entry(form_frame, width=8)
        self.prod_cal.grid(row=1, column=1, padx=5, pady=2, sticky='w')

        ttk.Label(form_frame, text="Белки:").grid(row=1, column=2, padx=5, pady=2, sticky='w')
        self.prod_prot = ttk.Entry(form_frame, width=8)
        self.prod_prot.grid(row=1, column=3, padx=5, pady=2, sticky='w')

        ttk.Label(form_frame, text="Жиры:").grid(row=1, column=4, padx=5, pady=2, sticky='w')
        self.prod_fat = ttk.Entry(form_frame, width=8)
        self.prod_fat.grid(row=1, column=5, padx=5, pady=2, sticky='w')

        ttk.Label(form_frame, text="Углеводы:").grid(row=1, column=6, padx=5, pady=2, sticky='w')
        self.prod_carb = ttk.Entry(form_frame, width=8)
        self.prod_carb.grid(row=1, column=7, padx=5, pady=2, sticky='w')

        ttk.Label(form_frame, text="Вес упаковки (г/шт):").grid(row=2, column=0, padx=5, pady=2, sticky='w')
        self.prod_weight = ttk.Entry(form_frame, width=10)
        self.prod_weight.grid(row=2, column=1, padx=5, pady=2, sticky='w')

        hint = "Для 'г' КБЖУ вводится на 100 г\nДля 'шт', 'мл' – на 1 единицу"
        ttk.Label(form_frame, text=hint, foreground='gray').grid(row=2, column=2, columnspan=6, padx=5, pady=2, sticky='w')

        ttk.Button(form_frame, text="Добавить продукт", command=self.add_product).grid(row=3, column=0, columnspan=8, pady=10)

        tree_frame = ttk.Frame(self.products_frame)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('id', 'name', 'price', 'unit', 'calories', 'proteins', 'fats', 'carbs', 'weight')
        self.prod_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        self.prod_tree.heading('id', text='ID')
        self.prod_tree.heading('name', text='Название')
        self.prod_tree.heading('price', text='Цена')
        self.prod_tree.heading('unit', text='Ед.')
        self.prod_tree.heading('calories', text='Ккал')
        self.prod_tree.heading('proteins', text='Белки')
        self.prod_tree.heading('fats', text='Жиры')
        self.prod_tree.heading('carbs', text='Углеводы')
        self.prod_tree.heading('weight', text='Вес упаковки')
        self.prod_tree.column('id', width=40)
        self.prod_tree.column('name', width=120)
        self.prod_tree.column('price', width=60)
        self.prod_tree.column('unit', width=40)
        self.prod_tree.column('calories', width=60)
        self.prod_tree.column('proteins', width=60)
        self.prod_tree.column('fats', width=60)
        self.prod_tree.column('carbs', width=60)
        self.prod_tree.column('weight', width=70)
        self.prod_tree.pack(side='left', fill='both', expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.prod_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.prod_tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(self.products_frame)
        btn_frame.pack(fill='x', padx=10, pady=5)
        ttk.Button(btn_frame, text="Удалить выбранный продукт", command=self.delete_product).pack(side='left')

        self.refresh_products()

    def add_product(self):
        name = self.prod_name.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите название продукта")
            return
        try:
            price = float(self.prod_price.get().replace(',', '.'))
            cal = float(self.prod_cal.get().replace(',', '.')) if self.prod_cal.get() else 0.0
            prot = float(self.prod_prot.get().replace(',', '.')) if self.prod_prot.get() else 0.0
            fat = float(self.prod_fat.get().replace(',', '.')) if self.prod_fat.get() else 0.0
            carb = float(self.prod_carb.get().replace(',', '.')) if self.prod_carb.get() else 0.0
            unit = self.prod_unit.get()
            weight = self.prod_weight.get().strip()
            weight = float(weight.replace(',', '.')) if weight else None
        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте числовые поля (используйте точку как разделитель)")
            return

        db.add_product(name, price, cal, prot, fat, carb, unit, weight)
        self.refresh_products()
        self.load_products_combobox()
        self.prod_name.delete(0, tk.END)
        self.prod_price.delete(0, tk.END)
        self.prod_cal.delete(0, tk.END)
        self.prod_prot.delete(0, tk.END)
        self.prod_fat.delete(0, tk.END)
        self.prod_carb.delete(0, tk.END)
        self.prod_weight.delete(0, tk.END)

    def refresh_products(self):
        for row in self.prod_tree.get_children():
            self.prod_tree.delete(row)
        df = db.get_all_products()
        for _, row in df.iterrows():
            values = list(row)
            for i in [2, 4, 5, 6, 7, 8]:
                if i < len(values) and values[i] is not None:
                    values[i] = round(values[i], 2)
            self.prod_tree.insert('', 'end', values=values)

    def delete_product(self):
        selected = self.prod_tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите продукт для удаления")
            return
        item = self.prod_tree.item(selected[0])
        product_id = item['values'][0]
        product_name = item['values'][1]

        if not messagebox.askyesno("Подтверждение", f"Удалить продукт '{product_name}'?\nОн также будет удалён из всех рецептов."):
            return

        if db.delete_product(product_id):
            messagebox.showinfo("Успех", f"Продукт '{product_name}' удалён")
            self.refresh_products()
            self.load_products_combobox()
        else:
            messagebox.showerror("Ошибка", "Не удалось удалить продукт")

    def create_recipes_tab(self):
        main_frame = ttk.Frame(self.recipes_frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)

        left_frame = ttk.LabelFrame(main_frame, text="Новый рецепт")
        left_frame.pack(side='left', fill='both', expand=True, padx=5)

        ttk.Label(left_frame, text="Название:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.recipe_name = ttk.Entry(left_frame, width=30)
        self.recipe_name.grid(row=0, column=1, padx=5, pady=2, columnspan=2)

        ttk.Label(left_frame, text="Описание:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.recipe_desc = ttk.Entry(left_frame, width=30)
        self.recipe_desc.grid(row=1, column=1, padx=5, pady=2, columnspan=2)

        ttk.Label(left_frame, text="Порций:").grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.recipe_servings = ttk.Entry(left_frame, width=10)
        self.recipe_servings.grid(row=2, column=1, sticky='w', padx=5, pady=2)
        self.recipe_servings.insert(0, "1")

        ingred_frame = ttk.LabelFrame(left_frame, text="Ингредиенты")
        ingred_frame.grid(row=3, column=0, columnspan=3, sticky='ew', padx=5, pady=5)

        ttk.Label(ingred_frame, text="Продукт:").grid(row=0, column=0, padx=5, pady=2)
        self.ingred_product = ttk.Combobox(ingred_frame, width=25)
        self.ingred_product.grid(row=0, column=1, padx=5, pady=2)
        self.load_products_combobox()

        ttk.Label(ingred_frame, text="Количество:").grid(row=0, column=2, padx=5, pady=2)
        self.ingred_quantity = ttk.Entry(ingred_frame, width=10)
        self.ingred_quantity.grid(row=0, column=3, padx=5, pady=2)

        self.use_pack_var = tk.BooleanVar()
        self.use_pack_check = ttk.Checkbutton(ingred_frame, text="в пачках", variable=self.use_pack_var)
        self.use_pack_check.grid(row=0, column=4, padx=5, pady=2)

        ttk.Button(ingred_frame, text="Добавить ингредиент", command=self.add_ingredient).grid(row=0, column=5, padx=5)

        self.ingred_list = ttk.Treeview(ingred_frame, columns=('product', 'quantity_display'), show='headings', height=5)
        self.ingred_list.heading('product', text='Продукт')
        self.ingred_list.heading('quantity_display', text='Количество (в единицах продукта)')
        self.ingred_list.column('product', width=200)
        self.ingred_list.column('quantity_display', width=150)
        self.ingred_list.grid(row=1, column=0, columnspan=6, padx=5, pady=5, sticky='ew')

        ttk.Button(ingred_frame, text="Удалить выбранный", command=self.remove_ingredient).grid(row=2, column=0, columnspan=6, pady=2)

        ttk.Button(left_frame, text="Сохранить рецепт", command=self.save_recipe).grid(row=4, column=0, columnspan=3, pady=10)

        right_frame = ttk.LabelFrame(main_frame, text="Существующие рецепты")
        right_frame.pack(side='right', fill='both', expand=True, padx=5)

        self.recipes_tree = ttk.Treeview(right_frame, columns=('id', 'name', 'servings'), show='headings')
        self.recipes_tree.heading('id', text='ID')
        self.recipes_tree.heading('name', text='Название')
        self.recipes_tree.heading('servings', text='Порций')
        self.recipes_tree.column('id', width=40)
        self.recipes_tree.column('name', width=150)
        self.recipes_tree.column('servings', width=60)
        self.recipes_tree.pack(fill='both', expand=True)

        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="Удалить выбранный рецепт", command=self.delete_recipe).pack()

        info_frame = ttk.LabelFrame(right_frame, text="КБЖУ на порцию")
        info_frame.pack(fill='x', padx=5, pady=5)

        self.kcal_label = ttk.Label(info_frame, text="Калории: --")
        self.kcal_label.pack(anchor='w')
        self.protein_label = ttk.Label(info_frame, text="Белки: --")
        self.protein_label.pack(anchor='w')
        self.fat_label = ttk.Label(info_frame, text="Жиры: --")
        self.fat_label.pack(anchor='w')
        self.carb_label = ttk.Label(info_frame, text="Углеводы: --")
        self.carb_label.pack(anchor='w')

        self.recipes_tree.bind('<<TreeviewSelect>>', self.on_recipe_select)
        self.refresh_recipes_list()

    def load_products_combobox(self):
        products = db.get_all_products()
        self.product_names = dict(zip(products['name'], products['id']))
        self.ingred_product['values'] = list(self.product_names.keys())

    def add_ingredient(self):
        product_name = self.ingred_product.get()
        if not product_name:
            messagebox.showerror("Ошибка", "Выберите продукт")
            return
        try:
            quantity = float(self.ingred_quantity.get().replace(',', '.'))
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное количество")
            return

        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT unit, weight FROM products WHERE name=?", (product_name,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            messagebox.showerror("Ошибка", "Продукт не найден")
            return
        unit, weight = row
        weight = weight if weight else 0

        if self.use_pack_var.get():
            if weight <= 0:
                messagebox.showerror("Ошибка", f"Для продукта '{product_name}' не указан вес упаковки. Сначала укажите вес в карточке продукта.")
                return
            actual_quantity = quantity * weight
            display_text = f"{quantity} пач. → {actual_quantity} {unit}"
        else:
            actual_quantity = quantity
            display_text = f"{actual_quantity} {unit}"

        item_id = self.ingred_list.insert('', 'end', values=(product_name, display_text))
        self.ingred_list.item(item_id, tags=(product_name, actual_quantity))

        self.ingred_product.set('')
        self.ingred_quantity.delete(0, tk.END)
        self.use_pack_var.set(False)

    def remove_ingredient(self):
        selected = self.ingred_list.selection()
        if selected:
            self.ingred_list.delete(selected[0])

    def save_recipe(self):
        name = self.recipe_name.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите название рецепта")
            return
        desc = self.recipe_desc.get().strip()
        try:
            servings = int(self.recipe_servings.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Количество порций должно быть целым числом")
            return

        ingredients = []
        for child in self.ingred_list.get_children():
            tags = self.ingred_list.item(child, 'tags')
            if tags and len(tags) >= 2:
                product_name = tags[0]
                actual_quantity = float(tags[1])
                product_id = self.product_names.get(product_name)
                if product_id:
                    ingredients.append((product_id, actual_quantity))

        if not ingredients:
            messagebox.showerror("Ошибка", "Добавьте хотя бы один ингредиент")
            return

        recipe_id = db.add_recipe(name, desc, servings, ingredients)
        if recipe_id:
            messagebox.showinfo("Успех", f"Рецепт '{name}' сохранён")
            self.recipe_name.delete(0, tk.END)
            self.recipe_desc.delete(0, tk.END)
            self.recipe_servings.delete(0, tk.END)
            self.recipe_servings.insert(0, "1")
            for row in self.ingred_list.get_children():
                self.ingred_list.delete(row)
            self.refresh_recipes_list()
        else:
            messagebox.showerror("Ошибка", "Не удалось сохранить рецепт")

    def refresh_recipes_list(self):
        for row in self.recipes_tree.get_children():
            self.recipes_tree.delete(row)
        recipes = db.get_all_recipes()
        for _, row in recipes.iterrows():
            self.recipes_tree.insert('', 'end', values=(row['id'], row['name'], row['servings_count']))
        self.kcal_label.config(text="Калории: --")
        self.protein_label.config(text="Белки: --")
        self.fat_label.config(text="Жиры: --")
        self.carb_label.config(text="Углеводы: --")

    def on_recipe_select(self, event):
        selected = self.recipes_tree.selection()
        if not selected:
            return
        item = self.recipes_tree.item(selected[0])
        recipe_id = item['values'][0]
        kbju = db.get_recipe_nutrition(recipe_id)
        if kbju:
            self.kcal_label.config(text=f"Калории: {kbju['calories']:.1f}")
            self.protein_label.config(text=f"Белки: {kbju['proteins']:.1f}")
            self.fat_label.config(text=f"Жиры: {kbju['fats']:.1f}")
            self.carb_label.config(text=f"Углеводы: {kbju['carbs']:.1f}")
        else:
            self.kcal_label.config(text="Калории: --")
            self.protein_label.config(text="Белки: --")
            self.fat_label.config(text="Жиры: --")
            self.carb_label.config(text="Углеводы: --")

    def delete_recipe(self):
        selected = self.recipes_tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите рецепт для удаления")
            return
        item = self.recipes_tree.item(selected[0])
        recipe_id = item['values'][0]
        recipe_name = item['values'][1]

        if not messagebox.askyesno("Подтверждение", f"Удалить рецепт '{recipe_name}'?"):
            return

        if db.delete_recipe(recipe_id):
            messagebox.showinfo("Успех", f"Рецепт '{recipe_name}' удалён")
            self.refresh_recipes_list()
        else:
            messagebox.showerror("Ошибка", "Не удалось удалить рецепт")

    def create_plan_tab(self):
        label = ttk.Label(self.plan_frame, text="Раздел в разработке")
        label.pack(pady=20)

    def create_stats_tab(self):
        control_frame = ttk.Frame(self.stats_frame)
        control_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(control_frame, text="Период:").pack(side='left', padx=5)
        self.period_var = tk.StringVar(value='день')
        period_combo = ttk.Combobox(control_frame, textvariable=self.period_var,
                                     values=['день', 'неделя', 'месяц'], state='readonly', width=10)
        period_combo.pack(side='left', padx=5)

        ttk.Label(control_frame, text="Начало (ГГГГ-ММ-ДД):").pack(side='left', padx=5)
        self.start_date = ttk.Entry(control_frame, width=12)
        self.start_date.pack(side='left', padx=5)
        self.start_date.insert(0, datetime.now().strftime('%Y-%m-%d'))

        ttk.Label(control_frame, text="Конец:").pack(side='left', padx=5)
        self.end_date = ttk.Entry(control_frame, width=12)
        self.end_date.pack(side='left', padx=5)
        self.end_date.insert(0, datetime.now().strftime('%Y-%m-%d'))

        ttk.Button(control_frame, text="Показать", command=self.show_stats).pack(side='left', padx=10)

        self.figure = plt.Figure(figsize=(8, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, self.stats_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=5)

        self.stats_tree = ttk.Treeview(self.stats_frame, columns=('date', 'cost'), show='headings')
        self.stats_tree.heading('date', text='Дата/Период')
        self.stats_tree.heading('cost', text='Расходы (руб)')
        self.stats_tree.pack(fill='both', expand=True, padx=10, pady=5)

    def show_stats(self):
        period = self.period_var.get()
        start = self.start_date.get()
        end = self.end_date.get()

        if period == 'день':
            df = db.get_daily_cost(start, end)
            if df.empty:
                messagebox.showinfo("Инфо", "Нет данных за указанный период")
                return
            self.ax.clear()
            dates = pd.to_datetime(df['date'])
            self.ax.plot(dates, df['daily_cost'], marker='o')
            self.ax.set_title('Ежедневные расходы')
            self.ax.set_xlabel('Дата')
            self.ax.set_ylabel('Руб.')
            self.ax.grid(True)
            self.figure.autofmt_xdate()
            self.canvas.draw()

            for row in self.stats_tree.get_children():
                self.stats_tree.delete(row)
            for _, row in df.iterrows():
                self.stats_tree.insert('', 'end', values=(row['date'], f"{row['daily_cost']:.2f}"))
        else:
            messagebox.showinfo("Инфо", f"Статистика за '{period}' ещё не реализована")

    def refresh_all(self):
        self.refresh_products()
        self.refresh_recipes_list()
        self.load_products_combobox()
        messagebox.showinfo("Обновление", "Данные обновлены")

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()