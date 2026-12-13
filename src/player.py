"""Персонаж игрока."""

import pygame

import settings
from physics import Actor
from sprites import character_frames

WALK_CYCLE = ("stride", "stand", "close", "stand")  # порядок кадров шага
BLINK_SPEED = 20


class Player(Actor):
    """Управляемый герой. Наследует физику от Actor."""

    def __init__(self, data, x, inventory):
        super().__init__((x, settings.GROUND_Y), settings.PLAYER_HITBOX)
        self.data = data  # характеристики из settings.CHARACTERS
        self.inventory = inventory  # предметы меняют характеристики
        self.air_jumps = 0  # сколько прыжков в воздухе осталось
        # Дробное здоровье нужно для плавного яда и восстановления
        self.hp = float(data.hp)
        self.gold = 0
        self.facing = 1  # 1 - смотрит вправо, -1 - влево
        self.move_direction = 0
        self.on_ground = True
        self.edge_margin = settings.PLAYER_SPRITE_HALF
        self.invulnerable = 0.0  # сколько секунд ещё нельзя ранить
        self.poison_time = 0.0
        self.dash_time = 0.0
        self.dash_speed = 0.0
        self._walk_time = 0.0
        right = character_frames(data.key)
        # кадры для взгляда влево получаем отражением кадров вправо
        left = {
            pose: pygame.transform.flip(image, True, False)
            for pose, image in right.items()
        }
        self._frames = {1: right, -1: left}
        self.image = right["stand"]
        self.sync_image()

    @property
    def is_dead(self):
        """Закончилось ли здоровье."""
        return self.hp <= 0

    @property
    def max_hp(self):
        """Максимум здоровья с учётом энергобатончиков."""
        return self.data.hp + self.inventory.max_hp_bonus

    @property
    def speed(self):
        """Скорость бега с учётом гравикроссов."""
        return self.data.speed * self.inventory.speed_multiplier

    @property
    def visible(self):
        """Во время неуязвимости герой мигает."""
        return int(self.invulnerable * BLINK_SPEED) % 2 == 0

    def move(self, direction):
        """Задаёт направление ходьбы: -1, 0 или 1."""
        self.move_direction = direction
        self.velocity.x = direction * self.speed
        if direction:
            self.facing = direction

    def jump(self):
        """Прыгает с опоры или в воздухе, если есть пружинные ботинки."""
        if not self.on_ground:
            if self.air_jumps <= 0:
                return
            self.air_jumps -= 1
        self.velocity.y = -settings.JUMP_SPEED  # минус - это вверх
        self.on_ground = False

    def start_dash(self, distance, protection):
        """Начинает рывок в сторону движения или взгляда."""
        direction = self.move_direction or self.facing
        self.facing = direction
        self.dash_time = settings.DASH_TIME
        # Скорость = расстояние / время
        self.dash_speed = direction * distance / settings.DASH_TIME
        self.protect(protection)

    def protect(self, seconds):
        """Даёт неуязвимость, не укорачивая уже действующую."""
        self.invulnerable = max(self.invulnerable, seconds)

    def take_damage(self, amount):
        """Наносит урон. Возвращает True, если удар прошёл."""
        if self.invulnerable > 0 or self.is_dead:
            return False
        self.hp = max(0.0, self.hp - amount)
        self.protect(settings.INVULNERABLE_TIME)
        return True

    def poison(self):
        """Отравляет кислотой на несколько секунд."""
        self.poison_time = settings.POISON_TIME

    def heal(self, amount):
        """Лечит, но не выше максимума."""
        self.hp = min(float(self.max_hp), self.hp + amount)

    def revive(self):
        """Перо феникса: возвращает к жизни с половиной здоровья."""
        self.hp = self.max_hp * settings.PHOENIX_HEAL
        self.poison_time = 0.0
        self.protect(settings.PHOENIX_PROTECTION)

    def update(self, dt, platforms):
        """Один кадр жизни героя."""
        self._update_health(dt)
        if self.dash_time > 0:  # рывок: летим по прямой
            self.dash_time -= dt
            self.velocity.x = self.dash_speed
            self.velocity.y = 0
        self.move_and_fall(dt, platforms)
        if self.on_ground:  # на земле прыжки в воздухе восстанавливаются
            self.air_jumps = self.inventory.extra_jumps
        self._animate(dt)

    def _update_health(self, dt):
        self.invulnerable = max(0.0, self.invulnerable - dt)
        if self.poison_time > 0:
            self.poison_time -= dt
            self.hp = max(0.0, self.hp - settings.POISON_PER_SECOND * dt)
        if not self.is_dead:
            regen = settings.REGEN_PER_SECOND + self.inventory.regen
            self.heal(regen * dt)

    def _animate(self, dt):
        if not self.on_ground:
            pose = "stride"
        elif self.velocity.x:
            self._walk_time += dt
            step = int(self._walk_time / settings.WALK_FRAME_TIME)
            pose = WALK_CYCLE[step % len(WALK_CYCLE)]  # % зацикливает
        else:
            pose = "stand"
        self.image = self._frames[self.facing][pose]
        self.sync_image()
