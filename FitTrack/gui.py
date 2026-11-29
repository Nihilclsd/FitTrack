import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import simpledialog
from datetime import datetime
from db import db
from bson.objectid import ObjectId
from logic import WorkoutLogic
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class FitTrackApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FitTrack - Дневник тренировок")
        self.root.geometry("1100x750")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(pady=10, expand=True, fill="both")

        # --- ВКЛАДКА 1: ДОБАВЛЕНИЕ ---
        self.frame_add = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_add, text="Добавить тренировку")
        self.setup_add_tab()

        # --- ВКЛАДКА 2: ИСТОРИЯ ---
        self.frame_history = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_history, text="История")
        self.setup_history_tab()

        # --- ВКЛАДКА 3: ГРАФИКИ ---
        self.frame_charts = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_charts, text="Графики")
        self.setup_charts_tab()

        # АВТОЗАГРУЗКА ИСТОРИИ ПРИ СТАРТЕ
        self.refresh_history()

    # ================= ВКЛАДКА ДОБАВЛЕНИЯ =================
    def setup_add_tab(self):
        header_frame = ttk.LabelFrame(self.frame_add, text="Информация о тренировке")
        header_frame.pack(pady=10, fill="x", padx=20)

        ttk.Label(header_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5, pady=10, sticky="e")
        self.date_entry = ttk.Entry(header_frame, width=15)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=0, column=1, padx=5, pady=10, sticky="w")

        ttk.Label(header_frame, text="Тип тренировки:").grid(row=0, column=2, padx=15, pady=10, sticky="e")
        self.type_combobox = ttk.Combobox(header_frame, values=db.get_workout_types(), width=20)
        self.type_combobox.grid(row=0, column=3, padx=5, pady=10, sticky="w")

        ttk.Label(header_frame, text="Заметки:").grid(row=0, column=4, padx=15, pady=10, sticky="e")
        self.notes_entry = ttk.Entry(header_frame, width=40)
        self.notes_entry.grid(row=0, column=5, padx=5, pady=10, sticky="w")

        ex_frame = ttk.LabelFrame(self.frame_add, text="Добавить упражнение")
        ex_frame.pack(pady=10, fill="x", padx=20)

        ttk.Label(ex_frame, text="Упражнение:").grid(row=0, column=0, padx=5, pady=10)
        self.exercise_combobox = ttk.Combobox(ex_frame, values=db.get_exercise_names(), width=25)
        self.exercise_combobox.grid(row=0, column=1, padx=5, pady=10)

        ttk.Label(ex_frame, text="Вес (кг):").grid(row=0, column=2, padx=5)
        self.weight_entry = ttk.Entry(ex_frame, width=8)
        self.weight_entry.grid(row=0, column=3, padx=5)

        ttk.Label(ex_frame, text="Кол-во подходов:").grid(row=0, column=4, padx=5)
        self.sets_entry = ttk.Entry(ex_frame, width=8)
        self.sets_entry.grid(row=0, column=5, padx=5)

        ttk.Label(ex_frame, text="Повторы:").grid(row=0, column=6, padx=5)
        self.reps_entry = ttk.Entry(ex_frame, width=8)
        self.reps_entry.grid(row=0, column=7, padx=5)

        ttk.Button(ex_frame, text="Добавить в таблицу", command=self.add_set_to_table).grid(row=0, column=8, padx=15)

        table_frame = ttk.Frame(self.frame_add)
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)

        columns = ("exercise", "weight", "sets_count", "reps")
        self.tree_add = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        self.tree_add.heading("exercise", text="Упражнение")
        self.tree_add.heading("weight", text="Вес (кг)")
        self.tree_add.heading("sets_count", text="Подходов")
        self.tree_add.heading("reps", text="Повторов")
        
        self.tree_add.column("exercise", width=300)
        self.tree_add.column("weight", width=100, anchor="center")
        self.tree_add.column("sets_count", width=100, anchor="center")
        self.tree_add.column("reps", width=100, anchor="center")
        self.tree_add.pack(side="left", fill="both", expand=True)
        self.tree_add.bind("<Double-1>", self.edit_set_in_table)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_add.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree_add.configure(yscrollcommand=scrollbar.set)

        bottom_frame = ttk.Frame(self.frame_add)
        bottom_frame.pack(fill="x", padx=20, pady=15)

        ttk.Button(bottom_frame, text="Удалить выбранное", command=self.delete_set_from_table).pack(side="left")
        self.status_label = ttk.Label(bottom_frame, text="", foreground="green")
        self.status_label.pack(side="left", padx=20)
        ttk.Button(bottom_frame, text="СОХРАНИТЬ ВСЮ ТРЕНИРОВКУ", command=self.save_whole_workout).pack(side="right")

    def add_set_to_table(self):
        ex_name = self.exercise_combobox.get().strip()
        weight_str = self.weight_entry.get().strip()
        sets_str = self.sets_entry.get().strip()
        reps_str = self.reps_entry.get().strip()

        is_valid, weight_val, sets_val, reps_val, error = WorkoutLogic.validate_inputs(ex_name, weight_str, sets_str, reps_str)
        if not is_valid:
            messagebox.showerror("Ошибка", error)
            return

        if not WorkoutLogic.check_and_add_exercise(ex_name):
            messagebox.showwarning("Отмена", "Без группы мышц нельзя добавить упражнение.")
            return
        
        self.exercise_combobox['values'] = db.get_exercise_names()

        display_weight = weight_val if weight_val else "Свой вес"
        self.tree_add.insert("", "end", values=(ex_name, display_weight, sets_val, reps_val))

        self.exercise_combobox.set("")
        self.weight_entry.delete(0, tk.END)
        self.sets_entry.delete(0, tk.END)
        self.reps_entry.delete(0, tk.END)
        self.weight_entry.focus()

    def edit_set_in_table(self, event):
        selected = self.tree_add.selection()
        if not selected: return
        
        item_id = selected[0]
        values = self.tree_add.item(item_id)['values']
        
        # Открываем окно редактирования, передавая ему текущие значения и ID строки
        EditSetWindow(self.root, values, item_id, self.update_row_in_table)

    def update_row_in_table(self, item_id, new_values):
        """Обновляет данные в таблице после редактирования"""
        self.tree_add.item(item_id, values=new_values)

    def delete_set_from_table(self):
        selected = self.tree_add.selection()
        if not selected: return
        for item in selected:
            self.tree_add.delete(item)

    def save_whole_workout(self):
        w_type = self.type_combobox.get().strip()
        w_date = self.date_entry.get().strip()
        notes = self.notes_entry.get().strip()

        if not w_type or not w_date:
            messagebox.showwarning("Внимание", "Укажите дату и тип тренировки!")
            return

        all_items = self.tree_add.get_children()
        if not all_items:
            messagebox.showwarning("Внимание", "Добавьте хотя бы один подход!")
            return

        rows_data = [self.tree_add.item(item)['values'] for item in all_items]
        workout_doc = WorkoutLogic.prepare_workout_doc(rows_data, w_date, w_type, notes)
        
        db.add_workout(workout_doc)

        if w_type not in db.get_workout_types():
            db.add_workout_type(w_type)

        self.type_combobox['values'] = db.get_workout_types()

        for item in all_items:
            self.tree_add.delete(item)
        
        self.status_label.config(text="Тренировка сохранена!", foreground="green")
        self.root.after(3000, lambda: self.status_label.config(text=""))
        
        # АВТООБНОВЛЕНИЕ ИСТОРИИ ПОСЛЕ ДОБАВЛЕНИЯ
        self.refresh_history()

    # ================= ВКЛАДКА ИСТОРИИ =================
    def setup_history_tab(self):
        # Блок фильтров
        filter_frame = ttk.Frame(self.frame_history)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Поиск по упражнению:").pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.refresh_history()) # Автообновление при вводе
        self.search_entry = ttk.Entry(filter_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="Фильтр по типу:").pack(side="left", padx=10)
        self.filter_type_var = tk.StringVar()
        self.filter_type_combo = ttk.Combobox(filter_frame, textvariable=self.filter_type_var, values=["Все"] + db.get_workout_types(), state="readonly")
        self.filter_type_combo.set("Все")
        self.filter_type_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_history())
        self.filter_type_combo.pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Редактировать", command=self.open_edit_workout_dialog).pack(side="right", padx=5)

        ttk.Button(filter_frame, text="Удалить", command=self.delete_workout).pack(side="right", padx=5)

        paned = ttk.PanedWindow(self.frame_history, orient=tk.HORIZONTAL)
        paned.pack(fill="both", expand=True, padx=10, pady=5)

        # --- ЛЕВАЯ ЧАСТЬ: ТРЕНИРОВКИ ---
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1) # weight=1 означает, что при растяжении окна эта часть будет расти

        ttk.Label(left_frame, text="Тренировки:").pack(anchor="w")
        columns = ("date", "type", "notes")
        self.tree_history = ttk.Treeview(left_frame, columns=columns, show="headings", height=10)
        self.tree_history.heading("date", text="Дата")
        self.tree_history.heading("type", text="Тип")
        self.tree_history.heading("notes", text="Заметки")
        self.tree_history.column("date", width=90, anchor="center")
        self.tree_history.column("type", width=100, anchor="center")
        self.tree_history.column("notes", width=150)
        
        self.tree_history.pack(fill="both", expand=True)
        self.tree_history.bind("<Double-1>", self.on_workout_double_click)

        # --- ПРАВАЯ ЧАСТЬ: УПРАЖНЕНИЯ ---
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=3) # weight=3, чтобы правая часть была шире

        ttk.Label(right_frame, text="Упражнения:").pack(anchor="w")
        detail_columns = ("workout_id", "date", "type", "exercise", "weight", "sets_count", "reps")
        self.tree_details = ttk.Treeview(right_frame, columns=detail_columns, show="headings", height=10)
        
        self.tree_details.heading("date", text="Дата")
        self.tree_details.heading("type", text="Тип")
        self.tree_details.heading("exercise", text="Упражнение")
        self.tree_details.heading("weight", text="Вес")
        self.tree_details.heading("sets_count", text="Подходы")
        self.tree_details.heading("reps", text="Повторы")
        
        self.tree_details.column("workout_id", width=0, stretch=tk.NO) # Скрытая колонка
        self.tree_details.column("date", width=80, anchor="center")
        self.tree_details.column("type", width=80, anchor="center")
        self.tree_details.column("exercise", width=180)
        self.tree_details.column("weight", width=60, anchor="center")
        self.tree_details.column("sets_count", width=60, anchor="center")
        self.tree_details.column("reps", width=60, anchor="center")

        # Скроллбар для правой таблицы
        scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=self.tree_details.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree_details.configure(yscrollcommand=scrollbar.set)

        self.tree_details.pack(fill="both", expand=True)
        self.tree_details.bind("<Double-1>", self.edit_exercise_in_history)

    def refresh_history(self):
        """Загружает историю с учетом фильтров и сортировки, обновляет обе таблицы"""
        # Очищаем обе таблицы
        for i in self.tree_history.get_children():
            self.tree_history.delete(i)
        for i in self.tree_details.get_children():
            self.tree_details.delete(i)

        workouts = db.get_all_workouts()
        workouts = WorkoutLogic.sort_workouts_by_date(workouts)

        search_text = self.search_var.get().lower()
        filter_type = self.filter_type_var.get()

        # Список для сбора найденных подходов в нижнюю таблицу
        found_details = []

        for w in workouts:
            w_type = w.get("type", "Неизвестно")
            w_date = w.get("date", "Неизвестно")
            
            if filter_type != "Все" and w_type != filter_type:
                continue

            # Проверяем упражнения в тренировке
            ex_names = [ex.get("name", "").lower() for ex in w.get("exercises", [])]
            
            # Если поиск задан, но ни одно упражнение не подходит — пропускаем тренировку
            if search_text and not any(search_text in name for name in ex_names):
                continue

            # Добавляем в верхнюю таблицу
            self.tree_history.insert("", "end", iid=str(w["_id"]), values=(w_date, w_type, w.get("notes", "")))

            # СБОР ДАННЫХ ДЛЯ НИЖНЕЙ ТАБЛИЦЫ
            # Если поиск задан, мы собираем только совпавшие упражнения.
            # Если поиска нет, мы показываем ВСЕ упражнения из всех тренировок.
            for ex in w.get("exercises", []):
                ex_name = ex.get("name", "?")
                
                # Фильтр для нижней таблицы
                if search_text and search_text not in ex_name.lower():
                    continue

                for s in ex.get("sets", []):
                    weight = s.get("weight", "?")
                    if weight is None: weight = "Свой вес"
                    sets_count = s.get("sets_count", "?") 
                    reps = s.get("reps", "?")
                    # Добавляем ID тренировки первым элементом
                    found_details.append((str(w["_id"]), w_date, w_type, ex_name, weight, sets_count, reps))

        # Заполняем нижнюю таблицу найденными данными
        for detail in found_details:
            self.tree_details.insert("", "end", values=detail)

    def on_workout_double_click(self, event):
        """При двойном клике показывает только упражнения выбранной тренировки"""
        selected = self.tree_history.selection()
        if not selected: return
        
        workout_id = selected[0]
        
        # Очищаем нижнюю таблицу
        for i in self.tree_details.get_children():
            self.tree_details.delete(i)

        # Ищем тренировку в БД
        workouts = db.get_all_workouts()
        for w in workouts:
            if str(w["_id"]) == workout_id:
                w_date = w.get("date", "?")
                w_type = w.get("type", "?")
                
                # Выводим только упражнения этой тренировки
                for ex in w.get("exercises", []):
                    ex_name = ex.get("name", "?")
                    for s in ex.get("sets", []):
                        weight = s.get("weight", "?")
                        if weight is None: weight = "Свой вес"
                        sets_count = s.get("sets_count", "?") 
                        reps = s.get("reps", "?")
                        
                        self.tree_details.insert("", "end", values=(str(w["_id"]), w_date, w_type, ex_name, weight, sets_count, reps))
                break

    def edit_exercise_in_history(self, event):
        """Открывает окно редактирования подхода прямо из истории"""
        selected_detail = self.tree_details.selection()
        if not selected_detail: return
        
        item_id = selected_detail[0]
        # Берем ВСЕ данные из строки (включая скрытый ID тренировки)
        row_values = self.tree_details.item(item_id)['values']
        
        workout_id = row_values[0] # Первый элемент - это ID
        
        # Обрезаем ID для окна редактирования (там нужны только дата, тип, упр, вес, подходы, повторы)
        # Но EditSetWindow ждет (упр, вес, подходы, повторы), поэтому передаем срез
        values_for_window = (row_values[3], row_values[4], row_values[5], row_values[6])
        
        # Открываем окно редактирования
        EditSetWindow(self.root, values_for_window, item_id, 
                      lambda iid, new_vals: self.update_set_in_db(workout_id, values_for_window, new_vals))        

    def update_set_in_db(self, workout_id, old_values, new_values):
        """Обновляет конкретный подход в MongoDB"""
        from bson.objectid import ObjectId # Импорт лучше делать локально или вверху файла
        
        # old_values = (ex_name, weight, sets_count, reps) - старые данные
        # new_values = (ex_name, weight, sets_count, reps) - новые данные
        
        old_ex_name = old_values[0]
        old_weight = None if old_values[1] == "Свой вес" else float(old_values[1])
        old_sets = int(old_values[2])
        old_reps = int(old_values[3])
        
        new_ex_name = new_values[0]
        new_weight = None if new_values[1] == "Свой вес" else float(new_values[1])
        new_sets = int(new_values[2])
        new_reps = int(new_values[3])

        # 1. Находим тренировку и удаляем старый подход
        workout = db.db.workouts.find_one({"_id": ObjectId(workout_id)})
        if not workout: return

        # Проходим по всем упражнениям и ищем нужный подход
        for ex in workout.get("exercises", []):
            if ex.get("name") == old_ex_name:
                for s in ex.get("sets", []):
                    if s.get("weight") == old_weight and s.get("sets_count") == old_sets and s.get("reps") == old_reps:
                        # Нашли! Удаляем его
                        ex["sets"].remove(s)
                        break
                # Если подходов больше нет, удаляем и само упражнение
                if not ex["sets"]:
                    workout["exercises"].remove(ex)
                break

        # 2. Добавляем новый подход (или новое упражнение)
        found_new_ex = False
        for ex in workout.get("exercises", []):
            if ex.get("name") == new_ex_name:
                ex["sets"].append({"weight": new_weight, "sets_count": new_sets, "reps": new_reps})
                found_new_ex = True
                break
        
        if not found_new_ex:
            workout["exercises"].append({
                "name": new_ex_name,
                "sets": [{"weight": new_weight, "sets_count": new_sets, "reps": new_reps}]
            })

        # 3. Сохраняем обратно в БД
        db.db.workouts.update_one(
            {"_id": ObjectId(workout_id)},
            {"$set": {"exercises": workout["exercises"]}}
        )
        
        # 4. Обновляем интерфейс
        self.refresh_history()

    def edit_workout_info(self, event):
        """Открывает окно редактирования даты, типа и заметок тренировки"""
        selected = self.tree_history.selection()
        if not selected: return
        
        workout_id = selected[0]
        
        # Ищем тренировку в БД, чтобы взять текущие значения
        workouts = db.get_all_workouts()
        for w in workouts:
            if str(w["_id"]) == workout_id:
                # Открываем окно
                EditWorkoutWindow(self.root, w, self.refresh_history)
                break

    def open_edit_workout_dialog(self):
        """Открывает окно редактирования для выбранной тренировки (для кнопки)"""
        selected = self.tree_history.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите тренировку в списке!")
            return
        
        workout_id = selected[0]
        workouts = db.get_all_workouts()
        for w in workouts:
            if str(w["_id"]) == workout_id:
                EditWorkoutWindow(self.root, w, self.refresh_history)
                break        

    def delete_workout(self):
        """Удаление тренировки"""
        selected = self.tree_history.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите тренировку в списке!")
            return
        
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту тренировку?"):
            workout_id = selected[0]
            db.delete_workout(workout_id)
            self.refresh_history()
            # Очищаем детали
            for i in self.tree_details.get_children():
                self.tree_details.delete(i)

    # ================= ВКЛАДКА ГРАФИКОВ =================
    def setup_charts_tab(self):
        # Панель управления
        control_frame = ttk.Frame(self.frame_charts)
        control_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(control_frame, text="Выберите упражнение для графика:").pack(side="left", padx=5)
        self.chart_exercise_combo = ttk.Combobox(control_frame, values=db.get_exercise_names(), width=30)
        self.chart_exercise_combo.pack(side="left", padx=5)
        
        ttk.Button(control_frame, text="Построить график", command=self.draw_chart).pack(side="left", padx=15)

        # Место для графика
        self.chart_frame = ttk.Frame(self.frame_charts)
        self.chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def draw_chart(self):
        ex_name = self.chart_exercise_combo.get().strip()
        if not ex_name:
            messagebox.showwarning("Внимание", "Выберите упражнение!")
            return

        # Собираем данные из БД
        workouts = db.get_all_workouts()
        workouts = WorkoutLogic.sort_workouts_by_date(workouts) # Сортируем по дате (от старых к новым для графика)

        dates = []
        volumes = [] # Ось X: подходы * повторения
        weights = [] # Ось Y: вес

        for w in workouts:
            for ex in w.get("exercises", []):
                if ex.get("name") == ex_name:
                    for s in ex.get("sets", []):
                        # Пропускаем "Свой вес", чтобы не ломать график
                        if s.get("weight") is None: continue
                        
                        dates.append(w.get("date"))
                        volumes.append(s.get("sets_count", 0) * s.get("reps", 0))
                        weights.append(s.get("weight", 0))

        if not dates:
            messagebox.showinfo("Нет данных", "Для этого упражнения нет записей с весом.")
            return

        # Очищаем старый график, если был
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        # Строим график через Matplotlib
        fig, ax = plt.subplots(figsize=(8, 5))
        
        # Точечный график (scatter) - каждый подход это точка
        scatter = ax.scatter(volumes, weights, c=range(len(weights)), cmap='viridis', s=100, alpha=0.7)
        
        # Можно добавить линию тренда (просто соединить точки по порядку)
        ax.plot(volumes, weights, color='gray', linestyle='--', alpha=0.5)

        ax.set_title(f"Прогресс: {ex_name}")
        ax.set_xlabel("Объем (Подходы × Повторы)")
        ax.set_ylabel("Вес (кг)")
        ax.grid(True, linestyle='--', alpha=0.6)

        # Добавляем цветовую шкалу для дат (чем темнее, тем позже)
        cbar = fig.colorbar(scatter, ax=ax)
        cbar.set_label('Порядковый номер тренировки (0 - самая ранняя)')

        # Встраиваем в Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

