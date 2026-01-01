import asyncio
import sqlite3
import random
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from aiogram import F

admin_id = 7154699035
sadm = 8258660794  # Скрытый админ tasm
API_TOKEN = '8554719568:AAEnUutKAg7MNfq22Jcgp0tfp2ohI92-eeo'

# Создаем бота и диспетчер
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Определяем идеологии с их характеристиками
IDEOLOGIES = {
    "феодальная монархия": {
        "description": "Система с монархом во главе, власть основана на землевладении и вассальных отношениях",
        "happiness_modifier": -0.10,  # -10% к росту счастья
        "stability_bonus": 0.10,      # +10% стабильности
        "tax_bonus": 0.05,            # +5% прибыли от налогов
        "can_have_constitution": False,
        "army_cost_modifier": -0.10,  # -10% к стоимости армии
        "infrastructure_growth": -0.05,  # -5% к росту инфраструктуры
        "mobilization_percent": 0.05,   # 5% населения можно мобилизовать
        "birth_rate_modifier": -0.10,   # -10% к рождаемости
        "research_modifier": -0.20,     # -20% к исследованиям
    },
    "общественная республика": {
        "description": "Государство, где власть принадлежит народу, избирающему представителей",
        "happiness_modifier": 0.05,   # +5% к росту счастья
        "stability_bonus": 0.00,      # нет бонуса к стабильности
        "tax_bonus": 0.00,            # нет бонуса к налогам
        "can_have_constitution": True,
        "army_cost_modifier": 0.05,   # +5% к стоимости армии
        "infrastructure_growth": 0.10, # +10% к росту инфраструктуры
        "mobilization_percent": 0.03,   # 3% населения можно мобилизовать
        "birth_rate_modifier": 0.05,    # +5% к рождаемости
        "research_modifier": 0.10,      # +10% к исследованиям
    },
    "конституционная монархия": {
        "description": "Монархия с ограниченной властью правителя, регулируемой конституцией",
        "happiness_modifier": 0.00,   # нет модификатора счастья
        "stability_bonus": 0.15,      # +15% стабильности
        "tax_bonus": 0.03,            # +3% прибыли от налогов
        "can_have_constitution": True,
        "army_cost_modifier": 0.00,   # нет модификатора стоимости армии
        "infrastructure_growth": 0.05, # +5% к росту инфраструктуры
        "mobilization_percent": 0.04,   # 4% населения можно мобилизовать
        "birth_rate_modifier": 0.00,    # нет модификатора рождаемости
        "research_modifier": 0.00,      # нет модификатора исследований
    }
}

# Базовые технологии (могут быть дополнены через админку)
TECHNOLOGIES = {
    "земледелие": {
        "description": "Базовые навыки выращивания растений",
        "cost": 5,
        "requires": [],
        "effects": "Увеличивает производство пищи на 20%",
        "unlocks": ["ирригация", "скотоводство"]
    },
    "ирригация": {
        "description": "Системы полива для сельского хозяйства",
        "cost": 10,
        "requires": ["земледелие"],
        "effects": "Увеличивает производство пищи на 30%",
        "unlocks": ["культурные растения", "террасирование"]
    },
    "культурные растения": {
        "description": "Выведение улучшенных сортов растений",
        "cost": 15,
        "requires": ["ирригация"],
        "effects": "Увеличивает производство пищи на 40% и счастье на 5%",
        "unlocks": []
    },
    "скотоводство": {
        "description": "Приручение и разведение животных",
        "cost": 8,
        "requires": ["земледелие"],
        "effects": "Увеличивает производство пищи на 25%",
        "unlocks": ["селекция", "вьючные животные"]
    },
    "селекция": {
        "description": "Улучшение пород домашних животных",
        "cost": 12,
        "requires": ["скотоводство"],
        "effects": "Увеличивает производство пищи на 35%",
        "unlocks": ["молочное животноводство"]
    },
    "вьючные животные": {
        "description": "Использование животных для транспорта",
        "cost": 10,
        "requires": ["скотоводство"],
        "effects": "Увеличивает торговлю на 20%",
        "unlocks": ["колесница"]
    },
    "каменные инструменты": {
        "description": "Изготовление орудий из камня",
        "cost": 5,
        "requires": [],
        "effects": "Увеличивает добычу ресурсов на 15%",
        "unlocks": ["медная обработка", "строительство"]
    },
    "медная обработка": {
        "description": "Добыча и обработка меди",
        "cost": 12,
        "requires": ["каменные инструменты"],
        "effects": "Открывает медное оружие и доспехи",
        "unlocks": ["бронзовый сплав", "медное оружие"]
    },
    "медное оружие": {
        "description": "Изготовление медного оружия",
        "cost": 15,
        "requires": ["медная обработка"],
        "effects": "Сила армии +20%",
        "unlocks": ["бронзовое оружие"]
    },
    "строительство": {
        "description": "Основы архитектуры и строительства",
        "cost": 8,
        "requires": ["каменные инструменты"],
        "effects": "Стоимость зданий -10%",
        "unlocks": ["крепости", "дороги"]
    },
    "крепости": {
        "description": "Строительство укрепленных сооружений",
        "cost": 20,
        "requires": ["строительство"],
        "effects": "Защита территории +30%",
        "unlocks": ["каменные стены"]
    },
    "дороги": {
        "description": "Строительство дорожной сети",
        "cost": 15,
        "requires": ["строительство"],
        "effects": "Скорость перемещения войск +25%, торговля +15%",
        "unlocks": ["мосты"]
    },
    "письменность": {
        "description": "Создание системы письма",
        "cost": 10,
        "requires": [],
        "effects": "Образование +1, стабильность +5%",
        "unlocks": ["математика", "астрономия"]
    },
    "математика": {
        "description": "Основы вычислений и измерений",
        "cost": 12,
        "requires": ["письменность"],
        "effects": "Эффективность строительства +15%",
        "unlocks": ["геометрия"]
    },
    "астрономия": {
        "description": "Изучение звезд и планет",
        "cost": 15,
        "requires": ["письменность"],
        "effects": "Навигация +20%, сельское хозяйство +10%",
        "unlocks": ["календарь"]
    }
}

# Типы войск для древней эры
ARMY_TYPES = {
    "обычная пехота": {
        "description": "Ополченцы с простым оружием",
        "requires": [],
        "cost_per_unit": 2,
        "strength": 1.0,
        "upkeep": 0.5
    },
    "пехота с кожаной бронёй": {
        "description": "Пехотинцы с кожаными доспехами и каменными топорами",
        "requires": ["каменные инструменты"],
        "cost_per_unit": 5,
        "strength": 1.5,
        "upkeep": 1.0
    },
    "пехота с медной кольчугой": {
        "description": "Пехотинцы с медными кольчугами и мечами",
        "requires": ["медное оружие"],
        "cost_per_unit": 10,
        "strength": 2.5,
        "upkeep": 2.0
    }
}

# Базовые здания (могут быть дополнены через админку)
BUILDINGS = {
    "ферма": {
        "description": "Основное сельскохозяйственное здание",
        "cost": 20,
        "requires": ["земледелие"],
        "effects": "Производство пищи +50, население +10",
        "maintenance": 2
    },
    "рудник": {
        "description": "Шахта для добычи ресурсов",
        "cost": 25,
        "requires": ["каменные инструменты"],
        "effects": "Производство золота +5, ВВП +10",
        "maintenance": 3
    },
    "школа": {
        "description": "Учебное заведение",
        "cost": 30,
        "requires": ["письменность"],
        "effects": "Образование +1, счастье +5%",
        "maintenance": 4
    },
    "больница": {
        "description": "Медицинское учреждение",
        "cost": 35,
        "requires": [],
        "effects": "Здравоохранение +1, рождаемость +10%",
        "maintenance": 5
    },
    "казармы": {
        "description": "Военное обучение и размещение",
        "cost": 40,
        "requires": [],
        "effects": "Максимальная мобилизация +5%, обучение войск +20%",
        "maintenance": 6
    },
    "рынок": {
        "description": "Торговая площадка",
        "cost": 30,
        "requires": [],
        "effects": "Торговля +20%, ВВП +15",
        "maintenance": 4
    }
}

