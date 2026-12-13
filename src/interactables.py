"""Объекты, которые включаются клавишей F: сундуки, обелиск и врата."""

import math

import pygame

import settings
from items import random_item, roll_rarity
from sprites import chest_images, obelisk_image

PORTAL_SIZE = (96, 132)
PORTAL_RINGS = 5


class Interactable(pygame.sprite.Sprite):
    """Общий шаблон: подсказка над объектом и действие по F."""

    def __init__(self, image, midbottom):
        super().__init__()
        self.image = image
        self.rect = image.get_rect(midbottom=midbottom)

    def active(self, world):
        """Можно ли сейчас нажать F."""
        return True

    def prompt(self, world):
        """Подсказка: текст и его цвет."""
        raise NotImplementedError

    def use(self, world):
        """Что происходит после нажатия F."""
        raise NotImplementedError


class Chest(Interactable):
    """Сундук: за золото даёт случайный предмет."""

    def __init__(self, data, midbottom):
        self.data = data  # вид сундука из settings
        self.closed_image, self.open_image = chest_images(data)
        super().__init__(self.closed_image, midbottom)
        self.opened = False

    def price(self, world):
        """Цена растёт со сложностью, у Болта скидка."""
        price = self.data.price * (
            1 + settings.CHEST_PRICE_PER_TIER * world.clock.tier
        )
        if world.player.data.key == "bolt":  # пассивка "Торгаш"
            price *= 1 - settings.BOLT_DISCOUNT
        return round(price)

    def active(self, world):
        return not self.opened

    def prompt(self, world):
        price = self.price(world)
        enough = world.player.gold >= price
        color = settings.GOLD if enough else settings.RED
        return f"F: {self.data.name} - {price} зол.", color

    def use(self, world):
        price = self.price(world)
        if world.player.gold < price:
            world.add_text(self.rect.midtop, "Мало золота", settings.RED)
            return
        world.player.gold -= price
        self.opened = True
        self.image = self.open_image
        # Сначала редкость по шансам сундука, потом предмет этой редкости
        item = random_item(roll_rarity(self.data.weights))
        world.give_item(item, self.rect.midtop)


class Obelisk(Interactable):
    """Обелиск разлома: после активации появляется босс."""

    def __init__(self, x):
        super().__init__(obelisk_image(False), (x, settings.GROUND_Y))
        self.activated = False

    def active(self, world):
        return not self.activated

    def prompt(self, world):
        return "F: активировать обелиск", settings.ACCENT

    def use(self, world):
        self.activated = True
        self.image = obelisk_image(True)
        world.summon_boss()


class Portal(Interactable):
    """Врата на следующий уровень. Кольца переливаются."""

    def __init__(self, midbottom):
        super().__init__(
            pygame.Surface(PORTAL_SIZE, pygame.SRCALPHA), midbottom
        )
        self.time = 0.0
        self._paint()

    def update(self, dt):
        """Перерисовывает кольца каждый кадр: получается анимация."""
        self.time += dt
        self._paint()

    def _paint(self):
        self.image.fill((0, 0, 0, 0))
        width, height = PORTAL_SIZE
        for ring in range(PORTAL_RINGS):
            # синус от времени заставляет кольца "дышать"
            pulse = math.sin(self.time * 4 + ring) * 4
            inset = ring * 9 + pulse
            rect = pygame.Rect(0, 0, width - inset * 2, height - inset * 2)
            rect.center = (width // 2, height // 2)
            color = settings.PURPLE if ring % 2 == 0 else settings.ACCENT
            pygame.draw.ellipse(self.image, color, rect, 4)

    def prompt(self, world):
        last = world.stage >= settings.STAGE_COUNT
        text = "F: последние врата" if last else "F: войти во врата"
        return text, settings.PURPLE

    def use(self, world):
        world.portal_entered = True
