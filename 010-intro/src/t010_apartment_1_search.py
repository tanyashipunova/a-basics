import numpy as np
import pandas as pd

data = pd.read_csv("data_example.csv")

def estimate_apartment_price_cascade(
    df: pd.DataFrame, target: dict, min_comparables: int = 5
) -> dict:
    df_clean = df.copy()

    # 1. Подготовка данных и очистка выбросов
    df_clean['price_sqm'] = df_clean['sale_price'] / df_clean['area']
    q_low, q_high = df_clean['price_sqm'].quantile([0.05, 0.95])
    df_clean = df_clean[
        (df_clean['price_sqm'] >= q_low) & (df_clean['price_sqm'] <= q_high)
    ]

    # Индексация цен по времени
    monthly_growth_rate = 0.008
    df_clean['indexed_price_sqm'] = df_clean['price_sqm'] * (
        1 + df_clean['months_ago'] * monthly_growth_rate
    )

    # Расчёт расстояния до всех объектов в базе
    df_clean['distance_km'] = np.sqrt(
        (df_clean['x_km'] - target['x_km']) ** 2
        + (df_clean['y_km'] - target['y_km']) ** 2
    )

    # 2. Каскадный поиск аналогов (от строгих фильтров к мягким)
    search_stages = [
        {
            'name': 'Этап 1: Базовый (1.5 км, 6 мес, тот же тип дома)',
            'radius': 1.5,
            'months': 6,
            'strict_wall': True,
        },
        {
            'name': 'Этап 2: Расширенный радиус (3.0 км, 6 мес, тот же тип дома)',
            'radius': 3.0,
            'months': 6,
            'strict_wall': True,
        },
        {
            'name': 'Этап 3: Глубокая история (3.0 км, 12 мес, тот же тип дома)',
            'radius': 3.0,
            'months': 12,
            'strict_wall': True,
        },
        {
            'name': 'Этап 4: Максимальный охват (5.0 км, 12 мес, любой тип дома)',
            'radius': 5.0,
            'months': 12,
            'strict_wall': False,
        },
    ]

    comparables = pd.DataFrame()
    used_stage = None

    for stage in search_stages:
        # Базовые условия: комнатность, радиус, свежесть сделки
        condition = (
            (df_clean['rooms'] == target['rooms'])
            & (df_clean['distance_km'] <= stage['radius'])
            & (df_clean['months_ago'] <= stage['months'])
        )

        # Добавляем фильтр по типу стен, если этап требует строгого совпадения
        if stage['strict_wall']:
            condition = condition & (
                df_clean['wall_type'] == target['wall_type']
            )

        candidates = df_clean[condition].copy()

        # Если набрали достаточно аналогов — останавливаем расширение
        if len(candidates) >= min_comparables:
            comparables = candidates
            used_stage = stage['name']
            break
        # Запоминаем лучший промежуточный результат на случай, если ни один этап не наберёт минимум
        elif len(candidates) > len(comparables):
            comparables = candidates
            used_stage = stage['name'] + ' (набрано меньше минимума)'

    if len(comparables) == 0:
        return {
            'error': 'Аналоги не найдены даже при максимальном расширении фильтров.'
        }

    # Берем топ-10 ближайших
    comparables = comparables.sort_values('distance_km').head(10)

    # 3. Внесение корректировок
    # Поправка на этаж
    target_is_edge = (target['floor'] == 1) or (
        target['floor'] == target['total_floors']
    )
    comp_is_edge = (comparables['floor'] == 1) | (
        comparables['floor'] == comparables['total_floors']
    )
    k_floor = np.where(
        comp_is_edge & ~int(target_is_edge),
        0.07,
        np.where(~comp_is_edge & target_is_edge, -0.07, 0.0),
    )

    # Поправка на ремонт
    renovation_scores = {
        'без ремонта': -0.10,
        'косметический': 0.0,
        'евроремонт': 0.15,
    }
    k_renovation = renovation_scores[target['renovation']] - comparables[
        'renovation'
    ].map(renovation_scores)

    # Поправка на балкон
    k_balcony = np.where(
        ~comparables['has_balcony'] & target['has_balcony'],
        0.03,
        np.where(comparables['has_balcony'] & ~int(target['has_balcony']), -0.03, 0.0),
    )

    # Поправка на площадь
    k_area = -((target['area'] - comparables['area']) / 10.0) * 0.02

    # НОВАЯ ПОПРАВКА: на тип дома (сработает на Этапе 4, если попадутся дома с другими стенами)
    wall_scores = {'панель': 0.0, 'кирпич': 0.06, 'монолит': 0.10}
    k_wall = wall_scores[target['wall_type']] - comparables['wall_type'].map(
        wall_scores
    )

    # Итоговый коэффициент корректировки
    total_adjustment = k_floor + k_renovation + k_balcony + k_area + k_wall
    comparables['adj_price_sqm'] = comparables['indexed_price_sqm'] * (
        1 + total_adjustment
    )

    # 4. Взвешивание и расчёт
    # Увеличиваем штраф за расстояние и поправки, чтобы дальние/непохожие аналоги меньше влияли на итог
    comparables['weight'] = 1 / (
        (comparables['distance_km'] + 0.1) * (1 + 2 * np.abs(total_adjustment))
    )

    weighted_price_sqm = (
        np.sum(comparables['adj_price_sqm'] * comparables['weight'])
        / comparables['weight'].sum()
    )
    estimated_total_price = weighted_price_sqm * target['area']

    return {
        'estimated_price': round(estimated_total_price, -3),
        'estimated_price_sqm': round(weighted_price_sqm, 0),
        'search_stage': used_stage,
        'comparables_found': len(comparables),
        'comparables_details': comparables[[
            'id',
            'distance_km',
            'wall_type',
            'months_ago',
            'area',
            'adj_price_sqm',
            'weight',
        ]],
    }


# Проверка на "редкой" квартире на окраине (координаты 0.5, 0.5)
rare_apartment = {
    'x_km': 0.5,
    'y_km': 0.5,
    'wall_type': 'монолит',
    'rooms': 3,
    'area': 85.0,
    'floor': 5,
    'total_floors': 16,
    'renovation': 'евроремонт',
    'has_balcony': True,
}

res = estimate_apartment_price_cascade(data, rare_apartment, min_comparables=5)
print(f"Сработал фильтр: {res['search_stage']}")
print(f"Оценочная стоимость: {res['estimated_price']:,.0f} руб.")
print(res['comparables_details'].to_string(index=False))
