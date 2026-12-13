"""Летящие снаряды и опасные лужи: пули, кислота, атаки босса."""

import math

import pygame

import settings


class Projectile(pygame.sprite.Sprite):
    """Базовый снаряд: летит и исчезает через некоторое время."""

    poisons = False  # отравляет ли при попадании
    cuttable = True  # можно ли сбить ударом клинка

    def __init__(self, position, velocity, damage, image, lifetime, gravity):
        super().__init__()
        self.position = pygame.math.Vector2(position)
        self.velocity = pygame.math.Vector2(velocity)
        self.damage = damage
        self.image = image
        self.lifetime = lifetime
        self.gravity = gravity
        self.rect = image.get_rect(center=position)

    def update(self, dt):
        """Двигает снаряд и удаляет ненужный."""
        self.lifetime -= dt
        self.velocity.y += self.gravity * dt
        self.position += self.velocity * dt
        self.rect.center = (round(self.position.x), round(self.position.y))
        if self.lifetime <= 0 or self.position.y > settings.GROUND_Y:
            self.kill()  # убирает спрайт из всех групп


class Bullet(Projectile):
    """Пуля игрока или турели. Летит по прямой."""

    def __init__(self, position, direction, damage, speed, color, critical):
        size = settings.BULLET_SIZE
        if critical:
            size = (size[0] * 2, size[1] * 2)
        image = pygame.Surface(size, pygame.SRCALPHA)
        image.fill(color)
        # поворачиваем картинку по направлению полёта
        angle = -math.degrees(math.atan2(direction.y, direction.x))
        image = pygame.transform.rotate(image, angle)
        super().__init__(
            position,
            direction * speed,
            damage,
            image,
            settings.BULLET_LIFETIME,
            0,
        )
        self.critical = critical


class Acid(Projectile):
    """Плевок кислотой. Летит по дуге и отравляет."""

    poisons = True

    lifetime_limit = 3.0

    def __init__(self, position, target, damage):
        size = settings.ACID_SIZE
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(
            image, settings.GREEN, (size // 2, size // 2), size // 2
        )
        offset = target - position
        flight = max(0.3, offset.length() / settings.SPIT_SPEED)
        # формула броска под действием гравитации: попадаем в точку target
        velocity = pygame.math.Vector2(
            offset.x / flight,
            offset.y / flight - settings.ACID_GRAVITY * flight / 2,
        )
        super().__init__(
            position,
            velocity,
            damage,
            image,
            self.lifetime_limit,
            settings.ACID_GRAVITY,
        )


def _acid_ball(size, color):
    """Круглая капля кислоты с тёмным краем."""
    image = pygame.Surface((size, size), pygame.SRCALPHA)
    radius = size // 2
    pygame.draw.circle(image, settings.GRASS_DARK, (radius, radius), radius)
    pygame.draw.circle(image, color, (radius, radius), radius - 2)
    return image


class AcidOrb(Projectile):
    """Кислотный шар из кольца босса. Летит по прямой."""

    poisons = True

    def __init__(self, position, direction, damage):
        super().__init__(
            position,
            direction * settings.RING_SPEED,
            damage,
            _acid_ball(settings.ORB_SIZE, settings.PURPLE),
            3.0,
            0,
        )


class AcidDrop(Projectile):
    """Капля кислотного дождя: падает с неба и оставляет лужу."""

    poisons = True

    def __init__(self, x, y, damage, puddles):
        super().__init__(
            (x, y),
            (0, 0),
            damage,
            _acid_ball(settings.ACID_SIZE, settings.GREEN),
            4.0,
            settings.RAIN_GRAVITY,
        )
        self.puddles = puddles  # группа, куда добавить лужу

    def update(self, dt):
        super().update(dt)
        # Родитель удаляет каплю у земли, а мы на этом месте делаем лужу
        if self.position.y > settings.GROUND_Y:
            self.puddles.add(Puddle(self.position.x))


class Shockwave(Projectile):
    """Волна от удара хвостом. Бежит по земле, её надо перепрыгнуть."""

    cuttable = False

    def __init__(self, x, direction, damage):
        width, height = settings.SHOCKWAVE_SIZE
        image = pygame.Surface((width, height), pygame.SRCALPHA)
        # Треугольный гребень волны, наклонённый по ходу движения
        tip = width - 4 if direction > 0 else 4
        points = [(0, height), (tip, 0), (width, height)]
        pygame.draw.polygon(image, settings.SOIL, points)
        pygame.draw.lines(image, settings.GRASS, False, points, 3)
        super().__init__(
            (x, settings.GROUND_Y - height / 2),
            (direction * settings.SHOCKWAVE_SPEED, 0),
            damage,
            image,
            settings.SHOCKWAVE_TIME,
            0,
        )


class Puddle(pygame.sprite.Sprite):
    """Кислотная лужа: отравляет, пока в ней стоишь."""

    def __init__(self, x):
        super().__init__()
        self.image = pygame.Surface(settings.PUDDLE_SIZE, pygame.SRCALPHA)
        pygame.draw.ellipse(
            self.image, (*settings.GREEN, 170), self.image.get_rect()
        )
        self.rect = self.image.get_rect(
            midbottom=(round(x), settings.GROUND_Y + 4)
        )
        self.time_left = settings.PUDDLE_TIME

    def update(self, dt):
        """Лужа со временем высыхает."""
        self.time_left -= dt
        if self.time_left <= 0:
            self.kill()
