"""Турели инженера."""

import settings
from physics import Actor
from sprites import TURRET, build_surface


class Turret(Actor):
    """Стоит на месте и стреляет по ближайшему врагу."""

    # Атрибуты класса: HeavyTurret просто заменяет их своими
    damage = settings.TURRET_DAMAGE
    fire_delay = settings.TURRET_FIRE_DELAY
    lifetime = settings.TURRET_LIFETIME
    scale = 4

    def __init__(self, position):
        image = build_surface(TURRET, self.scale)
        super().__init__(position, image.get_size())
        self.image = image
        self.time_left = self.lifetime
        self.cooldown = 0.0
        self.sync_image()

    def update(self, dt, world):
        """Падает на опору, стреляет и со временем ломается."""
        self.time_left -= dt
        self.cooldown -= dt
        self.move_and_fall(dt, world.platforms)
        self.sync_image()
        if self.on_ground:
            self.on_landed(world)
            self._fire(world)
        if self.time_left <= 0:
            self.kill()

    def on_landed(self, world):
        """Обычная турель при приземлении ничего не делает."""

    def _fire(self, world):
        if self.cooldown > 0:
            return
        # Ищем цель; вернётся None, если рядом никого нет
        target = world.nearest_enemy(self.center, settings.TURRET_RANGE)
        if target:
            direction = (target.center - self.center).normalize()
            world.shoot(
                self.center,
                direction,
                self.damage,
                settings.NAIL_SPEED,
                settings.GOLD,
            )
            self.cooldown = self.fire_delay


class HeavyTurret(Turret):
    """Тяжёлая турель: падает с неба и взрывом бьёт всех вокруг."""

    damage = settings.HEAVY_DAMAGE
    fire_delay = settings.HEAVY_FIRE_DELAY
    lifetime = settings.HEAVY_LIFETIME
    scale = 6

    def __init__(self, position):
        super().__init__(position)
        self.exploded = False

    def on_landed(self, world):
        # Взрыв происходит только при первом приземлении
        if not self.exploded:
            self.exploded = True
            world.explode(
                self.center,
                settings.HEAVY_BLAST_RADIUS,
                settings.HEAVY_BLAST_DAMAGE,
            )
