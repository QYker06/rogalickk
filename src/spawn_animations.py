"""Уникальные анимации высадки персонажей."""

import math
import random

import pygame

import settings
import sprites
import ui
from particles import Debris, burst

FIRE = (settings.ORANGE, settings.GOLD, settings.RED)
SMOKE = (settings.GRAY, settings.PANEL_LIGHT)
DUST = (settings.SOIL, settings.GRASS_DARK, settings.CLOUD_SHADE)
PETALS = (settings.PINK, settings.WHITE, settings.PURPLE)
SPARKS = (settings.GOLD, settings.WHITE, settings.ACCENT)
UPWARD = (180, 360)
SHAKE_TIME = 0.45
FLASH_FADE = 600


# Помощник: 0 до начала отрезка, 1 после конца, между ними доля
def _progress(time, start, end):
    """Доля пройденного отрезка времени от 0 до 1."""
    return max(0.0, min(1.0, (time - start) / (end - start)))


# Линейная интерполяция: точка между start и end
def _lerp(start, end, share):
    return start + (end - start) * share


# Плавное торможение в конце движения
def _ease_out(share):
    return 1 - (1 - share) ** 3


# Родитель трёх анимаций: общие время, тряска, вспышка, подпись
class SpawnAnimation:
    """Базовый сценарий высадки: частицы, тряска, вспышка и подпись."""

    duration = 4.8
    banner_time = 3.6

    def __init__(self, data):
        self.data = data
        self.time = 0.0
        self.x = settings.PLAYER_START_X
        self.ground = settings.GROUND_Y
        self.hero = sprites.character_frames(data.key)["stand"]
        self.particles = pygame.sprite.Group()
        self.leftover = None
        self._events = set()
        self._shake = 0.0
        self._shake_power = 0
        self._flash = 0.0

    @property
    def finished(self):
        """Закончилась ли анимация."""
        return self.time >= self.duration

    def shake_offset(self):
        """Смещение экрана при тряске."""
        if self._shake <= 0:
            return 0, 0
        power = self._shake_power
        return random.randint(-power, power), random.randint(-power, power)

    def update(self, dt):
        """Продвигает сценарий."""
        self.time += dt
        self._shake = max(0.0, self._shake - dt)
        self._flash = max(0.0, self._flash - FLASH_FADE * dt)
        self.particles.update(dt)
        self.animate()

    def draw(self, surface):
        """Рисует сцену, эффекты и подпись."""
        self.draw_scene(surface)
        self.particles.draw(surface)
        if self._flash:
            ui.draw_overlay(surface, settings.WHITE, self._flash)
        if self.time >= self.banner_time:
            self._draw_banner(surface)

    def animate(self):
        """Логика конкретной анимации."""
        raise NotImplementedError

    def draw_scene(self, surface):
        """Рисунок конкретной анимации."""
        raise NotImplementedError

    def once(self, name, moment):
        """True только один раз, когда наступил указанный момент."""
        # Событие (взрыв, удар) должно случиться один раз, а не каждый кадр
        if self.time >= moment and name not in self._events:
            self._events.add(name)
            return True
        return False

    def impact(self, power, flash=0):
        """Запускает тряску и вспышку."""
        self._shake = SHAKE_TIME
        self._shake_power = power
        self._flash = flash

    def draw_hero(self, surface, x, bottom):
        """Рисует героя по центру нижней кромки."""
        surface.blit(self.hero, self.hero.get_rect(midbottom=(x, bottom)))

    def _draw_banner(self, surface):
        center = settings.SCREEN_WIDTH // 2
        title = f"{self.data.name.upper()} НА МЕСТЕ"
        ui.draw_title(surface, title, 44, self.data.color, (center, 140))
        ui.draw_title(
            surface, self.data.role, 20, settings.WHITE, (center, 184)
        )


