from django.core.management.base import BaseCommand
from CookAI.models import InventoryItem, Product

class Command(BaseCommand):
    help = 'Заполняет базу данных 120+ продуктами с КБЖУ, аллергенами и диетами'

    def handle(self, *args, **kwargs):
        products_data = [
            # --- ОВОЩИ (18) ---
            {"name": "Капуста белокочанная", "calories": 25, "protein": 1.3, "fat": 0.1, "carbs": 5.8, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Огурец", "calories": 15, "protein": 0.8, "fat": 0.1, "carbs": 2.8, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Свёкла", "calories": 43, "protein": 1.6, "fat": 0.2, "carbs": 9.6, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Чеснок", "calories": 149, "protein": 6.4, "fat": 0.5, "carbs": 33.1, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Кабачок", "calories": 17, "protein": 1.2, "fat": 0.3, "carbs": 3.1, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Перец болгарский", "calories": 31, "protein": 1.0, "fat": 0.3, "carbs": 6.0, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Брокколи", "calories": 34, "protein": 2.8, "fat": 0.4, "carbs": 6.6, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Баклажан", "calories": 25, "protein": 1.0, "fat": 0.2, "carbs": 5.9, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Морковь", "calories": 41, "protein": 0.9, "fat": 0.2, "carbs": 9.6, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Лук репчатый", "calories": 40, "protein": 1.1, "fat": 0.1, "carbs": 9.3, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Помидор", "calories": 18, "protein": 0.9, "fat": 0.2, "carbs": 3.9, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Картофель", "calories": 77, "protein": 2.0, "fat": 0.1, "carbs": 17.0, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Тыква", "calories": 26, "protein": 1.0, "fat": 0.1, "carbs": 6.5, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Редис", "calories": 16, "protein": 0.7, "fat": 0.1, "carbs": 3.4, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Спаржа", "calories": 20, "protein": 2.2, "fat": 0.1, "carbs": 3.9, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Кукуруза", "calories": 86, "protein": 3.3, "fat": 1.4, "carbs": 19.0, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Горошек зеленый", "calories": 81, "protein": 5.4, "fat": 0.4, "carbs": 14.5, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Шпинат", "calories": 23, "protein": 2.9, "fat": 0.4, "carbs": 3.6, "category": "овощи", "allergens": [], "is_vegetarian": True, "is_vegan": True},

            # --- ФРУКТЫ (10) ---
            {"name": "Яблоко", "calories": 52, "protein": 0.3, "fat": 0.2, "carbs": 14.0, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Банан", "calories": 89, "protein": 1.1, "fat": 0.3, "carbs": 22.8, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Апельсин", "calories": 47, "protein": 0.9, "fat": 0.1, "carbs": 11.8, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Лимон", "calories": 29, "protein": 1.1, "fat": 0.3, "carbs": 9.3, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Груша", "calories": 57, "protein": 0.4, "fat": 0.1, "carbs": 15.2, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Виноград", "calories": 69, "protein": 0.7, "fat": 0.2, "carbs": 18.1, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Клубника", "calories": 32, "protein": 0.7, "fat": 0.3, "carbs": 7.7, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Черника", "calories": 57, "protein": 0.7, "fat": 0.3, "carbs": 14.5, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Киви", "calories": 61, "protein": 1.1, "fat": 0.5, "carbs": 14.7, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Персик", "calories": 39, "protein": 0.9, "fat": 0.3, "carbs": 9.5, "category": "фрукты", "allergens": [], "is_vegetarian": True, "is_vegan": True},

            # --- КРУПЫ (10) ---
            {"name": "Рис белый сырой", "calories": 344, "protein": 6.7, "fat": 0.7, "carbs": 78.9, "category": "крупы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Гречка сырая", "calories": 343, "protein": 12.6, "fat": 3.3, "carbs": 71.5, "category": "крупы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Овсянка сырая", "calories": 389, "protein": 16.9, "fat": 6.9, "carbs": 66.3, "category": "крупы", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Пшено", "calories": 378, "protein": 11.0, "fat": 4.2, "carbs": 72.8, "category": "крупы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Перловка", "calories": 352, "protein": 9.9, "fat": 1.2, "carbs": 77.7, "category": "крупы", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Булгур", "calories": 342, "protein": 12.3, "fat": 1.3, "carbs": 75.9, "category": "крупы", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Манка", "calories": 360, "protein": 10.3, "fat": 1.0, "carbs": 73.3, "category": "крупы", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Киноа", "calories": 368, "protein": 14.1, "fat": 6.1, "carbs": 64.2, "category": "крупы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Кукурузная крупа", "calories": 337, "protein": 8.3, "fat": 1.2, "carbs": 75.0, "category": "крупы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Макароны сухие", "calories": 371, "protein": 13.0, "fat": 1.5, "carbs": 75.0, "category": "крупы", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},

            # --- МЯСО (8) ---
            {"name": "Говядина", "calories": 250, "protein": 26.0, "fat": 15.0, "carbs": 0.0, "category": "мясо", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Свинина", "calories": 263, "protein": 27.0, "fat": 16.0, "carbs": 0.0, "category": "мясо", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Фарш говяжий", "calories": 254, "protein": 26.0, "fat": 16.0, "carbs": 0.0, "category": "мясо", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Печень говяжья", "calories": 135, "protein": 20.0, "fat": 5.0, "carbs": 4.0, "category": "мясо", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Баранина", "calories": 294, "protein": 25.0, "fat": 21.0, "carbs": 0.0, "category": "мясо", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Кролик", "calories": 173, "protein": 21.0, "fat": 9.0, "carbs": 0.0, "category": "мясо", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Колбаса вареная", "calories": 257, "protein": 12.0, "fat": 22.0, "carbs": 1.5, "category": "мясо", "allergens": ["milk", "soy"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Сосиски", "calories": 266, "protein": 13.0, "fat": 23.0, "carbs": 1.5, "category": "мясо", "allergens": ["milk", "soy", "gluten"], "is_vegetarian": False, "is_vegan": False},

            # --- ПТИЦА (6) ---
            {"name": "Куриная грудка", "calories": 165, "protein": 31.0, "fat": 3.6, "carbs": 0.0, "category": "птица", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Куриное бедро", "calories": 209, "protein": 26.0, "fat": 11.0, "carbs": 0.0, "category": "птица", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Индейка", "calories": 189, "protein": 29.0, "fat": 7.0, "carbs": 0.0, "category": "птица", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Фарш куриный", "calories": 143, "protein": 17.0, "fat": 8.0, "carbs": 0.0, "category": "птица", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Утка", "calories": 337, "protein": 19.0, "fat": 28.0, "carbs": 0.0, "category": "птица", "allergens": [], "is_vegetarian": False, "is_vegan": False},
            {"name": "Куриные крылья", "calories": 222, "protein": 18.0, "fat": 16.0, "carbs": 0.0, "category": "птица", "allergens": [], "is_vegetarian": False, "is_vegan": False},

            # --- РЫБА (8) ---
            {"name": "Лосось", "calories": 208, "protein": 20.0, "fat": 13.0, "carbs": 0.0, "category": "рыба", "allergens": ["fish"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Треска", "calories": 82, "protein": 18.0, "fat": 0.7, "carbs": 0.0, "category": "рыба", "allergens": ["fish"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Минтай", "calories": 72, "protein": 16.0, "fat": 0.9, "carbs": 0.0, "category": "рыба", "allergens": ["fish"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Тунец", "calories": 132, "protein": 28.0, "fat": 1.0, "carbs": 0.0, "category": "рыба", "allergens": ["fish"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Сельдь", "calories": 248, "protein": 18.0, "fat": 19.0, "carbs": 0.0, "category": "рыба", "allergens": ["fish"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Креветки", "calories": 99, "protein": 24.0, "fat": 0.3, "carbs": 0.0, "category": "рыба", "allergens": ["crustaceans"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Скумбрия", "calories": 205, "protein": 19.0, "fat": 14.0, "carbs": 0.0, "category": "рыба", "allergens": ["fish"], "is_vegetarian": False, "is_vegan": False},
            {"name": "Горбуша", "calories": 142, "protein": 21.0, "fat": 6.0, "carbs": 0.0, "category": "рыба", "allergens": ["fish"], "is_vegetarian": False, "is_vegan": False},

            # --- МОЛОЧНЫЙ (9) ---
            {"name": "Молоко 2.5%", "calories": 52, "protein": 2.8, "fat": 2.5, "carbs": 4.7, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Кефир", "calories": 40, "protein": 3.0, "fat": 1.0, "carbs": 4.0, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Творог 5%", "calories": 121, "protein": 17.0, "fat": 5.0, "carbs": 3.0, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Сыр твердый", "calories": 350, "protein": 25.0, "fat": 27.0, "carbs": 0.0, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Йогурт натуральный", "calories": 60, "protein": 4.0, "fat": 3.0, "carbs": 4.5, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Сметана 20%", "calories": 206, "protein": 2.8, "fat": 20.0, "carbs": 3.2, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Ряженка", "calories": 54, "protein": 2.8, "fat": 2.5, "carbs": 4.2, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Сливки 10%", "calories": 118, "protein": 2.8, "fat": 10.0, "carbs": 4.0, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Сыр моцарелла", "calories": 280, "protein": 18.0, "fat": 22.0, "carbs": 2.0, "category": "молочный", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Масло сливочное", "calories": 717, "protein": 0.8, "fat": 81.0, "carbs": 0.1, "category": "масла", "allergens": ["milk"], "is_vegetarian": True, "is_vegan": False},

            # --- ЯЙЦА (3) ---
            {"name": "Яйцо куриное", "calories": 155, "protein": 13.0, "fat": 11.0, "carbs": 1.1, "category": "яйца", "allergens": ["eggs"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Желток", "calories": 322, "protein": 16.0, "fat": 27.0, "carbs": 3.6, "category": "яйца", "allergens": ["eggs"], "is_vegetarian": True, "is_vegan": False},
            {"name": "Белок", "calories": 52, "protein": 11.0, "fat": 0.2, "carbs": 0.7, "category": "яйца", "allergens": ["eggs"], "is_vegetarian": True, "is_vegan": False},

            # --- МАСЛА (4) ---
            {"name": "Оливковое масло", "calories": 884, "protein": 0.0, "fat": 100.0, "carbs": 0.0, "category": "масла", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Подсолнечное масло", "calories": 884, "protein": 0.0, "fat": 100.0, "carbs": 0.0, "category": "масла", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Кокосовое масло", "calories": 892, "protein": 0.0, "fat": 99.0, "carbs": 0.0, "category": "масла", "allergens": [], "is_vegetarian": True, "is_vegan": True},

            # --- БОБОВЫЕ (8) ---
            {"name": "Нут", "calories": 364, "protein": 19.0, "fat": 6.0, "carbs": 61.0, "category": "бобовые", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Горох", "calories": 352, "protein": 24.0, "fat": 1.0, "carbs": 60.0, "category": "бобовые", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Фасоль сухая", "calories": 333, "protein": 24.0, "fat": 1.0, "carbs": 60.0, "category": "бобовые", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Чечевица", "calories": 352, "protein": 25.0, "fat": 1.0, "carbs": 60.0, "category": "бобовые", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Тофу", "calories": 76, "protein": 8.0, "fat": 4.8, "carbs": 1.9, "category": "бобовые", "allergens": ["soy"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Соя", "calories": 446, "protein": 36.0, "fat": 20.0, "carbs": 30.0, "category": "бобовые", "allergens": ["soy"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Маш", "calories": 347, "protein": 24.0, "fat": 1.0, "carbs": 60.0, "category": "бобовые", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Фасоль стручковая", "calories": 31, "protein": 1.8, "fat": 0.1, "carbs": 7.0, "category": "бобовые", "allergens": [], "is_vegetarian": True, "is_vegan": True},

            # --- ХЛЕБ (6) ---
            {"name": "Хлеб цельнозерновой", "calories": 247, "protein": 13.0, "fat": 3.4, "carbs": 41.0, "category": "хлеб", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Хлеб ржаной", "calories": 210, "protein": 6.0, "fat": 1.0, "carbs": 45.0, "category": "хлеб", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Лаваш", "calories": 275, "protein": 8.0, "fat": 1.0, "carbs": 57.0, "category": "хлеб", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Батон", "calories": 264, "protein": 8.0, "fat": 1.0, "carbs": 55.0, "category": "хлеб", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Багет", "calories": 270, "protein": 8.5, "fat": 1.2, "carbs": 56.0, "category": "хлеб", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Хлебцы", "calories": 300, "protein": 10.0, "fat": 2.0, "carbs": 60.0, "category": "хлеб", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},

            # --- ЗЕЛЕНЬ (8) ---
            {"name": "Укроп", "calories": 38, "protein": 2.5, "fat": 1.1, "carbs": 6.3, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Петрушка", "calories": 36, "protein": 3.0, "fat": 0.8, "carbs": 6.3, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Кинза", "calories": 23, "protein": 2.1, "fat": 0.5, "carbs": 3.6, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Базилик", "calories": 23, "protein": 3.2, "fat": 0.6, "carbs": 2.6, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Лук зелёный", "calories": 32, "protein": 1.8, "fat": 0.2, "carbs": 7.3, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Салат листовой", "calories": 15, "protein": 1.4, "fat": 0.2, "carbs": 2.9, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Руккола", "calories": 25, "protein": 2.6, "fat": 0.7, "carbs": 3.7, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Щавель", "calories": 22, "protein": 2.0, "fat": 0.3, "carbs": 3.2, "category": "зелень", "allergens": [], "is_vegetarian": True, "is_vegan": True},

            # --- ГРИБЫ (4) ---
            {"name": "Шампиньоны", "calories": 27, "protein": 4.3, "fat": 1.0, "carbs": 0.1, "category": "грибы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Вешенки", "calories": 33, "protein": 3.3, "fat": 0.4, "carbs": 4.1, "category": "грибы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Опята", "calories": 22, "protein": 2.2, "fat": 1.2, "carbs": 1.2, "category": "грибы", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Белые грибы сухие", "calories": 286, "protein": 30.0, "fat": 4.0, "carbs": 30.0, "category": "грибы", "allergens": [], "is_vegetarian": True, "is_vegan": True},

            # --- ОРЕХИ (6) ---
            {"name": "Грецкий орех", "calories": 654, "protein": 15.0, "fat": 65.0, "carbs": 14.0, "category": "орехи", "allergens": ["nuts"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Миндаль", "calories": 579, "protein": 21.0, "fat": 49.0, "carbs": 22.0, "category": "орехи", "allergens": ["nuts"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Фундук", "calories": 628, "protein": 15.0, "fat": 61.0, "carbs": 17.0, "category": "орехи", "allergens": ["nuts"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Кешью", "calories": 553, "protein": 18.0, "fat": 44.0, "carbs": 30.0, "category": "орехи", "allergens": ["nuts"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Семечки подсолнечника", "calories": 584, "protein": 21.0, "fat": 51.0, "carbs": 20.0, "category": "орехи", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Кунжут", "calories": 573, "protein": 17.0, "fat": 50.0, "carbs": 23.0, "category": "орехи", "allergens": ["sesame"], "is_vegetarian": True, "is_vegan": True},

            # --- БАКАЛЕЯ (12) ---
            {"name": "Мука пшеничная", "calories": 364, "protein": 10.3, "fat": 1.0, "carbs": 76.0, "category": "бакалея", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Сахар", "calories": 387, "protein": 0.0, "fat": 0.0, "carbs": 100.0, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Соль", "calories": 0, "protein": 0.0, "fat": 0.0, "carbs": 0.0, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Томатная паста", "calories": 82, "protein": 4.9, "fat": 0.5, "carbs": 18.9, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Мёд", "calories": 304, "protein": 0.3, "fat": 0.0, "carbs": 82.0, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": False},
            {"name": "Соевый соус", "calories": 53, "protein": 8.0, "fat": 0.0, "carbs": 4.9, "category": "бакалея", "allergens": ["soy", "gluten"], "is_vegetarian": True, "is_vegan": True},
            {"name": "Уксус", "calories": 21, "protein": 0.0, "fat": 0.0, "carbs": 0.9, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Дрожжи", "calories": 105, "protein": 12.0, "fat": 1.0, "carbs": 12.0, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Какао-порошок", "calories": 228, "protein": 19.6, "fat": 13.7, "carbs": 57.9, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Крахмал кукурузный", "calories": 381, "protein": 0.3, "fat": 0.1, "carbs": 91.0, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Разрыхлитель", "calories": 53, "protein": 0.0, "fat": 0.0, "carbs": 21.0, "category": "бакалея", "allergens": [], "is_vegetarian": True, "is_vegan": True},
            {"name": "Молоко овсяное", "calories": 45, "protein": 1.0, "fat": 1.5, "carbs": 6.7, "category": "бакалея", "allergens": ["gluten"], "is_vegetarian": True, "is_vegan": True},
        ]

        self.stdout.write("Начинаем заполнение базы...")
        
        created_count = 0
        updated_count = 0

        for data in products_data:
            obj, created = Product.objects.update_or_create(
                name=data["name"],
                defaults={
                    "calories": data["calories"],
                    "protein": data["protein"],
                    "fat": data["fat"],
                    "carbs": data["carbs"],
                    "category": data["category"],
                    "allergens": data.get("allergens", []),
                    "is_vegetarian": data.get("is_vegetarian", False),
                    "is_vegan": data.get("is_vegan", False),
                }
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self._merge_duplicate_butter()

        self.stdout.write(self.style.SUCCESS(
            f"Готово! Создано: {created_count}, Обновлено: {updated_count}. Всего в списке: {len(products_data)}"
        ))

    def _merge_duplicate_butter(self):
        """Оставить одно имя сливочного масла; инвентарь с дубля перенести."""
        canonical_name = "Масло сливочное"
        duplicate_name = "Сливочное масло"
        duplicate = Product.objects.filter(name=duplicate_name).first()
        if duplicate is None:
            return

        canonical = Product.objects.filter(name=canonical_name).first()
        if canonical is None:
            duplicate.name = canonical_name
            duplicate.save(update_fields=['name'])
            return

        for item in InventoryItem.objects.filter(product=duplicate):
            existing = InventoryItem.objects.filter(
                user=item.user, product=canonical,
            ).first()
            if existing:
                item.delete()
            else:
                item.product = canonical
                item.save(update_fields=['product'])
        duplicate.delete()