import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def clear_frame(parent_frame):
    """Очищает фрейм перед рисованием нового графика"""
    for widget in parent_frame.winfo_children():
        widget.destroy()

def draw_strength_chart(parent_frame, dates, weights, volumes, ex_name):
    """Линейный график для силовых (Вес и Объем по датам)"""
    clear_frame(parent_frame)
    fig, ax1 = plt.subplots(figsize=(8, 5))

    # Ось X - даты
    x = range(len(dates))
    
    # Ось Y1 - Вес (синяя линия)
    color = 'tab:blue'
    ax1.set_xlabel('Тренировки (по порядку)')
    ax1.set_ylabel('Максимальный вес (кг)', color=color)
    ax1.plot(x, weights, color=color, marker='o', label='Вес')
    ax1.tick_params(axis='y', labelcolor=color)
    
    # Ось Y2 - Объем (оранжевая линия)
    ax2 = ax1.twinx()
    color = 'tab:orange'
    ax2.set_ylabel('Объем (Подходы × Повторы)', color=color)
    ax2.plot(x, volumes, color=color, marker='s', linestyle='--', label='Объем')
    ax2.tick_params(axis='y', labelcolor=color)

    # Подписи дат на оси X
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(dates, rotation=45, ha='right')

    plt.title(f"Прогресс: {ex_name}")
    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

def draw_cardio_chart(parent_frame, dates, calories, pulse, ex_name):
    """График для кардио (Калории и Пульс)"""
    clear_frame(parent_frame)
    fig, ax1 = plt.subplots(figsize=(8, 5))

    x = range(len(dates))
    
    color = 'tab:red'
    ax1.set_xlabel('Тренировки (по порядку)')
    ax1.set_ylabel('Сожжено ккал', color=color)
    ax1.bar(x, calories, color=color, alpha=0.6, label='Калории')
    ax1.tick_params(axis='y', labelcolor=color)
    
    ax2 = ax1.twinx()
    color = 'tab:purple'
    ax2.set_ylabel('Пульс (уд/мин)', color=color)
    ax2.plot(x, pulse, color=color, marker='o', linestyle='-', label='Пульс')
    ax2.tick_params(axis='y', labelcolor=color)

    ax1.set_xticks(list(x))
    ax1.set_xticklabels(dates, rotation=45, ha='right')

    plt.title(f"Эффективность: {ex_name}")
    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

def draw_muscle_pie_chart(parent_frame, muscle_data):
    """Круговая диаграмма распределения подходов по группам мышц"""
    clear_frame(parent_frame)
    fig, ax = plt.subplots(figsize=(6, 6))
    
    labels = list(muscle_data.keys())
    sizes = list(muscle_data.values())
    
    # Если данных нет, рисуем заглушку
    if not sizes or sum(sizes) == 0:
        ax.text(0.5, 0.5, 'Нет данных для отображения', ha='center', va='center')
        ax.axis('off')
    else:
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140, colors=plt.cm.Paired.colors)
        ax.axis('equal')  # Чтобы пирог был круглым
        plt.title("Распределение нагрузки по группам мышц")

    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)