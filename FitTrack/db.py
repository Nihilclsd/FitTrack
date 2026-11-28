from pymongo import MongoClient
import config

class Database:
    def __init__(self):
        try:
            self.client = MongoClient(config.MONGO_URI)
            self.db = self.client[config.DB_NAME]
            print(f"Успешное подключение к БД: {config.DB_NAME}")
        except Exception as e:
            print(f"Ошибка подключения: {e}")

 # --- Работа с типами тренировок ---
    def add_workout_type(self, type_name):
        """Добавляет новый тип тренировки в справочник"""
        if self.db.workout_types.count_documents({"name": type_name}) == 0:
            self.db.workout_types.insert_one({"name": type_name})
            return True
        return False # Такой тип уже есть

    def get_workout_types(self):
        """Возвращает список названий типов тренировок"""
        return [t["name"] for t in self.db.workout_types.find()]

    # --- Работа с упражнениями ---
    def add_exercise(self, name, muscle_group, load_type):
        """Добавляет новое упражнение в справочник"""
        if self.db.exercises.count_documents({"name": name}) == 0:
            self.db.exercises.insert_one({
                "name": name,
                "muscle_group": muscle_group
            })
            return True
        return False # Такое упражнение уже есть

    def get_exercise_by_name(self, name):
        """Возвращает объект упражнения по его названию"""
        return self.db.exercises.find_one({"name": name})

    def get_exercises(self):
        """Возвращает список всех упражнений"""
        return list(self.db.exercises.find())

    def get_exercise_names(self):
        """Возвращает только названия упражнений (для выпадающего списка)"""
        return [ex["name"] for ex in self.db.exercises.find()]

    def add_workout(self, workout_data):
        # Пример добавления тренировки
        collection = self.db.workouts
        result = collection.insert_one(workout_data)
        print(f"Тренировка добавлена с ID: {result.inserted_id}")

    def get_all_workouts(self):
        return list(self.db.workouts.find())

# Создаем глобальный объект базы для использования в других файлах
db = Database()