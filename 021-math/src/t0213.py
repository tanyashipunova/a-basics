import numpy as np
import matplotlib.pyplot as plt

# Определим функцию
def f(x):
    return 1 / (1 + np.exp(-0.5 * (x - 2)))

# Создадим массив x
x = np.linspace(-5, 10, 1000)

# Вычислим значения y
y = f(x)

# Построим график
plt.figure(figsize=(10, 6))
plt.plot(x, y, 'b-', linewidth=2, label=r'$f(x) = \frac{1}{1 + e^{-0.5(x - 2)}}$')

# Отметим точку перегиба x = 2
plt.plot(2, f(2), 'ro', markersize=8, label=r'Точка перегиба $x = 2$')

# Добавим оси и метки
plt.xlabel(r'$x$')
plt.ylabel(r'$f(x)$')
plt.title(r'График функции $f(x) = \frac{1}{1 + e^{-0.5(x - 2)}}$')
plt.grid(True, alpha=0.3)
plt.legend()

# Укажем, где функция стремится к 0 и 1
plt.annotate(r'$\lim_{x \to -\infty} f(x) = 0$', xy=(-5, 0.01), xytext=(-4, 0.05),
             arrowprops=dict(facecolor='black', shrink=0.05), fontsize=10)
plt.annotate(r'$\lim_{x \to +\infty} f(x) = 1$', xy=(10, 0.99), xytext=(9, 0.95),
             arrowprops=dict(facecolor='black', shrink=0.05), fontsize=10)

# Показываем, где происходит смена вогнутости
plt.text(2, 0.5, r'Точка перегиба $x = 2$', fontsize=12, color='red', ha='center', va='bottom')

# Отобразим
plt.xlim(-5, 10)
plt.ylim(0, 1.1)

plt.show()
