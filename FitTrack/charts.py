import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def draw_exercise_chart(parent_frame, dates, volumes, weights, ex_name):
    """Строит график и встраивает его в указанный фрейм Tkinter"""
    # Очищаем старый график, если был
    for widget in parent_frame.winfo_children():
        widget.destroy()

    fig, ax = plt.subplots(figsize=(8, 5))
    
    # Точечный график
    scatter = ax.scatter(volumes, weights, c=range(len(weights)), cmap='viridis', s=100, alpha=0.7)
    ax.plot(volumes, weights, color='gray', linestyle='--', alpha=0.5)

    ax.set_title(f"Прогресс: {ex_name}")
    ax.set_xlabel("Объем (Подходы × Повторы)")
    ax.set_ylabel("Вес (кг)")
    ax.grid(True, linestyle='--', alpha=0.6)

    cbar = fig.colorbar(scatter, ax=ax)
    cbar.set_label('Порядковый номер тренировки')

    # Встраиваем в Tkinter
    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)