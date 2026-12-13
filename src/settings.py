"""Глобальные настройки и баланс игры."""

from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FONT_PATH = BASE_DIR / "assets" / "fonts" / "main.ttf"
SAVE_PATH = BASE_DIR / "saves" / "saves.json"

TITLE = "Небесный разлом"
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FPS = 60
MAX_FRAME_TIME = 0.05
FONT_NAMES = "consolas,menlo,dejavusansmono,couriernew,arial"

# Палитра интерфейса
WHITE = (240, 242, 250)
GRAY = (160, 164, 190)
DARK = (20, 18, 32)
PANEL = (32, 30, 54)
PANEL_LIGHT = (62, 58, 100)
ACCENT = (110, 220, 240)
GOLD = (250, 205, 70)
ORANGE = (240, 140, 50)
RED = (225, 70, 85)
CRIMSON = (255, 40, 60)
GREEN = (110, 205, 110)
PURPLE = (185, 110, 235)
PINK = (255, 150, 190)

# Палитра мира
SKY_COLORS = ((34, 28, 78), (110, 78, 150), (244, 156, 132))
STAR = (250, 240, 255)
PLANET = (255, 196, 160)
PLANET_SHADE = (214, 140, 148)
PLANET_RING = (255, 232, 200)
CLOUD = (255, 214, 218)
CLOUD_SHADE = (224, 168, 196)
MOUNTAIN_FAR = (108, 76, 134)
MOUNTAIN_NEAR = (74, 52, 104)
GRASS = (92, 184, 138)
GRASS_DARK = (58, 128, 112)
SOIL = (80, 56, 78)
SOIL_DARK = (58, 40, 62)

# Палитра пиксельных спрайтов: символ -> цвет
PIXEL_PALETTE = {
    "o": (24, 20, 36),
    "W": (232, 234, 244),
    "w": (168, 174, 198),
    "c": (70, 196, 228),
    "C": (206, 250, 255),
    "a": (242, 140, 52),
    "g": (132, 138, 160),
    "G": (74, 76, 96),
    "r": (220, 62, 78),
    "p": (156, 104, 212),
    "P": (92, 60, 138),
    "s": (240, 192, 154),
    "k": (48, 36, 58),
    "b": (170, 244, 255),
    "y": (250, 208, 72),
    "Y": (186, 132, 44),
    "m": (160, 170, 182),
    "n": (104, 190, 96),
    "N": (60, 122, 76),
}
PIXEL_SCALE = 4

# Физика
GRAVITY = 1700
MAX_FALL_SPEED = 900
JUMP_SPEED = 620
# Игрок
PLAYER_HITBOX = (36, 76)  # ширина и высота прямоугольника попаданий
PLAYER_SPRITE_HALF = 32  # половина ширины картинки героя
INVULNERABLE_TIME = 0.6  # секунды неуязвимости после удара
REGEN_PER_SECOND = 1.0  # здоровье восстанавливается само
DEATH_DELAY = 1.6  # пауза между гибелью и экраном Game Over
WALK_FRAME_TIME = 0.12

# Мир
WORLD_WIDTH = 3600
GROUND_Y = 440
PLAYER_START_X = 300
PLATFORM_HEIGHT = 18
# Платформы: (x, y верхней кромки, ширина)
PLATFORMS = (
    (520, 350, 170),
    (760, 265, 140),
    (1080, 340, 220),
    (1460, 355, 130),
    (1660, 270, 130),
    (1880, 190, 180),
    (2320, 345, 240),
    (2700, 260, 150),
    (3060, 340, 200),
)

# Сохранения, очки и сложность
SAVE_SLOT_COUNT = 3  # сколько слотов сохранения
SCORE_PER_SECOND = 1  # очки за каждую секунду забега
DIFFICULTY_STEP_SECONDS = 300
DIFFICULTY_TIERS = (
    ("Легко", GREEN),
    ("Нормально", GOLD),
    ("Сложно", ORANGE),
    ("Кошмар", RED),
    ("Безумие", PURPLE),
    ("Ад", CRIMSON),
)


