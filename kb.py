# kb.py
# База знаний экспертной системы - содержит все правила и их описания
# Определяет логику рекомендаций на основе пользовательских предпочтений

from engine import Rule

# Вспомогательная функция для проверки активности
def has_activity(facts, activity_name):
    """Проверяет, выбрана ли указанная активность пользователем"""
    """Проверяет, выбрана ли указанная активность пользователем"""
    return activity_name in facts.get('activities', [])

# Словарь с описаниями правил для понятного вывода в UI
rule_descriptions = {}

def rules():
    """
    Возвращает список всех правил экспертной системы.
    
    Структура каждого правила:
    - Условие (лямбда-функция, проверяющая факты)
    - Действие (функция, добавляющая баллы стране и причины)
    - Страна/страны рекомендации
    - Причина (текстовое объяснение)
    - Вес (сколько баллов добавляет правило)
    - Приоритет (порядок выполнения)
    - Описание (детальное пояснение для UI)
    
    Правила сгруппированы по категориям для лучшей читаемости.
    """
    all_rules = []
    
    def add_rule(name, condition, countries, reason, score, priority, description=None):
        """
        Вспомогательная функция для создания правила.
        
        Аргументы:
        - name: уникальный идентификатор правила
        - condition: функция-условие (lambda facts -> bool)
        - countries: строка или список строк с названиями стран
        - reason: краткое объяснение правила
        - score: вес правила (положительный или отрицательный)
        - priority: приоритет выполнения
        - description: детальное описание для UI
        """
        # Нормализуем страны к списку
        if isinstance(countries, str):
            countries = [countries]
        
        # Создаем действие правила
        def rule_action(engine, rule_name, 
                       countries=countries, reason=reason, score=score):
            # Для каждой страны из списка добавляем баллы и причину
            for country in countries:
                rec = engine.recommendations[country]
                rec['score'] += score
                rec['reasons'].append(f"{reason} ({rule_name})")
        
        # Создаем и добавляем правило
        rule = Rule(name, condition, rule_action, priority)
        all_rules.append(rule)
        
        # Сохраняем описание для UI
        rule_descriptions[name] = description or reason
        
        return rule
    
    # ========== ГРУППА 1: ПРАВИЛА ДЛЯ ОДИНОЧНЫХ ПУТЕШЕСТВЕННИКОВ ==========
    
    # Позитивные правила для одиночек
    add_rule(
        "SOLO_BEACH_SOCIAL",
        lambda f: f.get('travel_type') == 'solo' and has_activity(f, 'beach') 
                  and f.get('budget') in ('medium', 'high'),
        ["Thailand", "Indonesia", "Spain", "Portugal", "Mexico"],
        "Пляжные направления с социальной атмосферой для одиночек",
        1.4, 10,
        "Для одиночных путешественников важна возможность знакомств и общения. "
        "Эти страны имеют развитую hostel-культуру и много активностей."
    )
    
    add_rule(
        "SOLO_CULTURE_SAFE",
        lambda f: f.get('travel_type') == 'solo' and has_activity(f, 'culture') 
                  and f.get('prefer_safety', True),
        ["Japan", "Singapore", "Taiwan", "South Korea", "Czech Republic"],
        "Безопасные культурные направления для самостоятельных путешественников",
        1.3, 9,
        "Высокий уровень безопасности и развитая туристическая инфраструктура "
        "делают эти страны идеальными для solo travelers."
    )
    
    # Негативные правила для одиночек (чего избегать)
    add_rule(
        "NOT_SOLO_LUXURY_RESORTS",
        lambda f: f.get('travel_type') == 'solo' and f.get('budget') == 'high' 
                  and has_activity(f, 'beach'),
        ["Maldives", "Seychelles", "Mauritius", "Bora Bora"],
        "Люксовые курорты не подходят для одиночных путешественников",
        -1.2, 11,
        "Элитные курорты ориентированы на пары и семьи. "
        "Одиночкам будет скучно, а цены на single occupancy часто завышены."
    )
    
    # ========== ГРУППА 2: ПРАВИЛА ДЛЯ ПАР ==========
    
    add_rule(
        "COUPLE_ROMANTIC_BEACH",
        lambda f: f.get('travel_type') == 'couple' and has_activity(f, 'beach') 
                  and f.get('budget') in ('medium', 'high'),
        ["Maldives", "Seychelles", "Greece", "Italy", "France"],
        "Романтические пляжные направления для пар",
        1.7, 10,
        "Идеальные места для романтического отдыха: уединенные пляжи, "
        "люксовые отели, романтическая атмосфера."
    )
    
    add_rule(
        "COUPLE_CULTURE_ROMANCE",
        lambda f: f.get('travel_type') == 'couple' and has_activity(f, 'culture') 
                  and f.get('budget') != 'low',
        ["France", "Italy", "Spain", "Portugal", "Japan"],
        "Культурно-романтические направления",
        1.4, 9,
        "Страны с богатой культурой, романтической атмосферой и "
        "отличной кухней для пар."
    )
    
    # ========== ГРУППА 3: ПРАВИЛА ДЛЯ СЕМЕЙ ==========
    
    add_rule(
        "FAMILY_SAFE_BEACH",
        lambda f: f.get('travel_type') == 'family' and has_activity(f, 'beach') 
                  and f.get('prefer_safety', True),
        ["Spain", "Portugal", "Greece", "Croatia", "Cyprus", "Turkey"],
        "Безопасные пляжные курорты для семей с детьми",
        1.5, 10,
        "Страны с пологими пляжами, чистой водой, развитой инфраструктурой "
        "и медицинским обслуживанием."
    )
    
    add_rule(
        "FAMILY_ALL_INCLUSIVE",
        lambda f: f.get('travel_type') == 'family' and f.get('budget') in ('medium', 'high'),
        ["Turkey", "Egypt", "Dominican Republic", "Mexico", "Greece"],
        "Отели all-inclusive для беззаботного семейного отдыха",
        1.2, 8,
        "Пакетные туры с питанием и развлечениями - оптимальный выбор "
        "для отдыха с детьми."
    )
    
    # ========== ГРУППА 4: ПРАВИЛА ПО БЮДЖЕТУ ==========
    
    # Низкий бюджет
    add_rule(
        "BUDGET_LOW_EUROPE",
        lambda f: f.get('budget') == 'low' and f.get('max_flight_time') in ('short', 'medium', 'any'),
        ["Bulgaria", "Romania", "Hungary", "Poland", "Czech Republic"],
        "Бюджетные европейские направления",
        1.1, 7,
        "Страны с низкой стоимостью проживания, питания и развлечений."
    )
    
    add_rule(
        "BUDGET_LOW_ASIA",
        lambda f: f.get('budget') == 'low' and f.get('max_flight_time') in ('medium', 'long', 'any'),
        ["Vietnam", "Thailand", "Indonesia", "Philippines", "Cambodia"],
        "Бюджетные азиатские направления",
        1.3, 8,
        "Оптимальное соотношение цены и качества, дешевые перелеты, "
        "низкая стоимость жизни."
    )
    
    # Высокий бюджет
    add_rule(
        "BUDGET_HIGH_LUXURY",
        lambda f: f.get('budget') == 'high',
        ["Switzerland", "Monaco", "Dubai", "Singapore", "Japan", "Norway"],
        "Люксовые направления для взыскательных путешественников",
        1.6, 9,
        "Премиум сервис, эксклюзивные отели, высочайший уровень комфорта."
    )
    
    # ========== ГРУППА 5: ПРАВИЛА ПО СЕЗОНУ ==========
    
    # Лето
    add_rule(
        "SEASON_SUMMER_BEACH",
        lambda f: f.get('season') == 'summer' and has_activity(f, 'beach'),
        ["Spain", "Italy", "Greece", "Croatia", "Turkey", "Portugal"],
        "Летние пляжные направления Средиземноморья",
        1.4, 9,
        "Идеальная летняя погода, теплое море, развитая пляжная инфраструктура."
    )
    
    # Зима
    add_rule(
        "SEASON_WINTER_SKI",
        lambda f: f.get('season') == 'winter' and has_activity(f, 'skiing'),
        ["Austria", "Switzerland", "France", "Italy", "Japan", "Canada"],
        "Зимние горнолыжные курорты",
        1.5, 9,
        "Лучшие горнолыжные трассы, гарантированный снег, развитая инфраструктура."
    )
    
    add_rule(
        "SEASON_WINTER_SUN",
        lambda f: f.get('season') == 'winter' and has_activity(f, 'beach'),
        ["Thailand", "Vietnam", "Sri Lanka", "UAE", "Egypt", "Dominican Republic"],
        "Теплые направления для побега от зимы",
        1.3, 8,
        "Тропический климат круглый год, идеально для зимнего отдыха."
    )
    
    # ========== ГРУППА 6: ПРАВИЛА ПО АКТИВНОСТЯМ ==========
    
    # Пляжный отдых
    add_rule(
        "ACTIVITY_BEACH_TROPICAL",
        lambda f: has_activity(f, 'beach') and f.get('climate') in ('tropical', 'any'),
        ["Thailand", "Philippines", "Indonesia", "Maldives", "Seychelles"],
        "Тропические пляжи с белым песком",
        1.3, 8,
        "Идеальные условия для пляжного отдыха: мягкий песок, чистая вода, пальмы."
    )
    
    # Культура и история
    add_rule(
        "ACTIVITY_CULTURE_EUROPE",
        lambda f: has_activity(f, 'culture') and f.get('max_flight_time') in ('short', 'medium'),
        ["Italy", "France", "Spain", "Greece", "Portugal", "UK"],
        "Богатое культурное наследие Европы",
        1.4, 8,
        "Многовековая история, архитектура, музеи, гастрономия."
    )
    
    add_rule(
        "ACTIVITY_CULTURE_ASIA",
        lambda f: has_activity(f, 'culture') and f.get('budget') in ('low', 'medium'),
        ["Vietnam", "Cambodia", "Laos", "Myanmar", "Indonesia"],
        "Древние азиатские цивилизации",
        1.2, 7,
        "Уникальные храмовые комплексы, древние традиции, восточная философия."
    )
    
    # Походы и природа
    add_rule(
        "ACTIVITY_HIKING_NOVICE",
        lambda f: has_activity(f, 'hiking') and f.get('budget') in ('low', 'medium'),
        ["Nepal", "Vietnam", "Peru", "Costa Rica", "Georgia"],
        "Доступные треккинговые маршруты",
        1.1, 7,
        "Маршруты для начинающих и среднего уровня, доступные по цене."
    )
    
    add_rule(
        "ACTIVITY_HIKING_ADVANCED",
        lambda f: has_activity(f, 'hiking') and f.get('budget') in ('medium', 'high'),
        ["New Zealand", "Chile", "Argentina", "Canada", "Norway"],
        "Сложные горные маршруты",
        1.5, 9,
        "Профессиональные трекки, альпинизм, дикая природа."
    )
    
    # Дайвинг
    add_rule(
        "ACTIVITY_DIVING_CORAL",
        lambda f: has_activity(f, 'diving') and f.get('climate') == 'tropical',
        ["Egypt", "Thailand", "Philippines", "Indonesia", "Australia"],
        "Лучшие места для дайвинга",
        1.4, 8,
        "Коралловые рифы, разнообразная морская фауна, хорошая видимость."
    )
    
    # Сафари
    add_rule(
        "ACTIVITY_SAFARI_AFRICA",
        lambda f: has_activity(f, 'safari') and f.get('budget') in ('medium', 'high'),
        ["Kenya", "Tanzania", "South Africa", "Botswana", "Namibia"],
        "Африканское сафари",
        1.6, 9,
        "Наблюдение за дикими животными в естественной среде обитания."
    )
    
    # Ночная жизнь
    add_rule(
        "ACTIVITY_NIGHTLIFE_PARTY",
        lambda f: has_activity(f, 'nightlife') or has_activity(f, 'party'),
        ["Spain", "Thailand", "Germany", "Netherlands", "USA"],
        "Активная ночная жизнь и клубы",
        1.2, 7,
        "Известные клубные столицы, фестивали, вечеринки до утра."
    )
    
    # ========== ГРУППА 7: КОМБИНИРОВАННЫЕ АКТИВНОСТИ ==========
    
    add_rule(
        "COMBO_BEACH_CULTURE",
        lambda f: has_activity(f, 'beach') and has_activity(f, 'culture'),
        ["Greece", "Italy", "Spain", "Portugal", "Turkey", "Croatia"],
        "Пляж + культурные достопримечательности",
        0.6, 6,
        "Идеальное сочетание пляжного отдыха и культурного обогащения."
    )
    
    add_rule(
        "COMBO_ADVENTURE_NATURE",
        lambda f: has_activity(f, 'hiking') and has_activity(f, 'safari'),
        ["South Africa", "Kenya", "Tanzania", "Namibia", "Botswana"],
        "Сафари + треккинг в дикой природе",
        0.7, 6,
        "Активный отдых с полным погружением в природу."
    )
    
    # ========== ГРУППА 8: ПРАВИЛА ПО КЛИМАТУ ==========
    
    add_rule(
        "CLIMATE_TROPICAL_BEACH",
        lambda f: f.get('climate') == 'tropical' and has_activity(f, 'beach'),
        ["Thailand", "Philippines", "Indonesia", "Sri Lanka", "Fiji"],
        "Тропический климат для пляжного отдыха",
        1.2, 7,
        "Теплый климат круглый год, идеально для купания и загара."
    )
    
    add_rule(
        "CLIMATE_TEMPERATE_CULTURE",
        lambda f: f.get('climate') == 'temperate' and has_activity(f, 'culture'),
        ["UK", "Germany", "Netherlands", "Belgium", "France"],
        "Умеренный климат для культурного туризма",
        1.1, 7,
        "Комфортная температура для долгих прогулок и осмотра достопримечательностей."
    )
    
    add_rule(
        "CLIMATE_COLD_NATURE",
        lambda f: f.get('climate') == 'cold' and has_activity(f, 'hiking'),
        ["Iceland", "Norway", "Finland", "Sweden", "Canada"],
        "Холодный климат для любителей северной природы",
        1.3, 8,
        "Уникальные ландшафты, северное сияние, дикая природа."
    )
    
    # ========== ГРУППА 9: ПРАВИЛА ПО ВРЕМЕНИ ПЕРЕЛЕТА ==========
    
    add_rule(
        "FLIGHT_SHORT_EUROPE",
        lambda f: f.get('max_flight_time') == 'short',
        ["Poland", "Czech Republic", "Hungary", "Slovakia", "Romania"],
        "Близкие направления (до 3 часов полета)",
        0.9, 6,
        "Минимальное время в пути, идеально для коротких поездок."
    )
    
    add_rule(
        "FLIGHT_MEDIUM_MEDITERRANEAN",
        lambda f: f.get('max_flight_time') == 'medium',
        ["Spain", "Portugal", "Italy", "Greece", "Turkey"],
        "Средиземноморские направления (4-6 часов)",
        1.0, 7,
        "Оптимальное время перелета для полноценного отдыха."
    )
    
    # ========== ГРУППА 10: ПРАВИЛА БЕЗОПАСНОСТИ ==========
    
    add_rule(
        "SAFETY_HIGH_PRIORITY",
        lambda f: f.get('prefer_safety') and f.get('travel_type') in ('solo', 'family'),
        ["Japan", "Singapore", "Iceland", "Norway", "Switzerland"],
        "Самые безопасные страны мира",
        1.2, 9,
        "Низкий уровень преступности, высокое качество медицинской помощи."
    )
    
    # ========== ГРУППА 11: СПЕЦИАЛЬНЫЕ ПРАВИЛА ==========
    
    # Правило для медового месяца
    add_rule(
        "SPECIAL_HONEYMOON",
        lambda f: f.get('travel_type') == 'couple' and f.get('budget') == 'high',
        ["Maldives", "Seychelles", "Bora Bora", "Mauritius"],
        "Идеальные направления для медового месяца",
        1.8, 12,
        "Эксклюзивные бунгало над водой, приватность, романтическая атмосфера."
    )
    
    # Правило для backpackers
    add_rule(
        "SPECIAL_BACKPACKER",
        lambda f: f.get('travel_type') == 'solo' and f.get('budget') == 'low' 
                  and f.get('max_flight_time') in ('medium', 'long'),
        ["Thailand", "Vietnam", "Indonesia", "Cambodia", "Laos"],
        "Классические маршруты для бэкпекеров",
        1.4, 10,
        "Развитая hostel-инфраструктура, дешевый транспорт, множество туристов."
    )

    add_rule(
        "ALL_INCLUSIVE_FAMILY",
        lambda f: f.get('prefer_all_inclusive') and f.get('travel_type') == 'family',
        ["Turkey", "Egypt", "Dominican Republic", "Mexico", "Tunisia"],
        "Отели all-inclusive для семейного отдыха",
        1.2, 8,
        "Страны с развитой системой all-inclusive отелей, идеально для семей с детьми"
    )
    
    add_rule(
        "ALL_INCLUSIVE_COUPLE",
        lambda f: f.get('prefer_all_inclusive') and f.get('travel_type') == 'couple' 
                  and f.get('budget') in ('medium', 'high'),
        ["Maldives", "Seychelles", "Mauritius", "Greece", "Spain"],
        "Романтические all-inclusive отели для пар",
        1.1, 7,
        "Люксовые all-inclusive отели с романтической атмосферой"
    )
    
    add_rule(
        "ALL_INCLUSIVE_BUDGET",
        lambda f: f.get('prefer_all_inclusive') and f.get('budget') == 'low',
        ["Turkey", "Egypt", "Bulgaria", "Tunisia", "Morocco"],
        "Бюджетные all-inclusive отели",
        0.9, 6,
        "Доступные all-inclusive варианты для экономного отдыха"
    )
    
    # Правила для luxury
    add_rule(
        "LUXURY_BEACH",
        lambda f: f.get('prefer_luxury') and has_activity(f, 'beach') 
                  and f.get('budget') == 'high',
        ["Maldives", "Seychelles", "Bora Bora", "Mauritius", "French Polynesia"],
        "Люксовые пляжные курорты",
        1.6, 9,
        "Эксклюзивные острова с премиум отелями и приватными пляжами"
    )
    
    add_rule(
        "LUXURY_CITY",
        lambda f: f.get('prefer_luxury') and has_activity(f, 'culture') 
                  and f.get('budget') == 'high',
        ["Switzerland", "Monaco", "Dubai", "Singapore", "Qatar"],
        "Люксовый городской отдых",
        1.4, 8,
        "Премиум отели в финансовых и культурных столицах мира"
    )
    
    add_rule(
        "LUXURY_SAFARI",
        lambda f: f.get('prefer_luxury') and has_activity(f, 'safari') 
                  and f.get('budget') == 'high',
        ["South Africa", "Botswana", "Kenya", "Tanzania", "Rwanda"],
        "Люксовое сафари",
        1.5, 9,
        "Премиум лоджи в национальных парках с высоким уровнем сервиса"
    )
    
    add_rule(
        "LUXURY_SKI",
        lambda f: f.get('prefer_luxury') and has_activity(f, 'skiing') 
                  and f.get('budget') == 'high',
        ["Switzerland", "Austria", "France", "Japan", "USA"],
        "Люксовые горнолыжные курорты",
        1.5, 8,
        "Премиум отели на склонах, шале с подогреваемыми бассейнами"
    )
    
    add_rule(
        "LUXURY_WELLNESS",
        lambda f: f.get('prefer_luxury') and has_activity(f, 'wellness') 
                  and f.get('budget') == 'high',
        ["Switzerland", "Austria", "Thailand", "Bali", "Costa Rica"],
        "Люксовые спа-курорты",
        1.3, 7,
        "Пятизвездочные wellness-отели с комплексными программами"
    )
    
    return all_rules

def get_all_countries():
    """Возвращает список всех стран, упомянутых в правилах"""
    all_countries = set()
    for rule in rules():
        # Извлекаем страны из описания (в реальной системе нужен более надежный способ)
        # Здесь просто возвращаем статический список
        pass
    
    return sorted([
        "Austria", "Belgium", "Bulgaria", "Croatia", "Czech Republic",
        "France", "Germany", "Greece", "Hungary", "Italy", "Netherlands",
        "Poland", "Portugal", "Romania", "Slovakia", "Spain", "Switzerland",
        "Turkey", "UK", "Egypt", "Kenya", "Morocco", "South Africa",
        "Tanzania", "UAE", "Thailand", "Vietnam", "Cambodia", "China",
        "Indonesia", "Japan", "Malaysia", "Philippines", "Singapore",
        "South Korea", "Sri Lanka", "Taiwan", "Australia", "New Zealand",
        "Fiji", "Argentina", "Brazil", "Canada", "Chile", "Costa Rica",
        "Dominican Republic", "Mexico", "Peru", "USA", "Iceland", "Norway",
        "Sweden", "Maldives", "Seychelles", "Mauritius", "Bora Bora"
    ])