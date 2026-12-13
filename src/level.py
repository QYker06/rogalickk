"""Земля и платформы уровня."""

import pygame

import settings

TILE = 32
GRASS_HEIGHT = 8
STONE = 8


def _draw_land(surface, rect):
    pygame.draw.rect(surface, settings.SOIL, rect)
    pygame.draw.rect(
        surface, settings.GRASS, (rect.x, rect.y, rect.width, GRASS_HEIGHT)
    )
    pygame.draw.rect(
        surface,
        settings.GRASS_DARK,
        (rect.x, rect.y + GRASS_HEIGHT, rect.width, GRASS_HEIGHT // 2),
    )


def draw_ground(surface, camera_x=0):
    """Рисует землю с камнями."""
    depth = settings.SCREEN_HEIGHT - settings.GROUND_Y
    ground = pygame.Rect(0, settings.GROUND_Y, settings.SCREEN_WIDTH, depth)
    _draw_land(surface, ground)
    # Номер первой видимой колонки камней
    first = int(camera_x // TILE)
    for column in range(first, first + settings.SCREEN_WIDTH // TILE + 2):
        x = column * TILE - camera_x
        scatter = (column * column * 7 + column * 13) % (depth - TILE * 2)
        y = settings.GROUND_Y + TILE + scatter
        pygame.draw.rect(surface, settings.SOIL_DARK, (x, y, STONE, STONE))


# Наследуемся от Sprite: у спрайта есть image и rect
class Platform(pygame.sprite.Sprite):
    """Летающая платформа, на которую можно запрыгнуть снизу."""

    def __init__(self, x, y, width):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, settings.PLATFORM_HEIGHT)
        self.image = pygame.Surface(self.rect.size)
        _draw_land(self.image, self.image.get_rect())


class Level:
    """Набор платформ и отрисовка земли."""

    def __init__(self, data=settings.LEVELS[0]):
        self.data = data  # LevelData: название, небо и платформы
        # Группа создаётся из списка платформ; * раскрывает его в аргументы
        self.platforms = pygame.sprite.Group(
            *[Platform(*spec) for spec in data.platforms]
        )

    def draw(self, surface, camera_x=0):
        """Рисует видимую часть уровня."""
        draw_ground(surface, camera_x)
        for platform in self.platforms:
            # Камера: сдвигаем всё влево на camera_x
            surface.blit(platform.image, platform.rect.move(-camera_x, 0))
