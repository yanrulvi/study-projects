import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Cursor

# Функция для чтения файла и преобразования его в массив чисел
def read_file(filename):
    with open(filename, 'r') as file:
        data = file.readlines()
    return np.array([float(line.strip()) for line in data])

# Функция для чтения двумерного массива из файла
def read_2d_file(filename):
    return np.loadtxt(filename)

# Чтение координат и значений потенциала, Mu и J
coordinatesX1 = read_file('20на20/coordinatesX.txt')
BArray1 = read_2d_file('20на20/BArray.txt')
coordinatesX2 = read_file('40на40/coordinatesX.txt')
BArray2 = read_2d_file('40на40/BArray.txt')
coordinatesX3 = read_file('80на80/coordinatesX.txt')
BArray3 = read_2d_file('80на80/BArray.txt')
coordinatesX4 = read_file('150на150/coordinatesX.txt')
BArray4 = read_2d_file('150на150/BArray.txt')
coordinatesX5 = read_file('сгущенка/coordinatesX.txt')
BArray5 = read_2d_file('сгущенка/BArray.txt')


sres = 43

#coordinatesX = coordinatesX[:-sres]
#coordinatesY = coordinatesY[:-sres]
#potentials = potentials[:-sres, :-sres]
#MuArray = MuArray[:-sres, :-sres]
#JArray = JArray[:-sres, :-sres]
#BArray = BArray[:-sres, :-sres]

# Функция для отображения контурного графика с курсором
def plot_contour(ax, X, Y, Z, title):
    contour = ax.contourf(X, Y, Z.T, cmap='viridis')  # Используем Z.T для корректного отображения
    fig.colorbar(contour, ax=ax)
    ax.set_title(title)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    
    # Добавление курсора, который показывает значение функции в точке
    cursor = Cursor(ax, useblit=True, color='red', linewidth=1)

    def format_coord(x, y):
        # Поиск ближайшего индекса
        if (x < X.min() or x > X.max() or y < Y.min() or y > Y.max()):
            return ''
        
        col = np.argmin(np.abs(X[0, :] - x))
        row = np.argmin(np.abs(Y[:, 0] - y))
        
        z = Z[col, row]
        return f'x={x:.2f}, y={y:.2f}, z={z:.10f}'

    ax.format_coord = format_coord

# Функция для отображения 3D-графика
def plot_3d(ax, X, Y, Z, title):
    surf = ax.plot_surface(X, Y, Z.T, cmap='viridis')
    fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5)
    ax.set_title(title)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')

# Создание сетки координат для potentials и JArray
X1 = np.meshgrid(coordinatesX1)
X2 = np.meshgrid(coordinatesX2)
X3 = np.meshgrid(coordinatesX3)
X4 = np.meshgrid(coordinatesX4)
X5 = np.meshgrid(coordinatesX5)

F1 = BArray1[len(X1)//2 + 1]
F2 = BArray2[len(X2)//2 + 1]
F3 = BArray3[len(X3)//2 + 1]
F4 = BArray4[len(X4)//2 + 1]
F5 = BArray5[len(X5)//2 + 1]

#F = BArray[39]


# Создание графика
plt.figure(figsize=(10, 6))

# График 1
plt.plot(X1, F1, label='20', linestyle='-', color='blue')

# График 2
plt.plot(X2, F2, label='40', linestyle='--', color='green')

# График 3
plt.plot(X3, F3, label='80', linestyle='-.', color='red')

# График 4
plt.plot(X4, F4, label='150', linestyle=':', color='purple')

# График 5
plt.plot(X4, F4, label='Сгущенная в центре', linestyle=':', color='purple')

# Добавление заголовка и легенды
plt.title('Графики различных функций')
plt.xlabel('x')
plt.ylabel('y')
plt.legend()

# Показ графика
plt.grid(True)
plt.show()
