PRIORITY_XP = {1: 50, 5: 20, 9: 10, "default": 20}
DISCIPLINE_XP = {
    'подъем': 10, 'отжиманий': 15, 'приседаний': 15,
    'основная тренировка': 20, 'калистеника': 20, 'торс и руки': 20,
    'ноги и пресс': 20, 'силовая': 20, 'растяжка': 20, 'пробежка': 20,
    'холодный душ': 15, 'холодная ванна': 20, 'медитация': 15,
    'чтение': 20, 'duolingo': 10, 'смонтировать': 20, 'выложить ролик': 20,
    'вечерняя прогулка': 15, 'прогулка': 15, 'подготовка ко сну': 10,
    'книга': 15, 'самовнушение': 15, 'курсы': 15, 'дневник благодарностей': 10,
}
PENALTY_MULTIPLIER = 0.4
MAIN_TASK_BONUS = 100
MAIN_TASK_PENALTY = 40
GOLD_PER_XP_RATIO = 1
STREAK_MULTIPLIERS = {3: 1.2, 7: 1.5, 14: 2.0, 30: 3.0}
QUALITY_POINTS_MAP = {
    'калистеника': [('strength',15),('agility',10),('speed',5)],
    'торс и руки': [('strength',15),('speed',10),('agility',5)],
    'пробежка 10': [('endurance',20),('speed',10)],
    'пробежка': [('endurance',15),('flexibility',5)],
    'ноги и пресс': [('strength',15),('flexibility',10)],
    'силовая растяжка': [('strength',10),('flexibility',15)],
    'растяжка': [('flexibility',20),('strength',5)],
    'отжима': [('strength',8),('agility',2)],
    'приседа': [('strength',8),('agility',2)],
    'холодный душ': [('endurance',5),('agility',5)],
    'медитац': [('flexibility',5),('agility',5)],
    'чтение': [('flexibility',5)],
    'прогулк': [('endurance',5),('flexibility',5)],
}
CALENDARS = {
    "задачи": "general", "ежедневные задачи": "daily",
    "ежемесячное": "monthly", "Финансы": "finance",
    "Дисциплина": "discipline", "Награды": "rewards",
}
PROGRESSIVE_ACHIEVEMENTS = {
    'pushups': {'name':'💪 Силач','category':'sport','levels':[
        {'target':100,'reward':'Сходить в баню/сауну','budget':10000},
        {'target':300,'reward':'Купить спорт. снаряд','budget':20000},
        {'target':500,'reward':'Абонемент в зал на месяц','budget':30000}]},
    'runs': {'name':'🏃 Бегун','category':'sport','levels':[
        {'target':50,'reward':'Новая спортивная форма','budget':10000},
        {'target':100,'reward':'Профессиональные кроссовки','budget':20000},
        {'target':200,'reward':'Участие в забеге','budget':30000}]},
    'cold_showers': {'name':'❄️ Морж','category':'sport','levels':[
        {'target':100,'reward':'Абонемент на массаж','budget':10000},
        {'target':200,'reward':'Абонемент в банный комплекс','budget':20000},
        {'target':500,'reward':'Путешествие в горы','budget':30000}]},
    'stretching': {'name':'🧘 Гуттаперцевый','category':'sport','levels':[
        {'target':30,'reward':'Массажный ролл','budget':10000},
        {'target':100,'reward':'Коврик для йоги премиум','budget':20000},
        {'target':300,'reward':'Абонемент на йогу','budget':30000}]},
    'books': {'name':'📖 Книжный червь','category':'learning','levels':[
        {'target':20,'reward':'Новая электронная книга','budget':10000},
        {'target':50,'reward':'Стол для работы','budget':20000},
        {'target':100,'reward':'Уютное кресло','budget':30000}]},
    'courses': {'name':'🎓 Студент','category':'learning','levels':[
        {'target':30,'reward':'Онлайн-курс по хобби','budget':10000},
        {'target':60,'reward':'Профессиональный сертификат','budget':20000},
        {'target':100,'reward':'Курс повышения квалификации','budget':30000}]},
    'duolingo': {'name':'🦉 Полиглот','category':'learning','levels':[
        {'target':100,'reward':'Ресторан национальной кухни','budget':10000},
        {'target':200,'reward':'Книги на иностранном языке','budget':20000},
        {'target':365,'reward':'Поездка в страну языка','budget':100000}]},
    'meditations': {'name':'🧘 Дзен-мастер','category':'spirit','levels':[
        {'target':50,'reward':'СПА-процедуры','budget':10000},
        {'target':150,'reward':'Абонемент на медитации','budget':20000},
        {'target':365,'reward':'Ретрит на выходные','budget':30000}]},
    'walks': {'name':'🌅 Рассветный странник','category':'spirit','levels':[
        {'target':50,'reward':'Билет на природу','budget':10000},
        {'target':150,'reward':'Рюкзак для походов','budget':20000},
        {'target':365,'reward':'Путешествие','budget':30000}]},
}
LEVEL_ACHIEVEMENTS = {
    1000: ("🔥 Новичок","Ты набрал первые 1000 XP!"),
    2000: ("⚔️ Искатель","2000 XP — путь только начинается!"),
    5000: ("🌟 Герой","5000 XP! Ты настоящий герой!"),
    10000: ("💎 Легенда","10000 XP! Легенда возвращается!"),
    20000: ("⚡ Избранный","20000 XP! Ты избранный!"),
    50000: ("🎮 Бог RPG","50000 XP! Абсолютный чемпион!"),
}
