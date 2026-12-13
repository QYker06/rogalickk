"""Таймер забега и ступени сложности."""

import settings


class DifficultyClock:
    """Считает время и определяет текущую ступень сложности."""

    def __init__(self):
        self.elapsed = 0.0
        self.stage = 1  # номер уровня: время идёт дальше, а уровень растёт

    def update(self, dt):
        """Добавляет прошедшее время."""
        self.elapsed += dt

    # property позволяет писать clock.tier без скобок
    @property
    def tier(self):
        """Номер ступени, начиная с нуля."""
        # // деление нацело: каждые 300 секунд ступень растёт на 1
        step = int(self.elapsed // settings.DIFFICULTY_STEP_SECONDS)
        return min(step, len(settings.DIFFICULTY_TIERS) - 1)

    @property
    def name(self):
        """Название ступени."""
        return settings.DIFFICULTY_TIERS[self.tier][0]

    @property
    def color(self):
        """Цвет ступени."""
        return settings.DIFFICULTY_TIERS[self.tier][1]

    @property
    def progress(self):
        """Доля пути до следующей ступени."""
        if self.tier == len(settings.DIFFICULTY_TIERS) - 1:
            return 1.0
        step = settings.DIFFICULTY_STEP_SECONDS
        # % - сколько секунд прошло внутри текущей ступени
        return (self.elapsed % step) / step

    @property
    def health_multiplier(self):
        """Во сколько раз крепче враги: растёт со ступенью и уровнем."""
        tier_bonus = 1 + settings.HEALTH_PER_TIER * self.tier
        stage_bonus = 1 + settings.HEALTH_PER_STAGE * (self.stage - 1)
        return tier_bonus * stage_bonus

    @property
    def damage_multiplier(self):
        """Во сколько раз сильнее бьют враги."""
        return 1 + settings.DAMAGE_PER_TIER * self.tier

    @property
    def gold_multiplier(self):
        """Во сколько раз больше золота."""
        return 1 + settings.GOLD_PER_TIER * self.tier

    @property
    def spawn_interval(self):
        """Пауза между появлениями врагов в секундах."""
        interval = settings.SPAWN_INTERVAL
        interval *= settings.SPAWN_INTERVAL_FACTOR**self.tier
        return max(settings.SPAWN_INTERVAL_MIN, interval)

    @property
    def enemy_limit(self):
        """Сколько врагов может быть одновременно."""
        extra = settings.ENEMY_LIMIT_PER_TIER * self.tier
        return settings.ENEMY_LIMIT + extra


def format_time(seconds):
    """Переводит секунды в вид ММ:СС."""
    # divmod возвращает сразу минуты и остаток секунд
    minutes, rest = divmod(int(seconds), 60)
    return f"{minutes:02}:{rest:02}"
