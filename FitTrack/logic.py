from db import db
from tkinter import simpledialog
from bson.objectid import ObjectId
ALLOWED_WORKOUT_TYPES = ["Силовая", "Кардио", "Растяжка", "Другое"]
from dialogs import MuscleGroupWindow 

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
    def check_and_add_exercise_and_get_muscle(ex_name, parent_window=None, w_type="Силовая"):
        """Проверяет наличие упражнения. Если нет — спрашивает группу мышц (кроме кардио/растяжки)"""
        existing = db.get_exercise_by_name(ex_name)
        if not existing:
            # Если это Кардио или Растяжка, не мучаем пользователя, ставим "Все тело"
            if w_type in ["Кардио", "Растяжка", "Другое"]:
                muscle = "Все тело"
                db.add_exercise(ex_name, muscle)
                return True, muscle
            
            # Для силовых спрашиваем группу мышц
            from dialogs import MuscleGroupWindow
            dialog = MuscleGroupWindow(parent_window, ex_name)
            if parent_window:
                parent_window.wait_window(dialog.window)
            else:
                dialog.window.wait_window()
            
            muscle = dialog.result
            if not muscle:
                return False, None
                
            db.add_exercise(ex_name, muscle)
            return True, muscle
        return True, existing.get("muscle_group", "Не указана")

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

    @staticmethod
    def get_filtered_history(search_text, filter_type, filter_muscle="Все"):
        """Возвращает два списка: тренировки и детали (подходы) с учетом фильтров"""
        workouts = db.get_all_workouts()
        workouts = WorkoutLogic.sort_workouts_by_date(workouts)

        filtered_workouts = []
        found_details = []

        for w in workouts:
            w_type = w.get("type", "Неизвестно")
            w_date = w.get("date", "Неизвестно")
            w_id = str(w["_id"])

            # 1. Фильтр по типу тренировки
            if filter_type != "Все" and w_type != filter_type:
                continue

            # 2. Проверяем, подходит ли тренировка под поиск и фильтр мышц
            has_matching_exercise = False
            exercise_details = [] # Временный список для деталей этой тренировки

            for ex in w.get("exercises", []):
                ex_name = ex.get("name", "?")
                
                # Проверка на поиск
                if search_text and search_text not in ex_name.lower():
                    continue
                
                # Получаем группу мышц
                ex_info = db.get_exercise_by_name(ex_name)
                muscle = ex_info.get("muscle_group", "Не указана") if ex_info else "Не указана"

                # Проверка на фильтр мышц
                if filter_muscle != "Все" and muscle != filter_muscle:
                    continue

                # Если мы дошли сюда, значит упражнение подходит под все фильтры
                has_matching_exercise = True

                for s in ex.get("sets", []):
                    weight = s.get("weight", "?")
                    if weight is None: weight = "Свой вес"
                    sets_count = s.get("sets_count", "?") 
                    reps = s.get("reps", "?")
                    exercise_details.append((w_id, w_date, w_type, ex_name, muscle, weight, sets_count, reps))

            # Если в тренировке есть хотя бы одно подходящее упражнение — добавляем её в левую таблицу
            if has_matching_exercise:
                filtered_workouts.append((w_id, w_date, w_type, w.get("notes", "")))
                found_details.extend(exercise_details) # Добавляем её детали в общий список

        return filtered_workouts, found_details

    @staticmethod
    def update_workout_set(workout_id, old_values, new_values):
        """Обновляет подход в MongoDB (удаляет старый, добавляет новый)"""
        old_ex_name = old_values[0]
        old_weight = None if old_values[1] == "Свой вес" else float(old_values[1])
        old_sets = int(old_values[2])
        old_reps = int(old_values[3])
        
        new_ex_name = new_values[0]
        new_weight = None if new_values[1] == "Свой вес" else float(new_values[1])
        new_sets = int(new_values[2])
        new_reps = int(new_values[3])

        workout = db.db.workouts.find_one({"_id": ObjectId(workout_id)})
        if not workout: return False

        # 1. Удаляем старый подход
        for ex in workout.get("exercises", []):
            if ex.get("name") == old_ex_name:
                for s in ex.get("sets", []):
                    if s.get("weight") == old_weight and s.get("sets_count") == old_sets and s.get("reps") == old_reps:
                        ex["sets"].remove(s)
                        break
                if not ex["sets"]:
                    workout["exercises"].remove(ex)
                break

        # 2. Добавляем новый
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

        # 3. Сохраняем
        db.db.workouts.update_one(
            {"_id": ObjectId(workout_id)},
            {"$set": {"exercises": workout["exercises"]}}
        )
        return True