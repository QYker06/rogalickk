"""Враги: общий класс, рептилия и летающий скат."""

import math
import random

import pygame

import settings
from physics import Actor
from projectiles import Acid
from sprites import enemy_frames

FRAME_TIME = 0.18
FLASH_COLOR = (140, 140, 140)
HEALTH_BAR_HEIGHT = 5


class Enemy(Actor):
    """Базовый враг: здоровье, награда, урон и анимация."""

    sprite_key = ""  # каждый наследник указывает свою картинку
    coin_count = settings.COINS_PER_ENEMY  # на сколько монет делится золото
    boss = False

    def __init__(self, data, position, clock, elite):
        super().__init__(position, data.hitbox)
        # Элита получает усиливающие множители, обычный враг - единицу
        health = settings.ELITE_HEALTH if elite else 1
        power = settings.ELITE_DAMAGE if elite else 1
        reward = settings.ELITE_REWARD if elite else 1
        # чем дольше идёт забег, тем больше множители
        self.max_hp = data.hp * clock.health_multiplier * health
        self.hp = self.max_hp
        self.damage = data.damage * clock.damage_multiplier * power
        self.gold = round(data.gold * clock.gold_multiplier * reward)
        self.score = data.score * reward
        self.speed = data.speed
        self.elite = elite
        self.facing = 1
        self.flash = 0.0
        self.poison_left = 0.0  # яд от железы рептилии
        self.poison_damage = 0.0  # урон яда в секунду
        self._time = random.random()  # чтобы враги шагали не в такт
        self.frames = self.load_frames(elite)
        self.image = self.frames[1][0]
        self.sync_image()

    def load_frames(self, elite):
        """Кадры анимации. Босс заменяет этот метод своим."""
        return enemy_frames(self.sprite_key, elite)

    @property
    def damage_factor(self):
        """Множитель получаемого урона (у босса в фазе разлома больше 1)."""
        return 1

    def poison(self, damage_per_second, seconds):
        """Отравляет врага. Новый яд не слабее старого."""
        if self.poison_left > 0:
            damage_per_second = max(damage_per_second, self.poison_damage)
        self.poison_damage = damage_per_second
        self.poison_left = seconds

    def take_damage(self, amount):
        """Получает урон. Возвращает True, если враг погиб."""
        self.hp -= amount
        # max не обрывает долгое мигание-предупреждение перед атакой
        self.flash = max(self.flash, settings.HIT_FLASH)
        return self.hp <= 0

    def update(self, dt, world):
        """Кадр врага: решить, что делать, подвинуться, нарисоваться."""
        self._time += dt
        self.flash = max(0.0, self.flash - dt)
        if self.poison_left > 0:  # яд отнимает здоровье каждый кадр
            self.poison_left -= dt
            self.hp -= self.poison_damage * dt
            if self.hp <= 0:
                world.kill_enemy(self)
                return
        self.think(dt, world)
        self.move(dt, world.platforms)
        # Чередуем два кадра анимации
        frame = int(self._time / FRAME_TIME) % 2
        self.image = self.frames[self.facing][frame]
        self.sync_image()

    def think(self, dt, world):
        """Поведение. Обязательно переопределяется в наследнике."""
        raise NotImplementedError

    def move(self, dt, platforms):
        """Обычные враги ходят по земле и платформам."""
        self.move_and_fall(dt, platforms)

    def draw(self, surface, camera_x):
        """Рисует врага и полоску здоровья, если он ранен."""
        image = self.image
        if self.flash > 0:  # белая вспышка при попадании
            image = image.copy()
            image.fill(FLASH_COLOR, special_flags=pygame.BLEND_RGB_ADD)
        rect = self.rect.move(-camera_x, 0)
        surface.blit(image, rect)
        if self.hp < self.max_hp:
            bar = pygame.Rect(
                rect.x, rect.y - 9, rect.width, HEALTH_BAR_HEIGHT
            )
            pygame.draw.rect(surface, settings.DARK, bar)
            bar.width = max(0, int(rect.width * self.hp / self.max_hp))
            color = settings.GOLD if self.elite else settings.RED
            if self.poison_left > 0:
                color = settings.GREEN
            pygame.draw.rect(surface, color, bar)