@dataclass(frozen=True)
class CharacterData:
    """Характеристики и описание персонажа."""

    key: str
    name: str
    role: str
    color: tuple
    hp: int
    speed: int
    damage: int
    attack_rate: float
    passive: str
    skill_name: str
    skill_text: str
    skill_cooldown: int
    ultimate_name: str
    ultimate_text: str
    ultimate_cooldown: int


CHARACTERS = (
    CharacterData(
        key="orion",
        name="Орион",
        role="Астронавт-стрелок",
        color=ACCENT,
        hp=110,
        speed=260,
        damage=12,
        attack_rate=4.0,
        passive="Ритм: каждый 6-й выстрел бьёт вдвое.",
        skill_name="Рывок",
        skill_text="бросок вперёд с неуязвимостью",
        skill_cooldown=4,
        ultimate_name="Шквал",
        ultimate_text="30 выстрелов за 3 секунды",
        ultimate_cooldown=30,
    ),
    CharacterData(
        key="kaira",
        name="Кайра",
        role="Клинок бури",
        color=PINK,
        hp=140,
        speed=290,
        damage=30,
        attack_rate=1.8,
        passive="Кураж: убийства ускоряют атаку.",
        skill_name="Разрез бури",
        skill_text="рывок сквозь врагов",
        skill_cooldown=5,
        ultimate_name="Тысяча клинков",
        ultimate_text="серия ударов по всем рядом",
        ultimate_cooldown=35,
    ),
    CharacterData(
        key="bolt",
        name="Болт",
        role="Инженер",
        color=GOLD,
        hp=95,
        speed=230,
        damage=9,
        attack_rate=5.0,
        passive="Торгаш: сундуки дешевле на 15%.",
        skill_name="Турель",
        skill_text="ставит стреляющую турель",
        skill_cooldown=8,
        ultimate_name="Посылка с неба",
        ultimate_text="сбрасывает тяжёлую турель",
        ultimate_cooldown=40,
    ),
)
CHARACTERS_BY_KEY = {data.key: data for data in CHARACTERS}


# Орион: пистолеты, рывок и шквал
BULLET_SPEED = 900  # пикселей в секунду
BULLET_LIFETIME = 0.8  # через сколько секунд пуля исчезает
BULLET_SIZE = (14, 6)
ORION_CRIT_EVERY = 6  # каждый 6-й выстрел двойной
DASH_DISTANCE = 180
DASH_TIME = 0.18
DASH_PROTECTION = 0.25  # неуязвимость во время рывка
BARRAGE_SHOTS = 30
BARRAGE_TIME = 3.0
BARRAGE_SPREAD = 9  # разброс шквала в градусах

# Кайра: удар клинком, разрез и тысяча клинков
SLASH_RANGE = 105  # длина удара
SLASH_ARC = 150  # ширина удара в градусах
SLASH_CLOSE = 34  # вплотную задевает с любой стороны
SLASH_TIME = 0.14
RAGE_BONUS = 0.08  # +8% скорости атаки за заряд
RAGE_TIME = 4.0
RAGE_MAX_STACKS = 5
STORM_DASH_DISTANCE = 230
STORM_DASH_DAMAGE = 45
BLADES_HITS = 8
BLADES_DAMAGE = 25
BLADES_RADIUS = 260
BLADES_TIME = 1.5

# Болт: гвоздомёт и турели
NAIL_SPEED = 780
TURRET_LIFETIME = 12
TURRET_DAMAGE = 10
TURRET_FIRE_DELAY = 0.5
TURRET_RANGE = 430
TURRET_LIMIT = 2
HEAVY_LIFETIME = 10
HEAVY_DAMAGE = 20
HEAVY_FIRE_DELAY = 0.35
HEAVY_BLAST_DAMAGE = 150  # урон при приземлении
HEAVY_BLAST_RADIUS = 130


