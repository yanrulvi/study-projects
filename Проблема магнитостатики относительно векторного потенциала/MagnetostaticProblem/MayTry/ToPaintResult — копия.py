import numpy as np
from bokeh.plotting import figure, show, output_file, gridplot
from bokeh.models import HoverTool
from bokeh.palettes import Viridis256

def load_data(filename):
    """ Загружаем данные из файла """
    return np.loadtxt(filename)

def create_plot(title, x, y, potentials, tooltip):
    """ Создает и возвращает настроенный контурный график """
    p = figure(title=title, tools="wheel_zoom,pan,reset,save",
               x_axis_label='X', y_axis_label='Y', tooltips=tooltip)
    p.image(image=[potentials], x=min(x), y=min(y), dw=max(x)-min(x), dh=max(y)-min(y), palette=Viridis256)
    p.scatter(x, y, size=5, color="white", alpha=0.2)
    hover = HoverTool()
    hover.tooltips=[('X', '@x'), ('Y', '@y'), ('Potential', '@image')]
    p.add_tools(hover)
    return p

def main():
    potentials = load_data('potentials.txt')
    coordinates = load_data('coordinates.txt')
    MuArray = load_data('MuArray.txt')
    JArray = load_data('JArray.txt')

    # Разбиваем координаты на x и y
    x = coordinates[:, 0::2].flatten()
    y = coordinates[:, 1::2].flatten()
    pot = potentials.flatten()
    Mu = MuArray.flatten()
    J = JArray.flatten()

    # Настройка вывода в HTML файл
    output_file("contour_plot.html")

    # Создание трех графиков
    tooltips = [("x", "$x"), ("y", "$y"), ("pot", "@image")]
    p1 = create_plot("Поле потенциала", x, y, potentials, tooltips)
    p2 = create_plot("Поле 1/Mu", x, y, Mu, tooltips)
    p3 = create_plot("Конфигурация токов", x, y, J, tooltips)

    # Создаем layout с тремя графиками
    layout = gridplot([[p1, p2, p3]])

    show(layout)

if __name__ == "__main__":
    main()