class Reptile(Enemy):
    """Рептилия: подбегает, кусает и плюётся кислотой."""

    sprite_key = "reptile"

    def __init__(self, position, clock, elite=False):
        super().__init__(settings.REPTILE, position, clock, elite)
        self.bite_cooldown = 0.0
        self.windup = 0.0
        self.spit_cooldown = random.uniform(1.0, settings.SPIT_COOLDOWN)
        self.jump_cooldown = settings.REPTILE_JUMP_COOLDOWN

    def think(self, dt, world):
        player = world.player
        # Знак разницы координат показывает, с какой стороны игрок
        offset_x = player.position.x - self.position.x
        distance = abs(offset_x)
        self.facing = 1 if offset_x > 0 else -1
        self.bite_cooldown -= dt
        self.spit_cooldown -= dt
        self.jump_cooldown -= dt
        # Зона укуса: прямоугольник врага, расширенный в обе стороны
        reach = self.hitbox.inflate(settings.BITE_REACH * 2, 0)
        if self.windup > 0:  # идёт замах перед укусом
            self.velocity.x = 0
            self.windup -= dt
            if self.windup <= 0 and reach.colliderect(player.hitbox):
                player.take_damage(self.damage)
            return
        if reach.colliderect(player.hitbox):
            self.velocity.x = 0
            if self.bite_cooldown <= 0:
                self.windup = settings.BITE_WINDUP
                self.bite_cooldown = settings.BITE_COOLDOWN
            return
        self.velocity.x = self.facing * self.speed if distance > 8 else 0
        self._try_spit(world, distance)
        self._try_jump(player, distance)

    def _try_spit(self, world, distance):
        in_range = (
            settings.SPIT_MIN_RANGE <= distance <= settings.SPIT_MAX_RANGE
        )
        if in_range and self.spit_cooldown <= 0:
            damage = settings.SPIT_DAMAGE * world.clock.damage_multiplier
            if self.elite:
                damage *= settings.ELITE_DAMAGE
            world.enemy_shots.add(
                Acid(self.center, world.player.center, damage)
            )
            self.spit_cooldown = settings.SPIT_COOLDOWN

    def _try_jump(self, player, distance):
        player_above = player.position.y < self.position.y - 50
        close = distance < settings.REPTILE_JUMP_DISTANCE
        ready = self.on_ground and self.jump_cooldown <= 0
        if player_above and close and ready:
            self.velocity.y = -settings.REPTILE_JUMP_SPEED
            self.jump_cooldown = settings.REPTILE_JUMP_COOLDOWN


class Stingray(Enemy):
    """Летающий скат: парит над игроком и пикирует на него."""

    sprite_key = "stingray"
    gravity = 0  # не падает

    def __init__(self, position, clock, elite=False):
        super().__init__(settings.STINGRAY, position, clock, elite)
        self.mode = "hover"  # три режима: hover, warn, dive
        self.timer = settings.STINGRAY_DIVE_COOLDOWN
        self.has_hit = False

    def think(self, dt, world):
        self.timer -= dt
        if self.mode == "hover":
            self._hover(world.player)
        elif self.mode == "warn":
            self.velocity.update(0, 0)  # замер перед атакой
            if self.timer <= 0:
                self._start_dive(world.player)
        else:
            self._dive(world.player)

    def _hover(self, player):
        # Синус даёт плавное покачивание ската туда-сюда
        swing = math.sin(self._time * 1.7) * settings.STINGRAY_SWING
        target = pygame.math.Vector2(
            player.position.x + swing,
            player.position.y - settings.STINGRAY_HEIGHT,
        )
        offset = target - self.position
        if offset.length() > 4:
            # normalize делает длину вектора равной 1: остаётся направление
            self.velocity = offset.normalize() * self.speed
        else:
            self.velocity.update(0, 0)
        self.facing = 1 if player.position.x > self.position.x else -1
        near = abs(player.position.x - self.position.x)
        if self.timer <= 0 and near < settings.STINGRAY_DIVE_RANGE:
            self.mode = "warn"
            self.timer = settings.STINGRAY_WARNING
            self.flash = settings.STINGRAY_WARNING

    def _start_dive(self, player):
        offset = player.center - self.center
        if offset.length() == 0:  # нулевой вектор нельзя нормализовать
            offset = pygame.math.Vector2(0, 1)
        self.velocity = offset.normalize() * settings.STINGRAY_DIVE_SPEED
        self.mode = "dive"
        self.timer = settings.STINGRAY_DIVE_TIME
        self.has_hit = False

    def _dive(self, player):
        if not self.has_hit and self.hitbox.colliderect(player.hitbox):
            player.take_damage(self.damage)
            self.has_hit = True  # за одно пикирование бьёт один раз
        if self.timer <= 0:
            self.mode = "hover"
            self.timer = settings.STINGRAY_DIVE_COOLDOWN

    def move(self, dt, platforms):
        """Скат летит сквозь платформы, но не уходит под землю."""
        self.position += self.velocity * dt
        self.position.y = min(self.position.y, settings.GROUND_Y)
        self.keep_inside_world()
