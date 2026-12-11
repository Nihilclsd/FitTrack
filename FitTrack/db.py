from pymongo import MongoClient
from bson.objectid import ObjectId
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
    def add_exercise(self, name, muscle_group):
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

    def update_workout_info(self, workout_id, new_date, new_type, new_notes):
        """Обновляет дату, тип и заметки тренировки"""
        self.db.workouts.update_one(
            {"_id": ObjectId(workout_id)},
            {"$set": {
                "date": new_date, 
                "type": new_type, 
                "notes": new_notes
            }}
        )

    def delete_workout(self, workout_id):
        """Удаляет тренировку по ID"""
        self.db.workouts.delete_one({"_id": ObjectId(workout_id)})

    def get_profile(self):
        """Возвращает данные профиля (если нет, создает пустой)"""
        profile = self.db.profile.find_one()
        if not profile:
            profile = {
                "name": "Пользователь",
                "weight": 70.0,
                "target_calories": 500,
                "target_pulse": 120
            }
            self.db.profile.insert_one(profile)
        return profile

    def update_profile(self, name, weight, target_calories, target_pulse):
        """Обновляет данные профиля"""
        self.db.profile.update_one(
            {}, 
            {"$set": {
                "name": name,
                "weight": weight,
                "target_calories": target_calories,
                "target_pulse": target_pulse
            }}
        )    
# Создаем глобальный объект базы для использования в других файлах
db = Database()