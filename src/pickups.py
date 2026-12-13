"""Бонусы, выпадающие из врагов."""

import random

import settings
from physics import Actor
from sprites import COIN, MEDKIT, build_surface

COIN_SCALE = 3
TOSS_X = 130
TOSS_Y = (-420, -240)


class Pickup(Actor):
    """Бонус: подпрыгивает, падает и притягивается к игроку."""

    def __init__(self, position, image):
        super().__init__(position, image.get_size())
        self.image = image
        self.age = 0.0
        self.velocity.update(
            random.uniform(-TOSS_X, TOSS_X), random.uniform(*TOSS_Y)
        )
        self.sync_image()

    def update(self, dt, world):
        """Двигает бонус и проверяет, подобрал ли его игрок."""
        self.age += dt
        player = world.player
        # Вектор от бонуса к игроку
        offset = player.center - self.center
        distance = offset.length()
        # Магнит включается после короткой паузы и только вблизи
        pulled = (
            self.age > settings.MAGNET_DELAY
            and 0 < distance < settings.MAGNET_RADIUS
            and self.wanted(player)
        )
        if pulled:  # магнит: летим прямо к игроку
            step = min(distance, settings.MAGNET_SPEED * dt)
            self.position += offset.normalize() * step
        else:
            self.move_and_fall(dt, world.platforms)
            if self.on_ground:
                self.velocity.x = 0
        self.sync_image()
        if self.hitbox.colliderect(player.hitbox) and self.wanted(player):
            self.apply(world)
            self.kill()
        elif self.age > settings.PICKUP_LIFETIME:
            self.kill()

    def wanted(self, player):
        """Нужен ли бонус игроку прямо сейчас."""
        return not player.is_dead

    def apply(self, world):
        """Эффект бонуса. Переопределяется в наследниках."""
        raise NotImplementedError


class Coin(Pickup):
    """Монета."""

    def __init__(self, position, value):
        super().__init__(position, build_surface(COIN, COIN_SCALE))
        self.value = value

    def apply(self, world):
        world.player.gold += self.value


class Medkit(Pickup):
    """Аптечка: лежит, пока игроку не понадобится лечение."""

    def __init__(self, position):
        super().__init__(position, build_surface(MEDKIT))

    def wanted(self, player):
        # super() берёт проверку родителя и добавляет своё условие
        return super().wanted(player) and player.hp < player.max_hp

    def apply(self, world):
        world.player.heal(settings.MEDKIT_HEAL)
        world.add_text(
            world.player.center, f"+{settings.MEDKIT_HEAL} HP", settings.GREEN
        )
