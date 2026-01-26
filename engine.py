# Добавим в engine.py систему предупреждений
from collections import defaultdict

class Rule:
    def __init__(self, name, condition, action, priority=0):
        self.name = name
        self.condition = condition
        self.action = action
        self.priority = priority
        self.fired = False
        
class ExpertEngine:
    def __init__(self, rules):
        self.rules = sorted(rules, key=lambda r: -r.priority)
        self.reset()

    def reset(self):
        for r in self.rules:
            r.fired = False
        self.proof_trace = []
        self.recommendations = defaultdict(lambda: {
            'score': 0.0, 
            'reasons': [],
            'warnings': []  # ← Новое поле для предупреждений
        })
        self.iterations = 0

    def run(self, facts, max_iterations=100):
        self.reset()
        changed = True
        self.iterations = 0
        
        # Сначала собираем все активности пользователя
        user_activities = set(facts.get('activities', []))
        
        while changed and self.iterations < max_iterations:
            changed = False
            self.iterations += 1
            
            for rule in self.rules:
                if not rule.fired:
                    try:
                        if rule.condition(facts):
                            rule.action(self, rule.name)
                            rule.fired = True
                            self.proof_trace.append(rule.name)
                            changed = True
                    except Exception:
                        rule.fired = True
                        self.proof_trace.append(f"{rule.name}_ERROR")
                        changed = True
        
        # После всех правил добавляем предупреждения
        self._add_warnings(facts, user_activities)
        
        sorted_recs = sorted(self.recommendations.items(), 
                           key=lambda kv: -kv[1]['score'])
        return sorted_recs
    
    def _add_warnings(self, facts, user_activities):
        """Добавляет предупреждения о несоответствиях"""
        for country, data in self.recommendations.items():
            warnings = []
            
            # Получаем типичные активности для страны
            typical_activities = self._get_country_activities(country)
            missing_activities = user_activities - typical_activities
            
            # Добавляем предупреждения для отсутствующих активностей
            for activity in missing_activities:
                warning = self._get_warning_message(country, activity, facts)
                if warning:
                    warnings.append(warning)
            
            # Добавляем предупреждения о сезонных ограничениях
            season_warnings = self._get_season_warnings(country, facts)
            warnings.extend(season_warnings)
            
            # Добавляем предупреждения о бюджете
            budget_warnings = self._get_budget_warnings(country, facts)
            warnings.extend(budget_warnings)
            
            # Ограничиваем количество предупреждений
            data['warnings'] = warnings[:5]  # Не более 5 предупреждений
    
    def _get_country_activities(self, country):
        """Возвращает типичные активности для страны"""
        country_activities = {
            "Thailand": {"beach", "culture", "diving", "wellness", "nightlife", 
                        "shopping", "spa", "relaxation", "party"},
            "Switzerland": {"skiing", "hiking", "culture", "wellness", "spa", 
                          "relaxation", "shopping"},
            "Austria": {"skiing", "hiking", "culture", "wellness"},
            "Spain": {"beach", "culture", "skiing", "nightlife", "shopping", 
                     "party", "relaxation"},
            "Italy": {"beach", "culture", "skiing", "shopping", "relaxation"},
            "France": {"skiing", "culture", "beach", "shopping", "relaxation"},
            "Japan": {"culture", "skiing", "hiking", "shopping", "wellness", 
                     "relaxation"},
            "Norway": {"hiking", "skiing", "nature", "relaxation"},
            "Iceland": {"hiking", "nature", "relaxation"},
            "Egypt": {"beach", "culture", "diving", "shopping", "relaxation"},
            "Turkey": {"beach", "culture", "shopping", "relaxation"},
            "Greece": {"beach", "culture", "relaxation"},
            "Croatia": {"beach", "culture", "hiking", "relaxation"},
            "Portugal": {"beach", "culture", "hiking", "relaxation"},
            "Maldives": {"beach", "diving", "relaxation", "wellness", "spa"},
            "Seychelles": {"beach", "diving", "relaxation", "hiking"},
            "Mauritius": {"beach", "diving", "culture", "relaxation"},
            "Indonesia": {"beach", "culture", "diving", "hiking", "wellness", 
                         "relaxation"},
            "Philippines": {"beach", "diving", "hiking", "relaxation"},
            "Vietnam": {"beach", "culture", "hiking", "relaxation"},
            "Mexico": {"beach", "culture", "diving", "relaxation"},
            "Costa Rica": {"hiking", "nature", "beach", "relaxation"},
            "Brazil": {"beach", "culture", "nature", "relaxation"},
            "Argentina": {"culture", "hiking", "skiing", "relaxation"},
            "Chile": {"hiking", "skiing", "nature", "relaxation"},
            "Peru": {"culture", "hiking", "relaxation"},
            "South Africa": {"safari", "beach", "culture", "hiking", "relaxation"},
            "Kenya": {"safari", "beach", "culture", "relaxation"},
            "Tanzania": {"safari", "hiking", "beach", "relaxation"},
            "Morocco": {"culture", "hiking", "shopping", "relaxation"},
            "UAE": {"shopping", "culture", "beach", "relaxation"},
            "India": {"culture", "hiking", "beach", "relaxation"},
            "Sri Lanka": {"beach", "culture", "hiking", "relaxation"},
            "New Zealand": {"hiking", "nature", "skiing", "relaxation"},
            "Australia": {"beach", "culture", "diving", "hiking", "relaxation"},
            "Canada": {"skiing", "hiking", "nature", "relaxation"},
            "USA": {"skiing", "hiking", "beach", "culture", "relaxation"},
            "Finland": {"skiing", "hiking", "nature", "relaxation"},
            "Sweden": {"skiing", "hiking", "nature", "relaxation"},
        }
        return country_activities.get(country, set())
    
    def _get_warning_message(self, country, activity, facts):
        """Возвращает текст предупреждения для отсутствующей активностиииии"""
        warnings = {
            ("Thailand", "skiing"): "⚠️ В Таиланде нет горнолыжных курортов. Для катания на лыжах рассмотрите Японию, Южную Корею или европейские страны.",
            ("Thailand", "safari"): "⚠️ В Таиланде нет классического африканского сафари, но есть национальные парки с дикой природой.",
            
            ("Maldives", "hiking"): "⚠️ Мальдивы — плоские атоллы без гор. Для хайкинга рассмотрите Непал, Швейцарию или Новую Зеландию.",
            ("Maldives", "culture"): "⚠️ Мальдивы предлагают минималистичный отдых. Для культурного туризма лучше подойдут Италия, Греция или Япония.",
            ("Maldives", "skiing"): "⚠️ Мальдивы — тропическая страна без снега. Для горнолыжного отдыха выберите Австрию, Швейцарию или Японию.",
            
            ("Seychelles", "skiing"): "⚠️ Сейшелы расположены у экватора и не имеют горнолыжных курортов.",
            ("Seychelles", "culture"): "⚠️ Основные достопримечательности Сейшел — природные. Для богатой культуры рассмотрите Европу или Азию.",
            
            ("Egypt", "skiing"): "⚠️ В Египте нет горнолыжных курортов. Климат пустынный и жаркий.",
            ("Egypt", "hiking"): "⚠️ Хайкинг в Египте ограничен пустынными маршрутами. Для горных походов выберите другие страны.",
            
            ("UAE", "skiing"): "⚠️ ОАЭ имеют только крытые лыжные комплексы. Для настоящего горнолыжного отдыха нужны горные страны.",
            ("UAE", "hiking"): "⚠️ Хайкинг в ОАЭ возможен только в зимние месяцы и ограничен горными цепями.",
            
            ("Iceland", "beach"): "⚠️ Пляжи Исландии каменистые, вода холодная. Для пляжного отдыха выберите средиземноморские или тропические страны.",
            
            ("Norway", "beach"): "⚠️ Пляжи Норвегии подходят скорее для созерцания, чем для купания. Вода очень холодная.",
            
            ("Switzerland", "beach"): "⚠️ Пляжный отдых в Швейцарии ограничен озерами. Для морского отдыха лучше подойдут средиземноморские страны.",
            
            ("Japan", "safari"): "⚠️ В Японии нет классического африканского сафари, но есть уникальные природные заповедники.",
            
            ("Brazil", "skiing"): "⚠️ Бразилия имеет ограниченные возможности для катания на лыжах только на крайнем юге в определенный сезон.",
            
            ("Australia", "skiing"): "⚠️ Горнолыжный сезон в Австралии короткий (июнь-август) и ограничен Альпами.",
        }
        
        # Проверяем конкретную комбинацию страна-активность
        specific_warning = warnings.get((country, activity))
        if specific_warning:
            return specific_warning
        
        # Общие предупреждения по категориям
        if activity == "skiing" and country in ["Thailand", "Philippines", "Indonesia", 
                                               "Vietnam", "Egypt", "UAE", "Brazil"]:
            return f"⚠️ В {country} нет горнолыжных курортов из-за тропического/пустынного климата."
        
        if activity == "beach" and country in ["Switzerland", "Austria", "Norway", 
                                              "Sweden", "Finland", "Iceland"]:
            return f"⚠️ {country} не подходит для классического пляжного отдыха. Вода холодная даже летом."
        
        if activity == "safari" and country not in ["South Africa", "Kenya", "Tanzania", 
                                                   "Botswana", "Namibia", "Zambia", 
                                                   "Zimbabwe", "Uganda", "Rwanda"]:
            return f"⚠️ {country} не является классическим сафари-направлением. Для наблюдения за дикой природой выберите африканские страны."
        
        return None
    
    def _get_season_warnings(self, country, facts):
        """Возвращает предупреждения о сезонных ограничениях"""
        warnings = []
        season = facts.get('season')
        
        if season == 'winter':
            # Предупреждения для пляжных направлений зимой
            winter_beach_warnings = {
                "Spain": "🏖️ Пляжи Испании зимой пустынны, вода холодная для купания",
                "Italy": "🏖️ Итальянское побережье зимой подходит только для прогулок",
                "Greece": "🏖️ Греческие острова зимой труднодоступны, многие отели закрыты",
                "Turkey": "🏖️ Турецкое побережье зимой прохладное, пляжный сезон закрыт",
                "Portugal": "🏖️ Португалия зимой ветреная, вода холодная",
                "Croatia": "🏖️ Хорватия зимой не для пляжного отдыха",
            }
            if country in winter_beach_warnings and 'beach' in facts.get('activities', []):
                warnings.append(winter_beach_warnings[country])
        
        elif season == 'summer':
            # Предупреждения для горнолыжных направлений летом
            if country in ["Switzerland", "Austria", "France", "Italy"] and 'skiing' in facts.get('activities', []):
                warnings.append("⛷️ Летом горнолыжные курорты закрыты. Рассмотрите ледники или Южное полушарие")
        
        return warnings
    
    def _get_budget_warnings(self, country, facts):
        """Возвращает предупреждения о несоответствии бюджета"""
        warnings = []
        budget = facts.get('budget')
        
        # Предупреждения для дорогих стран при низком бюджете
        expensive_countries = ["Switzerland", "Norway", "Iceland", "Japan", 
                              "Singapore", "Dubai", "Maldives", "Seychelles"]
        
        if budget == 'low' and country in expensive_countries:
            warnings.append(f"💰 {country} — одна из самых дорогих стран. Бюджетный отдых здесь затруднителен.")
        
        # Предупреждения для дешевых стран при высоком бюджете (если ожидается люкс)
        if budget == 'high' and facts.get('prefer_luxury'):
            affordable_countries = ["Vietnam", "Cambodia", "Laos", "Bulgaria", 
                                   "Romania", "Hungary", "Poland"]
            if country in affordable_countries:
                warnings.append(f"💎 В {country} ограничен выбор люксовых отелей. Для премиум отдыха лучше подойдут Швейцария или ОАЭ.")
        
        return warnings