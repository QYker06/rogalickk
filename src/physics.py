"""Общая физика для всех, кто ходит и падает."""

import pygame

import settings


class Actor(pygame.sprite.Sprite):
    """Родительский класс: позиция, скорость, гравитация и столкновения.

    От него наследуются игрок, враги, турели и бонусы.
    position - это точка между ступнями (середина нижней стороны).
    """

    gravity = settings.GRAVITY  # летающие классы заменяют это значение

    def __init__(self, position, hitbox_size):
        super().__init__()  # запускаем конструктор pygame.sprite.Sprite
        self.position = pygame.math.Vector2(position)  # где стоит
        self.velocity = pygame.math.Vector2(0, 0)  # куда и как быстро
        self.hitbox_size = hitbox_size
        self.edge_margin = hitbox_size[0] / 2  # отступ от краёв мира
        self.on_ground = False

    @property
    def hitbox(self):
        """Прямоугольник, по которому считаются столкновения."""
        rect = pygame.Rect((0, 0), self.hitbox_size)
        rect.midbottom = (round(self.position.x), round(self.position.y))
        return rect

    @property
    def center(self):
        """Центр тела: сюда целятся и отсюда стреляют."""
        height = self.hitbox_size[1]
        return pygame.math.Vector2(
            self.position.x, self.position.y - height / 2
        )

    def move_and_fall(self, dt, platforms):
        """Применяет гравитацию, двигает объект и ставит его на опору.

        dt - время кадра в секундах. Умножаем на него, чтобы скорость
        игры не зависела от количества кадров в секунду.
        """
        previous_y = self.position.y
        self.velocity.y += self.gravity * dt  # гравитация тянет вниз
        self.velocity.y = min(self.velocity.y, settings.MAX_FALL_SPEED)
        self.position += self.velocity * dt  # путь = скорость * время
        self.keep_inside_world()
        self.on_ground = False
        if self.velocity.y >= 0:  # опоры проверяем только при падении
            floor = self.find_floor(previous_y, platforms)
            if self.position.y >= floor:
                self.position.y = floor
                self.velocity.y = 0
                self.on_ground = True

    def keep_inside_world(self):
        """Не выпускает объект за левый и правый край уровня."""
        right_edge = settings.WORLD_WIDTH - self.edge_margin
        self.position.x = max(
            self.edge_margin, min(self.position.x, right_edge)
        )

    def find_floor(self, previous_y, platforms):
        """Возвращает высоту опоры под объектом."""
        floor = settings.GROUND_Y  # по умолчанию это земля
        half = self.hitbox_size[0] / 2
        for platform in platforms:
            rect = platform.rect
            overlaps = (
                rect.left < self.position.x + half
                and rect.right > self.position.x - half
            )
            # платформа считается, только если в прошлом кадре были выше неё
            if overlaps and previous_y <= rect.top <= self.position.y:
                floor = min(floor, rect.top)
        return floor

    def sync_image(self):
        """Ставит картинку туда, где находится объект."""
        self.rect = self.image.get_rect(
            midbottom=(round(self.position.x), round(self.position.y))
        )
