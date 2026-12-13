"""Алгоритм появления врагов."""

import random

import settings
from enemy import Reptile, Stingray


class Spawner:
    """Раз в несколько секунд добавляет врага за краем экрана."""

    def __init__(self):
        self.timer = settings.SPAWN_FIRST_DELAY

    def update(self, dt, world):
        """Отсчитывает паузу и создаёт врага, если лимит не достигнут."""
        # Обратный отсчёт до следующего врага
        self.timer -= dt
        if self.timer > 0:
            return
        self.timer = world.clock.spawn_interval
        if len(world.enemies) < world.clock.enemy_limit:
            world.enemies.add(self.create_enemy(world))

    def create_enemy(self, world):
        """Случайно выбирает вид врага, место и элитность."""
        clock = world.clock
        x = self.pick_x(world.player.position.x)
        # Элита: только с нужной ступени сложности и по случайному шансу
        elite = (
            clock.tier >= settings.ELITE_FIRST_TIER
            and random.random() < settings.ELITE_CHANCE
        )
        flying = (
            clock.elapsed >= settings.STINGRAY_FIRST_TIME
            and random.random() < settings.STINGRAY_CHANCE
        )
        if flying:
            return Stingray((x, settings.SPAWN_SKY_Y), clock, elite)
        return Reptile((x, settings.GROUND_Y), clock, elite)

    @staticmethod
    def pick_x(player_x):
        """Место появления: слева или справа от игрока, но в мире."""
        # Расстояние больше половины экрана: враг не появится перед носом
        distance = random.uniform(*settings.SPAWN_DISTANCE)
        side = random.choice((-1, 1))
        x = player_x + side * distance
        if not 0 < x < settings.WORLD_WIDTH:
            x = player_x - side * distance  # пробуем с другой стороны
        return x
