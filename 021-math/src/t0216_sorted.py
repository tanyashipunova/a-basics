from functools import cmp_to_key
import sympy as sp

# Объявляем символьную переменную x (положительную, стремящуюся к бесконечности)
x = sp.Symbol('x', positive=True)

# Список функций (задаются как символьные выражения, а не через def)
functions = [
    100_000 * x,      # Линейная с большим коэффициентом
    x**2,             # Квадратичная
    sp.log(x)**10,    # Полилогарифмическая
    2**x,             # Показательная
    sp.factorial(x),  # Факториальная
    x * sp.log(x),    # Линеаритмическая
    sp.sqrt(x),       # Корневая
    sp.Integer(500)   # Константа
]

def compare_growth(f, g):
    """
    Сравнивает скорость роста f и g при x -> oo.
    Возвращает:
      -1, если f растет медленнее g
       1, если f растет быстрее g
       0, если скорость роста одинаковая (отличаются только на константу)
    """
    ratio_limit = sp.limit(f / g, x, sp.oo)
    
    if ratio_limit == 0:
        return -1
    elif ratio_limit == sp.oo or ratio_limit == -sp.oo:
        return 1
    else:
        return 0

# Сортируем список от самой медленной функции к самой быстрой
sorted_functions = sorted(functions, key=cmp_to_key(compare_growth))

print("Функции в порядке возрастания скорости роста:")
for i, func in enumerate(sorted_functions, 1):
    print(f"{i}. {func}")
