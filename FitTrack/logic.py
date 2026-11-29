from db import db
from tkinter import simpledialog

class WorkoutLogic:
    @staticmethod
    def validate_inputs(ex_name, weight_str, sets_str, reps_str):
        """Проверяет данные и возвращает (успех, вес, подходы, повторы, ошибка)"""
        if not ex_name:
            return False, None, None, None, "Введите название упражнения!"
        if not sets_str or not reps_str:
            return False, None, None, None, "Укажите количество подходов и повторений!"

        try:
            sets_val = int(sets_str)
            reps_val = int(reps_str)
            if sets_val <= 0 or reps_val <= 0:
                raise ValueError
        except ValueError:
            return False, None, None, None, "Подходы и повторы должны быть целыми числами больше нуля!"

        weight_val = None
        if weight_str:
            try:
                weight_val = float(weight_str)
                if weight_val <= 0: raise ValueError
            except ValueError:
                return False, None, None, None, "Вес должен быть числом больше нуля (или оставьте пустым)!"

        return True, weight_val, sets_val, reps_val, None

    @staticmethod
    def check_and_add_exercise(ex_name):
        """Проверяет наличие упражнения и спрашивает группу мышц, если его нет"""
        existing = db.get_exercise_by_name(ex_name)
        if not existing:
            muscle = simpledialog.askstring("Новое упражнение", f"Упражнение '{ex_name}' не найдено.\nУкажите группу мышц:")
            if not muscle:
                return False
            db.add_exercise(ex_name, muscle)
        return True

    @staticmethod
    def sort_workouts_by_date(workouts):
        """Сортирует список тренировок по дате (сначала новые)"""
        # Формат даты у нас "ГГГГ-ММ-ДД", поэтому обычная сортировка строк сработает идеально
        return sorted(workouts, key=lambda x: x.get("date", ""), reverse=True)

    @staticmethod
    def prepare_workout_doc(rows_data, w_date, w_type, notes):
        """Группирует подходы в структуру для MongoDB"""
        exercises_dict = {}
        for values in rows_data:
            ex_name = str(values[0])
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

        return {
            "date": w_date,
            "type": w_type,
            "exercises": list(exercises_dict.values()),
            "notes": notes
        }