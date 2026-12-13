"""Визуальные эффекты боя: цифры урона, взмах клинка, молния."""

import math
import random

import pygame

import settings
import ui

TEXT_TIME = 0.7
TEXT_SPEED = 60
ARC_STEPS = 12
INNER_SHARE = 0.6


class FloatingText(pygame.sprite.Sprite):
    """Надпись, которая всплывает вверх и исчезает."""

    def __init__(self, position, text, color, size=16):
        super().__init__()
        # Картинка этого спрайта - нарисованный текст
        self.image = ui.get_font(size, True).render(text, True, color)
        self.position = pygame.math.Vector2(position)
        self.rect = self.image.get_rect(center=position)
        self.time_left = TEXT_TIME

    def update(self, dt):
        """Поднимает надпись."""
        self.time_left -= dt
        self.position.y -= TEXT_SPEED * dt
        self.rect.center = (round(self.position.x), round(self.position.y))
        if self.time_left <= 0:
            self.kill()


class SlashEffect(pygame.sprite.Sprite):
    """Полумесяц от удара клинком."""

    def __init__(self, center, angle, radius):
        super().__init__()
        size = (radius * 2, radius * 2)
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        half = settings.SLASH_ARC / 2
        # Внешняя и внутренняя дуги вместе образуют полумесяц
        outer = self._arc(radius, angle - half, angle + half, radius)
        inner = self._arc(
            radius, angle + half, angle - half, radius * INNER_SHARE
        )
        pygame.draw.polygon(self.image, (*settings.PINK, 150), outer + inner)
        pygame.draw.lines(self.image, settings.WHITE, False, outer, 3)
        self.rect = self.image.get_rect(
            center=(round(center.x), round(center.y))
        )
        self.time_left = settings.SLASH_TIME

    def update(self, dt):
        """Держится долю секунды."""
        self.time_left -= dt
        if self.time_left <= 0:
            self.kill()

    @staticmethod
    def _arc(middle, start, end, radius):
        """Точки дуги по формуле круга: x = cos, y = sin."""
        points = []
        for step in range(ARC_STEPS + 1):
            angle = math.radians(start + (end - start) * step / ARC_STEPS)
            points.append(
                (
                    middle + math.cos(angle) * radius,
                    middle + math.sin(angle) * radius,
                )
            )
        return points


class LightningEffect(pygame.sprite.Sprite):
    """Ломаная молния катушки Теслы от одного врага к другому."""

    def __init__(self, start, end):
        super().__init__()
        margin = 12
        left = min(start.x, end.x) - margin
        top = min(start.y, end.y) - margin
        width = abs(end.x - start.x) + margin * 2
        height = abs(end.y - start.y) + margin * 2
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        # Точки делят путь на отрезки и чуть сдвигаются случайно: зигзаг
        points = []
        for step in range(ARC_STEPS // 2 + 1):
            share = step / (ARC_STEPS // 2)
            point = start.lerp(end, share)
            if 0 < step < ARC_STEPS // 2:
                point += (random.uniform(-9, 9), random.uniform(-9, 9))
            points.append((point.x - left, point.y - top))
        pygame.draw.lines(self.image, settings.ACCENT, False, points, 4)
        pygame.draw.lines(self.image, settings.WHITE, False, points, 2)
        self.rect = self.image.get_rect(topleft=(round(left), round(top)))
        self.time_left = settings.LIGHTNING_TIME

    def update(self, dt):
        """Молния гаснет за долю секунды."""
        self.time_left -= dt
        if self.time_left <= 0:
            self.kill()
