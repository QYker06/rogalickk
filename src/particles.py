"""Частицы и разлетающиеся обломки."""

import math
import random

import pygame


# Маленький квадрат для искр, дыма и пыли
class Particle(pygame.sprite.Sprite):
    """Квадратная частица с ограниченным временем жизни."""

    def __init__(self, position, velocity, color, size, lifetime, gravity=0):
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=position)
        self.position = pygame.math.Vector2(position)
        self.velocity = pygame.math.Vector2(velocity)
        self.lifetime = lifetime
        self.gravity = gravity

    def update(self, dt):
        """Двигает частицу и удаляет по истечении жизни."""
        self.lifetime -= dt
        if self.lifetime <= 0:
            # kill удаляет спрайт из всех групп
            self.kill()
            return
        # Гравитация меняет скорость, скорость меняет позицию
        self.velocity.y += self.gravity * dt
        self.position += self.velocity * dt
        self.rect = self.image.get_rect(
            center=(round(self.position.x), round(self.position.y))
        )


class Debris(Particle):
    """Крупный вращающийся обломок."""

    def __init__(self, position, velocity, image, lifetime, gravity, spin):
        super().__init__(position, velocity, (0, 0, 0), 1, lifetime, gravity)
        self._original = image
        self.image = image
        self.angle = 0.0
        self.spin = spin

    def update(self, dt):
        """Вращает и двигает обломок."""
        self.angle += self.spin * dt
        self.image = pygame.transform.rotate(self._original, self.angle)
        super().update(dt)


def burst(
    group,
    position,
    count,
    colors,
    speed,
    size,
    lifetime,
    gravity=0,
    angles=(0, 360),
):
    """Выбрасывает пучок частиц в заданном секторе (в градусах)."""
    for _ in range(count):
        # Случайный угол; cos и sin превращают угол в направление
        angle = math.radians(random.uniform(*angles))
        power = random.uniform(speed * 0.3, speed)
        velocity = (math.cos(angle) * power, math.sin(angle) * power)
        group.add(
            Particle(
                position,
                velocity,
                random.choice(colors),
                size,
                random.uniform(lifetime * 0.5, lifetime),
                gravity,
            )
        )