@dataclass(frozen=True)
class EnemyData:
    """Базовые характеристики врага."""

    hp: int
    speed: int
    damage: int
    gold: int
    score: int
    hitbox: tuple


REPTILE = EnemyData(
    hp=60, speed=90, damage=12, gold=7, score=10, hitbox=(52, 46)
)
STINGRAY = EnemyData(
    hp=40, speed=140, damage=14, gold=9, score=10, hitbox=(64, 30)
)

# Рептилия: укус, плевок и прыжок
BITE_REACH = 14
BITE_WINDUP = 0.35  # замах: игрок успевает отскочить
BITE_COOLDOWN = 1.2
SPIT_MIN_RANGE = 130
SPIT_MAX_RANGE = 380
SPIT_COOLDOWN = 3.5
SPIT_DAMAGE = 8
SPIT_SPEED = 340
ACID_GRAVITY = 500
ACID_SIZE = 12
POISON_PER_SECOND = 3
POISON_TIME = 3.0
REPTILE_JUMP_SPEED = 620
REPTILE_JUMP_COOLDOWN = 2.0
REPTILE_JUMP_DISTANCE = 180

# Скат: парит над игроком и пикирует
STINGRAY_HEIGHT = 170  # на сколько выше игрока он парит
STINGRAY_SWING = 120  # размах покачивания по горизонтали
STINGRAY_DIVE_RANGE = 260
STINGRAY_DIVE_COOLDOWN = 3.5
STINGRAY_WARNING = 0.55  # мигает перед пикированием
STINGRAY_DIVE_SPEED = 390
STINGRAY_DIVE_TIME = 0.8
STINGRAY_FIRST_TIME = 60  # появляется после первой минуты
STINGRAY_CHANCE = 0.35

# Элитные враги
ELITE_FIRST_TIER = 1  # появляются после 5 минут
ELITE_CHANCE = 0.15
ELITE_HEALTH = 2.5
ELITE_DAMAGE = 1.5
ELITE_REWARD = 3  # множитель золота и очков
ELITE_TINT = (255, 90, 90)  # приглушает зелёный и синий
ELITE_GLOW = (90, 0, 0)  # добавляет красного

# Появление врагов и рост сложности
SPAWN_FIRST_DELAY = 2.0
SPAWN_INTERVAL = 3.2
SPAWN_INTERVAL_FACTOR = 0.85  # каждая ступень ускоряет появление
SPAWN_INTERVAL_MIN = 1.5
SPAWN_DISTANCE = (540, 720)  # за краем экрана
SPAWN_SKY_Y = 110
ENEMY_LIMIT = 8
ENEMY_LIMIT_PER_TIER = 2
HEALTH_PER_TIER = 0.35
DAMAGE_PER_TIER = 0.20
GOLD_PER_TIER = 0.25
HIT_FLASH = 0.1

# Бонусы: монеты и аптечки
COINS_PER_ENEMY = 3
MEDKIT_CHANCE = 0.12
MEDKIT_HEAL = 25
MAGNET_RADIUS = 140  # бонус сам летит к игроку
MAGNET_SPEED = 560
MAGNET_DELAY = 0.35
PICKUP_LIFETIME = 25


# ===== Этап 3: уровни, сундуки, предметы, обелиск и босс =====


@dataclass(frozen=True)
class LevelData:
    """Один уровень: название, цвета неба и платформы."""

    name: str
    sky: tuple  # три цвета неба: верх, середина, низ
    platforms: tuple


