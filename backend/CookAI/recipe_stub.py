"""
Заглушка генератора рецептов (пункт 4, без модели).

Чистые функции: на вход — список позиций инвентаря (dict) и провалидированные
фильтры (dict), на выход — dict рецепта формы из раздела 4 ТЗ.

Ни DRF, ни БД, ни HTTP, ни внешних моделей здесь нет: позже этот модуль
заменится вызовом своей модели с тем же входом и тем же выходом.
"""
from decimal import Decimal, InvalidOperation


# --- закрытые наборы из раздела 2 -------------------------------------------

DISH_TYPE_LABELS = {
    'soup': 'суп',
    'salad': 'салат',
    'main': 'горячее',
    'side': 'гарнир',
    'breakfast': 'блюдо на завтрак',
    'dessert': 'десерт',
    'snack': 'закуска',
    'drink': 'напиток',
}

METHOD_LABELS = {
    'boil': 'варка',
    'fry': 'жарка',
    'bake': 'запекание',
    'stew': 'тушение',
    'steam': 'на пару',
    'raw': 'без готовки',
    'mix': 'смешать',
}

APPLIANCE_LABELS = {
    'stove': 'плита',
    'oven': 'духовка',
    'microwave': 'микроволновка',
    'blender': 'блендер',
    'multicooker': 'мультиварка',
    'kettle': 'чайник',
    'none': 'без приборов',
}

# Порядок аллергенов — как в Product.Allergen, чтобы объединение было стабильным.
ALLERGEN_ORDER = [
    'gluten', 'milk', 'eggs', 'fish', 'crustaceans',
    'nuts', 'peanuts', 'soy', 'sesame',
]

# Группы категорий для выбора «основы» (раздел 3, шаг 5).
BASE_CATEGORIES = {'крупы', 'бобовые', 'хлеб'}
PROTEIN_CATEGORIES = {'мясо', 'птица', 'рыба', 'яйца', 'молочный', 'тофу'}
VEG_CATEGORIES = {'овощи', 'грибы'}
OIL_CATEGORY = 'масла'

SALT_NAME = 'Соль'

# Масса-заглушка для pcs (раздел 3, шаг 10).
EGG_NAME_HINT = 'яйц'
EGG_MASS_G = 50
DEFAULT_PCS_MASS_G = 100


