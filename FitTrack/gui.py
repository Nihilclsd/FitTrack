import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import simpledialog
from datetime import datetime
from db import db
from bson.objectid import ObjectId
from logic import WorkoutLogic
from dialogs import EditSetWindow, EditWorkoutWindow  
from logic import ALLOWED_WORKOUT_TYPES

class FitTrackApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FitTrack - Дневник тренировок")
        self.root.geometry("1100x750")

        self.profile_frame = ttk.LabelFrame(root, text="Профиль пользователя")
        self.profile_frame.pack(fill="x", padx=10, pady=5)

        profile = db.get_profile()

        ttk.Label(self.profile_frame, text="Имя:").pack(side="left", padx=5)
        self.prof_name = ttk.Entry(self.profile_frame, width=15)
        self.prof_name.insert(0, profile.get("name", ""))
        self.prof_name.pack(side="left", padx=5)

        ttk.Label(self.profile_frame, text="Вес (кг):").pack(side="left", padx=5)
        self.prof_weight = ttk.Entry(self.profile_frame, width=8)
        self.prof_weight.insert(0, profile.get("weight", ""))
        self.prof_weight.pack(side="left", padx=5)

        ttk.Label(self.profile_frame, text="Цель (ккал):").pack(side="left", padx=5)
        self.prof_cal = ttk.Entry(self.profile_frame, width=8)
        self.prof_cal.insert(0, profile.get("target_calories", ""))
        self.prof_cal.pack(side="left", padx=5)

        ttk.Label(self.profile_frame, text="Цель (пульс):").pack(side="left", padx=5)
        self.prof_pulse = ttk.Entry(self.profile_frame, width=8)
        self.prof_pulse.insert(0, profile.get("target_pulse", ""))
        self.prof_pulse.pack(side="left", padx=5)

        ttk.Button(self.profile_frame, text="Сохранить профиль", command=self.save_profile).pack(side="left", padx=15)

        self.initial_profile = db.get_profile()

        self.notebook = ttk.Notebook(root)
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)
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
        # Привязка к закрытию окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ================= ВКЛАДКА ДОБАВЛЕНИЯ =================
    def setup_add_tab(self):
        header_frame = ttk.LabelFrame(self.frame_add, text="Информация о тренировке")
        header_frame.pack(pady=10, fill="x", padx=20)

        ttk.Label(header_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5, pady=10, sticky="e")
        self.date_entry = ttk.Entry(header_frame, width=15)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=0, column=1, padx=5, pady=10, sticky="w")

        ttk.Label(header_frame, text="Тип тренировки:").grid(row=0, column=2, padx=15, pady=10, sticky="e")
        self.type_combobox = ttk.Combobox(header_frame, values=ALLOWED_WORKOUT_TYPES, width=20, state="readonly")
        self.type_combobox.set("Силовая")
        self.type_combobox.grid(row=0, column=3, padx=5, pady=10, sticky="w")
        self.type_combobox.bind("<<ComboboxSelected>>", self.on_type_change) # Привязка к смене типа!

        ttk.Label(header_frame, text="Заметки:").grid(row=0, column=4, padx=15, pady=10, sticky="e")
        self.notes_entry = ttk.Entry(header_frame, width=40)
        self.notes_entry.grid(row=0, column=5, padx=5, pady=10, sticky="w")

        # --- ДИНАМИЧЕСКАЯ ПАНЕЛЬ ДОБАВЛЕНИЯ ---
        self.dynamic_frame = ttk.LabelFrame(self.frame_add, text="Добавить упражнение")
        self.dynamic_frame.pack(pady=10, fill="x", padx=20)
        
        # Вызываем функцию отрисовки полей для первого типа (Силовая)
        self.render_fields_for_type("Силовая")

        # --- ТАБЛИЦА (остается без изменений) ---
        table_frame = ttk.Frame(self.frame_add)
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)
        columns = ("exercise", "muscle", "weight", "sets_count", "reps") 
        self.tree_add = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        self.tree_add.heading("exercise", text="Упражнение")
        self.tree_add.heading("muscle", text="Группа мышц") 
        self.tree_add.heading("weight", text="Вес (кг)")
        self.tree_add.heading("sets_count", text="Подходов")
        self.tree_add.heading("reps", text="Повторов")
        
        self.tree_add.column("exercise", width=250)
        self.tree_add.column("muscle", width=150, anchor="center")
        self.tree_add.column("weight", width=80, anchor="center")
        self.tree_add.column("sets_count", width=80, anchor="center")
        self.tree_add.column("reps", width=80, anchor="center")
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

    def add_strength_set(self):
        ex_name = self.exercise_combobox.get().strip()
        weight_str = self.weight_entry.get().strip()
        sets_str = self.sets_entry.get().strip()
        reps_str = self.reps_entry.get().strip()

        is_valid, weight_val, sets_val, reps_val, error = WorkoutLogic.validate_inputs(ex_name, weight_str, sets_str, reps_str)
        if not is_valid:
            messagebox.showerror("Ошибка", error)
            return

        # Проверяем наличие упражнения и получаем его группу мышц
        is_success, muscle_group = WorkoutLogic.check_and_add_exercise_and_get_muscle(ex_name, self.root, "Силовая")
        if not is_success:
            messagebox.showwarning("Отмена", "Без группы мышц нельзя добавить упражнение.")
            return
        
        self.exercise_combobox['values'] = db.get_exercise_names()

        display_weight = weight_val if weight_val else "Свой вес"
        # Вставляем группу мышц в таблицу
        self.tree_add.insert("", "end", values=(ex_name, muscle_group, display_weight, sets_val, reps_val))

        self.exercise_combobox.set("")
        self.weight_entry.delete(0, tk.END)
        self.sets_entry.delete(0, tk.END)
        self.reps_entry.delete(0, tk.END)
        self.weight_entry.focus()

    def add_cardio_set(self):
        ex_name = self.exercise_combobox.get().strip()
        time_str = self.time_entry.get().strip()
        cal_str = self.cal_entry.get().strip()
        pulse_str = self.pulse_entry.get().strip()

        if not ex_name or not time_str or not cal_str or not pulse_str:
            messagebox.showwarning("Внимание", "Заполните все поля (Упражнение, Время, Калории, Пульс)!")
            return

        try:
            time_val = int(time_str)
            cal_val = int(cal_str)
            pulse_val = int(pulse_str)
            if time_val <= 0 or cal_val <= 0 or pulse_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Время, калории и пульс должны быть целыми числами больше нуля!")
            return

        # Проверяем упражнение (кардио тоже может быть в справочнике)
        is_success, muscle_group = WorkoutLogic.check_and_add_exercise_and_get_muscle(ex_name, self.root, "Кардио")
        if not is_success:
            return
        
        self.exercise_combobox['values'] = db.get_exercise_names()

        # Для кардио записываем данные так, чтобы они влезли в нашу таблицу
        # Вместо веса пишем время, вместо подходов - калории, вместо повторов - пульс
        display_time = f"{time_val} мин"
        display_cal = f"{cal_val} ккал"
        display_pulse = f"{pulse_val} уд/мин"
        
        self.tree_add.insert("", "end", values=(ex_name, muscle_group, display_time, display_cal, display_pulse))

        # Очищаем поля
        self.exercise_combobox.set("")
        self.time_entry.delete(0, tk.END)
        self.cal_entry.delete(0, tk.END)
        self.pulse_entry.delete(0, tk.END)
        self.exercise_combobox.focus()

    def add_stretch_set(self):
        ex_name = self.exercise_combobox.get().strip()
        time_str = self.time_entry.get().strip()

        if not ex_name or not time_str:
            messagebox.showwarning("Внимание", "Заполните Упражнение и Время!")
            return

        try:
            time_val = int(time_str)
            if time_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Время должно быть целым числом больше нуля!")
            return

        is_success, muscle_group = WorkoutLogic.check_and_add_exercise_and_get_muscle(ex_name, self.root, "Растяжка")
        if not is_success:
            return
        
        self.exercise_combobox['values'] = db.get_exercise_names()

        display_time = f"{time_val} мин"
        
        # Для растяжки вес и подходы не нужны, пишем прочерки
        self.tree_add.insert("", "end", values=(ex_name, muscle_group, display_time, "-", "-"))

        self.exercise_combobox.set("")
        self.time_entry.delete(0, tk.END)
        self.exercise_combobox.focus()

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
            messagebox.showwarning("Внимание", "Добавьте хотя бы одно упражнение!")
            return

        exercises_dict = {}
        total_calories = 0

        for item in all_items:
            values = self.tree_add.item(item)['values']
            ex_name = str(values[0])
            
            # Если упражнения еще нет в словаре, добавляем
            if ex_name not in exercises_dict:
                exercises_dict[ex_name] = {"name": ex_name, "sets": []}

            # В зависимости от типа тренировки по-разному читаем данные из таблицы
            if w_type == "Силовая":
                # values = (ex_name, muscle, weight, sets_count, reps)
                weight = None if values[2] == "Свой вес" else float(values[2])
                sets_count = int(values[3])
                reps = int(values[4])
                
                exercises_dict[ex_name]["sets"].append({
                    "weight": weight, 
                    "sets_count": sets_count, 
                    "reps": reps
                })
            
            elif w_type == "Кардио":
                # values = (ex_name, muscle, time, calories, pulse)
                time_val = int(str(values[2]).replace(" мин", ""))
                cal_val = int(str(values[3]).replace(" ккал", ""))
                pulse_val = int(str(values[4]).replace(" уд/мин", ""))
                total_calories += cal_val
                
                exercises_dict[ex_name]["sets"].append({
                    "time": time_val, 
                    "calories": cal_val, 
                    "pulse": pulse_val
                })

            else: # Растяжка и Другое
                # values = (ex_name, muscle, time, "-", "-")
                time_val = int(str(values[2]).replace(" мин", ""))
                exercises_dict[ex_name]["sets"].append({
                    "time": time_val
                })

        # Формируем итоговый документ для MongoDB
        workout_doc = {
            "date": w_date,
            "type": w_type,
            "exercises": list(exercises_dict.values()),
            "notes": notes
        }
        
        db.add_workout(workout_doc)

        # Очистка таблицы
        for item in all_items:
            self.tree_add.delete(item)
        
        self.status_label.config(text="Тренировка сохранена!", foreground="green")
        self.root.after(3000, lambda: self.status_label.config(text=""))
        
        # Проверка целей (только для кардио)
        if w_type == "Кардио":
            profile = db.get_profile()
            target = profile.get("target_calories", 0)
            if target > 0:
                if total_calories >= target:
                    messagebox.showinfo("Цель достигнута!", f"Вы сожгли {total_calories} ккал.\nЦель {target} ккал ВЫПОЛНЕНА!")
                else:
                    messagebox.showwarning("Норма не выполнена", f"Вы сожгли {total_calories} ккал из {target}.\nОсталось: {target - total_calories} ккал.")
        
        # 1. Обновляем выпадающий список упражнений на вкладке добавления (чтобы появились новые)
        self.exercise_combobox['values'] = db.get_exercise_names()
        
        # 2. Обновляем фильтр по группам мышц (чтобы появилась новая группа, например "Все тело")
        exercises = db.get_exercises()
        muscles = sorted(list(set(ex.get("muscle_group") for ex in exercises if ex.get("muscle_group"))))
        if "Все тело" not in muscles:
            muscles.append("Все тело")
            muscles = sorted(muscles)
        self.filter_muscle_combo['values'] = ["Все"] + muscles
        # АВТООБНОВЛЕНИЕ ИСТОРИИ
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
        self.filter_type_combo = ttk.Combobox(filter_frame, textvariable=self.filter_type_var, values=["Все"] + ALLOWED_WORKOUT_TYPES, state="readonly")
        self.filter_type_combo.set("Все")
        self.filter_type_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_history())
        self.filter_type_combo.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="Группа мышц:").pack(side="left", padx=10)
        self.filter_muscle_var = tk.StringVar()
        
        # Получаем список всех уникальных групп мышц
        exercises = db.get_exercises()
        muscles = sorted(list(set(ex.get("muscle_group") for ex in exercises if ex.get("muscle_group"))))
        
        self.filter_muscle_combo = ttk.Combobox(filter_frame, textvariable=self.filter_muscle_var, values=["Все"] + muscles, state="readonly", width=15)
        self.filter_muscle_combo.set("Все")
        self.filter_muscle_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_history())
        self.filter_muscle_combo.pack(side="left", padx=5)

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
        detail_columns = ("workout_id", "date", "type", "exercise", "muscle", "weight", "sets_count", "reps")
        self.tree_details = ttk.Treeview(right_frame, columns=detail_columns, show="headings", height=10)
        
        self.tree_details.heading("date", text="Дата")
        self.tree_details.heading("type", text="Тип")
        self.tree_details.heading("exercise", text="Упражнение")
        self.tree_details.heading("muscle", text="Группа мышц")
        self.tree_details.heading("weight", text="Вес")
        self.tree_details.heading("sets_count", text="Подходы")
        self.tree_details.heading("reps", text="Повторы")
        
        self.tree_details.column("workout_id", width=0, stretch=tk.NO) # Скрытая колонка
        self.tree_details.column("date", width=80, anchor="center")
        self.tree_details.column("type", width=80, anchor="center")
        self.tree_details.column("exercise", width=180)
        self.tree_details.column("muscle", width=120, anchor="center")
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
        """Обновляет обе таблицы и фильтры"""
        
        # --- ОБНОВЛЯЕМ СПИСКИ ФИЛЬТРОВ ---
        # 1. Обновляем типы тренировок
        self.filter_type_combo['values'] = ["Все"] + ALLOWED_WORKOUT_TYPES
        
        # 2. Обновляем группы мышц
        exercises = db.get_exercises()
        muscles = sorted(list(set(ex.get("muscle_group") for ex in exercises if ex.get("muscle_group"))))
        if "Все тело" not in muscles:
            muscles.append("Все тело")
            muscles = sorted(muscles)
            
        self.filter_muscle_combo['values'] = ["Все"] + muscles

        # Очищаем обе таблицы
        for i in self.tree_history.get_children():
            self.tree_history.delete(i)
        for i in self.tree_details.get_children():
            self.tree_details.delete(i)

        search_text = self.search_var.get().lower()
        filter_type = self.filter_type_var.get()
        filter_muscle = self.filter_muscle_var.get() # Берем значение из нового фильтра

        # Передаем все три параметра в логику
        workouts, details = WorkoutLogic.get_filtered_history(search_text, filter_type, filter_muscle)

        # Заполняем верхнюю таблицу
        for w in workouts:
            self.tree_history.insert("", "end", iid=w[0], values=(w[1], w[2], w[3]))

        # Заполняем нижнюю таблицу
        for d in details:
            self.tree_details.insert("", "end", values=d)

    def on_workout_double_click(self, event):
        selected = self.tree_history.selection()
        if not selected: return
        
        workout_id = selected[0]
        
        for i in self.tree_details.get_children():
            self.tree_details.delete(i)

        search_text = self.search_var.get().lower()

        workouts = db.get_all_workouts()
        for w in workouts:
            if str(w["_id"]) == workout_id:
                w_date = w.get("date", "?")
                w_type = w.get("type", "?")
                
                for ex in w.get("exercises", []):
                    ex_name = ex.get("name", "?")
                    
                    if search_text and search_text not in ex_name.lower():
                        continue
                    
                    ex_info = db.get_exercise_by_name(ex_name)
                    muscle = ex_info.get("muscle_group", "Не указана") if ex_info else "Не указана"

                    for s in ex.get("sets", []):
                        if w_type == "Силовая":
                            weight = s.get("weight", "?")
                            if weight is None: weight = "Свой вес"
                            sets_count = s.get("sets_count", "?") 
                            reps = s.get("reps", "?")
                        elif w_type == "Кардио":
                            weight = f"{s.get('time', '?')} мин"
                            sets_count = f"{s.get('calories', '?')} ккал"
                            reps = f"{s.get('pulse', '?')} уд/мин"
                        else:
                            weight = f"{s.get('time', '?')} мин"
                            sets_count = "-"
                            reps = "-"

                        self.tree_details.insert("", "end", values=(
                            str(w["_id"]), w_date, w_type, ex_name, muscle, weight, sets_count, reps
                        ))
                break

    def edit_exercise_in_history(self, event):
        """Открывает окно редактирования подхода прямо из истории"""
        selected_detail = self.tree_details.selection()
        if not selected_detail: return
        
        item_id = selected_detail[0]
        # Берем ВСЕ данные из строки (включая скрытый ID тренировки)
        row_values = self.tree_details.item(item_id)['values']
        
        # ВАЖНО: workout_id берем из скрытой колонки (индекс 0)
        workout_id = row_values[0]
        
        # Индексы: 3 - упражнение, 5 - вес, 6 - подходы, 7 - повторы (4 - это группа мышц, её пропускаем)
        values_for_window = (row_values[3], row_values[5], row_values[6], row_values[7])
        
        # Открываем окно редактирования
        EditSetWindow(self.root, values_for_window, item_id, 
                      lambda iid, new_vals: self.update_set_in_db(workout_id, values_for_window, new_vals))        

    def update_set_in_db(self, workout_id, old_values, new_values):
        """Обновляет подход, вызывая логику из logic.py"""
        success = WorkoutLogic.update_workout_set(workout_id, old_values, new_values)
        if success:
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
        control_frame = ttk.Frame(self.frame_charts)
        control_frame.pack(fill="x", padx=20, pady=10)

        # Выбор упражнения
        ttk.Label(control_frame, text="Упражнение:").pack(side="left", padx=5)
        self.chart_exercise_combo = ttk.Combobox(control_frame, values=db.get_exercise_names(), width=25)
        self.chart_exercise_combo.pack(side="left", padx=5)
        
        # Выбор типа графика
        ttk.Label(control_frame, text="Тип графика:").pack(side="left", padx=15)
        self.chart_type_var = tk.StringVar(value="Прогресс упражнения")
        self.chart_type_combo = ttk.Combobox(
            control_frame, 
            textvariable=self.chart_type_var,
            values=["Прогресс упражнения", "Круговая диаграмма (мышцы)"],
            state="readonly",
            width=25
        )
        self.chart_type_combo.pack(side="left", padx=5)

        ttk.Button(control_frame, text="Построить", command=self.draw_chart).pack(side="left", padx=15)

        self.chart_frame = ttk.Frame(self.frame_charts)
        self.chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def draw_chart(self):
        chart_type = self.chart_type_var.get()

        # --- ВАРИАНТ 1: КРУГОВАЯ ДИАГРАММА ---
        if chart_type == "Круговая диаграмма (мышцы)":
            from charts import draw_muscle_pie_chart
            workouts = db.get_all_workouts()
            
            muscle_counts = {}
            for w in workouts:
                for ex in w.get("exercises", []):
                    ex_name = ex.get("name", "?")
                    # Получаем группу мышц
                    ex_info = db.get_exercise_by_name(ex_name)
                    muscle = ex_info.get("muscle_group", "Не указана") if ex_info else "Не указана"
                    
                    # Считаем количество подходов
                    for s in ex.get("sets", []):
                        # Если есть sets_count (силовые), берем его, иначе 1 (для кардио/растяжки)
                        count = s.get("sets_count", 1)
                        muscle_counts[muscle] = muscle_counts.get(muscle, 0) + count
            
            draw_muscle_pie_chart(self.chart_frame, muscle_counts)
            return

        # --- ВАРИАНТ 2: ПРОГРЕСС УПРАЖНЕНИЯ ---
        ex_name = self.chart_exercise_combo.get().strip()
        if not ex_name:
            messagebox.showwarning("Внимание", "Выберите упражнение!")
            return

        workouts = db.get_all_workouts()
        workouts = WorkoutLogic.sort_workouts_by_date(workouts)

        dates, volumes, weights, calories, pulses = [], [], [], [], []

        for w in workouts:
            for ex in w.get("exercises", []):
                if ex.get("name") == ex_name:
                    # Определяем тип тренировки по первому подходу (или по самой тренировке)
                    w_type = w.get("type")
                    
                    for s in ex.get("sets", []):
                        dates.append(w.get("date"))
                        if w_type == "Силовая":
                            # Для силовых берем вес и объем
                            weight = s.get("weight", 0)
                            if weight is None: weight = 0
                            vol = s.get("sets_count", 0) * s.get("reps", 0)
                            weights.append(weight)
                            volumes.append(vol)
                        elif w_type == "Кардио":
                            # Для кардио берем калории и пульс
                            calories.append(s.get("calories", 0))
                            pulses.append(s.get("pulse", 0))
                        else:
                            # Для растяжки пока ничего не строим
                            pass

        if not dates:
            messagebox.showinfo("Нет данных", "Для этого упражнения нет записей.")
            return

        # Рисуем нужный график
        if weights and volumes: # Если есть данные для силовых
            from charts import draw_strength_chart
            draw_strength_chart(self.chart_frame, dates, weights, volumes, ex_name)
        elif calories and pulses: # Если есть данные для кардио
            from charts import draw_cardio_chart
            draw_cardio_chart(self.chart_frame, dates, calories, pulses, ex_name)
        else:
            messagebox.showinfo("Нет данных", "Для этого упражнения нет подходящих данных для графика.")

    def save_profile(self):
        # Получаем данные из полей
        name = self.prof_name.get().strip()
        weight_str = self.prof_weight.get().strip()
        cal_str = self.prof_cal.get().strip()
        pulse_str = self.prof_pulse.get().strip()

        # 1. Проверка на пустые поля
        if not name:
            messagebox.showwarning("Внимание", "Имя не может быть пустым!")
            return
            
        if not weight_str or not cal_str or not pulse_str:
            messagebox.showwarning("Внимание", "Все числовые поля должны быть заполнены!")
            return

        # 2. Проверка на корректность чисел
        try:
            weight = float(weight_str)
            cal = int(cal_str)
            pulse = int(pulse_str)
            
            if weight <= 0 or cal < 0 or pulse <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Вес и пульс должны быть больше нуля, а калории — не отрицательными!\n(Используйте точку для дробных чисел, например 70.5)")
            return

        # 3. Проверка на изменения (сравниваем с тем, что сейчас в БД)
        current_profile = db.get_profile()
        
        # Если всё совпадает — не сохраняем
        if (current_profile.get("name") == name and 
            current_profile.get("weight") == weight and 
            current_profile.get("target_calories") == cal and 
            current_profile.get("target_pulse") == pulse):
            
            messagebox.showinfo("Информация", "Данные профиля не изменились.")
            return

        # 4. Если всё ок и данные изменились — сохраняем
        db.update_profile(name, weight, cal, pulse)
        messagebox.showinfo("Успех", "Профиль успешно обновлен!")

    def on_type_change(self, event):
        """Вызывается при смене типа тренировки"""
        w_type = self.type_combobox.get()
        self.render_fields_for_type(w_type)

    def render_fields_for_type(self, w_type):
        """Отрисовывает нужные поля в зависимости от типа"""
        # Очищаем старые поля
        for widget in self.dynamic_frame.winfo_children():
            widget.destroy()

        ttk.Label(self.dynamic_frame, text="Упражнение:").grid(row=0, column=0, padx=5, pady=10)
        self.exercise_combobox = ttk.Combobox(self.dynamic_frame, values=db.get_exercise_names(), width=25)
        self.exercise_combobox.grid(row=0, column=1, padx=5, pady=10)

        # В зависимости от типа создаем разные поля
        if w_type == "Силовая":
            ttk.Label(self.dynamic_frame, text="Вес (кг):").grid(row=0, column=2, padx=5)
            self.weight_entry = ttk.Entry(self.dynamic_frame, width=8)
            self.weight_entry.grid(row=0, column=3, padx=5)

            ttk.Label(self.dynamic_frame, text="Подходы:").grid(row=0, column=4, padx=5)
            self.sets_entry = ttk.Entry(self.dynamic_frame, width=8)
            self.sets_entry.grid(row=0, column=5, padx=5)

            ttk.Label(self.dynamic_frame, text="Повторы:").grid(row=0, column=6, padx=5)
            self.reps_entry = ttk.Entry(self.dynamic_frame, width=8)
            self.reps_entry.grid(row=0, column=7, padx=5)

            ttk.Button(self.dynamic_frame, text="Добавить в таблицу", command=self.add_strength_set).grid(row=0, column=8, padx=15)

        elif w_type == "Кардио":
            ttk.Label(self.dynamic_frame, text="Время (мин):").grid(row=0, column=2, padx=5)
            self.time_entry = ttk.Entry(self.dynamic_frame, width=8)
            self.time_entry.grid(row=0, column=3, padx=5)

            ttk.Label(self.dynamic_frame, text="Калории:").grid(row=0, column=4, padx=5)
            self.cal_entry = ttk.Entry(self.dynamic_frame, width=8)
            self.cal_entry.grid(row=0, column=5, padx=5)

            ttk.Label(self.dynamic_frame, text="Пульс:").grid(row=0, column=6, padx=5)
            self.pulse_entry = ttk.Entry(self.dynamic_frame, width=8)
            self.pulse_entry.grid(row=0, column=7, padx=5)

            ttk.Button(self.dynamic_frame, text="Добавить в таблицу", command=self.add_cardio_set).grid(row=0, column=8, padx=15)

        else: # Растяжка и Другое
            ttk.Label(self.dynamic_frame, text="Время (мин):").grid(row=0, column=2, padx=5)
            self.time_entry = ttk.Entry(self.dynamic_frame, width=8)
            self.time_entry.grid(row=0, column=3, padx=5)

            ttk.Button(self.dynamic_frame, text="Добавить в таблицу", command=self.add_stretch_set).grid(row=0, column=8, padx=15)
    
    def check_unsaved_profile(self):
        """Проверяет, есть ли несохраненные изменения в профиле. Возвращает True, если изменения есть."""
        current = db.get_profile()
        
        # Получаем значения из полей
        name = self.prof_name.get().strip()
        weight_str = self.prof_weight.get().strip()
        cal_str = self.prof_cal.get().strip()
        pulse_str = self.prof_pulse.get().strip()

        # Если поля пустые (пользователь стер всё) — это тоже изменение
        if not name or not weight_str or not cal_str or not pulse_str:
            return True

        try:
            weight = float(weight_str)
            cal = int(cal_str)
            pulse = int(pulse_str)
        except ValueError:
            return True # Если ввели мусор, это тоже "изменение", которое не сохранено

        # Сравниваем
        if (current.get("name") != name or 
            current.get("weight") != weight or 
            current.get("target_calories") != cal or 
            current.get("target_pulse") != pulse):
            return True # Есть изменения
            
        return False # Изменений нет

    def on_tab_change(self, event):
        """Вызывается при переключении вкладок"""
        # Получаем индекс вкладки, на которую пытаемся перейти
        selected_tab = self.notebook.index(self.notebook.select())
        
        # Если мы УХОДИМ с вкладки профиля (индекс 0) или просто переключились
        # Проверяем несохраненные изменения
        if self.check_unsaved_profile():
            # Спрашиваем пользователя
            answer = messagebox.askyesnocancel(
                "Несохраненные изменения", 
                "Вы изменили профиль, но не сохранили его.\n\nСохранить изменения?"
            )
            
            if answer is True: # Да, сохранить
                self.save_profile() # Вызов твоего метода сохранения
            elif answer is None: # Отмена (вернуть на вкладку профиля)
                self.notebook.select(0) # Возвращаемся на 0-ю вкладку
                return
            # Если False (Нет) — просто продолжаем, изменения потеряются

    def on_closing(self):
        """Вызывается при попытке закрыть окно"""
        if self.check_unsaved_profile():
            answer = messagebox.askyesnocancel(
                "Выход", 
                "Вы изменили профиль, но не сохранили его.\n\nСохранить перед выходом?"
            )
            if answer is True: # Сохранить и выйти
                self.save_profile()
                self.root.destroy()
            elif answer is False: # Выйти без сохранения
                self.root.destroy()
            # Если None (Отмена) — ничего не делаем, окно остается открытым
        else:
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FitTrackApp(root)
    root.mainloop()