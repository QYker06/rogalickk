"""Элементы интерфейса: текст, панели и кнопки."""

from functools import cache

import pygame

import settings
from controls import KEYS_CONFIRM, KEYS_DOWN, KEYS_UP, key_pressed

BORDER = 2
SHADOW = 3
LINE_GAP = 3
LEFT_BUTTON = 1


# cache запоминает результат: каждый шрифт создаётся только один раз
@cache
def get_font(size, bold=False):
    """Возвращает шрифт из assets или системный с кириллицей."""
    if settings.FONT_PATH.exists():
        return pygame.font.Font(settings.FONT_PATH, size)
    return pygame.font.SysFont(settings.FONT_NAMES, size, bold=bold)


def draw_text(surface, text, size, color, bold=False, **position):
    """Рисует строку; позиция задаётся аргументами pygame.Rect."""
    # render превращает строку в картинку; True - сглаживание
    image = get_font(size, bold).render(text, True, color)
    # position - например center=(x, y) или topleft=(x, y)
    rect = image.get_rect(**position)
    surface.blit(image, rect)
    return rect


def draw_title(surface, text, size, color, center):
    """Крупный заголовок с тенью."""
    shadow = (center[0] + SHADOW, center[1] + SHADOW)
    draw_text(surface, text, size, settings.DARK, True, center=shadow)
    draw_text(surface, text, size, color, True, center=center)


def draw_wrapped(surface, text, size, color, topleft, width):
    """Рисует текст с переносом слов и возвращает нижнюю границу."""
    font = get_font(size)
    x, y = topleft
    line = ""
    # Добавляем слова по одному, пока строка помещается по ширине
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and font.size(candidate)[0] > width:
            draw_text(surface, line, size, color, topleft=(x, y))
            y += size + LINE_GAP
            line = word
        else:
            line = candidate
    draw_text(surface, line, size, color, topleft=(x, y))
    return y + size + LINE_GAP


def draw_panel(surface, rect, border=settings.PANEL_LIGHT):
    """Пиксельная панель с рамкой."""
    pygame.draw.rect(surface, settings.DARK, rect.inflate(6, 6))
    pygame.draw.rect(surface, settings.PANEL, rect)
    pygame.draw.rect(surface, border, rect, BORDER)


def draw_overlay(surface, color, alpha):
    """Полупрозрачная заливка всего экрана."""
    # SRCALPHA - поверхность с прозрачностью
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    overlay.fill((*color, max(0, min(255, int(alpha)))))
    surface.blit(overlay, (0, 0))


class Button:
    """Прямоугольная кнопка с действием."""

    def __init__(self, rect, text, action):
        self.rect = pygame.Rect(rect)
        self.text = text
        # action - функция, которая выполнится при нажатии
        self.action = action

    def draw(self, surface, selected):
        """Рисует кнопку."""
        border = settings.ACCENT if selected else settings.PANEL_LIGHT
        color = settings.WHITE if selected else settings.GRAY
        draw_panel(surface, self.rect, border)
        draw_text(surface, self.text, 20, color, True, center=self.rect.center)

    def clicked(self, event):
        """Нажали ли на кнопку мышью."""
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == LEFT_BUTTON
            # collidepoint: находится ли курсор внутри прямоугольника
            and self.rect.collidepoint(event.pos)
        )


class ButtonMenu:
    """Список кнопок с управлением мышью и клавиатурой."""

    def __init__(self, buttons):
        self.buttons = buttons
        self.selected = 0

    def handle_event(self, event):
        """Выбирает и нажимает кнопки."""
        if event.type == pygame.MOUSEMOTION:
            for index, button in enumerate(self.buttons):
                if button.rect.collidepoint(event.pos):
                    self.selected = index
        for button in self.buttons:
            if button.clicked(event):
                button.action()
                return
        if key_pressed(event, KEYS_UP):
            # % (остаток) переносит выбор с первой кнопки на последнюю
            self.selected = (self.selected - 1) % len(self.buttons)
        elif key_pressed(event, KEYS_DOWN):
            self.selected = (self.selected + 1) % len(self.buttons)
        elif key_pressed(event, KEYS_CONFIRM):
            self.buttons[self.selected].action()

    def draw(self, surface):
        """Рисует все кнопки."""
        for index, button in enumerate(self.buttons):
            button.draw(surface, index == self.selected)
