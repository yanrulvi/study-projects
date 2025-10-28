import numpy as np
import matplotlib.pyplot as plt
import colorama as cl

L = 4
p = 0.3

def find_root(x, parent):
    """Находит корневой элемент множества."""
    while parent[x] != x:
        x = parent[x]
    return x

def union(x, y, parent, rank):
    """Объединяет два множества."""
    root_x = find_root(x, parent)
    root_y = find_root(y, parent)
    if root_x != root_y:
        if rank[root_x] > rank[root_y]:
            parent[root_y] = root_x
        else:
            parent[root_x] = root_y
            if rank[root_x] == rank[root_y]:
                rank[root_y] += 1

def hoshen_kopelman(grid):
    """Реализация алгоритма Хошен-Копельмана."""
    m, n = grid.shape
    parent = list(range(m * n))
    rank = [0] * (m * n)
    
    for i in range(m):
        for j in range(n):
            if grid[i, j] == 1:  # Если узел занят
                # Поиск соседей слева и сверху
                neighbors = []
                if i > 0 and grid[i-1, j] == 1:
                    neighbors.append((i-1) * n + j)
                if j > 0 and grid[i, j-1] == 1:
                    neighbors.append(i * n + (j-1))
                
                min_label = i * n + j
                for neighbor in neighbors:
                    root = find_root(neighbor, parent)
                    if root < min_label:
                        min_label = root
                        
                parent[i * n + j] = min_label
                for neighbor in neighbors:
                    union(min_label, neighbor, parent, rank)
    
    # Минимизация меток
    for i in range(m):
        for j in range(n):
            if grid[i, j] == 1:
                root = find_root(i * n + j, parent)
                grid[i, j] = root + 1  # Смещение на 1 для визуализации

    return grid

def check_percolating_cluster(grid):
    """
    Поиск стягивающего кластера,
    возвращает 1, если нашел,
    иначе 0
    """
    top_row_clusters = set(grid[0, :])  # Множество кластеров в верхнем ряду
    bottom_row_clusters = set(grid[-1, :])  # Множество кластеров в нижнем ряду
    common_clusters = top_row_clusters.intersection(bottom_row_clusters)  # Пересечение множеств
    # Удаляем из рассмотрения незанятые узлы (если используется маркер, например, 0 для незанятых узлов)
    common_clusters.discard(0)
    return len(common_clusters) > 0  # Наличие общего кластера указывает на перколяцию

def plot_multiple_datasets(data_sets, LArray, show_error = False):
    """
    Рисует графики для нескольких наборов данных на одних осях.
    Каждый набор данных состоит из массивов X, Y и ошибок Y.

    Параметры:
    - data_sets (list of tuples): Список кортежей, каждый из которых содержит
      три массива: X, Y и ошибки Y.
    """
    # Создаем фигуру и оси для графика
    fig, ax = plt.subplots()

    # Итерируем по списку наборов данных
    for i, (x, y, yerr) in enumerate(data_sets):
        # Рисуем график с ошибками
        if(show_error):
            ax.errorbar(x, y, yerr=yerr, capsize=5, fmt='-o', label=f'Набор данных L = {LArray[i]}')
        else:
            ax.plot(x, y, '-o', label=f'Набор данных L = {LArray[i]}')

    # Добавляем легенду, заголовок и метки осей
    ax.legend()
    ax.set_title('График зависимости вероятности нахождения стягивающего кластера P от вероятности заполения узла сетки p')
    ax.set_xlabel('p')
    ax.set_ylabel('P')
    ax.grid(True, which='both', linestyle='--', linewidth=0.5)
    # Показываем график
    plt.show()

#Создание ансамбля
def ResultOfAnsambl(grid_size, p, sizeOfAnsambl = 100):
    """
    Возвращает вероятность перколяции и ее среднеквадратичную ошибку

    Параметры:
    -grid_size: размер сетки
    -p: вероятность заполнения узла
    -sizeOfAnsambl: размер ансамбля
    """
    thereAreClaster = 0
    for exp in range(1, sizeOfAnsambl + 1, 1):
        grid = (np.random.rand(grid_size, grid_size) < p).astype(int)
        result = hoshen_kopelman(grid)
        if (check_percolating_cluster(grid)):
            thereAreClaster+=1
    P = thereAreClaster/sizeOfAnsambl
    if(sizeOfAnsambl > 1):
        PError = np.sqrt((thereAreClaster * (1 - P)**2 + (sizeOfAnsambl - thereAreClaster) * P**2)/sizeOfAnsambl/(sizeOfAnsambl - 1))
    else:
        PError = 0.0
    return P, PError

def ToDoExp(countOfSegments, grid_size, sizeOfAnsambl):
    """
    Проведение эксперимента

    Параметры:
    -oountOfSegments: разбиение сетки
    -grid_size: размер сетки
    -sizeOfAnsambl: разбер ансамбля
    """
    pArray = np.concatenate([np.linspace(0, 0.5, 15, endpoint = False),
                             np.linspace(0.5, 0.7, countOfSegments, endpoint = False),
                             np.linspace(0.7, 1, 15)])
    result = []
    errorYArray = []
    for p in pArray:
        print(f"\r                         \rL = {grid_size}, p = {p:.6f}", end = '')
        P, errorY = ResultOfAnsambl(grid_size,p, sizeOfAnsambl)
        result.append(P)
        errorYArray.append(errorY)
    
    return pArray, result, errorYArray

