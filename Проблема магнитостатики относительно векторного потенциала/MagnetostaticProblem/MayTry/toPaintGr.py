import matplotlib.pyplot as plt
import numpy as np

# Функция для загрузки данных из файла
def load_data_from_file(filename):
    with open(filename, 'r') as file:
        data = [list(map(float, line.split())) for line in file.readlines()]
    return np.array(data)

# Функция для построения контурной диаграммы
def plot_contour(data):
    plt.figure()
    # Создаем сетку координат X и Y
    x = np.linspace(0, data.shape[1]-1, data.shape[1])
    y = np.linspace(0, data.shape[0]-1, data.shape[0])
    X, Y = np.meshgrid(x, y)
    # Строим контурную диаграмму
    plt.contourf(X, Y, data, cmap='viridis')
    plt.colorbar()  # Показываем шкалу цвета
    plt.title("Контурная диаграмма сетки")
    plt.xlabel("Ось X")
    plt.ylabel("Ось Y")
    plt.show()

# Загружаем данные
data = load_data_from_file('output.txt')

# Строим контурную диаграмму
plot_contour(data)
