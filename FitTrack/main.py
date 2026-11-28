import tkinter as tk
from gui import FitTrackApp

def main():
    # Создаем главное окно Tkinter
    root = tk.Tk()
    
    # Запускаем наше приложение FitTrack
    app = FitTrackApp(root)
    
    # Запускаем бесконечный цикл отображения окна
    root.mainloop()

if __name__ == "__main__":
    main()