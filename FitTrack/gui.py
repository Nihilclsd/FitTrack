import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import simpledialog
from datetime import datetime
from db import db

class FitTrackApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FitTrack - Дневник тренировок")
        self.root.geometry("1000x700")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(pady=10, expand=True, fill="both")

        self.frame_add = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_add, text="Добавить тренировку")
        self.setup_add_tab()

        self.frame_history = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_history, text="История")
        self.setup_history_tab()

    def setup_add_tab(self):
        # --- ШАПКА ТРЕНИРОВКИ ---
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

        # --- ПАНЕЛЬ ДОБАВЛЕНИЯ УПРАЖНЕНИЯ ---
        ex_frame = ttk.LabelFrame(self.frame_add, text="Добавить подход")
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

        # --- ТАБЛИЦА ПОДХОДОВ ---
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

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_add.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree_add.configure(yscrollcommand=scrollbar.set)

        # --- НИЗ ---
        bottom_frame = ttk.Frame(self.frame_add)
        bottom_frame.pack(fill="x", padx=20, pady=15)

        ttk.Button(bottom_frame, text="Удалить выбранное", command=self.delete_set_from_table).pack(side="left")
        
        self.status_label = ttk.Label(bottom_frame, text="", foreground="green")
        self.status_label.pack(side="left", padx=20)

        ttk.Button(bottom_frame, text="СОХРАНИТЬ ВСЮ ТРЕНИРОВКУ", command=self.save_whole_workout).pack(side="right")

    def setup_history_tab(self):
        columns = ("date", "type", "exercise", "weight", "sets_count", "reps")
        self.tree_history = ttk.Treeview(self.frame_history, columns=columns, show="headings")
        
        self.tree_history.heading("date", text="Дата")
        self.tree_history.heading("type", text="Тип")
        self.tree_history.heading("exercise", text="Упражнение")
        self.tree_history.heading("weight", text="Вес")
        self.tree_history.heading("sets_count", text="Подходы")
        self.tree_history.heading("reps", text="Повторы")
        
        self.tree_history.column("date", width=100)
        self.tree_history.column("type", width=100)
        self.tree_history.column("exercise", width=250)
        
        self.tree_history.pack(fill="both", expand=True, padx=10, pady=10)
        ttk.Button(self.frame_history, text="Обновить список", command=self.refresh_history).pack(pady=5)

    def add_set_to_table(self):
        ex_name = self.exercise_combobox.get().strip()
        weight_str = self.weight_entry.get().strip()
        sets_str = self.sets_entry.get().strip()
        reps_str = self.reps_entry.get().strip()

        if not ex_name:
            messagebox.showwarning("Внимание", "Введите название упражнения!")
            return
        if not sets_str or not reps_str:
            messagebox.showwarning("Внимание", "Укажите количество подходов и повторений!")
            return

        # --- ВАЛИДАЦИЯ ТИПОВ ---
        try:
            sets_val = int(sets_str)
            reps_val = int(reps_str)
            if sets_val <= 0 or reps_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Подходы и повторы должны быть целыми числами больше нуля!")
            return

        # Вес может быть пустым (для упражнений с собственным весом)
        if weight_str:
            try:
                weight_val = float(weight_str)
                if weight_val <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Вес должен быть числом больше нуля (или оставьте поле пустым)!")
                return
        else:
            weight_val = None # Если вес не указан

        # --- ПРОВЕРКА СПРАВОЧНИКА УПРАЖНЕНИЙ ---
        # Если упражнения нет в БД, спрашиваем группу мышц и сохраняем
        existing_ex = db.get_exercise_by_name(ex_name)
        if not existing_ex:
            # Создаем всплывающее окно для ввода группы мышц
            muscle = simpledialog.askstring("Новое упражнение", f"Упражнение '{ex_name}' не найдено.\nУкажите группу мышц (например: Грудь, Ноги):")
            if not muscle:
                messagebox.showwarning("Отмена", "Без группы мышц нельзя добавить упражнение.")
                return
            # Добавляем в справочник (пока тип нагрузки ставим "Не указан")
            db.add_exercise(ex_name, muscle)
            self.exercise_combobox['values'] = db.get_exercise_names() # Обновляем список

        # --- ДОБАВЛЕНИЕ В ТАБЛИЦУ ---
        display_weight = weight_val if weight_val else "Свой вес"
        self.tree_add.insert("", "end", values=(ex_name, display_weight, sets_val, reps_val))
        
        # Очищаем поля
        self.weight_entry.delete(0, tk.END)
        self.sets_entry.delete(0, tk.END)
        self.reps_entry.delete(0, tk.END)
        self.weight_entry.focus()

    def delete_set_from_table(self):
        selected = self.tree_add.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления.")
            return
        for item in selected:
            self.tree_add.delete(item)

    def save_whole_workout(self):
        w_type = self.type_combobox.get().strip()
        w_date = self.date_entry.get().strip()
        notes = self.notes_entry.get().strip()

        if not w_type or not w_date:
            messagebox.showwarning("Внимание", "Укажите дату и тип тренировки!")
            return

        all_rows = self.tree_add.get_children()
        if not all_rows:
            messagebox.showwarning("Внимание", "Добавьте хотя бы один подход!")
            return

        # Группируем по упражнениям
        exercises_dict = {}
        for item in all_rows:
            values = self.tree_add.item(item)['values']
            ex_name = str(values[0])
            # Если в таблице написано "Свой вес", сохраняем None
            weight = None if values[1] == "Свой вес" else float(values[1])
            sets_count = int(values[2])
            reps = int(values[3])

            if ex_name not in exercises_dict:
                exercises_dict[ex_name] = {"name": ex_name, "sets": []}
            
            exercises_dict[ex_name]["sets"].append({
                "weight": weight, 
                "sets_count": sets_count, 
                "reps": reps
            })

        workout_doc = {
            "date": w_date,
            "type": w_type,
            "exercises": list(exercises_dict.values()),
            "notes": notes
        }

        db.add_workout(workout_doc)

        if w_type not in db.get_workout_types():
            db.add_workout_type(w_type)

        self.type_combobox['values'] = db.get_workout_types()

        # Очистка
        for item in all_rows:
            self.tree_add.delete(item)
        
        self.status_label.config(text="Тренировка сохранена!", foreground="green")
        self.root.after(3000, lambda: self.status_label.config(text=""))

    def refresh_history(self):
        for i in self.tree_history.get_children():
            self.tree_history.delete(i)
        
        workouts = db.get_all_workouts()
        for w in workouts:
            date = w.get("date", "Неизвестно")
            w_type = w.get("type", "Неизвестно")
            
            for ex in w.get("exercises", []):
                ex_name = ex.get("name", "?")
                for s in ex.get("sets", []):
                    weight = s.get("weight", "?")
                    if weight is None: weight = "Свой вес" # Красиво выводим в историю
                    sets_count = s.get("sets_count", "?") 
                    reps = s.get("reps", "?")
                    self.tree_history.insert("", "end", values=(date, w_type, ex_name, weight, sets_count, reps))

if __name__ == "__main__":
    root = tk.Tk()
    app = FitTrackApp(root)
    root.mainloop()