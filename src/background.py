"""Пиксельное небо с планетой, облаками и горами."""

import random

import pygame

import settings

# Фон рисуется маленьким и увеличивается в 4 раза: получаются крупные пиксели
PIXEL = 4
LOW_WIDTH = settings.SCREEN_WIDTH // PIXEL
LOW_HEIGHT = settings.SCREEN_HEIGHT // PIXEL
SKY_BANDS = 24
STAR_COUNT = 45
CLOUD_COUNT = 7
CLOUD_SPEED = (6, 18)
CLOUD_PARALLAX = 0.1
MOUNTAIN_PERIOD = 480
CLOUD_ALPHA = 170
SEED = 7
# Слои гор: (цвет, параллакс, высоты от и до, шаг вершин)
MOUNTAIN_LAYERS = (
    (settings.MOUNTAIN_FAR, 0.2, (58, 88), 30),
    (settings.MOUNTAIN_NEAR, 0.4, (78, 102), 20),
)


def _upscale(surface):
    width, height = surface.get_size()
    return pygame.transform.scale(surface, (width * PIXEL, height * PIXEL))


def _mix(first, second, share):
    return tuple(int(a + (b - a) * share) for a, b in zip(first, second))


class SkyBackground:
    """Фон с параллаксом."""

    def __init__(self, colors=settings.SKY_COLORS):
        # Свой генератор с постоянным SEED: небо каждый раз одинаковое
        generator = random.Random(SEED)
        # colors - три цвета неба, у каждого уровня свои
        self._sky = _upscale(self._build_sky(generator, colors))
        self._mountains = [
            (
                _upscale(
                    self._build_mountains(generator, color, heights, step)
                ),
                parallax,
            )
            for color, parallax, heights, step in MOUNTAIN_LAYERS
        ]
        self._cloud = _upscale(self._build_cloud())
        self._cloud.set_alpha(CLOUD_ALPHA)
        self._clouds = [
            [
                generator.uniform(0, settings.SCREEN_WIDTH),
                generator.uniform(30, 230),
                generator.uniform(*CLOUD_SPEED),
            ]
            for _ in range(CLOUD_COUNT)
        ]
        self._time = 0.0

    def update(self, dt):
        """Двигает облака."""
        # Копим время, от него зависит положение облаков
        self._time += dt

    def draw(self, surface, camera_x=0):
        """Рисует все слои фона."""
        surface.blit(self._sky, (0, 0))
        span = settings.SCREEN_WIDTH + self._cloud.get_width()
        for x, y, speed in self._clouds:
            # Параллакс: дальние объекты сдвигаются слабее камеры
            shift = x + self._time * speed - camera_x * CLOUD_PARALLAX
            # % возвращает облако слева, когда оно ушло за правый край
            position = (shift % span - self._cloud.get_width(), y)
            surface.blit(self._cloud, position)
        for image, parallax in self._mountains:
            # Горы повторяются по кругу, поэтому рисуем две копии
            offset = -(camera_x * parallax) % image.get_width()
            for start in (offset - image.get_width(), offset):
                surface.blit(image, (start, 0))

    @staticmethod
    def _build_sky(generator, colors):
        sky = pygame.Surface((LOW_WIDTH, LOW_HEIGHT))
        top, middle, bottom = colors
        band_height = LOW_HEIGHT // SKY_BANDS + 1
        for band in range(SKY_BANDS):
            # share идёт от 0 до 1 сверху вниз: так получается градиент
            share = band / (SKY_BANDS - 1)
            if share < 0.5:
                color = _mix(top, middle, share * 2)
            else:
                color = _mix(middle, bottom, share * 2 - 1)
            sky.fill(color, (0, band * band_height, LOW_WIDTH, band_height))
        for _ in range(STAR_COUNT):
            point = (
                generator.randrange(LOW_WIDTH),
                generator.randrange(LOW_HEIGHT // 3),
            )
            sky.fill(settings.STAR, (*point, 1, 1))
        pygame.draw.circle(sky, settings.PLANET_SHADE, (188, 38), 22)
        pygame.draw.circle(sky, settings.PLANET, (184, 34), 18)
        pygame.draw.ellipse(sky, settings.PLANET_RING, (152, 30, 66, 12), 1)
        return sky

    @staticmethod
    def _build_mountains(generator, color, heights, step):
        layer = pygame.Surface((MOUNTAIN_PERIOD, LOW_HEIGHT), pygame.SRCALPHA)
        first = generator.randint(*heights)
        points = [(0, first)]
        for x in range(step, MOUNTAIN_PERIOD, step):
            points.append((x, generator.randint(*heights)))
        points += [
            (MOUNTAIN_PERIOD, first),
            (MOUNTAIN_PERIOD, LOW_HEIGHT),
            (0, LOW_HEIGHT),
        ]
        # Горы - это многоугольник по случайным вершинам
        pygame.draw.polygon(layer, color, points)
        return layer

    @staticmethod
    def _build_cloud():
        cloud = pygame.Surface((40, 14), pygame.SRCALPHA)
        cloud.fill(settings.CLOUD_SHADE, (2, 9, 36, 4))
        cloud.fill(settings.CLOUD, (0, 7, 40, 4))
        cloud.fill(settings.CLOUD, (8, 3, 16, 5))
        cloud.fill(settings.CLOUD, (20, 5, 14, 3))
        cloud.fill(settings.CLOUD, (12, 1, 8, 3))
        return cloud