LEVELS = (
    LevelData("Парящие луга", SKY_COLORS, PLATFORMS),
    LevelData(
        "Кислотные топи",
        ((18, 36, 50), (48, 98, 92), (168, 196, 118)),
        (
            (450, 360, 160),
            (700, 280, 120),
            (950, 200, 160),
            (1250, 340, 200),
            (1560, 255, 150),
            (1800, 350, 180),
            (2100, 270, 200),
            (2450, 190, 140),
            (2650, 340, 200),
        ),
    ),
    LevelData(
        "Грозовой пик",
        ((12, 10, 32), (58, 42, 108), (150, 108, 188)),
        (
            (500, 350, 140),
            (720, 270, 140),
            (940, 190, 140),
            (1200, 345, 260),
            (1550, 270, 120),
            (1750, 190, 120),
            (1950, 270, 120),
            (2200, 350, 200),
            (2500, 270, 160),
        ),
    ),
)
STAGE_COUNT = len(LEVELS)  # победа после последнего уровня
HEALTH_PER_STAGE = 0.25  # враги крепче на 25% с каждым уровнем
STAGE_SCORE = 1000  # очки за пройденный уровень

# Взаимодействие клавишей F
INTERACT_RANGE = (80, 100)  # насколько близко надо подойти: по x и по y

# Обелиск, врата и место для боя с боссом
OBELISK_X = 2950
PORTAL_OFFSET = -170  # врата открываются слева от обелиска
BOSS_SPAWN_OFFSET = 330  # босс падает справа от обелиска
BOSS_DROP_Y = -160


# Сундуки
@dataclass(frozen=True)
class ChestData:
    """Вид сундука: цена, шансы редкостей и цвета."""

    key: str
    name: str
    price: int
    weights: tuple  # шансы: обычный, необычный, легендарный
    body: str  # буква цвета корпуса из PIXEL_PALETTE
    trim: str  # буква цвета окантовки


RUSTY_CHEST = ChestData("rusty", "Ржавый сундук", 25, (75, 22, 3), "a", "Y")
FORTIFIED_CHEST = ChestData(
    "fortified", "Укреплённый сундук", 60, (0, 80, 20), "g", "G"
)
RELIC_CHEST = ChestData(
    "relic", "Реликтовый сундук", 150, (0, 0, 100), "p", "y"
)
CHEST_COUNT = (8, 10)  # сколько сундуков на уровне: от и до
RELIC_CHANCE = 0.08  # реликтовый сундук редкий
FORTIFIED_CHANCE = 0.30
CHEST_PRICE_PER_TIER = 0.35  # цена * (1 + 0.35 * ступень)
BOLT_DISCOUNT = 0.15  # пассивка Болта "Торгаш"
CHEST_ZONE = (650, 2700)  # где на земле могут стоять сундуки
CHEST_GROUND_STEP = 150
CHEST_SPACING = 130  # минимальное расстояние между сундуками
CHEST_SCALE = 3


# Предметы
RARITIES = ("common", "uncommon", "legendary")
RARITY_NAMES = {
    "common": "обычный",
    "uncommon": "необычный",
    "legendary": "легендарный",
}
RARITY_COLORS = {"common": WHITE, "uncommon": GREEN, "legendary": RED}


@dataclass(frozen=True)
class ItemData:
    """Описание предмета."""

    key: str
    name: str
    rarity: str
    icon: str  # две буквы для значка в интерфейсе
    text: str


ITEMS = (
    ItemData("energy_bar", "Энергобатончик", "common", "ЭБ",
             "+25 к максимуму HP"),
    ItemData("gravicross", "Гравикроссы", "common", "ГК",
             "+10% скорости бега"),
    ItemData("adrenaline", "Капсула адреналина", "common", "КА",
             "+12% скорости атаки"),
    ItemData("hunter_lens", "Линза охотника", "common", "ЛО",
             "+8% шанса крита"),
    ItemData("nanopatch", "Нанопластырь", "common", "НП",
             "+1.2 HP в секунду"),
    ItemData("spring_boots", "Пружинные ботинки", "uncommon", "ПБ",
             "+1 прыжок в воздухе"),
    ItemData("reptile_gland", "Железа рептилии", "uncommon", "ЖР",
             "+15% шанса отравить врага"),
    ItemData("tesla_coil", "Катушка Теслы", "uncommon", "КТ",
             "20% шанса молнии по 2 врагам"),
    ItemData("gold_tooth", "Золотой зуб", "uncommon", "ЗЗ",
             "+20% золота"),
    ItemData("pocket_sun", "Карманное солнце", "legendary", "КС",
             "шар на орбите жжёт врагов"),
    ItemData("phoenix_feather", "Перо феникса", "legendary", "ПФ",
             "одно воскрешение с 50% HP"),
    ItemData("echo_shutter", "Эхо-затвор", "legendary", "ЭЗ",
             "атака повторяется с 40% урона"),
)
ITEMS_BY_KEY = {item.key: item for item in ITEMS}

