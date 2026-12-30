from functools import cmp_to_key
import sympy as sp

x = sp.Symbol('x', positive=True)

# Набор функций, включая те, что имеют одинаковую асимптотику
functions = [
    100_000 * x,          # Линейная
    3 * x + 50,           # Тоже линейная (попадет в одну группу с предыдущей)
    x**2,                 # Квадратичная
    5 * x**2 - 10 * x,    # Тоже квадратичная
    sp.log(x, 2),         # Логарифм по основанию 2
    sp.log(x, 10) + 100,  # Логарифм по основанию 10 (константа не меняет класс)
    2**x,                 # Показательная
    2**(x + 3),           # Тоже 2^x (так как 2^(x+3) = 8 * 2^x)
    sp.factorial(x),      # Факториальная
    sp.Integer(500),      # Константа
    sp.Integer(1)         # Тоже константа
]

def compare_growth(f, g):
    """Сравнивает асимптотику f и g при x -> oo."""
    ratio_limit = sp.limit(f / g, x, sp.oo)
    if ratio_limit == 0:
        return -1
    elif ratio_limit == sp.oo or ratio_limit == -sp.oo:
        return 1
    return 0

# 1. Сначала сортируем функции от медленных к быстрым
sorted_funcs = sorted(functions, key=cmp_to_key(compare_growth))

# 2. Группируем соседние функции с одинаковой скоростью роста
groups = []
for func in sorted_funcs:
    # Если групп еще нет или текущая функция растет быстрее последней группы — создаем новую
    if not groups or compare_growth(groups[-1][0], func) != 0:
        groups.append([func])
    else:
        groups[-1].append(func)

# Выводим результат
print("Классы скорости роста (от самых медленных к самым быстрым):\n")
for i, group in enumerate(groups, 1):
    # Выделяем главный член (асимптотику) первой функции в группе для наглядности
    big_o_term = sp.Order(group[0], (x, sp.oo)).expr
    funcs_str = ",  ".join(str(f) for f in group)
    print(f"Группа {i} [~ {big_o_term}]:")
    print(f"   {funcs_str}\n")