class RecipeGenerationError(Exception):
    """Ошибка генерации, которую view превращает в 400 с текстом."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


# --- умолчания фильтров -----------------------------------------------------

def _with_defaults(filters):
    """Подставить умолчания из раздела 2, не мутируя исходный dict."""
    f = dict(filters or {})
    f.setdefault('dish_type', None)
    f.setdefault('meal', None)
    f.setdefault('method', None)
    f.setdefault('appliances', [])
    f.setdefault('servings', 2)
    f.setdefault('difficulty', None)
    f.setdefault('budget', None)
    f.setdefault('cuisine', 'any')
    f.setdefault('exclude_product_ids', [])
    f.setdefault('kbju_goal', None)
    f.setdefault('allergens', [])
    f.setdefault('diet', 'none')

    # Заглушка ставит свои умолчания там, где ТЗ разрешает «любое».
    if f['dish_type'] is None:
        f['dish_type'] = 'main'
    if f['method'] is None:
        f['method'] = 'stew'
    if f['difficulty'] is None:
        f['difficulty'] = 'easy'
    if f['cuisine'] is None:
        f['cuisine'] = 'any'
    if f['diet'] is None:
        f['diet'] = 'none'
    if f['servings'] is None:
        f['servings'] = 2
    if f['appliances'] is None:
        f['appliances'] = []
    if f['exclude_product_ids'] is None:
        f['exclude_product_ids'] = []
    if f['allergens'] is None:
        f['allergens'] = []
    return f


# --- отбор кандидатов -------------------------------------------------------

def _passes_diet(item, diet):
    allergens = set(item.get('allergens') or [])
    if diet == 'vegetarian':
        return bool(item.get('is_vegetarian'))
    if diet == 'vegan':
        return bool(item.get('is_vegan'))
    if diet == 'gluten_free':
        return 'gluten' not in allergens
    if diet == 'lactose_free':
        return 'milk' not in allergens
    if diet == 'none' or not diet:
        return True
    # Неизвестная диета — сюда не попадёт: сериализатор отсеет раньше.
    return True


def _filter_candidates(inventory_items, filters):
    excluded_ids = set(filters.get('exclude_product_ids') or [])
    forbidden_allergens = set(filters.get('allergens') or [])
    diet = filters.get('diet') or 'none'

    result = []
    for item in inventory_items:
        if item['product_id'] in excluded_ids:
            continue
        item_allergens = set(item.get('allergens') or [])
        if item_allergens & forbidden_allergens:
            continue
        if not _passes_diet(item, diet):
            continue
        result.append(item)
    return result


# --- выбор продуктов --------------------------------------------------------

def _pick_products(candidates):
    """
    До 6 продуктов: по одному из каждой группы-основы, остальное по имени.
    Соль добавляется отдельно, даже сверх шести.
    Возвращает (chosen_list, salt_item_or_None).
    """
    salt = None
    rest = []
    for item in candidates:
        if item['name'].strip().lower() == SALT_NAME.lower():
            if salt is None:
                salt = item
        else:
            rest.append(item)

    chosen = []
    chosen_ids = set()

    def take_from(categories):
        for item in rest:
            if item['product_id'] in chosen_ids:
                continue
            if item.get('category') in categories:
                chosen.append(item)
                chosen_ids.add(item['product_id'])
                return

    take_from(BASE_CATEGORIES)
    take_from(PROTEIN_CATEGORIES)
    take_from(VEG_CATEGORIES)
    take_from({OIL_CATEGORY})

    # Добрать остальное по имени до 6.
    for item in sorted(rest, key=lambda x: x['name'].lower()):
        if len(chosen) >= 6:
            break
        if item['product_id'] in chosen_ids:
            continue
        chosen.append(item)
        chosen_ids.add(item['product_id'])

    return chosen, salt


# --- количество -------------------------------------------------------------

def _to_decimal(value):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal('0')


def _quantity_for(item, servings, is_salt=False):
    """
    Количество по разделу 3, шаг 6. Не больше, чем лежит в инвентаре.
    Возвращает число (int для g/ml/pcs после округления вниз).
    """
    available = _to_decimal(item.get('quantity'))
    unit = item.get('unit')

    if is_salt:
        if unit == 'g':
            limit = Decimal(2) * Decimal(servings)
            qty = min(available, limit)
            return max(int(qty), 1)
        # соль не в граммах — берём как есть, но не меньше 1
        qty = min(available, Decimal(servings))
        return max(int(qty), 1)

    category = item.get('category')
    is_base = category in BASE_CATEGORIES or category in PROTEIN_CATEGORIES

    if unit in ('g', 'ml'):
        per_serving = 80 if is_base else 40
        limit = Decimal(per_serving) * Decimal(servings)
        qty = min(available, limit)
        return max(int(qty), 1)

    if unit == 'pcs':
        limit = Decimal(servings)
        qty = min(available, limit)
        return max(int(qty), 1)

    # Неизвестная единица — не должны сюда попасть, но на всякий случай.
    qty = min(available, Decimal(servings))
    return max(int(qty), 1)


# --- шаги -------------------------------------------------------------------

def _build_steps(chosen, method, appliances, servings):
    """
    4 шаблонных шага с подстановкой имён. Для raw/mix шаг с нагревом не пишем.
    order идёт с 1 без дыр.
    """
    names = [item['name'] for item in chosen]
    first = names[0] if names else 'основу'
    others = ', '.join(names[1:]) if len(names) > 1 else ''

    method_label = METHOD_LABELS.get(method, 'тушение')
    appliance_label = 'без приборов'
    real_appliances = [a for a in (appliances or []) if a != 'none']
    if real_appliances:
        appliance_label = ', '.join(
            APPLIANCE_LABELS.get(a, a) for a in real_appliances
        )

    steps_text = []

    # Шаг 1 — подготовка.
    if method in ('raw', 'mix'):
        steps_text.append(f"Подготовьте продукты: {', '.join(names)}.")
    else:
        steps_text.append(f"Нарежьте и подготовьте: {', '.join(names)}.")

    # Шаг 2 — нагрев/смешивание.
    if method in ('raw', 'mix'):
        steps_text.append("Смешайте подготовленные продукты в удобной посуде.")
    else:
        steps_text.append(f"Разогрейте посуду ({appliance_label}).")

    # Шаг 3 — основной процесс.
    if method in ('raw', 'mix'):
        steps_text.append("Дайте блюду настояться пару минут.")
    else:
        if method == 'boil':
            steps_text.append(f"Варите {first} до готовности.")
        elif method == 'fry':
            steps_text.append(f"Обжарьте {first} до румяной корочки.")
        elif method == 'bake':
            steps_text.append(f"Запеките {first} в духовке до готовности.")
        elif method == 'steam':
            steps_text.append(f"Готовьте {first} на пару до готовности.")
        else:  # stew по умолчанию
            steps_text.append(f"Тушите {first} до готовности.")

    # Шаг 4 — финал.
    if others:
        steps_text.append(
            f"Добавьте {others}, посолите и разложите на {servings} порций."
        )
    else:
        steps_text.append(f"Посолите и разложите на {servings} порций.")

    # Для raw/mix получилось 4 шага тоже; порядок 1..4 без дыр.
    return [
        {'order': i + 1, 'text': text}
        for i, text in enumerate(steps_text)
    ]


# --- КБЖУ -------------------------------------------------------------------

def _mass_for_nutrition(item, quantity):
    """Масса в граммах для расчёта КБЖУ. ml = 1:1, pcs — заглушка."""
    unit = item.get('unit')
    qty = _to_decimal(quantity)
    if unit in ('g', 'ml'):
        return qty
    if unit == 'pcs':
        if EGG_NAME_HINT in item['name'].lower():
            return qty * Decimal(EGG_MASS_G)
        return qty * Decimal(DEFAULT_PCS_MASS_G)
    return qty


def _round1(value):
    return float(round(value, 1))


def _nutrition_per_serving(chosen, quantities, servings):
    """
    Сумма по выбранным продуктам: значение_на_100г * масса / 100.
    Делим на servings, округляем до 1 знака. Числа — float, не Decimal.
    """
    total_cal = Decimal('0')
    total_prot = Decimal('0')
    total_fat = Decimal('0')
    total_carbs = Decimal('0')

    for item in chosen:
        qty = quantities[item['product_id']]
        mass = _mass_for_nutrition(item, qty)
        factor = mass / Decimal(100)
        total_cal += _to_decimal(item.get('calories')) * factor
        total_prot += _to_decimal(item.get('protein')) * factor
        total_fat += _to_decimal(item.get('fat')) * factor
        total_carbs += _to_decimal(item.get('carbs')) * factor

    s = Decimal(servings)
    return {
        'calories': _round1(total_cal / s),
        'protein': _round1(total_prot / s),
        'fat': _round1(total_fat / s),
        'carbs': _round1(total_carbs / s),
    }


# --- аллергены --------------------------------------------------------------

def _recipe_allergens(chosen):
    present = set()
    for item in chosen:
        present.update(item.get('allergens') or [])
    return [code for code in ALLERGEN_ORDER if code in present]


# --- публичный вход ---------------------------------------------------------

def generate_recipe(inventory_items, filters):
    """
    Собрать рецепт-заглушку.

    :param inventory_items: список dict (см. docstring модуля)
    :param filters: dict фильтров из раздела 2 (можно неполный)
    :return: dict рецепта из раздела 4
    :raises RecipeGenerationError: на 400-случаях
    """
    if not inventory_items:
        raise RecipeGenerationError("Инвентарь пуст — добавьте продукты")

    f = _with_defaults(filters)
    servings = int(f['servings'])
    if servings < 1:
        raise RecipeGenerationError("servings должно быть не меньше 1")

    candidates = _filter_candidates(inventory_items, f)
    if not candidates:
        raise RecipeGenerationError("После фильтров не осталось продуктов")

    chosen, salt = _pick_products(candidates)

    # Соль добавляем в конец списка ингредиентов, даже сверх шести.
    ingredients_source = list(chosen)
    if salt is not None:
        ingredients_source.append(salt)

    # Количества.
    quantities = {}
    for item in ingredients_source:
        is_salt = salt is not None and item['product_id'] == salt['product_id']
        quantities[item['product_id']] = _quantity_for(item, servings, is_salt=is_salt)

    # Название: «Черновик: {подпись dish_type} из {имя первого основного продукта}».
    main_item = None
    for item in chosen:
        if item.get('category') in BASE_CATEGORIES or item.get('category') in PROTEIN_CATEGORIES:
            main_item = item
            break
    if main_item is None and chosen:
        main_item = chosen[0]
    main_name = main_item['name'] if main_item else 'продуктов'
    title = f"Черновик: {DISH_TYPE_LABELS.get(f['dish_type'], f['dish_type'])} из {main_name}"

    ingredients = [
        {
            'product_id': item['product_id'],
            'name': item['name'],
            'quantity': quantities[item['product_id']],
            'unit': item['unit'],
        }
        for item in ingredients_source
    ]

    steps = _build_steps(
        chosen,
        f['method'],
        f['appliances'],
        servings,
    )

    nutrition = _nutrition_per_serving(chosen, quantities, servings)
    allergens = _recipe_allergens(chosen)

    return {
        'title': title,
        'servings': servings,
        'dish_type': f['dish_type'],
        'meal': f['meal'],
        'method': f['method'],
        'appliances': list(f['appliances']),
        'difficulty': f['difficulty'],
        'cuisine': f['cuisine'],
        'ingredients': ingredients,
        'steps': steps,
        'nutrition_per_serving': nutrition,
        'allergens': allergens,
        'notes': (
            "Рецепт собран заглушкой без модели. "
            "Состав взят из инвентаря с учётом фильтров."
        ),
    }