"""Меню паузы."""

import pygame

import settings
import ui
from controls import KEYS_PAUSE, key_pressed
from state_manager import State

PANEL = (310, 130, 340, 290)


class PauseState(State):
    """Пауза поверх забега."""

    def __init__(self, game):
        super().__init__(game)
        # Пока пауза наверху стека, забег не получает update и стоит
        actions = (
            ("Продолжить", game.states.pop),
            ("Управление", lambda: game.states.push("help")),
            ("В главное меню", lambda: game.states.change("main_menu")),
        )
        self.menu = ui.ButtonMenu(
            [
                ui.Button((350, 220 + index * 62, 260, 46), text, action)
                for index, (text, action) in enumerate(actions)
            ]
        )

    def handle_event(self, event):
        if key_pressed(event, KEYS_PAUSE):
            self.game.states.pop()
        else:
            self.menu.handle_event(event)

    def draw(self, surface):
        ui.draw_overlay(surface, settings.DARK, 150)
        ui.draw_panel(surface, pygame.Rect(PANEL), settings.ACCENT)
        ui.draw_title(surface, "ПАУЗА", 36, settings.WHITE, (480, 175))
        self.menu.draw(surface)