def Interface():
    """
    Функция запуска интерфеса в командной строке/терминале
    """
    while 1:
        print("Добро пожаловать в программу по генерации перколяции и поиска порога перколяции на модели двумерной квадратной сетки\n Выберите режим работы:\n 1) Найти порог перколяции с заданной точностью \n 2) Графики зависимости вероятности возникновения стягивающего кластера от вероятности заполнения узла для разных L\n 3) Наглядное представление двумерной сетки с вероятностью заполнения узлов p\n Для выхода введите любую другую команду")
        command = input()
        if (command == '1'):
            eps = float(input("Введите точность измерения порога перколяции "))
            if (eps <= 0):
                print("Вы ввели отрицательную точность или хотите посчитать с абсолютной точностью, что невозможно численно\n")
                return 0
            ToFindPercolationThreshold(eps)
        elif (command == '2'):
            ToDoMainExp()
        elif (command == '3'):
            ShowTheGrid()
        else:
            print("Выход")
            exit()

def ToFindPercolationThreshold(eps, N = 100):
    """
    Находит порог перколяции для двумерной сетки с заданной точностью
    С каждым шагом увеличивает размер сетки, пока половина длины отрезка D не будет меньше заданной ошибки
    Где D отрезок значений вероятности заполнения узла сетки(Далее р), началом которого является последняя точка,
    на которой функция вероятности обнаружения стягивающего кластера принимает значение 0, а концом - первая точка, на котором та же функция принимает значение 1
    Итоговым значением порога перколяции будет являться середина отрезка, удовлетворяющего заданной точности.
    """
    error = 100
    h = int(0.2*2.5/eps)
    print(f"h = {h}")
    L = 10
    plus = 10
    print("L\t P\t error")
    while (np.abs(error) > eps):
        P, error = ToCountPT(L, h, N)
        if (L >= 100):
            plus = 100
        print(f"\r{L}\t{P:.6f}\t{error:.6f}")
        L += plus
    print(P, error)
    return 1

def ToCountPT(grid_size, h, N):
    pArray, resultArray, errorsY = ToDoExp(h, grid_size, N)
    last_zero_index = WhereZero(resultArray, errorsY)
    first_one_index = WhereOne(resultArray, errorsY)

    firstPoint = pArray[last_zero_index]
    secondPoint = pArray[first_one_index]

    P = (secondPoint - firstPoint) / 2 + firstPoint
    PError = secondPoint - P
    return P, PError

def WhereZero(resultArray, errorsY):
    for i in range(len(resultArray) - 1, -1, -1):
        if ((resultArray[i] - errorsY[i]) <= 0):
            return i
    return 0
def WhereOne(resultArray, errorsY):
    for i in range(0, len(resultArray)):
        if ((resultArray[i] + errorsY[i]) >= 1):
            return i
    return len(resultArray) - 1
def ToDoMainExp():
    """
    Выводит на одних осях графики зависимости вероятности обнаружения стягивающего кластера от вероятности заполнения узла в сетке для разных L
    """
    h = 30
    N = 100
    LArray = np.array(input("Введите значения L для которых вы хотите вывести графики массива, разделенные пробелом: ").split(), dtype=int)
    #thereAreErrors = int(input("Если хотите добавить погрешности на графиках, то напишите 1")) == 1
    datasets = []
    for L in LArray:
        datasets.append(ToDoExp(h, L, N))
    plot_multiple_datasets(datasets, LArray, 0)
    plot_multiple_datasets(datasets, LArray, 1)
    return 1
        

def ShowTheGrid():
    """
    Показывает сетку, где одним цветом обозначены сетки, принадлежавшие одному кластеру.
    """
    grid_size = int(input("Введите размер сетки: "))
    if (grid_size <= 0):
        print("Размер сетки L должен быть больше нуля\n")
        return 0
    p = float(input("Введите вероятность заполнения узла сетки от 0 до 1: "))
    if (p < 0 or p > 1):
        print("Вероятность заполнения узла p должна лежать на отрезке [0,1]\n")
        return 0

    # Настройка сетки LxL с вероятностью занятия узлов p

    grid = (np.random.rand(grid_size, grid_size) < p).astype(int)
    result_large_p08 = hoshen_kopelman(grid)

    # Подготовка цветной сетки для новой вероятности
    unique_labels_p08 = np.unique(result_large_p08)
    label_colors_p08 = {label: np.random.rand(3,) for label in unique_labels_p08 if label != 0}

    color_grid_large_p08 = np.zeros((*result_large_p08.shape, 3))
    for i in range(result_large_p08.shape[0]):
        for j in range(result_large_p08.shape[1]):
            if result_large_p08[i, j] > 0:
                color_grid_large_p08[i, j] = label_colors_p08[result_large_p08[i, j]]
            else:
                color_grid_large_p08[i, j] = [1, 1, 1]

    # Визуализация обновленной сетки
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(color_grid_large_p08, interpolation='nearest', cmap='viridis', aspect='auto')

    widthBlackLine = 2
    if(grid_size >= 100):
        widthBlackLine = 0
    # Обведение каждой клетки черным
    for x in range(grid_size + 1):
        ax.axhline(x - 0.5, lw=widthBlackLine, color='black', zorder=5)
        ax.axvline(x - 0.5, lw=widthBlackLine, color='black', zorder=5)

    plt.xticks([])
    plt.yticks([])
    plt.axis('on')
    plt.grid(False)
    plt.title(f'Перколяционные кластеры на сетке {grid_size}x{grid_size} с p= {p}', fontsize=10, pad=15)
    plt.show()
    
    return 1

Interface()
#ToDoExp(25, 20, 20)
#plot_multiple_datasets([ToDoExp(25, 100, 20)])
