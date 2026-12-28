import numpy as np
import pandas as pd

# 1. ГЕНЕРАЦИЯ СИНТЕТИЧЕСКОГО ДАТАФРЕЙМА
np.random.seed(42)
n_samples = 500

# Имитация координат в пределах условного города (в км от центра)
data = pd.DataFrame({
    'id': range(1, n_samples + 1),
    'x_km': np.random.uniform(0, 10, n_samples),
    'y_km': np.random.uniform(0, 10, n_samples),
    'wall_type': np.random.choice(
        ['панель', 'кирпич', 'монолит'], n_samples, p=[0.4, 0.3, 0.3]
    ),
    'rooms': np.random.choice([1, 2, 3], n_samples, p=[0.4, 0.4, 0.2]),
    'total_floors': np.random.choice([5, 9, 16, 25], n_samples),
    'renovation': np.random.choice(
        ['без ремонта', 'косметический', 'евроремонт'], n_samples, p=[0.2, 0.5, 0.3]
    ),
    'has_balcony': np.random.choice([True, False], n_samples, p=[0.7, 0.3]),
    'months_ago': np.random.randint(
        0, 13, n_samples
    ),  # сколько месяцев назад продана
})

# Генерируем реалистичную площадь и этаж
data['area'] = np.round(
    data['rooms'] * 20 + np.random.uniform(10, 25, n_samples), 1
)
data['floor'] = [
    np.random.randint(1, tf + 1) for tf in data['total_floors']
]

# Генерируем базовую цену (условная рыночная логика)
base_price_sqm = 250_000
wall_bonus = data['wall_type'].map(
    {'панель': 0, 'кирпич': 15_000, 'монолит': 25_000}
)
renovation_bonus = data['renovation'].map(
    {'без ремонта': -20_000, 'косметический': 0, 'евроремонт': 35_000}
)
floor_penalty = np.where(
    (data['floor'] == 1) | (data['floor'] == data['total_floors']), -15_000, 0
)
# Чем дальше от точки (5, 5), тем дешевле
dist_from_center = np.sqrt((data['x_km'] - 5) ** 2 + (data['y_km'] - 5) ** 2)
location_discount = dist_from_center * 8_000
# Инфляция: старые сделки дешевле на 0.8% за каждый прошедший месяц
time_discount = data['months_ago'] * 0.008

price_sqm = (
    base_price_sqm
    + wall_bonus
    + renovation_bonus
    + floor_penalty
    - location_discount
) * (1 - time_discount)
# Добавляем случайный рыночный шум и пару выбросов
price_sqm = price_sqm * np.random.normal(1, 0.04, n_samples)
price_sqm.iloc[0] = 50_000  # аномально дешевый выброс
price_sqm.iloc[1] = 800_000  # аномально дорогой выброс

data['sale_price'] = np.round(price_sqm * data['area'], -3)

data.to_csv("data_example.csv")
print("data saved")