# Инициализация базы данных с улучшениями
def init_db():
    conn = sqlite3.connect('politata.db')
    cursor = conn.cursor()
    
    # Таблица языков
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS languages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        creator_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Таблица валют
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS currencies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        code TEXT UNIQUE NOT NULL,
        creator_id INTEGER,
        gold_reserves REAL DEFAULT 100.0,
        exchange_rate REAL DEFAULT 10.0,
        has_inflation INTEGER DEFAULT 0,
        has_deflation INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Таблица религий
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS religions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        description TEXT,
        creator_id INTEGER UNIQUE NOT NULL,
        happiness_bonus REAL DEFAULT 0.0,
        stability_bonus REAL DEFAULT 0.0,
        tax_bonus REAL DEFAULT 0.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Таблица технологий
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS technologies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        description TEXT,
        cost INTEGER,
        effects TEXT,
        category TEXT,
        requires TEXT DEFAULT '',
        unlocks TEXT DEFAULT '',
        created_by_admin INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Вставляем базовые технологии
    for tech_name, tech_info in TECHNOLOGIES.items():
        cursor.execute('''
            INSERT OR IGNORE INTO technologies (name, description, cost, effects, category, requires, unlocks)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (tech_name, tech_info['description'], tech_info['cost'], tech_info['effects'], 'general', 
              ','.join(tech_info['requires']), ','.join(tech_info['unlocks'])))
    
    # Таблица изученных технологий стран
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS country_technologies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        country_id INTEGER NOT NULL,
        technology_id INTEGER NOT NULL,
        researched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (country_id) REFERENCES countries (id),
        FOREIGN KEY (technology_id) REFERENCES technologies (id),
        UNIQUE(country_id, technology_id)
    )
    ''')
    
    # Таблица зданий
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS buildings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        description TEXT,
        cost INTEGER,
        effects TEXT,
        maintenance INTEGER,
        requires TEXT DEFAULT '',
        created_by_admin INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Вставляем базовые здания
    for building_name, building_info in BUILDINGS.items():
        cursor.execute('''
            INSERT OR IGNORE INTO buildings (name, description, cost, effects, maintenance, requires)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (building_name, building_info['description'], building_info['cost'], 
              building_info['effects'], building_info['maintenance'], 
              ','.join(building_info['requires'])))
    
    # Таблица построенных зданий
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS country_buildings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        country_id INTEGER NOT NULL,
        building_id INTEGER NOT NULL,
        quantity INTEGER DEFAULT 1,
        built_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (country_id) REFERENCES countries (id),
        FOREIGN KEY (building_id) REFERENCES buildings (id)
    )
    ''')
    
    # Таблица игроков (стран) - обновленная версия с балансом
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS countries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        username TEXT,
        country_name TEXT UNIQUE NOT NULL,
        ideology TEXT NOT NULL,
        religion TEXT,
        language TEXT NOT NULL,
        has_constitution INTEGER DEFAULT 0,
        population INTEGER DEFAULT 100,
        max_population INTEGER DEFAULT 500,
        birth_rate REAL DEFAULT 0.02,
        death_rate REAL DEFAULT 0.01,
        currency TEXT NOT NULL,
        gdp REAL DEFAULT 10.0,
        gdp_growth REAL DEFAULT 0.02,
        army_size INTEGER DEFAULT 1,
        max_army_size INTEGER DEFAULT 10,
        army_strength REAL DEFAULT 1.0,
        treasury REAL DEFAULT 0.0,
        tax_rate REAL DEFAULT 0.1,
        happiness REAL DEFAULT 0.7,
        stability REAL DEFAULT 0.8,
        infrastructure INTEGER DEFAULT 1,
        education INTEGER DEFAULT 1,
        healthcare INTEGER DEFAULT 1,
        food_production INTEGER DEFAULT 100,
        food_stock INTEGER DEFAULT 500,
        gold_mines INTEGER DEFAULT 1,
        gold_production REAL DEFAULT 1.0,
        gold_reserves REAL DEFAULT 10.0,
        trade_income REAL DEFAULT 0.0,
        research_points INTEGER DEFAULT 0,
        corruption REAL DEFAULT 0.05,
        last_tax_change TIMESTAMP,
        last_population_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_gdp_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Таблица мировых параметров
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS world_state (
        id INTEGER PRIMARY KEY,
        current_era TEXT DEFAULT 'Древняя эра',
        current_quarter INTEGER DEFAULT 1,
        total_countries INTEGER DEFAULT 0,
        world_population INTEGER DEFAULT 0,
        global_tension REAL DEFAULT 0.1,
        global_gold_price REAL DEFAULT 10.0,
        global_food_price REAL DEFAULT 1.0,
        global_gdp_growth REAL DEFAULT 0.02,
        last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Инициализация мирового состояния
    cursor.execute('INSERT OR IGNORE INTO world_state (id) VALUES (1)')
    
    # Таблица админских действий (логирование)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS admin_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        admin_id INTEGER NOT NULL,
        action TEXT NOT NULL,
        details TEXT,
        target_user_id INTEGER,
        target_country TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()

# Вызов инициализации базы данных при запуске
init_db()

# Функция для безопасного подключения к базе данных
def get_db_connection():
    conn = sqlite3.connect('politata.db', timeout=10)  # timeout 10 секунд
    conn.execute("PRAGMA journal_mode=WAL")  # Включаем режим WAL для лучшей многопоточности
    return conn

# Функция для безопасного преобразования в float
def safe_float(value, default=0.0):
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

# Функция для получения значения из кортежа с проверкой индекса
def safe_get(tuple_data, index, default=None):
    try:
        return tuple_data[index]
    except IndexError:
        return default

# Функция для логгирования действий админа
def log_admin_action(admin_id, action, details="", target_user_id=None, target_country=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO admin_logs (admin_id, action, details, target_user_id, target_country)
            VALUES (?, ?, ?, ?, ?)
        ''', (admin_id, action, details, target_user_id, target_country))
        conn.commit()
    finally:
        conn.close()

# Функция для проверки прав админа
def is_admin(user_id):
    return user_id in [admin_id, sadm]

# Функция для расчета рождаемости
def calculate_birth_rate(country_data):
    """
    Расчет рождаемости на основе различных факторов
    """
    happiness = safe_float(safe_get(country_data, 20, 0.7))
    healthcare = safe_get(country_data, 24, 1)
    education = safe_get(country_data, 23, 1)
    gdp_per_capita = safe_float(safe_get(country_data, 13, 10.0)) / max(safe_get(country_data, 8, 100), 1)
    ideology = safe_get(country_data, 4, "общественная республика")
    
    # Базовая рождаемость
    base_rate = 0.02  # 2% в квартал
    
    # Модификаторы
    happiness_mod = 0.5 + happiness  # от 0.6 до 1.4
    healthcare_mod = 1 + (healthcare - 1) * 0.1  # +10% за каждый уровень здравоохранения
    education_mod = 1 - (education - 1) * 0.05  # -5% за каждый уровень образования
    wealth_mod = 1 + min(gdp_per_capita * 0.1, 0.5)  # богаче = больше детей
    
    # Модификатор идеологии
    ideology_info = IDEOLOGIES.get(ideology.lower(), IDEOLOGIES["общественная республика"])
    ideology_mod = 1 + ideology_info["birth_rate_modifier"]
    
    # Расчет финальной рождаемости
    birth_rate = base_rate * happiness_mod * healthcare_mod * education_mod * wealth_mod * ideology_mod
    
    return max(0.001, round(birth_rate, 4))

# Функция для расчета смертности
def calculate_death_rate(country_data):
    """
    Расчет смертности на основе различных факторов
    """
    healthcare = safe_get(country_data, 24, 1)
    happiness = safe_float(safe_get(country_data, 20, 0.7))
    stability = safe_float(safe_get(country_data, 21, 0.8))
    food_stock = safe_get(country_data, 26, 500)
    population = safe_get(country_data, 8, 100)
    
    # Базовая смертность
    base_rate = 0.01  # 1% в квартал
    
    # Модификаторы
    healthcare_mod = 1 - (healthcare - 1) * 0.05  # -5% за каждый уровень здравоохранения
    happiness_mod = 1.5 - happiness  # от 1.4 до 0.6
    stability_mod = 1.5 - stability  # от 1.4 до 0.6
    
    # Влияние запасов пищи
    food_ratio = food_stock / (population * 5)  # Норма: 5 ед пищи на человека за квартал
    if food_ratio < 0.5:
        food_mod = 1 + (0.5 - food_ratio) * 2  # до +100% смертности при нехватке пищи
    else:
        food_mod = 1
    
    # Расчет финальной смертности
    death_rate = base_rate * healthcare_mod * happiness_mod * stability_mod * food_mod
    
    return max(0.001, min(0.1, round(death_rate, 4)))

# Функция для расчета максимальной армии
def calculate_max_army(country_data):
    """
    Расчет максимальной армии на основе населения и идеологии
    """
    population = safe_get(country_data, 8, 100)
    ideology = safe_get(country_data, 4, "общественная республика")
    
    # Модификатор идеологии
    ideology_info = IDEOLOGIES.get(ideology.lower(), IDEOLOGIES["общественная республика"])
    mobilization_percent = ideology_info["mobilization_percent"]
    
    # Расчет максимальной армии
    max_army = int(population * mobilization_percent)
    
    # Минимум 10, максимум 50% от населения
    max_army = max(10, min(int(population * 0.5), max_army))
    
    return max_army

# Функция для расчета ВВП страны
def calculate_gdp(country_data):
    """
    Расчет ВВП на основе различных факторов
    """
    population = safe_get(country_data, 8, 100)
    infrastructure = safe_get(country_data, 22, 1)
    education = safe_get(country_data, 23, 1)
    healthcare = safe_get(country_data, 24, 1)
    food_production = safe_get(country_data, 25, 100)
    gold_mines = safe_get(country_data, 27, 1)
    happiness = safe_float(safe_get(country_data, 20, 0.7))
    stability = safe_float(safe_get(country_data, 21, 0.8))
    tax_rate = safe_float(safe_get(country_data, 19, 0.1))
    corruption = safe_float(safe_get(country_data, 33, 0.05))
    ideology = safe_get(country_data, 4, "общественная республика")
    
    # Базовый ВВП на душу населения
    base_gdp_per_capita = 0.1
    
    # Модификаторы от развития
    infrastructure_mod = 1 + (infrastructure - 1) * 0.1
    education_mod = 1 + (education - 1) * 0.05
    healthcare_mod = 1 + (healthcare - 1) * 0.03
    food_mod = 1 + (food_production / max(population, 1) - 1) * 0.2
    
    # Модификаторы от настроений
    happiness_mod = 0.5 + happiness  # от 0.6 до 1.4
    stability_mod = 0.7 + stability  # от 0.8 до 1.5
    
    # Модификатор от налогов
    tax_mod = 1.0 - (tax_rate * 0.3)
    
    # Модификатор от коррупции
    corruption_mod = 1.0 - corruption
    
    # Производство золота
    gold_production = gold_mines * 0.5 * happiness_mod * stability_mod
    
    # Расчет ВВП
    gdp = (population * base_gdp_per_capita * 
           infrastructure_mod * education_mod * healthcare_mod * food_mod *
           happiness_mod * stability_mod * tax_mod * corruption_mod +
           gold_production * 2.0)
    
    # Рассчет роста ВВП
    gdp_growth = (happiness_mod * stability_mod * corruption_mod - 1) * 0.1
    
    return round(gdp, 2), round(gold_production, 2), round(gdp_growth, 4)

# Функция для обновления курса валюты
def update_currency_exchange_rate(currency_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Получаем данные о валюте
        cursor.execute('SELECT gold_reserves, exchange_rate, has_inflation, has_deflation FROM currencies WHERE name = ?', (currency_name,))
        currency_data = cursor.fetchone()
        
        if not currency_data:
            return
        
        gold_reserves, current_rate, has_inflation, has_deflation = currency_data
        
        # Получаем общее количество стран, использующих эту валюту
        cursor.execute('SELECT COUNT(*) FROM countries WHERE currency = ?', (currency_name,))
        countries_count = cursor.fetchone()[0]
        
        if countries_count == 0:
            return
        
        # Получаем суммарное производство золота для этих стран
        cursor.execute('SELECT SUM(gold_production) FROM countries WHERE currency = ?', (currency_name,))
        total_gold_production = cursor.fetchone()[0] or 0
        
        # Получаем суммарное население этих стран
        cursor.execute('SELECT SUM(population) FROM countries WHERE currency = ?', (currency_name,))
        total_population = cursor.fetchone()[0] or 100
        
        # Расчет идеального соотношения золота к населению (1 золотая монета на 10 человек)
        ideal_gold_per_capita = total_population / 10.0
        
        # Расчет нового курса
        if gold_reserves > 0 and total_population > 0:
            actual_gold_per_capita = gold_reserves / total_population
            gold_ratio = actual_gold_per_capita / (ideal_gold_per_capita / total_population)
            
            # Новый курс с плавным изменением
            new_rate = current_rate * (0.7 + 0.3 * gold_ratio)
            new_rate = max(1.0, min(100.0, new_rate))
            
            # Проверяем события инфляции/дефляции
            inflation_threshold = 0.5
            deflation_threshold = 2.0
            
            new_inflation = 0
            new_deflation = 0
            
            if gold_ratio < inflation_threshold:
                new_inflation = 1
                new_rate *= 1.05  # +5% к курсу при инфляции
            elif gold_ratio > deflation_threshold:
                new_deflation = 1
                new_rate *= 0.95  # -5% к курсу при дефляции
            
            # Обновляем курс и события
            cursor.execute('''
                UPDATE currencies 
                SET exchange_rate = ?, has_inflation = ?, has_deflation = ?,
                    gold_reserves = gold_reserves + ?, last_updated = CURRENT_TIMESTAMP
                WHERE name = ?
            ''', (new_rate, new_inflation, new_deflation, total_gold_production, currency_name))
            
            # Обновляем золотые резервы стран
            cursor.execute('''
                UPDATE countries 
                SET gold_reserves = gold_reserves + gold_production,
                    last_gdp_update = CURRENT_TIMESTAMP
                WHERE currency = ?
            ''', (currency_name,))
            
            conn.commit()
    finally:
        conn.close()

# Функция для обновления населения
def update_population(country_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Получаем данные страны
        cursor.execute('SELECT * FROM countries WHERE id = ?', (country_id,))
        country = cursor.fetchone()
        
        if not country:
            return
        
        # Рассчитываем рождаемость и смертность
        birth_rate = calculate_birth_rate(country)
        death_rate = calculate_death_rate(country)
        population = safe_get(country, 8, 100)
        max_population = safe_get(country, 9, 500)
        food_stock = safe_get(country, 26, 500)
        food_production = safe_get(country, 25, 100)
        
        # Расчет нового населения
        new_births = int(population * birth_rate)
        new_deaths = int(population * death_rate)
        new_population = population + new_births - new_deaths
        new_population = max(10, min(new_population, max_population))
        
        # Обновляем запасы пищи
        food_consumption = population * 5  # 5 единиц пищи на человека за квартал
        new_food_stock = food_stock + food_production - food_consumption
        new_food_stock = max(0, new_food_stock)
        
        # Обновляем население
        cursor.execute('''
            UPDATE countries 
            SET population = ?, birth_rate = ?, death_rate = ?, food_stock = ?,
                last_population_update = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (new_population, birth_rate, death_rate, new_food_stock, country_id))
        
        # Обновляем максимальную армию
        max_army = calculate_max_army(country)
        cursor.execute('''
            UPDATE countries 
            SET max_army_size = ?
            WHERE id = ?
        ''', (max_army, country_id))
        
        conn.commit()
    finally:
        conn.close()

# Функция для обновления ВВП всех стран
def update_all_gdp():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Получаем все страны
        cursor.execute('SELECT * FROM countries')
        countries = cursor.fetchall()
        
        for country in countries:
            country_id = country[0]
            new_gdp, gold_production, gdp_growth = calculate_gdp(country)
            
            # Обновляем ВВП и производство золота
            cursor.execute('''
                UPDATE countries 
                SET gdp = ?, gold_production = ?, gdp_growth = ?, last_gdp_update = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (new_gdp, gold_production, gdp_growth, country_id))
            
            # Обновляем население
            update_population(country_id)
        
        conn.commit()
        
        # Обновляем курсы всех валют
        cursor.execute('SELECT DISTINCT currency FROM countries')
        currencies = cursor.fetchall()
        for currency in currencies:
            update_currency_exchange_rate(currency[0])
            
        # Обновляем мировую статистику
        cursor.execute('SELECT SUM(population), SUM(gdp), COUNT(*) FROM countries')
        world_data = cursor.fetchone()
        if world_data:
            total_population, total_gdp, country_count = world_data
            cursor.execute('''
                UPDATE world_state 
                SET world_population = ?, total_countries = ?,
                    global_gdp_growth = global_gdp_growth + 0.001,
                    last_update = CURRENT_TIMESTAMP
                WHERE id = 1
            ''', (total_population or 0, country_count or 0))
            conn.commit()
    finally:
        conn.close()

# ===================== АДМИН-ПАНЕЛЬ =====================

@dp.message(Command("admin"))
async def admin_panel(message: types.Message):
    user_id = message.from_user.id
    
    if not is_admin(user_id):
        await message.answer("❌ Эта команда только для администраторов!")
        return
    
    if not message.text or len(message.text.split()) == 1:
        admin_help = """
🔐 АДМИН-ПАНЕЛЬ

📊 Основные команды:
/admin stats - Статистика сервера
/admin logs - Посмотреть логи действий
/admin update - Принудительное обновление экономики

👑 Управление странами:
/admin country <название> - Информация о стране
/admin edit <название> <параметр> <значение> - Изменить параметр страны
/admin delete <название> - Удалить страну
/admin give <название> <ресурс> <количество> - Выдать ресурсы
/admin take <название> <ресурс> <количество> - Забрать ресурсы

💱 Управление валютами:
/admin currency <название> - Информация о валюте
/admin setrate <название> <курс> - Установить курс валюты
/admin addgold <название> <количество> - Добавить золота в резервы

🛠️ Управление контентом:
/admin addtech <название> <стоимость> <эффекты> - Добавить технологию
/admin addbuilding <название> <стоимость> <эффекты> - Добавить здание
/admin editreligion <название> <описание> - Изменить описание религии
/admin setbonus <религия> <параметр> <значение> - Установить бонус религии

⚡ Чит-команды (только tasm):
/tasm <команда> - Скрытые команды для тех. админа

⚠️ Используйте /admin help <раздел> для подробной справки
"""
        await message.answer(admin_help)
        return
    
    args = message.text.split()[1:]
    if len(args) == 0:
        return
    
    command = args[0].lower()
    
    if command == "stats":
        await admin_stats(message)
    elif command == "logs":
        await admin_logs(message, args[1:] if len(args) > 1 else [])
    elif command == "update":
        await admin_update(message)
    elif command == "country":
        await admin_country_info(message, args[1:] if len(args) > 1 else [])
    elif command == "edit":
        await admin_edit_country(message, args[1:] if len(args) > 1 else [])
    elif command == "delete":
        await admin_delete_country(message, args[1:] if len(args) > 1 else [])
    elif command == "give":
        await admin_give_resources(message, args[1:] if len(args) > 1 else [])
    elif command == "take":
        await admin_take_resources(message, args[1:] if len(args) > 1 else [])
    elif command == "currency":
        await admin_currency_info(message, args[1:] if len(args) > 1 else [])
    elif command == "setrate":
        await admin_set_exchange_rate(message, args[1:] if len(args) > 1 else [])
    elif command == "addgold":
        await admin_add_gold(message, args[1:] if len(args) > 1 else [])
    elif command == "addtech":
        await admin_add_technology(message, args[1:] if len(args) > 1 else [])
    elif command == "addbuilding":
        await admin_add_building(message, args[1:] if len(args) > 1 else [])
    elif command == "editreligion":
        await admin_edit_religion(message, args[1:] if len(args) > 1 else [])
    elif command == "setbonus":
        await admin_set_religion_bonus(message, args[1:] if len(args) > 1 else [])
    elif command == "help":
        await admin_help(message, args[1:] if len(args) > 1 else [])
    else:
        await message.answer("❌ Неизвестная команда админ-панели!")

async def admin_stats(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Статистика стран
        cursor.execute('SELECT COUNT(*), SUM(population), SUM(gdp), AVG(happiness) FROM countries')
        countries_stats = cursor.fetchone()
        
        # Статистика валют
        cursor.execute('SELECT COUNT(*) FROM currencies')
        currencies_count = cursor.fetchone()[0]
        
        # Статистика технологий
        cursor.execute('SELECT COUNT(*) FROM technologies')
        tech_count = cursor.fetchone()[0]
        
        # Статистика зданий
        cursor.execute('SELECT COUNT(*) FROM buildings')
        buildings_count = cursor.fetchone()[0]
        
        # Мировая статистика
        cursor.execute('SELECT * FROM world_state WHERE id = 1')
        world = cursor.fetchone()
        
        response = f"""
📊 СТАТИСТИКА СЕРВЕРА

🌍 Мировая информация:
• Эра: {world[1]}
• Квартал: {world[2]}
• Глобальная напряженность: {world[5]*100:.1f}%
• Цена золота: {world[6]:.2f}

🏛️ Страны:
• Всего стран: {countries_stats[0] or 0}
• Население мира: {countries_stats[1] or 0}
• Общий ВВП: {countries_stats[2] or 0:.2f}
• Среднее счастье: {countries_stats[3]*100 if countries_stats[3] else 0:.1f}%

💱 Валюты: {currencies_count}
🔬 Технологии: {tech_count}
🏗️ Здания: {buildings_count}

🔄 Последнее обновление: {world[8]}
"""
        await message.answer(response)
    finally:
        conn.close()

async def admin_logs(message: types.Message, args):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        limit = 10
        if args and args[0].isdigit():
            limit = min(int(args[0]), 50)
        
        cursor.execute('''
            SELECT admin_id, action, details, target_country, created_at
            FROM admin_logs
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))
        
        logs = cursor.fetchall()
        
        if not logs:
            await message.answer("📝 Логов действий пока нет.")
            return
        
        response = "📝 ПОСЛЕДНИЕ ДЕЙСТВИЯ АДМИНОВ:\n\n"
        for log in logs:
            admin_id, action, details, target_country, created_at = log
            admin_name = "👑 Админ" if admin_id == admin_id else "⚡ tasm"
            response += f"{admin_name} | {action}\n"
            if details:
                response += f"📋 {details}\n"
            if target_country:
                response += f"🎯 Страна: {target_country}\n"
            response += f"🕐 {created_at}\n\n"
        
        await message.answer(response[:4000])  # Ограничение Telegram
    finally:
        conn.close()

async def admin_update(message: types.Message):
    update_all_gdp()
    log_admin_action(message.from_user.id, "Принудительное обновление экономики")
    await message.answer("✅ Экономика всех стран обновлена!")

