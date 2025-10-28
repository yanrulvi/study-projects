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
coordinatesX = read_file('coordinatesX.txt')
coordinatesY = read_file('coordinatesY.txt')
potentials = read_2d_file('potentials.txt')
MuArray = read_2d_file('MuArray.txt')
JArray = read_2d_file('JArray.txt')
BArray = read_2d_file('BArray.txt')

sres = 43

#coordinatesX = coordinatesX[:-sres]
#coordinatesY = coordinatesY[:-sres]
#potentials = potentials[:-sres, :-sres]
#MuArray = MuArray[:-sres, :-sres]
#JArray = JArray[:-sres, :-sres]
#BArray = BArray[:-sres, :-sres]

# Функция для отображения контурного графика с курсором
def plot_contour(ax, X, Y, Z, title):
    levels = np.linspace(Z.min(), Z.max(), 50)
    contour = ax.contourf(X, Y, Z.T, levels = levels, cmap='viridis')  # Используем Z.T для корректного отображения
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
X, Y = np.meshgrid(coordinatesX, coordinatesY)
F = BArray[len(X)//2 - 1]
#F = BArray[39]


# Создание сетки координат для MuArray
X_mid = (coordinatesX[:-1] + coordinatesX[1:]) / 2
Y_mid = (coordinatesY[:-1] + coordinatesY[1:]) / 2
X_mu, Y_mu = np.meshgrid(X_mid, Y_mid)

# Создание фигуры и осей для трех графиков
fig, axes = plt.subplots(1, 1, figsize=(10, 8))

# Построение контурных графиков для U(x,y), Mu(x,y) и J(x,y)
print(len(F))
print(X[0])


#plot_contour(axes[0, 0], X, Y, potentials, 'U(x,y)')
#plot_contour(axes[0, 1], X_mu, Y_mu, MuArray, 'Mu(x,y)')
#plot_contour(axes[1, 0], X, Y, JArray, 'J(x,y)')

# Построение контурных графиков для U(x,y) и Mu(x,y)
#ax1 = fig.add_subplot(2, 2, 1, projection='3d')
#plot_3d(ax1, X, Y, potentials, 'U(x,y)')

#ax2 = fig.add_subplot(2, 2, 2, projection='3d')
#plot_3d(ax2, X_mu, Y_mu, MuArray, 'Mu(x,y)')


axes.scatter(X[0], F, s=1, c='red', alpha=0.5)
#plot_contour(axes, X, Y, BArray, 'B(x,y)')

# Построение 3D-графиков для J(x,y) и B(x,y)
#ax3 = fig.add_subplot(2, 2, 3, projection='3d')
#plot_3d(ax3, X, Y, JArray, 'J(x,y)')

#ax4 = fig.add_subplot(1, 1, 1, projection='3d')
#plot_3d(ax4, X, Y, BArray, 'B(x,y)')

# Отображение графиков
plt.tight_layout()
plt.show()
