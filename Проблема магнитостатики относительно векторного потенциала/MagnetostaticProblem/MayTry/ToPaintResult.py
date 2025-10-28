import numpy as np
from bokeh.plotting import figure, show, output_file, gridplot
from bokeh.models import HoverTool
from bokeh.palettes import Viridis256

def load_data(filename):
    """ Загружаем данные из файла """
    return np.loadtxt(filename)

def main():
    potentials = load_data('potentials.txt')
    MuArray = load_data('MuArray.txt')
    JArray = load_data('JArray.txt')
    coordinatesX = load_data('coordinatesX.txt')
    coordinatesY = load_data('coordinatesY.txt')

    # Разбиваем координаты на x и y
    x = coordinatesX.flatten()
    y = coordinatesY.flatten()
    diff_x = np.diff(x)
    diff_y = np.diff(y)
    pot = potentials.flatten()
    Mu = MuArray.flatten()
    J = JArray.flatten()

    # Настройка вывода в HTML файл
    output_file("contour_plot.html")

    # Создание фигуры для отображения
    p1 = figure(title="Контурный график потенциалов", tools="wheel_zoom,pan,reset,save",
               x_axis_label='X', y_axis_label='Y', tooltips=[("x", "$x"), ("y", "$y"), ("pot", "@image")], toolbar_location=None)
    p2 = figure(title="Контурный график mu", tools="wheel_zoom,pan,reset,save",
               x_axis_label='X', y_axis_label='Y', tooltips=[("diff_x", "$x"), ("diff_y", "$y"), ("Mu", "@image")])
    p3 = figure(title="Контурный график J", tools="wheel_zoom,pan,reset,save",
               x_axis_label='X', y_axis_label='Y', tooltips=[("x", "$x"), ("y", "$y"), ("J", "@image")])

    # Рисуем контурный график
    p1.image(image=[potentials], x=min(x), y=min(y), dw=max(x)-min(x), dh=max(y)-min(y), palette=Viridis256)
    p2.image(image=[MuArray], x=min(x), y=min(y), dw=max(x)-min(x), dh=max(y)-min(y), palette=Viridis256)
    p3.image(image=[JArray], x=min(x), y=min(y), dw=max(x)-min(x), dh=max(y)-min(y), palette=Viridis256)

    # Добавление интерактивности с исправленным методом
    #p1.scatter(x, y, size=5, color="black", alpha=0.2)
    #p2.scatter(x, y, size=5, color="white", alpha=0.2)
    #p3.scatter(x, y, size=5, color="white", alpha=0.2)

    # Добавление интерактивного инструмента для просмотра данных при наведении
    #hover = HoverTool()
    #hover.tooltips=[('X', '@x'), ('Y', '@y'), ('Potential', '@image')]
    #p1.add_tools(hover)

    layout = gridplot([[p1, p2, p3]])

    show(layout)

if __name__ == "__main__":
    main()
