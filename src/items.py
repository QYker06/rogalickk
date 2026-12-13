"""Предметы: случайный выбор и инвентарь с бонусами."""

import random

import settings


def roll_rarity(weights):
    """Выбирает редкость по весам, например (75, 22, 3)."""
    # choices учитывает веса: чем больше вес, тем выше шанс
    return random.choices(settings.RARITIES, weights=weights)[0]


def random_item(rarity):
    """Случайный предмет нужной редкости."""
    pool = [item for item in settings.ITEMS if item.rarity == rarity]
    return random.choice(pool)


class Inventory:
    """Хранит предметы героя и считает их бонусы.

    Предметы складываются: каждая копия усиливает эффект.
    """

    def __init__(self):
        self.counts = {}  # ключ предмета -> сколько штук

    def add(self, item):
        """Кладёт предмет в инвентарь."""
        self.counts[item.key] = self.count(item.key) + 1

    def remove(self, key):
        """Забирает одну штуку (например, сгоревшее перо феникса)."""
        self.counts[key] -= 1
        if self.counts[key] <= 0:
            del self.counts[key]

    def count(self, key):
        """Сколько штук предмета есть. get вернёт 0, если ни одной."""
        return self.counts.get(key, 0)

    def items(self):
        """Пары (предмет, количество) в порядке из settings.ITEMS."""
        return [
            (item, self.counts[item.key])
            for item in settings.ITEMS
            if item.key in self.counts
        ]

    # --- бонусы: каждое свойство считает эффект от всех копий ---

    @property
    def max_hp_bonus(self):
        return settings.ITEM_MAX_HP * self.count("energy_bar")

    @property
    def speed_multiplier(self):
        bonus = settings.ITEM_SPEED * self.count("gravicross")
        return 1 + min(bonus, settings.ITEM_SPEED_CAP)

    @property
    def attack_speed_multiplier(self):
        bonus = settings.ITEM_ATTACK_SPEED * self.count("adrenaline")
        return 1 + min(bonus, settings.ITEM_ATTACK_SPEED_CAP)

    @property
    def crit_chance(self):
        return min(1.0, settings.ITEM_CRIT * self.count("hunter_lens"))

    @property
    def regen(self):
        return settings.ITEM_REGEN * self.count("nanopatch")

    @property
    def extra_jumps(self):
        return self.count("spring_boots")

    @property
    def poison_chance(self):
        chance = settings.ITEM_POISON_CHANCE * self.count("reptile_gland")
        return min(1.0, chance)

    @property
    def tesla_damage(self):
        """Доля урона молнии; 0, если катушки нет."""
        count = self.count("tesla_coil")
        if count == 0:
            return 0.0
        return settings.TESLA_DAMAGE + settings.TESLA_DAMAGE_PER_ITEM * (
            count - 1
        )

    @property
    def gold_multiplier(self):
        return 1 + settings.ITEM_GOLD * self.count("gold_tooth")

    @property
    def suns(self):
        return self.count("pocket_sun")

    @property
    def echo_share(self):
        """Доля урона эха; 0, если затвора нет."""
        count = self.count("echo_shutter")
        if count == 0:
            return 0.0
        return settings.ECHO_DAMAGE + settings.ECHO_PER_ITEM * (count - 1)