ITEM_MAX_HP = 25
ITEM_SPEED = 0.10
ITEM_SPEED_CAP = 0.60
ITEM_ATTACK_SPEED = 0.12
ITEM_ATTACK_SPEED_CAP = 1.50
ITEM_CRIT = 0.08
ITEM_REGEN = 1.2
ITEM_POISON_CHANCE = 0.15
ITEM_POISON_SHARE = 0.6  # яд наносит 60% урона удара
ITEM_POISON_TIME = 3.0
TESLA_CHANCE = 0.20
TESLA_TARGETS = 2
TESLA_DAMAGE = 0.60
TESLA_DAMAGE_PER_ITEM = 0.15
TESLA_RANGE = 320
LIGHTNING_TIME = 0.15
ITEM_GOLD = 0.20
SUN_DAMAGE = 0.8  # доля урона героя
SUN_ORBIT = 70  # радиус орбиты
SUN_SIZE = 10
SUN_SPEED = 200  # градусов в секунду
SUN_HIT_DELAY = 0.5  # один враг обжигается не чаще раза в полсекунды
PHOENIX_HEAL = 0.5
PHOENIX_PROTECTION = 2.0
ECHO_DAMAGE = 0.40
ECHO_PER_ITEM = 0.20
ECHO_DELAY = 0.15
NOTICE_TIME = 3.0  # сколько секунд висит сообщение посреди экрана


# Босс Небоглот
BOSS = EnemyData(
    hp=2000, speed=70, damage=20, gold=150, score=500, hitbox=(150, 90)
)
BOSS_NAME = "Небоглот"
BOSS_SCALE = 6
BOSS_COINS = 10
BOSS_SKY_SHARE = 0.60  # ниже 60% HP взлетает
BOSS_RIFT_SHARE = 0.25  # ниже 25% HP открывает ядро
BOSS_PHASE_NAMES = {"ground": "Земля", "sky": "Небо", "rift": "Разлом"}
BOSS_FIRST_ATTACK = 2.0
BOSS_ATTACK_DELAY = 2.6
BOSS_RIFT_DAMAGE_TAKEN = 1.5  # открытое ядро получает больше урона
BOSS_RIFT_SPEEDUP = 1.3  # и атакует на 30% быстрее
# Удар хвостом: волна по земле, её надо перепрыгнуть
TAIL_WINDUP = 0.7
SHOCKWAVE_SIZE = (34, 26)
SHOCKWAVE_SPEED = 430
SHOCKWAVE_DAMAGE = 18
SHOCKWAVE_TIME = 2.4
# Кислотный дождь: капли падают и оставляют лужи
RAIN_DROPS = 7
RAIN_SPREAD = 320
RAIN_DAMAGE = 8
RAIN_GRAVITY = 700
PUDDLE_SIZE = (70, 10)
PUDDLE_TIME = 5.0
# Небо: полёт, пикирование по тени и скаты
BOSS_HOVER_HEIGHT = 230
BOSS_FLY_SPEED = 220
DIVE_WARNING = 1.0
DIVE_SPEED = 950
DIVE_DAMAGE = 25
DIVE_REST = 0.7
BOSS_SUMMON = 2
BOSS_SUMMON_DELAY = 12
BOSS_STINGRAY_LIMIT = 4
# Разлом: кольцо кислотных шаров с брешью
RING_SHOTS = 18
RING_GAP = 3  # сколько шаров пропущено в бреши
RING_SPEED = 240
RING_DAMAGE = 10
ORB_SIZE = 14
