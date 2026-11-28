from db import db

def main_menu():
    while True:
        print("\n--- FitTrack Меню ---")
        print("1. Добавить тренировку (тест)")
        print("2. Показать все тренировки")
        print("0. Выход")
        
        choice = input("Выберите действие: ")
        
        if choice == "1":
            # Тестовые данные
            workout = {
                "date": "2023-10-27",
                "type": "Силовая",
                "exercises": [
                    {"name": "Жим лежа", "muscle_group": "Грудь", "sets": [{"weight": 60, "reps": 10}]}
                ],
                "notes": "Первая тестовая тренировка"
            }
            db.add_workout(workout)
            
        elif choice == "2":
            workouts = db.get_all_workouts()
            if not workouts:
                print("База пуста.")
            for w in workouts:
                print(f"Дата: {w.get('date')}, Тип: {w.get('type')}")
                
        elif choice == "0":
            print("Выход...")
            break
        else:
            print("Неверный ввод.")

if __name__ == "__main__":
    main_menu()