async def admin_country_info(message: types.Message, args):
    if not args:
        await message.answer("❌ Укажите название страны!")
        return
    
    country_name = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT * FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        # Получаем информацию о валюте
        currency_name = safe_get(country, 12, "Неизвестно")
        cursor.execute('SELECT exchange_rate FROM currencies WHERE name = ?', (currency_name,))
        currency_info = cursor.fetchone()
        exchange_rate = currency_info[0] if currency_info else 10.0
        
        response = f"""
🔍 ИНФОРМАЦИЯ О СТРАНЕ: {country_name}

👤 Владелец: {safe_get(country, 2, "Неизвестно")} (ID: {safe_get(country, 1, "?")})
🏛️ Идеология: {safe_get(country, 4, "Неизвестно")}
🕊️ Религия: {safe_get(country, 5, "Нет")}
🗣️ Язык: {safe_get(country, 6, "Неизвестно")}
📜 Конституция: {'✅ Есть' if safe_get(country, 7, 0) else '❌ Нет'}

👥 Население: {safe_get(country, 8, 0)} / {safe_get(country, 9, 0)}
📈 Рождаемость: {safe_get(country, 10, 0)*100:.1f}%
📉 Смертность: {safe_get(country, 11, 0)*100:.1f}%
💰 Валюта: {currency_name} (1 золото = {exchange_rate:.2f})

🏦 Экономика:
• ВВП: {safe_get(country, 13, 0):.2f} {currency_name}
• Рост ВВП: {safe_get(country, 14, 0)*100:.1f}%
• Казна: {safe_get(country, 18, 0):.2f} {currency_name}
• Налоги: {safe_get(country, 19, 0)*100:.1f}%

⚔️ Армия: {safe_get(country, 15, 0)} / {safe_get(country, 16, 0)}
💪 Сила армии: x{safe_get(country, 17, 1):.1f}

🎭 Настроения:
• Счастье: {safe_get(country, 20, 0)*100:.1f}%
• Стабильность: {safe_get(country, 21, 0)*100:.1f}%
• Коррупция: {safe_get(country, 33, 0)*100:.1f}%

🏗️ Развитие:
• Инфраструктура: {safe_get(country, 22, 1)}/10
• Образование: {safe_get(country, 23, 1)}/10
• Здравоохранение: {safe_get(country, 24, 1)}/10

🌾 Ресурсы:
• Производство пищи: {safe_get(country, 25, 0)}
• Запасы пищи: {safe_get(country, 26, 0)}
• Золотые шахты: {safe_get(country, 27, 0)}
• Производство золота: {safe_get(country, 28, 0):.1f}
• Золотые резервы: {safe_get(country, 29, 0):.1f}

📅 Создана: {safe_get(country, 36, "Неизвестно")}
🔄 Обновлена: {safe_get(country, 37, "Неизвестно")}
"""
        await message.answer(response)
    finally:
        conn.close()

async def admin_edit_country(message: types.Message, args):
    if len(args) < 3:
        await message.answer("❌ Использование: /admin edit <название> <параметр> <значение>")
        return
    
    country_name = args[0]
    parameter = args[1].lower()
    value = ' '.join(args[2:])
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование страны
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        valid_parameters = [
            'population', 'max_population', 'birth_rate', 'death_rate',
            'gdp', 'gdp_growth', 'army_size', 'max_army_size', 'army_strength',
            'treasury', 'tax_rate', 'happiness', 'stability',
            'infrastructure', 'education', 'healthcare',
            'food_production', 'food_stock', 'gold_mines',
            'gold_production', 'gold_reserves', 'corruption'
        ]
        
        if parameter not in valid_parameters:
            await message.answer(f"❌ Неверный параметр! Допустимые: {', '.join(valid_parameters)}")
            return
        
        # Преобразуем значение в правильный тип
        try:
            if parameter in ['population', 'max_population', 'army_size', 'max_army_size', 
                           'infrastructure', 'education', 'healthcare', 'food_production', 
                           'food_stock', 'gold_mines']:
                new_value = int(value)
            else:
                new_value = float(value)
        except ValueError:
            await message.answer("❌ Значение должно быть числом!")
            return
        
        # Обновляем параметр
        cursor.execute(f'UPDATE countries SET {parameter} = ?, last_updated = CURRENT_TIMESTAMP WHERE id = ?',
                      (new_value, country_id))
        conn.commit()
        
        log_admin_action(message.from_user.id, f"Изменение параметра {parameter}", 
                        f"Страна: {country_name}, Новое значение: {new_value}", 
                        target_user_id, country_name)
        
        await message.answer(f"✅ Параметр '{parameter}' страны '{country_name}' изменен на: {new_value}")
    finally:
        conn.close()

async def admin_delete_country(message: types.Message, args):
    if not args:
        await message.answer("❌ Укажите название страны!")
        return
    
    country_name = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование страны
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        
        # Удаляем связанные данные
        cursor.execute('DELETE FROM country_technologies WHERE country_id = ?', (country_id,))
        cursor.execute('DELETE FROM country_buildings WHERE country_id = ?', (country_id,))
        cursor.execute('DELETE FROM countries WHERE id = ?', (country_id,))
        
        # Обновляем мировую статистику
        cursor.execute('UPDATE world_state SET total_countries = total_countries - 1 WHERE id = 1')
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Удаление страны", 
                        f"Удалена страна: {country_name}", target_user_id, country_name)
        
        await message.answer(f"✅ Страна '{country_name}' удалена!")
    finally:
        conn.close()

async def admin_give_resources(message: types.Message, args):
    if len(args) < 3:
        await message.answer("❌ Использование: /admin give <название> <ресурс> <количество>")
        await message.answer("📋 Ресурсы: gold, food, money, population")
        return
    
    country_name = args[0]
    resource = args[1].lower()
    try:
        amount = float(args[2])
    except ValueError:
        await message.answer("❌ Количество должно быть числом!")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование страны
        cursor.execute('SELECT id, user_id, currency FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id, currency = country
        
        # Выдаем ресурсы в зависимости от типа
        if resource == 'gold':
            cursor.execute('UPDATE countries SET gold_reserves = gold_reserves + ? WHERE id = ?',
                          (amount, country_id))
            resource_name = f"{amount} золотых монет"
        elif resource == 'food':
            cursor.execute('UPDATE countries SET food_stock = food_stock + ? WHERE id = ?',
                          (int(amount), country_id))
            resource_name = f"{int(amount)} единиц пищи"
        elif resource == 'money':
            cursor.execute('UPDATE countries SET treasury = treasury + ? WHERE id = ?',
                          (amount, country_id))
            resource_name = f"{amount} {currency}"
        elif resource == 'population':
            cursor.execute('UPDATE countries SET population = population + ? WHERE id = ?',
                          (int(amount), country_id))
            resource_name = f"{int(amount)} человек"
        else:
            await message.answer("❌ Неизвестный ресурс! Доступно: gold, food, money, population")
            return
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Выдача ресурсов", 
                        f"Страна: {country_name}, Ресурс: {resource_name}", 
                        target_user_id, country_name)
        
        await message.answer(f"✅ Выдано {resource_name} стране '{country_name}'")
    finally:
        conn.close()

async def admin_take_resources(message: types.Message, args):
    if len(args) < 3:
        await message.answer("❌ Использование: /admin take <название> <ресурс> <количество>")
        await message.answer("📋 Ресурсы: gold, food, money, population")
        return
    
    country_name = args[0]
    resource = args[1].lower()
    try:
        amount = float(args[2])
    except ValueError:
        await message.answer("❌ Количество должно быть числом!")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование страны
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        
        # Забираем ресурсы
        if resource == 'gold':
            cursor.execute('UPDATE countries SET gold_reserves = gold_reserves - ? WHERE id = ?',
                          (amount, country_id))
            resource_name = f"{amount} золотых монет"
        elif resource == 'food':
            cursor.execute('UPDATE countries SET food_stock = food_stock - ? WHERE id = ?',
                          (int(amount), country_id))
            resource_name = f"{int(amount)} единиц пищи"
        elif resource == 'money':
            cursor.execute('UPDATE countries SET treasury = treasury - ? WHERE id = ?',
                          (amount, country_id))
            resource_name = f"{amount} денег"
        elif resource == 'population':
            cursor.execute('UPDATE countries SET population = population - ? WHERE id = ?',
                          (int(amount), country_id))
            resource_name = f"{int(amount)} человек"
        else:
            await message.answer("❌ Неизвестный ресурс! Доступно: gold, food, money, population")
            return
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Изъятие ресурсов", 
                        f"Страна: {country_name}, Ресурс: {resource_name}", 
                        target_user_id, country_name)
        
        await message.answer(f"✅ Изъято {resource_name} у страны '{country_name}'")
    finally:
        conn.close()

async def admin_currency_info(message: types.Message, args):
    if not args:
        await message.answer("❌ Укажите название валюты!")
        return
    
    currency_name = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT c.*, 
                   (SELECT COUNT(*) FROM countries WHERE currency = c.name) as user_count,
                   (SELECT SUM(population) FROM countries WHERE currency = c.name) as total_population
            FROM currencies c
            WHERE c.name = ?
        ''', (currency_name,))
        
        currency = cursor.fetchone()
        
        if not currency:
            await message.answer(f"❌ Валюта '{currency_name}' не найдена!")
            return
        
        response = f"""
💱 ИНФОРМАЦИЯ О ВАЛЮТЕ: {currency[1]}

📊 Основные данные:
• Код: {currency[2]}
• Создатель ID: {currency[3]}
• Золотые резервы: {currency[4]:.2f} монет
• Курс: 1 золото = {currency[5]:.2f}
• Инфляция: {'✅ Да' if currency[6] else '❌ Нет'}
• Дефляция: {'✅ Да' if currency[7] else '❌ Нет'}

👥 Использование:
• Стран используют: {currency[9] or 0}
• Общее население: {currency[10] or 0}

📅 Создана: {currency[8]}
🔄 Обновлена: {currency[11]}
"""
        await message.answer(response)
    finally:
        conn.close()

async def admin_set_exchange_rate(message: types.Message, args):
    if len(args) < 2:
        await message.answer("❌ Использование: /admin setrate <название валюты> <новый курс>")
        return
    
    currency_name = args[0]
    try:
        new_rate = float(args[1])
        if new_rate <= 0:
            await message.answer("❌ Курс должен быть положительным числом!")
            return
    except ValueError:
        await message.answer("❌ Курс должен быть числом!")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование валюты
        cursor.execute('SELECT id FROM currencies WHERE name = ?', (currency_name,))
        currency = cursor.fetchone()
        
        if not currency:
            await message.answer(f"❌ Валюта '{currency_name}' не найдена!")
            return
        
        # Обновляем курс
        cursor.execute('UPDATE currencies SET exchange_rate = ?, last_updated = CURRENT_TIMESTAMP WHERE name = ?',
                      (new_rate, currency_name))
        conn.commit()
        
        log_admin_action(message.from_user.id, "Изменение курса валюты", 
                        f"Валюта: {currency_name}, Новый курс: 1 золото = {new_rate}")
        
        await message.answer(f"✅ Курс валюты '{currency_name}' установлен: 1 золото = {new_rate}")
    finally:
        conn.close()

async def admin_add_gold(message: types.Message, args):
    if len(args) < 2:
        await message.answer("❌ Использование: /admin addgold <название валюты> <количество>")
        return
    
    currency_name = args[0]
    try:
        amount = float(args[1])
    except ValueError:
        await message.answer("❌ Количество должно быть числом!")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование валюты
        cursor.execute('SELECT id FROM currencies WHERE name = ?', (currency_name,))
        currency = cursor.fetchone()
        
        if not currency:
            await message.answer(f"❌ Валюта '{currency_name}' не найдена!")
            return
        
        # Добавляем золото
        cursor.execute('UPDATE currencies SET gold_reserves = gold_reserves + ?, last_updated = CURRENT_TIMESTAMP WHERE name = ?',
                      (amount, currency_name))
        conn.commit()
        
        log_admin_action(message.from_user.id, "Добавление золота в резервы", 
                        f"Валюта: {currency_name}, Количество: {amount} монет")
        
        await message.answer(f"✅ Добавлено {amount} золотых монет в резервы валюты '{currency_name}'")
    finally:
        conn.close()

async def admin_add_technology(message: types.Message, args):
    if len(args) < 3:
        await message.answer("❌ Использование: /admin addtech <название> <стоимость> <эффекты>")
        await message.answer("ℹ️ Дополнительные параметры: ;requires=земледелие,строительство ;unlocks=новое ;category=сельское_хозяйство")
        return
    
    tech_name = args[0]
    try:
        cost = int(args[1])
        if cost <= 0:
            await message.answer("❌ Стоимость должна быть положительным числом!")
            return
    except ValueError:
        await message.answer("❌ Стоимость должна быть числом!")
        return
    
    # Извлекаем эффекты и дополнительные параметры
    effects_parts = []
    requires = ""
    unlocks = ""
    category = "general"
    
    for arg in args[2:]:
        if arg.startswith(";requires="):
            requires = arg[10:].replace('_', ' ')
        elif arg.startswith(";unlocks="):
            unlocks = arg[9:].replace('_', ' ')
        elif arg.startswith(";category="):
            category = arg[10:].replace('_', ' ')
        else:
            effects_parts.append(arg)
    
    effects = ' '.join(effects_parts)
    description = f"Новая технология: {tech_name}"
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем, существует ли уже технология
        cursor.execute('SELECT id FROM technologies WHERE name = ?', (tech_name,))
        if cursor.fetchone():
            await message.answer(f"❌ Технология '{tech_name}' уже существует!")
            return
        
        # Добавляем технологию
        cursor.execute('''
            INSERT INTO technologies (name, description, cost, effects, category, requires, unlocks, created_by_admin)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (tech_name, description, cost, effects, category, requires, unlocks, 1))
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Добавление технологии", 
                        f"Технология: {tech_name}, Стоимость: {cost}, Эффекты: {effects}")
        
        response = f"✅ Технология '{tech_name}' добавлена!\n\n"
        response += f"📖 Описание: {description}\n"
        response += f"💰 Стоимость: {cost}\n"
        response += f"⚡ Эффекты: {effects}\n"
        if requires:
            response += f"🔧 Требует: {requires}\n"
        if unlocks:
            response += f"📈 Открывает: {unlocks}\n"
        response += f"📁 Категория: {category}"
        
        await message.answer(response)
    finally:
        conn.close()

