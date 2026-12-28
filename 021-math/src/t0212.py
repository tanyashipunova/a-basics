import math

# 1. Сумма i*(i - 1) от 1 до 4
ans1 = sum(i * (i - 1) for i in range(1, 5))
print("1:", ans1)  # 20

# 2. Бесконечный ряд (берём первые 100 членов, этого хватит с запасом для точности)
ans2 = sum(6 * (2 ** (1 - i)) for i in range(1, 101))
print("2:", round(ans2))  # 12

# 3. Произведение 1 / sqrt(j) от 2 до 4
ans3 = math.prod(1 / math.sqrt(j) for j in range(2, 5))
print("3:", f"{ans3:.2f}")  # 0.20

# 4. Сумма произведений (i + j)
ans4 = sum(math.prod(i + j for j in range(2, 5)) for i in range(1, 5))
print("4:", ans4)  # 726

print("-"*50) 

import sympy as sp

n, m, i, j = sp.symbols('n m i j', integer=True, positive=True)
x = sp.IndexedBase('x')

# 5. Двойная сумма sin^2 + cos^2
expr5 = sp.sin(x[i, j])**2 + sp.cos(x[i, j])**2
ans5 = sp.Sum(sp.Sum(sp.simplify(expr5), (j, 1, m)), (i, 1, n)).doit()
print("5:", ans5)  # m*n

# 6. Сумма с логарифмами (используем k как n/2, так как n — чётное)
k = sp.symbols('k', integer=True, positive=True)
# Подставляем 2k вместо n: чётных членов k штук (y_i = 2), нечётных тоже k штук (y_i = -1)
term_even = 2 * sp.log(sp.E) + (1 - 2) * sp.log(1)
term_odd = -1 * sp.log(sp.E) + (1 - (-1)) * sp.log(1)
ans6 = (k * term_even + k * term_odd).subs(k, n / 2)
print("6:", ans6)  # n/2

# 7. Двойное произведение 2 * tg * ctg
expr7 = 2 * sp.tan(x[i, j]) * sp.cot(x[i, j])
ans7 = sp.Product(sp.Product(sp.simplify(expr7), (j, 1, m)), (i, 1, n)).doit()
print("7:", ans7)  # 2**(m*n)
