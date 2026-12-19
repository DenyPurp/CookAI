"""
Экспорт сохранённого рецепта в TXT и PDF (пункт 4).

Чистые функции: на вход — объект Recipe, на выход — str (TXT) или bytes (PDF).
Ни DRF, ни HTTP здесь нет: view только отдаёт результат с нужными заголовками.
"""
import io
import os
from pathlib import Path

from django.conf import settings

from .models import Product


# --- общий текст для TXT и PDF ---------------------------------------------

def _allergen_labels(codes):
    """Коды аллергенов → русские подписи в порядке Product.Allergen."""
    labels = dict(Product.Allergen.choices)
    return [labels.get(code, code) for code in codes]


def _recipe_lines(recipe):
    """Список строк — один и тот же состав для TXT и PDF."""
    payload = recipe.payload or {}
    lines = []

    lines.append(payload.get('title') or recipe.title)
    lines.append('')

    meta = []
    if payload.get('servings') is not None:
        meta.append(f"Порции: {payload['servings']}")
    if payload.get('dish_type'):
        meta.append(f"Тип блюда: {payload['dish_type']}")
    if payload.get('meal'):
        meta.append(f"Приём пищи: {payload['meal']}")
    if payload.get('method'):
        meta.append(f"Способ: {payload['method']}")
    if payload.get('difficulty'):
        meta.append(f"Сложность: {payload['difficulty']}")
    if payload.get('cuisine'):
        meta.append(f"Кухня: {payload['cuisine']}")
    if meta:
        lines.append(' | '.join(meta))
        lines.append('')

    lines.append('Ингредиенты:')
    for ing in payload.get('ingredients') or []:
        lines.append(
            f"- {ing.get('name')}: {ing.get('quantity')} {ing.get('unit')}"
        )
    lines.append('')

    lines.append('Шаги:')
    for step in payload.get('steps') or []:
        lines.append(f"{step.get('order')}. {step.get('text')}")
    lines.append('')

    nut = payload.get('nutrition_per_serving') or {}
    lines.append('КБЖУ на порцию:')
    lines.append(
        f"Калории: {nut.get('calories', 0)} ккал | "
        f"Белки: {nut.get('protein', 0)} г | "
        f"Жиры: {nut.get('fat', 0)} г | "
        f"Углеводы: {nut.get('carbs', 0)} г"
    )
    lines.append('')

    allergens = payload.get('allergens') or []
    if allergens:
        lines.append('Аллергены: ' + ', '.join(_allergen_labels(allergens)))
    else:
        lines.append('Аллергены: нет')
    lines.append('')

    if payload.get('notes'):
        lines.append(payload['notes'])

    return lines


# --- TXT --------------------------------------------------------------------

def render_recipe_txt(recipe):
    return '\n'.join(_recipe_lines(recipe)) + '\n'


# --- PDF --------------------------------------------------------------------

_FONT_CANDIDATES = [
    Path(__file__).resolve().parent / 'fonts' / 'DejaVuSans.ttf',
    Path(settings.BASE_DIR) / 'CookAI' / 'fonts' / 'DejaVuSans.ttf',
    Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
    Path('/usr/share/fonts/dejavu/DejaVuSans.ttf'),
    Path('C:/Windows/Fonts/DejaVuSans.ttf'),
]


def _find_cyrillic_font():
    for path in _FONT_CANDIDATES:
        if path.is_file():
            return str(path)
    raise FileNotFoundError(
        "Не найден шрифт с кириллицей. Положите DejaVuSans.ttf в "
        "backend/CookAI/fonts/ или установите пакет dejavu-fonts."
    )


def render_recipe_pdf(recipe):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

    font_path = _find_cyrillic_font()
    pdfmetrics.registerFont(TTFont('DejaVuSans', font_path))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=recipe.title,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'RecipeTitle', parent=styles['Title'],
        fontName='DejaVuSans', fontSize=16, leading=20,
    )
    body_style = ParagraphStyle(
        'RecipeBody', parent=styles['BodyText'],
        fontName='DejaVuSans', fontSize=10.5, leading=15,
    )

    story = []
    for i, line in enumerate(_recipe_lines(recipe)):
        if not line:
            story.append(Spacer(1, 4 * mm))
            continue
        style = title_style if i == 0 else body_style
        # Экранируем HTML-спецсимволы, чтобы Paragraph не ругался.
        safe = (
            line.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
        )
        story.append(Paragraph(safe, style))

    doc.build(story)
    return buffer.getvalue()