# Числа ниже - расписание сцены в секундах
class CapsuleDrop(SpawnAnimation):
    """Орион: спасательная капсула падает с орбиты."""

    landing = 1.3
    hatch = 2.4
    jump_start = 2.6
    jump_end = 3.4
    offset = 100
    jump_height = 110

    def __init__(self, data):
        super().__init__(data)
        self.capsule = sprites.build_surface(sprites.CAPSULE, 5)
        self.opened = sprites.build_surface(sprites.CAPSULE_OPEN, 5)
        self.capsule_x = self.x - self.offset
        self.leftover = (
            self.opened,
            self.opened.get_rect(midbottom=(self.capsule_x, self.ground)),
        )

    def _capsule_position(self):
        # Квадрат доли даёт разгон при падении
        share = _progress(self.time, 0, self.landing) ** 2
        return (
            _lerp(self.capsule_x + 460, self.capsule_x, share),
            _lerp(-80, self.ground, share),
        )

    def animate(self):
        x, y = self._capsule_position()
        if self.time < self.landing:
            burst(
                self.particles,
                (x + 8, y - 70),
                4,
                FIRE,
                160,
                7,
                0.5,
                angles=(290, 340),
            )
        if self.once("landing", self.landing):
            burst(
                self.particles,
                (x, self.ground),
                70,
                DUST + FIRE,
                380,
                7,
                1.1,
                600,
                UPWARD,
            )
            self.impact(10, 220)
        if self.landing < self.time < self.hatch and random.random() < 0.4:
            burst(
                self.particles,
                (x, self.ground - 70),
                1,
                SMOKE,
                60,
                9,
                1.0,
                -60,
                UPWARD,
            )
        if self.once("hatch", self.hatch):
            door = pygame.Surface((26, 32), pygame.SRCALPHA)
            door.fill(settings.PIXEL_PALETTE["w"])
            self.particles.add(
                Debris(
                    (x, self.ground - 40), (-260, -420), door, 1.6, 900, 500
                )
            )
            burst(
                self.particles,
                (x, self.ground - 40),
                30,
                (settings.ACCENT, settings.WHITE),
                220,
                6,
                0.8,
            )
            self.impact(4)
        if self.once("hero_landing", self.jump_end):
            burst(
                self.particles,
                (self.x, self.ground),
                18,
                DUST,
                160,
                5,
                0.5,
                400,
                UPWARD,
            )

    def draw_scene(self, surface):
        if self.time < self.landing and int(self.time * 10) % 2 == 0:
            marker = pygame.Rect(0, 0, 90, 16)
            marker.center = (self.capsule_x, self.ground + 4)
            pygame.draw.ellipse(surface, settings.RED, marker, 3)
        image = self.opened if self.time >= self.hatch else self.capsule
        x, y = self._capsule_position()
        surface.blit(image, image.get_rect(midbottom=(x, y)))
        if self.time >= self.jump_start:
            share = _progress(self.time, self.jump_start, self.jump_end)
            # Синус от 0 до pi даёт дугу прыжка: вверх и вниз
            arc = math.sin(share * math.pi) * self.jump_height
            self.draw_hero(
                surface,
                _lerp(self.capsule_x, self.x, share),
                self.ground - arc,
            )