class EditSetWindow:
    def __init__(self, parent, values, item_id, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Редактировать")
        self.window.geometry("800x120") # Сделали широким и низким
        self.window.transient(parent)
        self.window.grab_set()

        self.item_id = item_id
        self.callback = callback

        # Создаем фрейм для горизонтального размещения
        frame = ttk.Frame(self.window, padding=10)
        frame.pack(fill="both", expand=True)

        # 1. Упражнение
        ttk.Label(frame, text="Упражнение:").grid(row=0, column=0, padx=5, pady=5)
        self.ex_name = ttk.Combobox(frame, values=db.get_exercise_names(), width=30)
        self.ex_name.insert(0, values[0])
        self.ex_name.grid(row=1, column=0, padx=5, pady=5)

        # 2. Вес
        ttk.Label(frame, text="Вес (кг):").grid(row=0, column=1, padx=5, pady=5)
        self.weight = ttk.Entry(frame, width=10)
        if values[1] != "Свой вес":
            self.weight.insert(0, values[1])
        self.weight.grid(row=1, column=1, padx=5, pady=5)

        # 3. Подходы
        ttk.Label(frame, text="Подходы:").grid(row=0, column=2, padx=5, pady=5)
        self.sets = ttk.Entry(frame, width=10)
        self.sets.insert(0, values[2])
        self.sets.grid(row=1, column=2, padx=5, pady=5)

        # 4. Повторы
        ttk.Label(frame, text="Повторы:").grid(row=0, column=3, padx=5, pady=5)
        self.reps = ttk.Entry(frame, width=10)
        self.reps.insert(0, values[3])
        self.reps.grid(row=1, column=3, padx=5, pady=5)

        # 5. Кнопка
        ttk.Button(frame, text="Сохранить", command=self.save).grid(row=1, column=4, padx=15, pady=5)

    def save(self):
        ex = self.ex_name.get().strip()
        w_str = self.weight.get().strip()
        s_str = self.sets.get().strip()
        r_str = self.reps.get().strip()

        try:
            s_val = int(s_str)
            r_val = int(r_str)
            w_val = float(w_str) if w_str else None
        except ValueError:
            messagebox.showerror("Ошибка", "Вес должен быть числом, а подходы и повторы — целыми!")
            return

        # Проверяем, есть ли новое упражнение в БД
        if not WorkoutLogic.check_and_add_exercise(ex):
            return

        display_weight = w_val if w_val else "Свой вес"
        self.callback(self.item_id, (ex, display_weight, s_val, r_val))
        self.window.destroy()

class EditWorkoutWindow:
    def __init__(self, parent, workout_data, refresh_callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Редактировать тренировку")
        self.window.geometry("700x120")
        self.window.transient(parent)
        self.window.grab_set()

        self.workout_id = workout_data["_id"]
        self.refresh_callback = refresh_callback

        frame = ttk.Frame(self.window, padding=10)
        frame.pack(fill="both", expand=True)

        # Дата
        ttk.Label(frame, text="Дата:").grid(row=0, column=0, padx=5, pady=5)
        self.date_entry = ttk.Entry(frame, width=15)
        self.date_entry.insert(0, workout_data.get("date", ""))
        self.date_entry.grid(row=1, column=0, padx=5, pady=5)

        # Тип
        ttk.Label(frame, text="Тип:").grid(row=0, column=1, padx=5, pady=5)
        self.type_combo = ttk.Combobox(frame, values=db.get_workout_types(), width=15)
        self.type_combo.insert(0, workout_data.get("type", ""))
        self.type_combo.grid(row=1, column=1, padx=5, pady=5)

        # Заметки
        ttk.Label(frame, text="Заметки:").grid(row=0, column=2, padx=5, pady=5)
        self.notes_entry = ttk.Entry(frame, width=40)
        self.notes_entry.insert(0, workout_data.get("notes", ""))
        self.notes_entry.grid(row=1, column=2, padx=5, pady=5)

        # Кнопка
        ttk.Button(frame, text="Сохранить", command=self.save).grid(row=1, column=3, padx=15, pady=5)

    def save(self):
        new_date = self.date_entry.get().strip()
        new_type = self.type_combo.get().strip()
        new_notes = self.notes_entry.get().strip()

        if not new_date or not new_type:
            messagebox.showerror("Ошибка", "Дата и тип не могут быть пустыми!")
            return

        # Обновляем в БД
        db.update_workout_info(self.workout_id, new_date, new_type, new_notes)
        
        # Если добавился новый тип тренировки, сохраняем в справочник
        if new_type not in db.get_workout_types():
            db.add_workout_type(new_type)

        self.refresh_callback() # Обновляем историю
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FitTrackApp(root)
    root.mainloop()