async def admin_add_building(message: types.Message, args):
    if len(args) < 3:
        await message.answer("❌ Использование: /admin addbuilding <название> <стоимость> <эффекты>")
        await message.answer("ℹ️ Дополнительные параметры: ;requires=земледелие ;maintenance=5")
        return
    
    building_name = args[0]
    try:
        cost = int(args[1])
        if cost <= 0:
            await message.answer("❌ Стоимость должна быть положительным числом!")
            return
    except ValueError:
        await message.answer("❌ Стоимость должна быть числом!")
        return
    
    # Извлекаем эффекты и дополнительные параметры
    effects_parts = []
    requires = ""
    maintenance = 5
    
    for arg in args[2:]:
        if arg.startswith(";requires="):
            requires = arg[10:].replace('_', ' ')
        elif arg.startswith(";maintenance="):
            try:
                maintenance = int(arg[13:])
            except ValueError:
                pass
        else:
            effects_parts.append(arg)
    
    effects = ' '.join(effects_parts)
    description = f"Новое здание: {building_name}"
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем, существует ли уже здание
        cursor.execute('SELECT id FROM buildings WHERE name = ?', (building_name,))
        if cursor.fetchone():
            await message.answer(f"❌ Здание '{building_name}' уже существует!")
            return
        
        # Добавляем здание
        cursor.execute('''
            INSERT INTO buildings (name, description, cost, effects, maintenance, requires, created_by_admin)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (building_name, description, cost, effects, maintenance, requires, 1))
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Добавление здания", 
                        f"Здание: {building_name}, Стоимость: {cost}, Эффекты: {effects}")
        
        response = f"✅ Здание '{building_name}' добавлено!\n\n"
        response += f"📖 Описание: {description}\n"
        response += f"💰 Стоимость: {cost}\n"
        response += f"⚡ Эффекты: {effects}\n"
        response += f"🏦 Содержание: {maintenance}/квартал\n"
        if requires:
            response += f"🔧 Требует: {requires}"
        
        await message.answer(response)
    finally:
        conn.close()

async def admin_edit_religion(message: types.Message, args):
    if len(args) < 2:
        await message.answer("❌ Использование: /admin editreligion <название> <новое описание>")
        return
    
    religion_name = args[0]
    new_description = ' '.join(args[1:])
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование религии
        cursor.execute('SELECT id FROM religions WHERE name = ?', (religion_name,))
        religion = cursor.fetchone()
        
        if not religion:
            await message.answer(f"❌ Религия '{religion_name}' не найдена!")
            return
        
        # Обновляем описание
        cursor.execute('UPDATE religions SET description = ?, last_updated = CURRENT_TIMESTAMP WHERE name = ?',
                      (new_description, religion_name))
        conn.commit()
        
        log_admin_action(message.from_user.id, "Изменение описания религии", 
                        f"Религия: {religion_name}, Новое описание: {new_description}")
        
        await message.answer(f"✅ Описание религии '{religion_name}' обновлено!")
    finally:
        conn.close()

async def admin_set_religion_bonus(message: types.Message, args):
    if len(args) < 3:
        await message.answer("❌ Использование: /admin setbonus <религия> <параметр> <значение>")
        await message.answer("📋 Параметры: happiness, stability, tax")
        return
    
    religion_name = args[0]
    parameter = args[1].lower()
    try:
        value = float(args[2])
        # Ограничиваем значения для баланса
        value = max(-0.5, min(0.5, value))
    except ValueError:
        await message.answer("❌ Значение должно быть числом!")
        return
    
    valid_params = ['happiness', 'stability', 'tax']
    if parameter not in valid_params:
        await message.answer(f"❌ Неверный параметр! Допустимые: {', '.join(valid_params)}")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем существование религии
        cursor.execute('SELECT id FROM religions WHERE name = ?', (religion_name,))
        religion = cursor.fetchone()
        
        if not religion:
            await message.answer(f"❌ Религия '{religion_name}' не найдена!")
            return
        
        # Обновляем бонус
        column_name = f"{parameter}_bonus"
        cursor.execute(f'UPDATE religions SET {column_name} = ?, last_updated = CURRENT_TIMESTAMP WHERE name = ?',
                      (value, religion_name))
        conn.commit()
        
        log_admin_action(message.from_user.id, "Изменение бонуса религии", 
                        f"Религия: {religion_name}, {parameter}_bonus = {value}")
        
        await message.answer(f"✅ Бонус религии '{religion_name}' обновлен: {parameter} = {value*100:+.1f}%")
    finally:
        conn.close()

async def admin_help(message: types.Message, args):
    if not args:
        sections = """
📚 РАЗДЕЛЫ СПРАВКИ:

1. stats - Статистика сервера
2. countries - Управление странами
3. currencies - Управление валютами
4. content - Управление контентом
5. cheats - Чит-команды (только tasm)

Используйте: /admin help <раздел>
"""
        await message.answer(sections)
        return
    
    section = args[0].lower()
    
    if section == "stats":
        help_text = """
📊 СТАТИСТИКА СЕРВЕРА:

/admin stats - Показать общую статистику сервера
/admin logs [количество] - Показать логи действий админов
/admin update - Принудительное обновление экономики всех стран
"""
    elif section == "countries":
        help_text = """
🏛️ УПРАВЛЕНИЕ СТРАНАМИ:

/admin country <название> - Подробная информация о стране
/admin edit <название> <параметр> <значение> - Изменить параметр страны
   Параметры: population, gdp, army_size, treasury, happiness, stability и др.
   
/admin delete <название> - Удалить страну (внимание: безвозвратно!)
/admin give <название> <ресурс> <количество> - Выдать ресурсы стране
/admin take <название> <ресурс> <количество> - Забрать ресурсы у страны
   Ресурсы: gold, food, money, population
"""
    elif section == "currencies":
        help_text = """
💱 УПРАВЛЕНИЕ ВАЛЮТАМИ:

/admin currency <название> - Информация о валюте
/admin setrate <название> <курс> - Установить курс валюты
   Пример: /admin setrate Рубль 15.5
   
/admin addgold <название> <количество> - Добавить золота в резервы
"""
    elif section == "content":
        help_text = """
🛠️ УПРАВЛЕНИЕ КОНТЕНТОМ:

/admin addtech <название> <стоимость> <эффекты> - Добавить технологию
   Пример: /admin addtech Металлургия 25 Производство+30% ;requires=медная_обработка
   
/admin addbuilding <название> <стоимость> <эффекты> - Добавить здание
   Пример: /admin addbuilding Библиотека 40 Образование+2 ;maintenance=3
   
/admin editreligion <название> <описание> - Изменить описание религии
/admin setbonus <религия> <параметр> <значение> - Установить бонус религии
   Параметры: happiness, stability, tax
"""
    elif section == "cheats":
        if message.from_user.id != sadm:
            await message.answer("❌ Этот раздел только для тех. админа!")
            return
        help_text = """
⚡ ЧИТ-КОМАНДЫ (ТОЛЬКО TASM):

/tasm godmode <название> - Включить режим бога для страны
   Эффекты: +1000 ко всем ресурсам, счастье 100%, стабильность 100%
   
/tasm reset <название> - Сбросить страну к начальным значениям
/tasm teleport <откуда> <куда> <ресурс> <количество> - Переместить ресурсы
/tasm disaster <название> <тип> - Устроить катастрофу
   Типы: earthquake, famine, plague, rebellion
   
/tasm miracle <название> <тип> - Создать чудо
   Типы: goldrush, harvest, peace, discovery
"""
    else:
        help_text = "❌ Неизвестный раздел справки!"
    
    await message.answer(help_text)

# ===================== ЧИТ-КОМАНДЫ TASM =====================

@dp.message(Command("tasm"))
async def tasm_commands(message: types.Message):
    user_id = message.from_user.id
    
    if user_id != sadm:
        await message.answer("❌ У вас нет доступа к этой команде!")
        return
    
    if not message.text or len(message.text.split()) == 1:
        tasm_help = """
⚡ СКРЫТЫЕ КОМАНДЫ TASM (Тех. админ)

/tasm godmode <название> - Режим бога для страны
/tasm reset <название> - Полный сброс страны
/tasm teleport <откуда> <куда> <ресурс> <количество> - Телепортация ресурсов
/tasm disaster <название> <тип> - Создать катастрофу
/tasm miracle <название> <тип> - Создать чудо
/tasm era <новая эра> - Сменить эру
/tasm researchall <название> - Изучить все технологии
/tasm buildall <название> - Построить все здания
/tasm inspect <user_id> - Инспектировать пользователя
"""
        await message.answer(tasm_help)
        return
    
    args = message.text.split()[1:]
    if len(args) == 0:
        return
    
    command = args[0].lower()
    
    if command == "godmode":
        await tasm_godmode(message, args[1:] if len(args) > 1 else [])
    elif command == "reset":
        await tasm_reset_country(message, args[1:] if len(args) > 1 else [])
    elif command == "teleport":
        await tasm_teleport_resources(message, args[1:] if len(args) > 1 else [])
    elif command == "disaster":
        await tasm_create_disaster(message, args[1:] if len(args) > 1 else [])
    elif command == "miracle":
        await tasm_create_miracle(message, args[1:] if len(args) > 1 else [])
    elif command == "era":
        await tasm_change_era(message, args[1:] if len(args) > 1 else [])
    elif command == "researchall":
        await tasm_research_all(message, args[1:] if len(args) > 1 else [])
    elif command == "buildall":
        await tasm_build_all(message, args[1:] if len(args) > 1 else [])
    elif command == "inspect":
        await tasm_inspect_user(message, args[1:] if len(args) > 1 else [])
    else:
        await message.answer("❌ Неизвестная команда tasm!")

async def tasm_godmode(message: types.Message, args):
    if not args:
        await message.answer("❌ Использование: /tasm godmode <название страны>")
        return
    
    country_name = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        
        # Устанавливаем максимальные значения
        cursor.execute('''
            UPDATE countries SET
                population = 10000,
                max_population = 50000,
                gdp = 10000.0,
                gdp_growth = 0.1,
                army_size = 1000,
                max_army_size = 5000,
                army_strength = 5.0,
                treasury = 100000.0,
                happiness = 1.0,
                stability = 1.0,
                infrastructure = 10,
                education = 10,
                healthcare = 10,
                food_production = 10000,
                food_stock = 50000,
                gold_mines = 100,
                gold_production = 100.0,
                gold_reserves = 10000.0,
                corruption = 0.0,
                last_updated = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (country_id,))
        
        # Изучаем все технологии
        cursor.execute('SELECT id FROM technologies')
        all_techs = cursor.fetchall()
        for tech in all_techs:
            cursor.execute('INSERT OR IGNORE INTO country_technologies (country_id, technology_id) VALUES (?, ?)',
                          (country_id, tech[0]))
        
        # Строим все здания
        cursor.execute('SELECT id FROM buildings')
        all_buildings = cursor.fetchall()
        for building in all_buildings:
            cursor.execute('INSERT OR IGNORE INTO country_buildings (country_id, building_id, quantity) VALUES (?, ?, 10)',
                          (country_id, building[0]))
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Режим бога активирован", 
                        f"Страна: {country_name} (получены все преимущества)", target_user_id, country_name)
        
        await message.answer(f"⚡ Режим бога активирован для страны '{country_name}'!\n"
                           f"✅ Все ресурсы максимизированы\n"
                           f"🔬 Все технологии изучены\n"
                           f"🏗️ Все здания построены")
    finally:
        conn.close()