# Сцена Кайры: темнота, меч, лепестки, молния, сборка
class StormBlade(SpawnAnimation):
    """Кайра: меч с неба, молния и сборка из помех."""

    dark_end = 0.8
    sword_land = 1.2
    strike = 2.3
    assembled = 3.4
    darkness = 150
    petal_count = 28

    def __init__(self, data):
        super().__init__(data)
        self.sword = sprites.build_surface(sprites.SWORD, 6)
        self.sword_x = self.x + 64
        self._slices = [
            random.choice((-1, 1)) * random.uniform(120, 380)
            for _ in range(self.hero.get_height() // settings.PIXEL_SCALE)
        ]

    def animate(self):
        if self.once("sword", self.sword_land):
            burst(
                self.particles,
                (self.sword_x, self.ground),
                30,
                DUST,
                240,
                6,
                0.7,
                500,
                UPWARD,
            )
            self.impact(6)
        if self.once("strike", self.strike):
            burst(
                self.particles,
                (self.sword_x, self.ground - 90),
                60,
                SPARKS,
                420,
                5,
                0.8,
                300,
            )
            self.impact(11, 240)
        if self.once("take", self.assembled):
            burst(
                self.particles,
                (self.sword_x, self.ground - 55),
                70,
                PETALS,
                260,
                6,
                1.2,
                90,
            )

    def draw_scene(self, surface):
        fade_in = _progress(self.time, 0, self.dark_end)
        fade_out = 1 - _progress(self.time, self.strike, self.assembled)
        ui.draw_overlay(
            surface, settings.DARK, self.darkness * min(fade_in, fade_out)
        )
        if self.dark_end <= self.time < self.assembled:
            share = _progress(self.time, self.dark_end, self.sword_land) ** 2
            bottom = _lerp(-10, self.ground + 14, share)
            surface.blit(
                self.sword,
                self.sword.get_rect(midbottom=(self.sword_x, bottom)),
            )
        if self.sword_land <= self.time < self.assembled:
            self._draw_petals(surface)
        if self.strike - 0.1 <= self.time < self.strike + 0.35:
            self._draw_lightning(surface)
        if self.time >= self.assembled:
            self.draw_hero(surface, self.x, self.ground)
        elif self.time >= self.strike:
            self._draw_glitch(surface)

    def _draw_petals(self, surface):
        shrink = _progress(self.time, self.sword_land, self.assembled)
        radius = _lerp(150, 40, shrink)
        for index in range(self.petal_count):
            # tau = 2*pi: лепестки равномерно по кругу и вращаются со временем
            angle = self.time * 5 + index * math.tau / self.petal_count
            wave = radius * (1 + 0.25 * math.sin(index * 2.1))
            x = self.sword_x + math.cos(angle) * wave
            y = self.ground - 60 + math.sin(angle) * wave * 0.45
            surface.fill(PETALS[index % len(PETALS)], (x, y, 7, 5))

    def _draw_lightning(self, surface):
        top = self.ground - 100
        # Молния - ломаная линия со случайными изломами
        points = [(self.sword_x + 90, 0)]
        for step in range(1, 8):
            share = step / 8
            x = self.sword_x + 90 * (1 - share) + random.randint(-28, 28)
            points.append((x, top * share))
        points.append((self.sword_x, top))
        pygame.draw.lines(surface, settings.ACCENT, False, points, 10)
        pygame.draw.lines(surface, settings.WHITE, False, points, 4)

    def _draw_glitch(self, surface):
        share = _ease_out(_progress(self.time, self.strike, self.assembled))
        rect = self.hero.get_rect(midbottom=(self.x, self.ground))
        height = settings.PIXEL_SCALE
        for index, shift in enumerate(self._slices):
            # Берём горизонтальную полоску картинки героя
            area = pygame.Rect(0, index * height, rect.width, height)
            position = (rect.x + shift * (1 - share), rect.y + index * height)
            surface.blit(self.hero, position, area)


# Сцена Болта: дрон, ящик, взрыв досок, сборка по пикселям
class CargoDrone(SpawnAnimation):
    """Болт: грузовой дрон сбрасывает ящик с деталями."""

    arrive = 1.3
    touch = 1.8
    settle = 2.4
    open_time = 2.9
    assembled = 3.9
    duration = 5.1
    banner_time = 3.9
    hover_y = 150
    rope = 70

    def __init__(self, data):
        super().__init__(data)
        self.drone = sprites.build_surface(sprites.DRONE, 5)
        self.crate = sprites.build_surface(sprites.CRATE, 5)
        rect = self.hero.get_rect(midbottom=(self.x, self.ground))
        rows = sprites.character_rows(data.key, "stand")
        scale = settings.PIXEL_SCALE
        # Для каждого пикселя героя: куда прилететь, откуда начать и цвет
        self._pixels = [
            (
                (rect.x + x * scale, rect.y + y * scale),
                (
                    self.x + random.uniform(-260, 260),
                    self.ground - random.uniform(0, 280),
                ),
                color,
            )
            for x, y, color in sprites.iter_pixels(rows)
        ]

    def _drone_position(self):
        if self.time < self.arrive:
            share = _ease_out(_progress(self.time, 0, self.arrive))
            x = _lerp(-100, self.x, share)
        else:
            x = self.x + (self.time - self.arrive) ** 2 * 420
        climb = max(0.0, self.time - self.arrive) * 60
        return x, self.hover_y + math.sin(self.time * 9) * 5 - climb

    def _crate_position(self):
        hanging = self.hover_y + self.rope + self.crate.get_height()
        if self.time < self.arrive:
            x, y = self._drone_position()
            return x, y + self.rope + self.crate.get_height()
        if self.time < self.touch:
            share = _progress(self.time, self.arrive, self.touch) ** 2
            return self.x, _lerp(hanging, self.ground, share)
        share = _progress(self.time, self.touch, self.settle)
        # Затухающие подскоки ящика
        bounce = abs(math.sin(share * math.tau)) * 45 * (1 - share)
        jitter = 0
        if self.settle <= self.time:
            jitter = random.randint(-4, 4)
        return self.x + jitter, self.ground - bounce

    def animate(self):
        if self.once("touch", self.touch):
            burst(
                self.particles,
                (self.x, self.ground),
                30,
                DUST,
                220,
                6,
                0.6,
                500,
                UPWARD,
            )
            self.impact(7)
        if self.settle < self.time < self.open_time and random.random() < 0.5:
            burst(
                self.particles,
                (self.x, self.ground - 30),
                3,
                SPARKS,
                260,
                4,
                0.4,
                500,
            )
        if self.once("open", self.open_time):
            for _ in range(7):
                plank = pygame.Surface((38, 11), pygame.SRCALPHA)
                plank.fill(settings.PIXEL_PALETTE["Y"])
                velocity = (
                    random.uniform(-380, 380),
                    random.uniform(-520, -180),
                )
                self.particles.add(
                    Debris(
                        (self.x, self.ground - 30),
                        velocity,
                        plank,
                        1.5,
                        1000,
                        random.uniform(-600, 600),
                    )
                )
            self.impact(9, 190)
        if self.once("ready", self.assembled):
            burst(
                self.particles,
                (self.x, self.ground - 45),
                35,
                SPARKS,
                240,
                5,
                0.6,
            )

    def draw_scene(self, surface):
        drone_x, drone_y = self._drone_position()
        if self.time < self.open_time:
            crate_x, crate_y = self._crate_position()
            if self.time < self.arrive:
                pygame.draw.line(
                    surface,
                    settings.DARK,
                    (drone_x, drone_y),
                    (crate_x, crate_y - self.crate.get_height()),
                    3,
                )
            surface.blit(
                self.crate, self.crate.get_rect(midbottom=(crate_x, crate_y))
            )
        elif self.time < self.assembled:
            self._draw_assembly(surface)
        else:
            self.draw_hero(surface, self.x, self.ground)
        surface.blit(
            self.drone, self.drone.get_rect(center=(drone_x, drone_y))
        )

    def _draw_assembly(self, surface):
        share = _ease_out(_progress(self.time, self.open_time, self.assembled))
        size = settings.PIXEL_SCALE
        for target, start, color in self._pixels:
            x = _lerp(start[0], target[0], share)
            y = _lerp(start[1], target[1], share)
            surface.fill(color, (x, y, size, size))


# Словарь: ключ героя -> класс его анимации
ANIMATIONS = {"orion": CapsuleDrop, "kaira": StormBlade, "bolt": CargoDrone}


def create_spawn_animation(data):
    """Создаёт анимацию высадки для персонажа."""
    return ANIMATIONS[data.key](data)
