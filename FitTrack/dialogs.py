import tkinter as tk
from tkinter import ttk, messagebox
from db import db
from logic import ALLOWED_WORKOUT_TYPES

class EditSetWindow:
    def __init__(self, parent, values, item_id, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Редактировать подход")
        self.window.geometry("950x130")
        self.window.transient(parent)
        self.window.grab_set()

        self.item_id = item_id
        self.callback = callback

        frame = ttk.Frame(self.window, padding=10)
        frame.pack(fill="both", expand=True)

        # 1. Упражнение
        ttk.Label(frame, text="Упражнение:").grid(row=0, column=0, padx=5, pady=5)
        self.ex_name = ttk.Combobox(frame, values=db.get_exercise_names(), width=25)
        self.ex_name.insert(0, values[0])
        self.ex_name.grid(row=1, column=0, padx=5, pady=5)

        # 2. Группа мышц
        ttk.Label(frame, text="Группа мышц:").grid(row=0, column=1, padx=5, pady=5)
        
        # Собираем уникальные группы мышц из БД
        existing_exercises = db.get_exercises()
        muscles = sorted(list(set(ex.get("muscle_group") for ex in existing_exercises if ex.get("muscle_group"))))
        
        self.muscle_entry = ttk.Combobox(frame, values=muscles, width=20)
        # Достаем текущую группу мышц из БД по названию упражнения
        ex_info = db.get_exercise_by_name(values[0])
        current_muscle = ex_info.get("muscle_group", "") if ex_info else ""
        self.muscle_entry.insert(0, current_muscle)
        self.muscle_entry.grid(row=1, column=1, padx=5, pady=5)

        # 3. Вес
        ttk.Label(frame, text="Вес (кг):").grid(row=0, column=2, padx=5, pady=5)
        self.weight = ttk.Entry(frame, width=10)
        if values[1] != "Свой вес":
            self.weight.insert(0, values[1])
        self.weight.grid(row=1, column=2, padx=5, pady=5)

        # 4. Подходы
        ttk.Label(frame, text="Подходы:").grid(row=0, column=3, padx=5, pady=5)
        self.sets = ttk.Entry(frame, width=10)
        self.sets.insert(0, values[2])
        self.sets.grid(row=1, column=3, padx=5, pady=5)

        # 5. Повторы
        ttk.Label(frame, text="Повторы:").grid(row=0, column=4, padx=5, pady=5)
        self.reps = ttk.Entry(frame, width=10)
        self.reps.insert(0, values[3])
        self.reps.grid(row=1, column=4, padx=5, pady=5)

        # 6. Кнопка
        ttk.Button(frame, text="Сохранить", command=self.save).grid(row=1, column=5, padx=15, pady=5)

    def save(self):
        ex = self.ex_name.get().strip()
        new_muscle = self.muscle_entry.get().strip()
        w_str = self.weight.get().strip()
        s_str = self.sets.get().strip()
        r_str = self.reps.get().strip()

        if not ex:
            messagebox.showerror("Ошибка", "Название упражнения не может быть пустым!")
            return
        if not new_muscle:
            messagebox.showerror("Ошибка", "Укажите группу мышц!")
            return

        try:
            s_val = int(s_str)
            r_val = int(r_str)
            w_val = float(w_str) if w_str else None
        except ValueError:
            messagebox.showerror("Ошибка", "Вес должен быть числом, а подходы и повторы — целыми!")
            return

        # Проверяем и обновляем справочник упражнений
        existing = db.get_exercise_by_name(ex)
        if not existing:
            # Если упражнения нет, добавляем его с новой группой мышц
            db.add_exercise(ex, new_muscle)
        else:
            # Если есть, но группа мышц изменилась — обновляем её в БД
            old_muscle = existing.get("muscle_group", "")
            if new_muscle != old_muscle:
                db.db.exercises.update_one(
                    {"name": ex},
                    {"$set": {"muscle_group": new_muscle}}
                )

        display_weight = w_val if w_val else "Свой вес"
        # Передаем в коллбэк обновленные данные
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

        ttk.Label(frame, text="Дата:").grid(row=0, column=0, padx=5, pady=5)
        self.date_entry = ttk.Entry(frame, width=15)
        self.date_entry.insert(0, workout_data.get("date", ""))
        self.date_entry.grid(row=1, column=0, padx=5, pady=5)

        ttk.Label(frame, text="Тип:").grid(row=0, column=1, padx=5, pady=5)
        self.type_combo = ttk.Combobox(frame, values=ALLOWED_WORKOUT_TYPES, width=15, state="readonly")
        self.type_combo.insert(0, workout_data.get("type", ""))
        self.type_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Заметки:").grid(row=0, column=2, padx=5, pady=5)
        self.notes_entry = ttk.Entry(frame, width=40)
        self.notes_entry.insert(0, workout_data.get("notes", ""))
        self.notes_entry.grid(row=1, column=2, padx=5, pady=5)

        ttk.Button(frame, text="Сохранить", command=self.save).grid(row=1, column=3, padx=15, pady=5)

    def save(self):
        new_date = self.date_entry.get().strip()
        new_type = self.type_combo.get().strip()
        new_notes = self.notes_entry.get().strip()

        if not new_date or not new_type:
            messagebox.showerror("Ошибка", "Дата и тип не могут быть пустыми!")
            return

        db.update_workout_info(self.workout_id, new_date, new_type, new_notes)
        
        # Эту проверку можно оставить, она не навредит
        if new_type not in db.get_workout_types():
            db.add_workout_type(new_type)

        self.refresh_callback()
        self.window.destroy()


class MuscleGroupWindow:
    def __init__(self, parent, ex_name):
        self.window = tk.Toplevel(parent)
        self.window.title("Новое упражнение")
        self.window.geometry("350x180")
        self.window.transient(parent)
        self.window.grab_set()

        self.result = None # Сюда запишем результат

        frame = ttk.Frame(self.window, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text=f"Упражнение '{ex_name}' не найдено.", font=("Arial", 10, "bold")).pack(pady=(0, 5))
        ttk.Label(frame, text="Укажите группу мышц (выберите или введите):").pack(pady=(0, 5))

        # Получаем список всех уникальных групп мышц из БД
        existing_exercises = db.get_exercises()
        muscles = set()
        for ex in existing_exercises:
            m = ex.get("muscle_group")
            if m: muscles.add(m)
        
        # Сортируем для красоты
        muscles_list = sorted(list(muscles))

        self.muscle_combo = ttk.Combobox(frame, values=muscles_list, width=30)
        self.muscle_combo.pack(pady=5)
        self.muscle_combo.focus()

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="OK", command=self.on_ok).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Отмена", command=self.window.destroy).pack(side="left", padx=10)

    def on_ok(self):
        val = self.muscle_combo.get().strip()
        if val:
            self.result = val
            self.window.destroy()
        else:
            messagebox.showwarning("Внимание", "Введите или выберите группу мышц!", parent=self.window)