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

    def add_workout(self, workout_data):
        # Пример добавления тренировки
        collection = self.db.workouts
        result = collection.insert_one(workout_data)
        print(f"Тренировка добавлена с ID: {result.inserted_id}")

    def get_all_workouts(self):
        return list(self.db.workouts.find())

# Создаем глобальный объект базы для использования в других файлах
db = Database()