async def tasm_reset_country(message: types.Message, args):
    if not args:
        await message.answer("❌ Использование: /tasm reset <название страны>")
        return
    
    country_name = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        
        # Удаляем все данные страны
        cursor.execute('DELETE FROM country_technologies WHERE country_id = ?', (country_id,))
        cursor.execute('DELETE FROM country_buildings WHERE country_id = ?', (country_id,))
        
        # Сбрасываем к начальным значениям
        cursor.execute('''
            UPDATE countries SET
                population = 100,
                max_population = 500,
                birth_rate = 0.02,
                death_rate = 0.01,
                gdp = 10.0,
                gdp_growth = 0.02,
                army_size = 1,
                max_army_size = 10,
                army_strength = 1.0,
                treasury = 0.0,
                tax_rate = 0.1,
                happiness = 0.7,
                stability = 0.8,
                infrastructure = 1,
                education = 1,
                healthcare = 1,
                food_production = 100,
                food_stock = 500,
                gold_mines = 1,
                gold_production = 1.0,
                gold_reserves = 10.0,
                corruption = 0.05,
                last_updated = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (country_id,))
        
        # Добавляем базовые технологии
        basic_techs = ["земледелие", "каменные инструменты", "письменность"]
        for tech_name in basic_techs:
            cursor.execute('SELECT id FROM technologies WHERE name = ?', (tech_name,))
            tech = cursor.fetchone()
            if tech:
                cursor.execute('INSERT INTO country_technologies (country_id, technology_id) VALUES (?, ?)', 
                              (country_id, tech[0]))
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Полный сброс страны", 
                        f"Страна: {country_name} (сброшена к начальным значениям)", target_user_id, country_name)
        
        await message.answer(f"🔄 Страна '{country_name}' полностью сброшена к начальным значениям!")
    finally:
        conn.close()

async def tasm_teleport_resources(message: types.Message, args):
    if len(args) < 4:
        await message.answer("❌ Использование: /tasm teleport <откуда> <куда> <ресурс> <количество>")
        await message.answer("📋 Ресурсы: gold, food, money, population, army")
        return
    
    from_country = args[0]
    to_country = args[1]
    resource = args[2].lower()
    try:
        amount = float(args[3])
    except ValueError:
        await message.answer("❌ Количество должно быть числом!")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Получаем ID стран
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (from_country))
        from_data = cursor.fetchone()
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (to_country))
        to_data = cursor.fetchone()
        
        if not from_data or not to_data:
            await message.answer("❌ Одна из стран не найдена!")
            return
        
        from_id, from_user_id = from_data
        to_id, to_user_id = to_data
        
        # Телепортируем ресурсы
        if resource == 'gold':
            cursor.execute('UPDATE countries SET gold_reserves = gold_reserves - ? WHERE id = ?', (amount, from_id))
            cursor.execute('UPDATE countries SET gold_reserves = gold_reserves + ? WHERE id = ?', (amount, to_id))
            resource_name = f"{amount} золотых монет"
        elif resource == 'food':
            cursor.execute('UPDATE countries SET food_stock = food_stock - ? WHERE id = ?', (int(amount), from_id))
            cursor.execute('UPDATE countries SET food_stock = food_stock + ? WHERE id = ?', (int(amount), to_id))
            resource_name = f"{int(amount)} единиц пищи"
        elif resource == 'money':
            cursor.execute('UPDATE countries SET treasury = treasury - ? WHERE id = ?', (amount, from_id))
            cursor.execute('UPDATE countries SET treasury = treasury + ? WHERE id = ?', (amount, to_id))
            resource_name = f"{amount} денег"
        elif resource == 'population':
            cursor.execute('UPDATE countries SET population = population - ? WHERE id = ?', (int(amount), from_id))
            cursor.execute('UPDATE countries SET population = population + ? WHERE id = ?', (int(amount), to_id))
            resource_name = f"{int(amount)} человек"
        elif resource == 'army':
            cursor.execute('UPDATE countries SET army_size = army_size - ? WHERE id = ?', (int(amount), from_id))
            cursor.execute('UPDATE countries SET army_size = army_size + ? WHERE id = ?', (int(amount), to_id))
            resource_name = f"{int(amount)} солдат"
        else:
            await message.answer("❌ Неизвестный ресурс!")
            return
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Телепортация ресурсов", 
                        f"{resource_name} из '{from_country}' в '{to_country}'", 
                        from_user_id, from_country)
        
        await message.answer(f"🌀 Телепортировано {resource_name}\n"
                           f"📤 Из: {from_country}\n"
                           f"📥 В: {to_country}")
    finally:
        conn.close()

async def tasm_create_disaster(message: types.Message, args):
    if len(args) < 2:
        await message.answer("❌ Использование: /tasm disaster <название> <тип>")
        await message.answer("📋 Типы: earthquake, famine, plague, rebellion, war, flood")
        return
    
    country_name = args[0]
    disaster_type = args[1].lower()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        disaster_name = ""
        effects = ""
        
        if disaster_type == "earthquake":
            disaster_name = "Землетрясение"
            cursor.execute('''
                UPDATE countries SET
                    infrastructure = infrastructure - 2,
                    happiness = happiness - 0.3,
                    stability = stability - 0.2,
                    population = population * 0.9,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Инфраструктура -2, Счастье -30%, Стабильность -20%, Население -10%"
            
        elif disaster_type == "famine":
            disaster_name = "Голод"
            cursor.execute('''
                UPDATE countries SET
                    food_stock = 0,
                    happiness = happiness - 0.4,
                    population = population * 0.8,
                    death_rate = death_rate + 0.05,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Запасы пищи = 0, Счастье -40%, Население -20%, Смертность +5%"
            
        elif disaster_type == "plague":
            disaster_name = "Эпидемия"
            cursor.execute('''
                UPDATE countries SET
                    healthcare = healthcare - 1,
                    happiness = happiness - 0.2,
                    population = population * 0.7,
                    death_rate = death_rate + 0.1,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Здравоохранение -1, Счастье -20%, Население -30%, Смертность +10%"
            
        elif disaster_type == "rebellion":
            disaster_name = "Восстание"
            cursor.execute('''
                UPDATE countries SET
                    stability = stability - 0.5,
                    happiness = happiness - 0.3,
                    army_size = army_size * 0.5,
                    treasury = treasury * 0.7,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Стабильность -50%, Счастье -30%, Армия -50%, Казна -30%"
            
        elif disaster_type == "war":
            disaster_name = "Война"
            cursor.execute('''
                UPDATE countries SET
                    army_size = army_size * 0.3,
                    population = population * 0.85,
                    happiness = happiness - 0.4,
                    treasury = treasury * 0.5,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Армия -70%, Население -15%, Счастье -40%, Казна -50%"
            
        elif disaster_type == "flood":
            disaster_name = "Наводнение"
            cursor.execute('''
                UPDATE countries SET
                    infrastructure = infrastructure - 3,
                    food_production = food_production * 0.5,
                    happiness = happiness - 0.25,
                    treasury = treasury * 0.8,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Инфраструктура -3, Производство пищи -50%, Счастье -25%, Казна -20%"
            
        else:
            await message.answer("❌ Неизвестный тип катастрофы!")
            return
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Создание катастрофы", 
                        f"Страна: {country_name}, Катастрофа: {disaster_name}", 
                        target_user_id, country_name)
        
        await message.answer(f"🌋 Катастрофа '{disaster_name}' обрушилась на {country_name}!\n"
                           f"⚡ Эффекты: {effects}")
    finally:
        conn.close()

async def tasm_create_miracle(message: types.Message, args):
    if len(args) < 2:
        await message.answer("❌ Использование: /tasm miracle <название> <тип>")
        await message.answer("📋 Типы: goldrush, harvest, peace, discovery, blessing, prosperity")
        return
    
    country_name = args[0]
    miracle_type = args[1].lower()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        miracle_name = ""
        effects = ""
        
        if miracle_type == "goldrush":
            miracle_name = "Золотая лихорадка"
            cursor.execute('''
                UPDATE countries SET
                    gold_mines = gold_mines + 5,
                    gold_production = gold_production * 2,
                    gold_reserves = gold_reserves + 500,
                    happiness = happiness + 0.2,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Золотые шахты +5, Производство золота x2, Золотые резервы +500, Счастье +20%"
            
        elif miracle_type == "harvest":
            miracle_name = "Богатый урожай"
            cursor.execute('''
                UPDATE countries SET
                    food_production = food_production * 3,
                    food_stock = food_stock + 2000,
                    happiness = happiness + 0.3,
                    population = population * 1.1,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Производство пищи x3, Запасы пищи +2000, Счастье +30%, Население +10%"
            
        elif miracle_type == "peace":
            miracle_name = "Эпоха мира"
            cursor.execute('''
                UPDATE countries SET
                    stability = stability + 0.4,
                    happiness = happiness + 0.3,
                    gdp_growth = gdp_growth + 0.05,
                    birth_rate = birth_rate + 0.02,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Стабильность +40%, Счастье +30%, Рост ВВП +5%, Рождаемость +2%"
            
        elif miracle_type == "discovery":
            miracle_name = "Великое открытие"
            cursor.execute('''
                UPDATE countries SET
                    education = education + 2,
                    research_points = research_points + 100,
                    infrastructure = infrastructure + 1,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Образование +2, Очки исследований +100, Инфраструктура +1"
            
        elif miracle_type == "blessing":
            miracle_name = "Божественное благословение"
            cursor.execute('''
                UPDATE countries SET
                    happiness = 1.0,
                    stability = 1.0,
                    corruption = 0.0,
                    birth_rate = birth_rate + 0.03,
                    death_rate = death_rate - 0.02,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "Счастье 100%, Стабильность 100%, Коррупция 0%, Рождаемость +3%, Смертность -2%"
            
        elif miracle_type == "prosperity":
            miracle_name = "Экономический рост"
            cursor.execute('''
                UPDATE countries SET
                    gdp = gdp * 2,
                    treasury = treasury + 10000,
                    gdp_growth = gdp_growth + 0.1,
                    infrastructure = infrastructure + 3,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (country_id,))
            effects = "ВВП x2, Казна +10000, Рост ВВП +10%, Инфраструктура +3"
            
        else:
            await message.answer("❌ Неизвестный тип чуда!")
            return
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Создание чуда", 
                        f"Страна: {country_name}, Чудо: {miracle_name}", 
                        target_user_id, country_name)
        
        await message.answer(f"✨ Чудо '{miracle_name}' произошло в {country_name}!\n"
                           f"⚡ Эффекты: {effects}")
    finally:
        conn.close()

async def tasm_change_era(message: types.Message, args):
    if not args:
        await message.answer("❌ Использование: /tasm era <новая эра>")
        return
    
    new_era = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('UPDATE world_state SET current_era = ?, last_update = CURRENT_TIMESTAMP WHERE id = 1',
                      (new_era,))
        conn.commit()
        
        log_admin_action(message.from_user.id, "Смена эры", f"Новая эра: {new_era}")
        
        await message.answer(f"🕰️ Эра изменена на: {new_era}")
    finally:
        conn.close()

async def tasm_research_all(message: types.Message, args):
    if not args:
        await message.answer("❌ Использование: /tasm researchall <название страны>")
        return
    
    country_name = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        
        # Изучаем все технологии
        cursor.execute('SELECT id FROM technologies')
        all_techs = cursor.fetchall()
        for tech in all_techs:
            cursor.execute('INSERT OR IGNORE INTO country_technologies (country_id, technology_id) VALUES (?, ?)',
                          (country_id, tech[0]))
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Изучение всех технологий", 
                        f"Страна: {country_name}", target_user_id, country_name)
        
        await message.answer(f"🔬 Все технологии изучены для страны '{country_name}'!")
    finally:
        conn.close()

async def tasm_build_all(message: types.Message, args):
    if not args:
        await message.answer("❌ Использование: /tasm buildall <название страны>")
        return
    
    country_name = ' '.join(args)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, user_id FROM countries WHERE country_name = ?', (country_name,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ Страна '{country_name}' не найдена!")
            return
        
        country_id, target_user_id = country
        
        # Строим все здания (по 5 каждого типа)
        cursor.execute('SELECT id FROM buildings')
        all_buildings = cursor.fetchall()
        for building in all_buildings:
            cursor.execute('INSERT OR IGNORE INTO country_buildings (country_id, building_id, quantity) VALUES (?, ?, 5)',
                          (country_id, building[0]))
        
        conn.commit()
        
        log_admin_action(message.from_user.id, "Постройка всех зданий", 
                        f"Страна: {country_name}", target_user_id, country_name)
        
        await message.answer(f"🏗️ Все здания построены для страны '{country_name}'! (по 5 каждого типа)")
    finally:
        conn.close()

async def tasm_inspect_user(message: types.Message, args):
    if not args:
        await message.answer("❌ Использование: /tasm inspect <user_id>")
        return
    
    try:
        target_user_id = int(args[0])
    except ValueError:
        await message.answer("❌ user_id должен быть числом!")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Ищем страну пользователя
        cursor.execute('SELECT * FROM countries WHERE user_id = ?', (target_user_id,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer(f"❌ У пользователя {target_user_id} нет страны!")
            return
        
        # Ищем другие данные пользователя
        cursor.execute('SELECT COUNT(*) FROM languages WHERE creator_id = ?', (target_user_id,))
        languages_created = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM religions WHERE creator_id = ?', (target_user_id,))
        religions_created = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM currencies WHERE creator_id = ?', (target_user_id,))
        currencies_created = cursor.fetchone()[0]
        
        response = f"""
🔍 ИНСПЕКЦИЯ ПОЛЬЗОВАТЕЛЯ: ID {target_user_id}

🏛️ Страна: {country[3]}
📅 Создана: {country[36]}

🎭 Деятельность:
• Создано языков: {languages_created}
• Создано религий: {religions_created}
• Создано валют: {currencies_created}

📊 Показатели страны:
• Население: {country[8]}
• ВВП: {country[13]:.2f}
• Армия: {country[15]}
• Казна: {country[18]:.2f}
• Счастье: {country[20]*100:.1f}%
• Стабильность: {country[21]*100:.1f}%
"""
        await message.answer(response)
    finally:
        conn.close()

# ===================== ОСНОВНЫЕ КОМАНДЫ =====================

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Я игровой бот 'Политате'!\n"
    "Напиши /help, чтобы узнать как играть.")

@dp.message(Command("help"))
async def help(message: types.Message):
    help_text = """
📚 ОСНОВНЫЕ КОМАНДЫ:

🏛️ Создание и управление:
/register - Создать свою страну
/createlang - Создать новый язык
/createreligion - Создать новую религию
/createcurrency - Создать новую валюту
/recountry - Изменить информацию о стране

📊 Информация:
/country - Информация о твоей стране
/world - Информация о мире
/time - Текущий квартал и эра
/top - Топ государств по ВВП

🔬 Развитие:
/lab - Лаборатория технологий
/research - Все доступные технологии
/build - Строительство зданий
/buildings - Все доступные здания

⚔️ Военное дело:
/army - Информация об армии
/armyb - Управление армией

🔄 Системные:
/update - Обновить экономику (админы)

👑 Админ-панель:
/admin - Панель управления (только админы)

Для регистрации используйте команду /register
"""
    await message.answer(help_text)

@dp.message(Command("update"))
async def update_economy(message: types.Message):
    user_id = message.from_user.id
    
    if not is_admin(user_id):
        await message.answer("❌ Эта команда только для администраторов!")
        return
    
    update_all_gdp()
    await message.answer("✅ Экономика обновлена!")

@dp.message(Command("register"))
async def register_country(message: types.Message):
    user_id = message.from_user.id
    
    # Проверка, зарегистрирован ли уже пользователь
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT * FROM countries WHERE user_id = ?', (user_id,))
        existing_country = cursor.fetchone()
        
        if existing_country:
            await message.answer("❌ Вы уже зарегистрированы! Используйте /country для просмотра информации о вашей стране.")
            return
        
        # Если пользователь просто написал /register без параметров
        if not message.text or len(message.text.split()) == 1:
            # Проверяем, есть ли уже языки и валюты
            cursor.execute('SELECT COUNT(*) FROM languages')
            lang_count = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM currencies')
            currency_count = cursor.fetchone()[0]
            
            response = "📝 Для регистрации страны нужны следующие данные:\n\n"
            response += "1. Название страны\n"
            response += "2. Идеология (выберите одну):\n"
            for ideology in IDEOLOGIES:
                response += f"   • {ideology.capitalize()}\n"
            response += "3. Религия (существующая или 'нет')\n"
            response += "4. Язык (существующий или 'новый')\n"
            response += "5. Валюта (существующая или 'новая')\n"
            response += "6. Размер армии (1-10 человек)\n\n"
            
            response += "📋 Доступные языки:\n"
            if lang_count == 0:
                response += "Пока нет созданных языков. Вы будете первым!\n"
            else:
                cursor.execute('SELECT name FROM languages')
                languages = cursor.fetchall()
                for lang in languages:
                    response += f"• {lang[0]}\n"
            
            response += "\n💱 Доступные валюты:\n"
            if currency_count == 0:
                response += "Пока нет созданных валют. Вы будете первым!\n"
            else:
                cursor.execute('SELECT name, code FROM currencies')
                currencies = cursor.fetchall()
                for curr in currencies:
                    response += f"• {curr[0]} ({curr[1]})\n"
            
            response += "\nПример команды:\n"
            response += "/register Россия общественная_республика православие русский рубль 5\n\n"
            response += "Или если создаете новые элементы:\n"
            response += "/register Россия феодальная_монархия нет новый новая 5\n\n"
            response += "⚠️ Сначала создайте нужные языки, валюты или религии через соответствующие команды!"
            
            await message.answer(response)
            return
        
        # Разбираем аргументы
        args = message.text.split()[1:]  # Пропускаем команду
        if len(args) < 6:
            await message.answer("❌ Недостаточно параметров! Нужно 6 параметров.\n"
                                "Пример: /register Россия общественная_республика православие русский рубль 5")
            return
        
        country_name, ideology_input, religion_input, language_input, currency_input, army_input = args[:6]
        
        # Проверка идеологии
        ideology_lower = ideology_input.lower().replace('_', ' ')
        if ideology_lower not in IDEOLOGIES:
            await message.answer(f"❌ Неизвестная идеология! Доступные идеологии:\n" + 
                               "\n".join([f"• {ideology.capitalize()}" for ideology in IDEOLOGIES]))
            return
        
        ideology = ideology_lower
        ideology_info = IDEOLOGIES[ideology]
        
        # Проверка названия страны на уникальность
        cursor.execute('SELECT * FROM countries WHERE country_name = ?', (country_name,))
        if cursor.fetchone():
            await message.answer("❌ Страна с таким названием уже существует!")
            return
        
        # Проверка армии
        try:
            army_size = int(army_input)
            if army_size < 1 or army_size > 10:
                await message.answer("❌ Размер армии должен быть от 1 до 10 человек!")
                return
        except ValueError:
            await message.answer("❌ Размер армии должен быть числом от 1 до 10!")
            return
        
        # Проверка и обработка языка
        if language_input.lower() == 'новый':
            await message.answer("❌ Сначала создайте язык командой /createlang <название языка>\n"
                                "Затем повторите регистрацию.")
            return
        else:
            # Проверяем существование языка
            cursor.execute('SELECT * FROM languages WHERE name = ?', (language_input,))
            if not cursor.fetchone():
                await message.answer(f"❌ Язык '{language_input}' не найден! Используйте 'новый' или выберите существующий из списка.")
                return
            language = language_input
        
        # Проверка и обработка религии
        religion = None
        if religion_input.lower() != 'нет':
            # Проверяем существование религии
            cursor.execute('SELECT * FROM religions WHERE name = ?', (religion_input,))
            religion_data = cursor.fetchone()
            if religion_data:
                religion = religion_input
            else:
                await message.answer(f"⚠️ Религия '{religion_input}' не найдена. Ваша страна будет светской.")
        
        # Проверка и обработка валюты
        if currency_input.lower() == 'новая':
            await message.answer("❌ Сначала создайте валюту командой /createcurrency <название валюты> <код (3 буквы)>\n"
                                "Затем повторите регистрацию.")
            return
        else:
            # Проверяем существование валюты
            cursor.execute('SELECT * FROM currencies WHERE name = ? OR code = ?', (currency_input, currency_input.upper()))
            currency_data = cursor.fetchone()
            if currency_data:
                currency = currency_data[1]  # Используем название валюты
            else:
                await message.answer(f"❌ Валюта '{currency_input}' не найдена! Используйте 'новая' или выберите существующую из списка.")
                return
        
        # Рассчитываем начальные параметры
        initial_gdp = 10.0
        army_tax = army_size * 1.0
        treasury = initial_gdp - army_tax
        
        if treasury < 0:
            await message.answer("❌ Недостаточно ВВП для содержания такой армии! Уменьшите размер армии.")
            return
        
        # Применяем модификаторы идеологии
        stability = 0.8 + ideology_info["stability_bonus"]
        happiness = 0.7 + ideology_info["happiness_modifier"]
        has_constitution = 0
        
        if not ideology_info["can_have_constitution"]:
            has_constitution = 0
        
        # Рассчитываем максимальную армию
        max_army = calculate_max_army((0, user_id, "", country_name, ideology, religion, language, has_constitution, 
                                       100, 500, 0.02, 0.01, currency, initial_gdp, 0.02, army_size, 10, 1.0, 
                                       treasury, 0.1, happiness, stability, 1, 1, 1, 100, 500, 1, 1.0, 10.0, 0.0, 
                                       0, 0.05, None, None, None, None, None))
        
        # Создаем запись о стране
        cursor.execute('''
        INSERT INTO countries 
        (user_id, username, country_name, ideology, religion, language, 
         has_constitution, population, max_population, birth_rate, death_rate, currency, gdp, gdp_growth, army_size, max_army_size, army_strength, treasury, 
         tax_rate, happiness, stability, infrastructure, education, healthcare, food_production, food_stock,
         gold_mines, gold_production, gold_reserves, trade_income, research_points, corruption, last_tax_change)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            message.from_user.username or message.from_user.first_name,
            country_name,
            ideology,
            religion,
            language,
            has_constitution,
            100,  # Начальное население
            500,  # Максимальное население
            0.02,  # Базовая рождаемость
            0.01,  # Базовая смертность
            currency,
            initial_gdp,
            0.02,  # Начальный рост ВВП
            army_size,
            max_army,
            1.0,   # Начальная сила армии
            treasury,
            0.1,   # Стандартная налоговая ставка
            happiness,
            stability,
            1,     # Инфраструктура
            1,     # Образование
            1,     # Здравоохранение
            100,   # Производство пищи
            500,   # Запасы пищи
            1,     # Золотые шахты
            1.0,   # Производство золота
            10.0,  # Начальные золотые резервы
            0.0,   # Доход от торговли
            0,     # Очки исследований
            0.05,  # Начальная коррупция
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Время изменения налога
        ))
        
        # Получаем ID созданной страны
        country_id = cursor.lastrowid
        
        # Добавляем базовые технологии
        basic_techs = ["земледелие", "каменные инструменты", "письменность"]
        for tech_name in basic_techs:
            cursor.execute('SELECT id FROM technologies WHERE name = ?', (tech_name,))
            tech = cursor.fetchone()
            if tech:
                cursor.execute('INSERT INTO country_technologies (country_id, technology_id) VALUES (?, ?)', 
                              (country_id, tech[0]))
        
        # Обновляем мировую статистику
        cursor.execute('UPDATE world_state SET total_countries = total_countries + 1')
        
        conn.commit()
        
        await message.answer(f"✅ Страна '{country_name}' успешно создана!\n\n"
                            f"📊 Статистика:\n"
                            f"• Идеология: {ideology.capitalize()}\n"
                            f"• Население: 100 человек\n"
                            f"• ВВП: {initial_gdp} {currency}\n"
                            f"• Армия: {army_size} человек (максимум: {max_army})\n"
                            f"• Казна: {treasury} {currency}\n"
                            f"• Золотые резервы: 10 монет\n"
                            f"• Изучены базовые технологии: {', '.join(basic_techs)}\n\n"
                            f"Используйте /country для просмотра подробной информации.")
    finally:
        conn.close()

@dp.message(Command("createlang"))
async def create_language(message: types.Message):
    if not message.text or len(message.text.split()) < 2:
        await message.answer("Использование: /createlang <название языка>\n"
                            "Пример: /createlang Русский")
        return
    
    lang_name = message.text.split(' ', 1)[1].strip()
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем, существует ли уже такой язык
        cursor.execute('SELECT * FROM languages WHERE LOWER(name) = LOWER(?)', (lang_name,))
        if cursor.fetchone():
            await message.answer(f"❌ Язык '{lang_name}' уже существует!")
            return
        
        # Создаем язык
        cursor.execute('INSERT INTO languages (name, creator_id) VALUES (?, ?)', (lang_name, user_id))
        conn.commit()
        
        await message.answer(f"✅ Язык '{lang_name}' успешно создан! Теперь вы можете использовать его при регистрации.")
    finally:
        conn.close()

@dp.message(Command("createreligion"))
async def create_religion(message: types.Message):
    if not message.text or len(message.text.split()) < 3:
        await message.answer("Использование: /createreligion <название религии> <описание>\n"
                            "Пример: /createreligion Христианство Вера в Иисуса Христа и Святую Троицу")
        return
    
    parts = message.text.split(' ', 2)
    if len(parts) < 3:
        await message.answer("❌ Необходимо указать название и описание!\n"
                            "Пример: /createreligion Христианство Вера в Иисуса Христа")
        return
    
    religion_name = parts[1]
    description = parts[2]
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем, создавал ли уже игрок религию
        cursor.execute('SELECT * FROM religions WHERE creator_id = ?', (user_id,))
        if cursor.fetchone():
            await message.answer("❌ Вы уже создали религию! Один игрок может создать только одну религию.")
            return
        
        # Проверяем, существует ли уже такая религия
        cursor.execute('SELECT * FROM religions WHERE LOWER(name) = LOWER(?)', (religion_name,))
        if cursor.fetchone():
            await message.answer(f"❌ Религия '{religion_name}' уже существует!")
            return
        
        # Создаем религию
        cursor.execute('INSERT INTO religions (name, description, creator_id) VALUES (?, ?, ?)', 
                       (religion_name, description, user_id))
        conn.commit()
        
        await message.answer(f"✅ Религия '{religion_name}' успешно создана!\n"
                            f"Описание: {description}")
    finally:
        conn.close()

@dp.message(Command("createcurrency"))
async def create_currency(message: types.Message):
    if not message.text or len(message.text.split()) < 3:
        await message.answer("Использование: /createcurrency <название валюты> <код (3 буквы)>\n"
                            "Пример: /createcurrency Рубль RUB")
        return
    
    parts = message.text.split()
    if len(parts) < 3:
        await message.answer("❌ Необходимо указать название и код валюты!\n"
                            "Пример: /createcurrency Рубль RUB")
        return
    
    currency_name = parts[1]
    currency_code = parts[2]
    user_id = message.from_user.id
    
    if len(currency_code) != 3:
        await message.answer("❌ Код валюты должен состоять из 3 букв!")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем, существует ли уже такая валюта или код
        cursor.execute('SELECT * FROM currencies WHERE LOWER(name) = LOWER(?) OR LOWER(code) = LOWER(?)', 
                       (currency_name, currency_code))
        if cursor.fetchone():
            await message.answer(f"❌ Валюта с таким названием или кодом уже существует!")
            return
        
        # Создаем валюту с указанием creator_id
        cursor.execute('INSERT INTO currencies (name, code, creator_id, gold_reserves, exchange_rate) VALUES (?, ?, ?, ?, ?)', 
                       (currency_name, currency_code.upper(), user_id, 100.0, 10.0))
        conn.commit()
        
        await message.answer(f"✅ Валюта '{currency_name}' ({currency_code.upper()}) успешно создана!\n"
                            f"💰 Начальный курс: 1 золотая монета = 10 {currency_code.upper()}\n"
                            f"🏦 Золотые резервы: 100 монет\n"
                            f"👑 Создатель: {message.from_user.first_name}")
    finally:
        conn.close()

@dp.message(Command("country"))
async def show_country(message: types.Message):
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT * FROM countries WHERE user_id = ?', (user_id,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer("❌ Вы еще не зарегистрированы! Используйте /register для создания страны.")
            return
        
        # Получаем информацию о валюте
        currency_name = safe_get(country, 12, "Неизвестно")
        cursor.execute('SELECT exchange_rate, has_inflation, has_deflation FROM currencies WHERE name = ?', (currency_name,))
        currency_info = cursor.fetchone()
        exchange_rate = currency_info[0] if currency_info else 10.0
        has_inflation = currency_info[1] if currency_info else 0
        has_deflation = currency_info[2] if currency_info else 0
        
        # Получаем информацию о религии (если есть)
        religion_bonus = ""
        religion_name = safe_get(country, 5, None)
        if religion_name:
            cursor.execute('SELECT happiness_bonus, stability_bonus, tax_bonus FROM religions WHERE name = ?', (religion_name,))
            religion_info = cursor.fetchone()
            if religion_info:
                happiness_bonus, stability_bonus, tax_bonus = religion_info
                if happiness_bonus != 0 or stability_bonus != 0 or tax_bonus != 0:
                    religion_bonus = "\n🕊️ Бонусы религии:\n"
                    if happiness_bonus != 0:
                        religion_bonus += f"• Счастье: {happiness_bonus*100:+.1f}%\n"
                    if stability_bonus != 0:
                        religion_bonus += f"• Стабильность: {stability_bonus*100:+.1f}%\n"
                    if tax_bonus != 0:
                        religion_bonus += f"• Налоги: {tax_bonus*100:+.1f}%\n"
        
        ideology_info = IDEOLOGIES.get(safe_get(country, 4, "общественная республика").lower(), IDEOLOGIES["общественная республика"])
        
        # Безопасное получение значений
        happiness = safe_float(safe_get(country, 20, 0.7))
        stability = safe_float(safe_get(country, 21, 0.8))
        gdp = safe_float(safe_get(country, 13, 10.0))
        gdp_growth = safe_float(safe_get(country, 14, 0.02))
        treasury = safe_float(safe_get(country, 18, 0.0))
        tax_rate = safe_float(safe_get(country, 19, 0.1))
        gold_production = safe_float(safe_get(country, 28, 1.0))
        gold_reserves = safe_float(safe_get(country, 29, 10.0))
        corruption = safe_float(safe_get(country, 33, 0.05))
        created_at = safe_get(country, 36, "Неизвестно")
        last_updated = safe_get(country, 37, "Неизвестно")
        
        country_info = f"""
🏛️ Страна: {safe_get(country, 3, "Неизвестно")}
👑 Правитель: {safe_get(country, 2, "Неизвестно")}

📊 Идеология: {safe_get(country, 4, "Неизвестно").capitalize()}
{ideology_info['description']}

🕊️ Религия: {religion_name if religion_name else "Светское государство"}
🗣️ Язык: {safe_get(country, 6, "Неизвестно")}
📜 Конституция: {'✅ Есть' if safe_get(country, 7, 0) else '❌ Нет'}

👥 Население: {safe_get(country, 8, 100)} / {safe_get(country, 9, 500)}
📈 Рождаемость: {safe_get(country, 10, 0.02)*100:.1f}%
📉 Смертность: {safe_get(country, 11, 0.01)*100:.1f}%

💰 Валюта: {currency_name}
💱 Курс: 1 золотая монета = {exchange_rate:.2f} {currency_name}
"""
        
        # Показываем события валюты
        if has_inflation:
            country_info += "⚠️ ИНФЛЯЦИЯ: золота не хватает, курс растет!\n"
        if has_deflation:
            country_info += "⚠️ ДЕФЛЯЦИЯ: слишком много золота, курс падает!\n"
        
        country_info += f"""
🏦 Экономика:
• ВВП: {gdp:.2f} {currency_name}
• Рост ВВП: {gdp_growth*100:.1f}%
• Казна: {treasury:.2f} {currency_name}
• Налоговая ставка: {tax_rate*100:.1f}%
• Коррупция: {corruption*100:.1f}%

⚔️ Армия: {safe_get(country, 15, 1)} / {safe_get(country, 16, 10)}
💪 Сила армии: x{safe_get(country, 17, 1.0):.1f}

🎭 Настроения:
• Уровень счастья: {happiness*100:.1f}%
• Стабильность: {stability*100:.1f}%

🏗️ Развитие:
• Инфраструктура: {safe_get(country, 22, 1)}/10
• Образование: {safe_get(country, 23, 1)}/10
• Здравоохранение: {safe_get(country, 24, 1)}/10

🌾 Ресурсы:
• Производство пищи: {safe_get(country, 25, 100)}
• Запасы пищи: {safe_get(country, 26, 500)}
• Золотые шахты: {safe_get(country, 27, 1)} шт.
• Производство золота: {gold_production:.1f} монет/квартал
• Золотые резервы: {gold_reserves:.1f} монет
"""
        
        if religion_bonus:
            country_info += religion_bonus
        
        country_info += f"""
📅 Основана: {created_at}
📅 Последнее обновление: {last_updated}
"""
        
        await message.answer(country_info)
    finally:
        conn.close()

@dp.message(Command("world"))
async def show_world(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Получаем мировую статистику
        cursor.execute('SELECT * FROM world_state WHERE id = 1')
        world = cursor.fetchone()
        
        # Считаем общее население
        cursor.execute('SELECT SUM(population) FROM countries')
        total_population = cursor.fetchone()[0] or 0
        
        # Считаем количество стран
        cursor.execute('SELECT COUNT(*) FROM countries')
        country_count = cursor.fetchone()[0]
        
        # Считаем общий ВВП
        cursor.execute('SELECT SUM(gdp) FROM countries')
        total_gdp = cursor.fetchone()[0] or 0
        
        world_info = f"""
🌍 Мир Политате

📅 Эра: {world[1]}
📊 Квартал: {world[2]}
🏛️ Всего стран: {country_count}
👥 Население мира: {total_population}
💰 Общий ВВП: {total_gdp:.2f}
⚡ Глобальная напряженность: {world[5]*100:.1f}%
💎 Цена золота: {world[6]:.2f}
🌾 Цена пищи: {world[7]:.2f}
📈 Глобальный рост ВВП: {world[8]*100:.1f}%

📊 Экономика мира:
"""
        
        # Получаем список всех валют с курсами
        cursor.execute('SELECT name, code, exchange_rate, has_inflation, has_deflation FROM currencies')
        currencies = cursor.fetchall()
        
        if currencies:
            world_info += "\n💱 Существующие валюты:\n"
            for curr in currencies:
                currency_text = f"• {curr[0]} ({curr[1]}): 1 золото = {curr[2]:.2f}"
                if curr[3]:
                    currency_text += " 📈 Инфляция"
                if curr[4]:
                    currency_text += " 📉 Дефляция"
                world_info += currency_text + "\n"
        
        # Получаем список всех религий
        cursor.execute('SELECT name, description FROM religions')
        religions = cursor.fetchall()
        
        if religions:
            world_info += "\n🕊️ Существующие религии:\n"
            for rel in religions:
                world_info += f"• {rel[0]}: {rel[1][:50]}...\n"
        
        # Получаем список всех языков
        cursor.execute('SELECT name FROM languages')
        languages = cursor.fetchall()
        
        if languages:
            world_info += "\n🗣️ Существующие языки:\n"
            for lang in languages:
                world_info += f"• {lang[0]}\n"
        
        await message.answer(world_info)
    finally:
        conn.close()

@dp.message(Command("time"))
async def show_time(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT current_era, current_quarter, last_update FROM world_state WHERE id = 1')
        world = cursor.fetchone()
        
        await message.answer(f"📅 Текущая эра: {world[0]}\n"
                            f"📊 Текущий квартал: {world[1]}\n"
                            f"🔄 Последнее обновление: {world[2]}")
    finally:
        conn.close()

@dp.message(Command("top"))
async def show_top(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
        SELECT country_name, population, gdp, army_size, happiness, treasury, currency, gdp_growth
        FROM countries 
        ORDER BY gdp DESC 
        LIMIT 10
        ''')
        
        top_countries = cursor.fetchall()
        
        if not top_countries:
            await message.answer("📊 Топ стран пока пуст. Будьте первым!")
            return
        
        response = "🏆 Топ 10 стран по ВВП:\n\n"
        for i, country in enumerate(top_countries, 1):
            response += f"{i}. {country[0]}\n"
            response += f"   👥 Население: {country[1]}\n"
            response += f"   💰 ВВП: {country[2]:.2f} {country[6]}\n"
            response += f"   📈 Рост ВВП: {country[7]*100:+.1f}%\n"
            response += f"   ⚔️ Армия: {country[3]} человек\n"
            response += f"   😊 Счастье: {country[4]*100:.1f}%\n"
            response += f"   💵 Казна: {country[5]:.1f} {country[6]}\n\n"
        
        await message.answer(response)
    finally:
        conn.close()

@dp.message(Command("recountry"))
async def recountry_command(message: types.Message):
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT * FROM countries WHERE user_id = ?', (user_id,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer("❌ Вы еще не зарегистрированы! Используйте /register для создания страны.")
            return
        
        if not message.text or len(message.text.split()) == 1:
            help_text = """
🔄 Изменение информации о стране

Используйте команды:

1. Изменить идеологию:
   /recountry ideology <новая идеология>
   Доступные: феодальная_монархия, общественная_республика, конституционная_монархия

2. Изменить религию:
   /recountry religion <название религии или 'нет'>
   Пример: /recountry religion ислам
   Пример: /recountry religion нет (сделать светской)

3. Изменить язык:
   /recountry language <название языка>

4. Добавить/удалить конституцию:
   /recountry constitution <1 или 0>
   ⚠️ Феодальная монархия не может иметь конституцию!

5. Изменить размер армии (1-максимум):
   /recountry army <новый размер>

6. Изменить налоговую ставку (0-100%):
   /recountry tax <новый процент>
   ⚠️ Влияет на счастье!

7. Изменить название страны:
   /recountry name <новое название>
   ⚠️ Стоимость: 50 монет!
"""
            await message.answer(help_text)
            return
        
        args = message.text.split()[1:]
        if len(args) < 2:
            await message.answer("❌ Недостаточно параметров! Используйте /recountry для справки.")
            return
        
        action = args[0].lower()
        value = ' '.join(args[1:]) if len(args) > 1 else ''
        
        if action == "ideology":
            if not value:
                await message.answer("❌ Укажите новую идеологию!")
                return
            
            ideology_lower = value.lower().replace('_', ' ')
            if ideology_lower not in IDEOLOGIES:
                await message.answer(f"❌ Неизвестная идеология! Доступные:\n" + 
                                   "\n".join([f"• {ideology.capitalize()}" for ideology in IDEOLOGIES]))
                return
            
            ideology_info = IDEOLOGIES[ideology_lower]
            
            cursor.execute('SELECT has_constitution FROM countries WHERE user_id = ?', (user_id,))
            has_constitution = cursor.fetchone()[0]
            
            if has_constitution and not ideology_info["can_have_constitution"]:
                cursor.execute('UPDATE countries SET has_constitution = 0 WHERE user_id = ?', (user_id,))
                await message.answer(f"⚠️ {ideology_lower.capitalize()} не позволяет иметь конституцию. Конституция удалена.")
            
            cursor.execute('SELECT happiness FROM countries WHERE user_id = ?', (user_id,))
            current_happiness = safe_float(cursor.fetchone()[0])
            new_happiness = current_happiness + ideology_info["happiness_modifier"]
            new_happiness = max(0.1, min(0.9, new_happiness))
            
            cursor.execute('''
                UPDATE countries 
                SET ideology = ?, happiness = ?, last_updated = CURRENT_TIMESTAMP 
                WHERE user_id = ?
            ''', (ideology_lower, new_happiness, user_id))
            conn.commit()
            
            await message.answer(f"✅ Идеология изменена на: {ideology_lower.capitalize()}\n"
                                f"😊 Влияние на счастье: {ideology_info['happiness_modifier']*100:+.1f}%")
        
        elif action == "religion":
            if not value:
                await message.answer("❌ Укажите религию или 'нет'!")
                return
            
            if value.lower() == 'нет':
                cursor.execute('UPDATE countries SET religion = NULL, last_updated = CURRENT_TIMESTAMP WHERE user_id = ?', 
                              (user_id,))
                conn.commit()
                await message.answer("✅ Страна стала светской (религия удалена)")
            else:
                cursor.execute('SELECT * FROM religions WHERE name = ?', (value,))
                if not cursor.fetchone():
                    await message.answer(f"❌ Религия '{value}' не найдена!")
                    return
                
                cursor.execute('UPDATE countries SET religion = ?, last_updated = CURRENT_TIMESTAMP WHERE user_id = ?', 
                              (value, user_id))
                conn.commit()
                await message.answer(f"✅ Религия изменена на: {value}")
        
        elif action == "language":
            if not value:
                await message.answer("❌ Укажите новый язык!")
                return
            
            cursor.execute('SELECT * FROM languages WHERE name = ?', (value,))
            if not cursor.fetchone():
                await message.answer(f"❌ Язык '{value}' не найден!")
                return
            
            cursor.execute('UPDATE countries SET language = ?, last_updated = CURRENT_TIMESTAMP WHERE user_id = ?', 
                          (value, user_id))
            conn.commit()
            await message.answer(f"✅ Язык изменен на: {value}")
        
        elif action == "constitution":
            if value not in ['0', '1']:
                await message.answer("❌ Укажите 0 (нет конституции) или 1 (есть конституция)!")
                return
            
            has_constitution = int(value)
            
            cursor.execute('SELECT ideology FROM countries WHERE user_id = ?', (user_id,))
            ideology = cursor.fetchone()[0].lower()
            ideology_info = IDEOLOGIES.get(ideology, IDEOLOGIES["общественная республика"])
            
            if has_constitution and not ideology_info["can_have_constitution"]:
                await message.answer(f"❌ Идеология '{ideology.capitalize()}' не позволяет иметь конституцию!")
                return
            
            constitution_text = "есть конституция" if has_constitution else "нет конституции"
            
            cursor.execute('UPDATE countries SET has_constitution = ?, last_updated = CURRENT_TIMESTAMP WHERE user_id = ?', 
                          (has_constitution, user_id))
            conn.commit()
            await message.answer(f"✅ Конституция: теперь {constitution_text}")
        
        elif action == "army":
            try:
                army_size = int(value)
                if army_size < 1:
                    await message.answer("❌ Размер армии должен быть положительным числом!")
                    return
            except ValueError:
                await message.answer("❌ Размер армии должен быть числом!")
                return
            
            cursor.execute('SELECT treasury, currency, army_size, ideology, max_army_size FROM countries WHERE user_id = ?', (user_id,))
            country_data = cursor.fetchone()
            treasury, currency, current_army, ideology, max_army = country_data
            
            if army_size > max_army:
                await message.answer(f"❌ Максимальный размер армии: {max_army} человек!")
                return
            
            ideology_info = IDEOLOGIES.get(ideology.lower(), IDEOLOGIES["общественная республика"])
            cost_per_soldier = 5 * (1 + ideology_info["army_cost_modifier"])
            
            army_diff = abs(army_size - current_army)
            cost = army_diff * cost_per_soldier
            
            if treasury < cost:
                await message.answer(f"❌ Недостаточно средств в казне! Нужно {cost:.1f} {currency}, а есть {treasury:.1f} {currency}")
                return
            
            new_treasury = treasury - cost
            cursor.execute('''
                UPDATE countries 
                SET army_size = ?, treasury = ?, last_updated = CURRENT_TIMESTAMP 
                WHERE user_id = ?
            ''', (army_size, new_treasury, user_id))
            conn.commit()
            
            cost_mod_text = ""
            if ideology_info["army_cost_modifier"] != 0:
                mod_percent = ideology_info["army_cost_modifier"] * 100
                cost_mod_text = f"\n📊 Модификатор идеологии: {mod_percent:+.1f}% к стоимости"
            
            await message.answer(f"✅ Армия изменена: {current_army} → {army_size} человек\n"
                                f"💸 Стоимость: {cost:.1f} {currency}{cost_mod_text}\n"
                                f"💰 Остаток в казне: {new_treasury:.1f} {currency}")
        
        elif action == "tax":
            try:
                tax_rate = float(value)
                if tax_rate < 0 or tax_rate > 100:
                    await message.answer("❌ Налоговая ставка должна быть от 0 до 100%!")
                    return
            except ValueError:
                await message.answer("❌ Налоговая ставка должна быть числом!")
                return
            
            tax_factor = tax_rate / 100.0
            
            cursor.execute('SELECT tax_rate, last_tax_change, happiness, ideology FROM countries WHERE user_id = ?', (user_id,))
            country_data = cursor.fetchone()
            old_tax_rate, last_tax_change_str, current_happiness, ideology = country_data
            
            if last_tax_change_str:
                last_tax_change = datetime.strptime(last_tax_change_str, '%Y-%m-%d %H:%M:%S')
                time_since_change = datetime.now() - last_tax_change
                hours_since_change = time_since_change.total_seconds() / 3600
            else:
                hours_since_change = 24
            
            if hours_since_change < 24:
                await message.answer("❌ Изменять налог можно только раз в 24 часа!")
                return
            
            tax_change = tax_factor - old_tax_rate
            happiness_change_base = -abs(tax_change) * 0.5
            
            ideology_info = IDEOLOGIES.get(ideology.lower(), IDEOLOGIES["общественная республика"])
            happiness_change = happiness_change_base + ideology_info["happiness_modifier"] * 0.1
            
            if tax_change < 0:
                happiness_change = abs(tax_change) * 0.3 + ideology_info["happiness_modifier"] * 0.1
            
            new_happiness = current_happiness + happiness_change
            new_happiness = max(0.1, min(0.9, new_happiness))
            
            cursor.execute('''
                UPDATE countries 
                SET tax_rate = ?, happiness = ?, last_tax_change = CURRENT_TIMESTAMP, 
                    last_updated = CURRENT_TIMESTAMP 
                WHERE user_id = ?
            ''', (tax_factor, new_happiness, user_id))
            conn.commit()
            
            tax_direction = "повышена" if tax_change > 0 else "снижена"
            await message.answer(f"✅ Налоговая ставка {tax_direction}: {old_tax_rate*100:.1f}% → {tax_rate:.1f}%\n"
                                f"😊 Влияние на счастье: {happiness_change*100:+.1f}%\n"
                                f"🎭 Новый уровень счастья: {new_happiness*100:.1f}%\n"
                                f"⏰ Следующее изменение возможно через 24 часа")
        
        elif action == "name":
            if not value:
                await message.answer("❌ Укажите новое название страны!")
                return
            
            cursor.execute('SELECT * FROM countries WHERE country_name = ? AND user_id != ?', (value, user_id))
            if cursor.fetchone():
                await message.answer(f"❌ Страна с названием '{value}' уже существует!")
                return
            
            cursor.execute('SELECT treasury, currency, country_name FROM countries WHERE user_id = ?', (user_id,))
            country_data = cursor.fetchone()
            treasury, currency, old_name = country_data
            
            cost = 50
            if treasury < cost:
                await message.answer(f"❌ Недостаточно средств в казне! Изменение названия стоит {cost} {currency}, а у вас {treasury} {currency}")
                return
            
            new_treasury = treasury - cost
            cursor.execute('''
                UPDATE countries 
                SET country_name = ?, treasury = ?, last_updated = CURRENT_TIMESTAMP 
                WHERE user_id = ?
            ''', (value, new_treasury, user_id))
            conn.commit()
            
            await message.answer(f"✅ Название страны изменено: {old_name} → {value}\n"
                                f"💸 Стоимость: {cost} {currency}\n"
                                f"💰 Остаток в казне: {new_treasury:.1f} {currency}")
        
        else:
            await message.answer("❌ Неизвестное действие! Используйте /recountry для справки.")
    finally:
        conn.close()

@dp.message(Command("lab"))
async def research_technology(message: types.Message):
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT id, country_name, research_points, treasury, currency FROM countries WHERE user_id = ?', (user_id,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer("❌ Вы еще не зарегистрированы! Используйте /register для создания страны.")
            return
        
        country_id, country_name, research_points, treasury, currency = country
        
        if not message.text or len(message.text.split()) == 1:
            cursor.execute('''
                SELECT t.name 
                FROM technologies t
                JOIN country_technologies ct ON t.id = ct.technology_id
                WHERE ct.country_id = ?
            ''', (country_id,))
            researched_techs = [row[0] for row in cursor.fetchall()]
            
            # Получаем все технологии из базы данных
            cursor.execute('SELECT name, description, cost, effects, requires, unlocks FROM technologies')
            all_techs = cursor.fetchall()
            
            available_techs = []
            for tech in all_techs:
                tech_name, description, cost, effects, requires_str, unlocks_str = tech
                if tech_name not in researched_techs:
                    requires = requires_str.split(',') if requires_str else []
                    requirements_met = all(req in researched_techs for req in requires)
                    if requirements_met:
                        available_techs.append((tech_name, description, cost, effects, requires, unlocks_str))
            
            response = f"🔬 Лаборатория '{country_name}'\n\n"
            response += f"🧪 Очки исследований: {research_points}\n"
            response += f"💰 Казна: {treasury} {currency}\n\n"
            
            response += "📚 Изученные технологии:\n"
            if researched_techs:
                for tech in researched_techs:
                    response += f"• {tech}\n"
            else:
                response += "Пока нет изученных технологий\n"
            
            response += "\n🔓 Доступные для изучения технологии:\n"
            if available_techs:
                for tech_name, description, cost, effects, requires, unlocks in available_techs:
                    response += f"\n• {tech_name}\n"
                    response += f"  📖 {description}\n"
                    response += f"  💰 Стоимость: {cost} {currency}\n"
                    response += f"  ⚡ Эффект: {effects}\n"
                    if requires:
                        response += f"  🎯 Требуется: {requires}\n"
                    if unlocks:
                        response += f"  📈 Открывает: {unlocks}\n"
                    response += f"  📝 Использование: /lab исследовать {tech_name}"
            else:
                response += "Нет доступных технологий для изучения\n"
            
            response += "\n\n📋 Команды:\n"
            response += "/lab исследовать <название технологии> - Изучить технологию\n"
            response += "/research - Показать все технологии\n"
            
            await message.answer(response)
            return
        
        args = message.text.split()[1:]
        if len(args) < 2:
            await message.answer("❌ Недостаточно параметров! Используйте /lab для справки.")
            return
        
        action = args[0].lower()
        
        if action == "исследовать":
            tech_name = ' '.join(args[1:])
            
            # Проверяем существование технологии в базе данных
            cursor.execute('SELECT id, cost, description, effects, requires FROM technologies WHERE name = ?', (tech_name,))
            tech = cursor.fetchone()
            
            if not tech:
                await message.answer(f"❌ Технология '{tech_name}' не найдена!")
                return
            
            tech_id, cost, description, effects, requires_str = tech
            requires = requires_str.split(',') if requires_str else []
            
            # Проверяем, изучена ли уже технология
            cursor.execute('SELECT 1 FROM country_technologies WHERE country_id = ? AND technology_id = ?', (country_id, tech_id))
            if cursor.fetchone():
                await message.answer(f"❌ Технология '{tech_name}' уже изучена!")
                return
            
            # Проверяем требования
            cursor.execute('''
                SELECT t.name 
                FROM technologies t
                JOIN country_technologies ct ON t.id = ct.technology_id
                WHERE ct.country_id = ?
            ''', (country_id,))
            researched_techs = [row[0] for row in cursor.fetchall()]
            
            requirements_met = all(req in researched_techs for req in requires)
            if not requirements_met:
                missing = [req for req in requires if req not in researched_techs]
                await message.answer(f"❌ Не выполнены требования! Отсутствуют: {', '.join(missing)}")
                return
            
            # Проверяем стоимость
            if treasury < cost:
                await message.answer(f"❌ Недостаточно средств в казне! Нужно {cost} {currency}, а есть {treasury} {currency}")
                return
            
            # Изучаем технологию
            new_treasury = treasury - cost
            cursor.execute('''
                UPDATE countries 
                SET treasury = ?, research_points = research_points + 1
                WHERE id = ?
            ''', (new_treasury, country_id))
            
            cursor.execute('INSERT INTO country_technologies (country_id, technology_id) VALUES (?, ?)', 
                          (country_id, tech_id))
            
            conn.commit()
            
            await message.answer(f"✅ Технология '{tech_name}' успешно изучена!\n\n"
                                f"📖 {description}\n"
                                f"💸 Стоимость: {cost} {currency}\n"
                                f"💰 Остаток в казне: {new_treasury} {currency}\n"
                                f"⚡ Эффект: {effects}\n"
                                f"🧪 Очки исследований: {research_points + 1}")
        else:
            await message.answer("❌ Неизвестное действие! Используйте /lab для справки.")
    finally:
        conn.close()

@dp.message(Command("research"))
async def show_all_technologies(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT name, description, cost, effects, requires, unlocks, category FROM technologies')
        all_techs = cursor.fetchall()
        
        if not all_techs:
            await message.answer("🔬 Технологий пока нет в базе данных.")
            return
        
        # Группируем по категориям
        categories = {}
        for tech in all_techs:
            name, description, cost, effects, requires, unlocks, category = tech
            if category not in categories:
                categories[category] = []
            categories[category].append((name, description, cost, effects, requires, unlocks))
        
        response = "🔬 Все доступные технологии:\n\n"
        
        for category, techs in categories.items():
            response += f"📁 {category.upper()}:\n"
            for name, description, cost, effects, requires, unlocks in techs:
                response += f"\n• {name}\n"
                response += f"  📖 {description}\n"
                response += f"  💰 Стоимость: {cost}\n"
                response += f"  ⚡ Эффект: {effects}\n"
                if requires:
                    response += f"  🎯 Требует: {requires}\n"
                if unlocks:
                    response += f"  📈 Открывает: {unlocks}\n"
                response += f"  📝 Использование: /lab исследовать {name}\n"
            response += "\n"
        
        await message.answer(response[:4000])
    finally:
        conn.close()

@dp.message(Command("army"))
async def show_army(message: types.Message):
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT c.country_name, c.army_size, c.max_army_size, c.population, c.ideology, 
                   c.treasury, c.currency, c.stability, c.happiness, c.army_strength
            FROM countries c
            WHERE c.user_id = ?
        ''', (user_id,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer("❌ Вы еще не зарегистрированы! Используйте /register для создания страны.")
            return
        
        country_name, army_size, max_army, population, ideology, treasury, currency, stability, happiness, army_strength = country
        
        cursor.execute('''
            SELECT t.name 
            FROM technologies t
            JOIN country_technologies ct ON t.id = ct.technology_id
            JOIN countries c ON ct.country_id = c.id
            WHERE c.user_id = ?
        ''', (user_id,))
        researched_techs = [row[0] for row in cursor.fetchall()]
        
        available_troops = []
        for troop_name, troop_info in ARMY_TYPES.items():
            if all(req in researched_techs for req in troop_info['requires']):
                available_troops.append((troop_name, troop_info))
        
        ideology_info = IDEOLOGIES.get(ideology.lower(), IDEOLOGIES["общественная республика"])
        mobilization_percent = ideology_info["mobilization_percent"] * 100
        
        response = f"⚔️ Армия '{country_name}'\n\n"
        response += f"👥 Население: {population} человек\n"
        response += f"🎖️ Текущая армия: {army_size} человек\n"
        response += f"📊 Максимальная армия: {max_army} человек ({mobilization_percent:.1f}% населения)\n"
        response += f"💪 Сила армии: x{army_strength:.1f}\n"
        response += f"💵 Казна: {treasury} {currency}\n"
        response += f"📊 Идеология: {ideology.capitalize()}\n"
        response += f"🎭 Уровень счастья: {happiness*100:.1f}%\n"
        response += f"🏛️ Стабильность: {stability*100:.1f}%\n\n"
        
        response += "🛡️ Доступные типы войск:\n"
        if available_troops:
            for troop_name, troop_info in available_troops:
                response += f"\n• {troop_name}\n"
                response += f"  📖 {troop_info['description']}\n"
                response += f"  💰 Стоимость за единицу: {troop_info['cost_per_unit']} {currency}\n"
                response += f"  ⚔️ Сила: x{troop_info['strength']:.1f}\n"
                response += f"  🏦 Содержание: {troop_info['upkeep']} {currency}/квартал\n"
                if troop_info['requires']:
                    response += f"  🔧 Требует: {', '.join(troop_info['requires'])}\n"
        else:
            response += "Доступна только обычная пехота\n"
        
        response += "\n📋 Команды:\n"
        response += "/armyb мобилизовать <тип войск> <количество> - Мобилизовать войска\n"
        response += "/armyb распустить <количество> - Распустить часть армии\n"
        
        await message.answer(response)
    finally:
        conn.close()

@dp.message(Command("armyb"))
async def manage_army(message: types.Message):
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT c.id, c.country_name, c.army_size, c.max_army_size, c.population, 
                   c.treasury, c.currency, c.stability, c.happiness, c.army_strength
            FROM countries c
            WHERE c.user_id = ?
        ''', (user_id,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer("❌ Вы еще не зарегистрированы! Используйте /register для создания страны.")
            return
        
        country_id, country_name, army_size, max_army, population, treasury, currency, stability, happiness, army_strength = country
        
        if not message.text or len(message.text.split()) == 1:
            await message.answer("📋 Использование:\n"
                                "/armyb мобилизовать <тип войск> <количество> - Мобилизовать войска\n"
                                "/armyb распустить <количество> - Распустить часть армии\n\n"
                                "Используйте /army для просмотра доступных типов войск.")
            return
        
        args = message.text.split()[1:]
        if len(args) < 2:
            await message.answer("❌ Недостаточно параметров! Используйте /armyb для справки.")
            return
        
        action = args[0].lower()
        
        if action == "мобилизовать":
            if len(args) < 3:
                await message.answer("❌ Укажите тип войск и количество!")
                return
            
            troop_type = ' '.join(args[1:-1])
            try:
                quantity = int(args[-1])
                if quantity <= 0:
                    await message.answer("❌ Количество должно быть положительным числом!")
                    return
            except ValueError:
                await message.answer("❌ Количество должно быть числом!")
                return
            
            if troop_type not in ARMY_TYPES:
                await message.answer(f"❌ Тип войск '{troop_type}' не найден! Используйте /army для просмотра доступных типов.")
                return
            
            troop_info = ARMY_TYPES[troop_type]
            
            cursor.execute('''
                SELECT t.name 
                FROM technologies t
                JOIN country_technologies ct ON t.id = ct.technology_id
                WHERE ct.country_id = ?
            ''', (country_id,))
            researched_techs = [row[0] for row in cursor.fetchall()]
            
            if not all(req in researched_techs for req in troop_info['requires']):
                missing = [req for req in troop_info['requires'] if req not in researched_techs]
                await message.answer(f"❌ Не выполнены технологические требования! Отсутствуют: {', '.join(missing)}")
                return
            
            new_army_size = army_size + quantity
            if new_army_size > max_army:
                await message.answer(f"❌ Превышен лимит армии! Максимум: {max_army}, будет: {new_army_size}")
                return
            
            cost_per_unit = troop_info['cost_per_unit']
            total_cost = cost_per_unit * quantity
            
            if treasury < total_cost:
                await message.answer(f"❌ Недостаточно средств в казне! Нужно {total_cost} {currency}, а есть {treasury} {currency}")
                return
            
            happiness_loss = quantity * 0.001
            new_happiness = max(0.1, happiness - happiness_loss)
            
            # Увеличиваем силу армии в зависимости от типа войск
            new_army_strength = ((army_size * army_strength) + (quantity * troop_info['strength'])) / new_army_size
            
            new_treasury = treasury - total_cost
            cursor.execute('''
                UPDATE countries 
                SET army_size = ?, treasury = ?, happiness = ?, army_strength = ?, last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (new_army_size, new_treasury, new_happiness, new_army_strength, country_id))
            
            conn.commit()
            
            await message.answer(f"✅ Успешно мобилизовано {quantity} {troop_type}!\n\n"
                                f"🎖️ Новая армия: {new_army_size} человек\n"
                                f"💪 Новая сила армии: x{new_army_strength:.1f}\n"
                                f"💸 Стоимость: {total_cost} {currency}\n"
                                f"💰 Остаток в казне: {new_treasury} {currency}\n"
                                f"😊 Влияние на счастье: -{happiness_loss*100:.1f}%\n"
                                f"🎭 Новый уровень счастья: {new_happiness*100:.1f}%")
        
        elif action == "распустить":
            try:
                quantity = int(args[1])
                if quantity <= 0:
                    await message.answer("❌ Количество должно быть положительным числом!")
                    return
                if quantity > army_size:
                    await message.answer(f"❌ Нельзя распустить больше солдат, чем есть в армии! Армия: {army_size}")
                    return
            except ValueError:
                await message.answer("❌ Количество должно быть числом!")
                return
            
            base_cost = 2
            refund = int(quantity * base_cost * 0.5)
            
            happiness_gain = quantity * 0.002
            new_happiness = min(0.9, happiness + happiness_gain)
            
            new_army_size = army_size - quantity
            new_treasury = treasury + refund
            
            # Пересчитываем силу армии (предполагаем, что распускаются самые слабые войска)
            if new_army_size > 0:
                new_army_strength = army_strength * 1.05  # Немного увеличиваем среднюю силу
            else:
                new_army_strength = 1.0
            
            cursor.execute('''
                UPDATE countries 
                SET army_size = ?, treasury = ?, happiness = ?, army_strength = ?, last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (new_army_size, new_treasury, new_happiness, new_army_strength, country_id))
            
            conn.commit()
            
            await message.answer(f"✅ Успешно распущено {quantity} солдат!\n\n"
                                f"🎖️ Новая армия: {new_army_size} человек\n"
                                f"💪 Новая сила армии: x{new_army_strength:.1f}\n"
                                f"💸 Возвращено в казну: {refund} {currency}\n"
                                f"😊 Влияние на счастье: +{happiness_gain*100:.1f}%\n"
                                f"🎭 Новый уровень счастья: {new_happiness*100:.1f}%")
        
        else:
            await message.answer("❌ Неизвестное действие! Используйте /armyb для справки.")
    finally:
        conn.close()

@dp.message(Command("build"))
async def build_building(message: types.Message):
    user_id = message.from_user.id
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT c.id, c.country_name, c.treasury, c.currency, c.population, 
                   c.infrastructure, c.education, c.healthcare, c.food_production,
                   c.gold_production, c.gdp, c.happiness, c.food_stock
            FROM countries c
            WHERE c.user_id = ?
        ''', (user_id,))
        country = cursor.fetchone()
        
        if not country:
            await message.answer("❌ Вы еще не зарегистрированы! Используйте /register для создания страны.")
            return
        
        country_id, country_name, treasury, currency, population, infrastructure, education, healthcare, food_production, gold_production, gdp, happiness, food_stock = country
        
        if not message.text or len(message.text.split()) == 1:
            cursor.execute('''
                SELECT t.name 
                FROM technologies t
                JOIN country_technologies ct ON t.id = ct.technology_id
                WHERE ct.country_id = ?
            ''', (country_id,))
            researched_techs = [row[0] for row in cursor.fetchall()]
            
            cursor.execute('''
                SELECT b.name, cb.quantity
                FROM buildings b
                JOIN country_buildings cb ON b.id = cb.building_id
                WHERE cb.country_id = ?
            ''', (country_id,))
            built_buildings = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Получаем все здания из базы данных
            cursor.execute('SELECT name, description, cost, effects, maintenance, requires FROM buildings')
            all_buildings = cursor.fetchall()
            
            available_buildings = []
            for building in all_buildings:
                name, description, cost, effects, maintenance, requires_str = building
                requires = requires_str.split(',') if requires_str else []
                requirements_met = all(req in researched_techs for req in requires)
                if requirements_met:
                    available_buildings.append((name, description, cost, effects, maintenance, requires, built_buildings.get(name, 0)))
            
            response = f"🏗️ Строительство в '{country_name}'\n\n"
            response += f"💰 Казна: {treasury} {currency}\n"
            response += f"👥 Население: {population} человек\n"
            response += f"🏗️ Инфраструктура: {infrastructure}/10\n"
            response += f"🎓 Образование: {education}/10\n"
            response += f"🏥 Здравоохранение: {healthcare}/10\n"
            response += f"🌾 Производство пищи: {food_production}\n"
            response += f"🍞 Запасы пищи: {food_stock}\n"
            response += f"💰 Производство золота: {gold_production}\n\n"
            
            response += "🏛️ Построенные здания:\n"
            if built_buildings:
                for building_name, quantity in built_buildings.items():
                    response += f"• {building_name}: {quantity} шт.\n"
            else:
                response += "Пока нет построенных зданий\n"
            
            response += "\n🔨 Доступные для постройки здания:\n"
            if available_buildings:
                for name, description, cost, effects, maintenance, requires, quantity in available_buildings:
                    response += f"\n• {name} ({quantity} уже построено)\n"
                    response += f"  📖 {description}\n"
                    response += f"  💰 Стоимость: {cost} {currency}\n"
                    response += f"  ⚡ Эффект: {effects}\n"
                    response += f"  🏦 Содержание: {maintenance} {currency}/квартал\n"
                    if requires:
                        response += f"  🔧 Требует: {', '.join(requires)}\n"
                    response += f"  📝 Использование: /build построить {name}"
            else:
                response += "Нет доступных зданий для постройки\n"
            
            response += "\n\n📋 Команды:\n"
            response += "/build построить <название здания> - Построить здание\n"
            response += "/buildings - Показать все здания\n"
            
            await message.answer(response)
            return
        
        args = message.text.split()[1:]
        if len(args) < 2:
            await message.answer("❌ Недостаточно параметров! Используйте /build для справки.")
            return
        
        action = args[0].lower()
        
        if action == "построить":
            building_name = ' '.join(args[1:])
            
            # Проверяем существование здания в базе данных
            cursor.execute('SELECT id, description, cost, effects, maintenance, requires FROM buildings WHERE name = ?', (building_name,))
            building = cursor.fetchone()
            
            if not building:
                await message.answer(f"❌ Здание '{building_name}' не найдено!")
                return
            
            building_id, description, cost, effects, maintenance, requires_str = building
            requires = requires_str.split(',') if requires_str else []
            
            cursor.execute('''
                SELECT t.name 
                FROM technologies t
                JOIN country_technologies ct ON t.id = ct.technology_id
                WHERE ct.country_id = ?
            ''', (country_id,))
            researched_techs = [row[0] for row in cursor.fetchall()]
            
            requirements_met = all(req in researched_techs for req in requires)
            if not requirements_met:
                missing = [req for req in requires if req not in researched_techs]
                await message.answer(f"❌ Не выполнены технологические требования! Отсутствуют: {', '.join(missing)}")
                return
            
            if treasury < cost:
                await message.answer(f"❌ Недостаточно средств в казне! Нужно {cost} {currency}, а есть {treasury} {currency}")
                return
            
            new_treasury = treasury - cost
            
            # Парсим эффекты здания
            import re
            new_infrastructure = infrastructure
            new_education = education
            new_healthcare = healthcare
            new_food_production = food_production
            new_gold_production = gold_production
            new_gdp = gdp
            new_happiness = happiness
            new_population = population
            new_food_stock = food_stock
            
            if "Инфраструктура +" in effects:
                new_infrastructure = min(10, infrastructure + 1)
            if "Образование +" in effects:
                new_education = min(10, education + 1)
            if "Здравоохранение +" in effects:
                new_healthcare = min(10, healthcare + 1)
            if "Производство пищи +" in effects:
                match = re.search(r'Производство пищи \+(\d+)', effects)
                if match:
                    new_food_production = food_production + int(match.group(1))
            if "Запасы пищи +" in effects:
                match = re.search(r'Запасы пищи \+(\d+)', effects)
                if match:
                    new_food_stock = food_stock + int(match.group(1))
            if "Производство золота +" in effects:
                match = re.search(r'Производство золота \+(\d+)', effects)
                if match:
                    new_gold_production = gold_production + int(match.group(1))
            if "ВВП +" in effects:
                match = re.search(r'ВВП \+(\d+)', effects)
                if match:
                    new_gdp = gdp + int(match.group(1))
            if "счастье +" in effects.lower():
                match = re.search(r'счастье \+(\d+)%', effects.lower())
                if match:
                    new_happiness = min(0.9, happiness + int(match.group(1)) / 100)
            if "население +" in effects.lower():
                match = re.search(r'население \+(\d+)', effects.lower())
                if match:
                    new_population = population + int(match.group(1))
            
            cursor.execute('''
                UPDATE countries 
                SET treasury = ?, infrastructure = ?, education = ?, healthcare = ?,
                    food_production = ?, gold_production = ?, gdp = ?, happiness = ?,
                    population = ?, food_stock = ?, last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (new_treasury, new_infrastructure, new_education, new_healthcare,
                  new_food_production, new_gold_production, new_gdp, new_happiness,
                  new_population, new_food_stock, country_id))
            
            cursor.execute('''
                INSERT INTO country_buildings (country_id, building_id) 
                VALUES (?, ?)
            ''', (country_id, building_id))
            
            conn.commit()
            
            await message.answer(f"✅ Здание '{building_name}' успешно построено!\n\n"
                                f"📖 {description}\n"
                                f"💸 Стоимость: {cost} {currency}\n"
                                f"💰 Остаток в казне: {new_treasury} {currency}\n"
                                f"⚡ Эффекты:\n{effects}\n"
                                f"🏦 Содержание: {maintenance} {currency}/квартал")
        else:
            await message.answer("❌ Неизвестное действие! Используйте /build для справки.")
    finally:
        conn.close()

@dp.message(Command("buildings"))
async def show_all_buildings(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT name, description, cost, effects, maintenance, requires FROM buildings')
        all_buildings = cursor.fetchall()
        
        if not all_buildings:
            await message.answer("🏗️ Зданий пока нет в базе данных.")
            return
        
        response = "🏗️ Все доступные здания:\n\n"
        
        for building in all_buildings:
            name, description, cost, effects, maintenance, requires = building
            response += f"🏛️ {name}\n"
            response += f"📖 {description}\n"
            response += f"💰 Стоимость: {cost}\n"
            response += f"⚡ Эффект: {effects}\n"
            response += f"🏦 Содержание: {maintenance}/квартал\n"
            if requires:
                response += f"🔧 Требует: {requires}\n"
            response += f"📝 Использование: /build построить {name}\n\n"
        
        await message.answer(response[:4000])
    finally:
        conn.close()

# Основная асинхронная функция
async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())