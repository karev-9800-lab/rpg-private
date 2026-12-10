"""Извлечение контекста из команды пользователя."""
import re
from datetime import datetime, date, timedelta
from typing import Dict, Optional

# Маппинг месяцев → номер
MONTHS = {
    'январ': 1, 'янв': 1,
    'феврал': 2, 'фев': 2,
    'март': 3, 'мар': 3,
    'апрел': 4, 'апр': 4,
    'ма': 5, 'май': 5,
    'июн': 6, 'июнь': 6,
    'июл': 7, 'июль': 7,
    'август': 8, 'авг': 8,
    'сентябр': 9, 'сен': 9,
    'октябр': 10, 'окт': 10,
    'ноябр': 11, 'ноя': 11,
    'декабр': 12, 'дек': 12,
}


def extract_context(command: str) -> Dict:
    """Извлекает контекст: срок, бюджет, материалы, уровень.
    
    Возвращает:
    {
        'deadline': datetime или None,
        'duration_days': int или None,
        'budget': str или None,
        'has_course': bool,
        'level': str (beginner/intermediate/expert),
        'extra_details': [список строк]
    }
    """
    cmd = command.lower()
    ctx = {
        'deadline': None,
        'duration_days': None,
        'budget': None,
        'has_course': False,
        'level': 'beginner',
        'extra_details': [],
    }

    # ── Срок: "до конца сентября", "к декабрю", "до 15 октября" ──
    # Вариант 1: "до конца <месяца>"
    m = re.search(r'до\s+конц[аы]\s+(\w+)', cmd)
    if m:
        month_str = m.group(1)
        month_num = None
        for key, val in MONTHS.items():
            if month_str.startswith(key):
                month_num = val
                break
        if month_num:
            today = date.today()
            year = today.year
            # Если месяц уже прошёл в этом году — следующий год
            if month_num < today.month or (month_num == today.month and today.day > 25):
                year += 1
            # Последний день месяца
            if month_num == 12:
                last_day = date(year, 12, 31)
            else:
                last_day = date(year, month_num + 1, 1) - timedelta(days=1)
            ctx['deadline'] = datetime.combine(last_day, datetime.min.time())
            ctx['duration_days'] = (last_day - today).days

    # Вариант 2: "к <месяцу>", "до <месяца>"
    if not ctx['deadline']:
        m = re.search(r'(?:к|до)\s+(\w+)(?:[а-я]*)?$', cmd)
        if m:
            month_str = m.group(1)
            for key, val in MONTHS.items():
                if month_str.startswith(key):
                    today = date.today()
                    year = today.year
                    if val < today.month:
                        year += 1
                    if val == 12:
                        target = date(year, 12, 31)
                    else:
                        target = date(year, val + 1, 1) - timedelta(days=1)
                    ctx['deadline'] = datetime.combine(target, datetime.min.time())
                    ctx['duration_days'] = (target - today).days
                    break

    # Вариант 3: "за N месяцев/недель/дней"
    if not ctx['deadline']:
        m = re.search(r'за\s+(\d+)\s+(месяц|месяцев|месяца|недел|недель|недели|день|дней|дня)', cmd)
        if m:
            num = int(m.group(1))
            unit = m.group(2)
            if 'месяц' in unit or 'месяцев' in unit or 'месяца' in unit:
                days = num * 30
            elif 'недел' in unit:
                days = num * 7
            else:
                days = num
            ctx['duration_days'] = days
            ctx['deadline'] = datetime.now() + timedelta(days=days)

    # Вариант 4: "до N-го <месяца>" или "до <числа> <месяца>"
    if not ctx['deadline']:
        m = re.search(r'до\s+(\d{1,2})\s+(\w+)', cmd)
        if m:
            day = int(m.group(1))
            month_str = m.group(2)
            for key, val in MONTHS.items():
                if month_str.startswith(key):
                    today = date.today()
                    year = today.year
                    target = date(year, val, min(day, 28))
                    if target < today:
                        target = date(year + 1, val, min(day, 28))
                    ctx['deadline'] = datetime.combine(target, datetime.min.time())
                    ctx['duration_days'] = (target - today).days
                    break

    # ── Бюджет: "бюджет 100к", "вложить 50000", "100 000 руб" ──
    m = re.search(r'(?:бюджет|вложит|капитал|сумма)[^\d]*(\d[\d\s.,]*)', cmd)
    if m:
        amount = m.group(1).strip().replace(' ', '').replace(',', '')
        if amount:
            ctx['budget'] = amount
    if not ctx['budget']:
        m = re.search(r'(\d[\d\s.,]*)\s*(?:руб|₽|rub|\$|usd|тыс|k)', cmd)
        if m:
            amount = m.group(1).strip().replace(' ', '').replace(',', '')
            if amount:
                if 'тыс' in cmd[m.start():m.end()+5] or 'k' in cmd[m.start():m.end()+5]:
                    ctx['budget'] = str(int(amount) * 1000)
                else:
                    ctx['budget'] = amount

    # ── Курс/материалы ──
    if any(w in cmd for w in ['есть курс', 'пройти курс', 'курс на', 'книг']):
        ctx['has_course'] = True

    # ── Уровень ──
    if any(w in cmd for w in ['новичок', 'начинающ', 'с нуля', 'никогда']):
        ctx['level'] = 'beginner'
    elif any(w in cmd for w in ['опыт', 'уже делал', 'знаком с', 'знаю']):
        ctx['level'] = 'intermediate'
    elif any(w in cmd for w in ['продвинут', 'эксперт', 'профи']):
        ctx['level'] = 'expert'

    # ── Дополнительные детали (после запятых, в скобках) ──
    # Извлекаем фразы в скобках
    for match in re.finditer(r'\(([^)]+)\)', command):
        ctx['extra_details'].append(match.group(1).strip())

    return ctx


def format_context_summary(ctx: Dict) -> str:
    """Форматирует контекст для описания задачи."""
    parts = []

    if ctx['deadline']:
        d = ctx['deadline'].date()
        parts.append(f"📅 Срок: до {d.strftime('%d.%m.%Y')}")
        if ctx['duration_days']:
            parts.append(f"⏳ Длительность: {ctx['duration_days']} дней")

    if ctx['budget']:
        parts.append(f"💰 Бюджет: {ctx['budget']} руб")

    if ctx['has_course']:
        parts.append(f"📚 Есть учебные материалы")

    level_ru = {
        'beginner': 'Начинающий',
        'intermediate': 'С опытом',
        'expert': 'Продвинутый'
    }
    parts.append(f"🎯 Уровень: {level_ru.get(ctx['level'], 'Не указан')}")

    for detail in ctx['extra_details']:
        parts.append(f"📝 {detail}")

    return '\n'.join(parts)
