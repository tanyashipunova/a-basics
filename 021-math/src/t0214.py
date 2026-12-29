#  Функции и обратные им

import sympy as sp

x = sp.symbols('x')
y = sp.symbols('y')

# y = e**x -> x = ln y
inv1 = sp.solve(sp.E**x - y, x)[0]

# y = x^e, x> -> x = y^(1/e)
inv2 = sp.solve(x**sp.Symbol('e') - y, x)[0]

# y =  2x - 1 -> x = (y + 1) / 2
inv3 = sp.solve(2*x - 1 - y, x)[0]

# y = x^2, x <= 0 -> x = -sqrt(y)
inv4 = -sp.sqrt(y)

# Выводим результаты
print(inv1)
print(inv2)
print(inv3)
print(inv4)
