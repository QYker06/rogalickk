"""Экран с управлением и правилами."""

import pygame

import settings
import ui
from controls import KEYS_BACK, key_pressed
from state_manager import State

PANEL = (130, 45, 700, 450)
# Таблица управления: клавиша и действие
LINES = (
    ("A / D, стрелки", "движение"),
    ("Пробел / W", "прыжок"),
    ("ЛКМ", "атака"),
    ("E", "способность"),
    ("R", "ультимейт"),
    ("F", "сундук, обелиск, врата"),
    ("Esc / P", "пауза"),
    ("F11", "полный экран"),
)
GOAL = (
    "Бей тварей, копи золото, открывай сундуки, найди обелиск и "
    "победи Небоглота. Каждые 5 минут мир становится опаснее."
)


class HelpState(State):
    """Справка поверх меню или паузы."""

    def __init__(self, game):
        super().__init__(game)
        self.menu = ui.ButtonMenu(
            [ui.Button((380, 430, 200, 44), "Назад", game.states.pop)]
        )

    def handle_event(self, event):
        if key_pressed(event, KEYS_BACK):
            self.game.states.pop()
        else:
            self.menu.handle_event(event)

    def draw(self, surface):
        ui.draw_overlay(surface, settings.DARK, 170)
        ui.draw_panel(surface, pygame.Rect(PANEL), settings.ACCENT)
        ui.draw_title(surface, "Управление", 30, settings.WHITE, (480, 82))
        for index, (key, action) in enumerate(LINES):
            y = 118 + index * 28
            ui.draw_text(
                surface, key, 17, settings.GOLD, True, topleft=(200, y)
            )
            ui.draw_text(surface, action, 17, settings.WHITE, topleft=(450, y))
        ui.draw_wrapped(surface, GOAL, 16, settings.GRAY, (170, 358), 620)
        self.menu.draw(surface)
