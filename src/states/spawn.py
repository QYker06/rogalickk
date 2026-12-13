"""Показ анимации высадки."""

import pygame

import settings
import ui
from background import SkyBackground
from controls import KEYS_BACK, KEYS_CONFIRM, key_pressed
from level import Level
from spawn_animations import create_spawn_animation
from state_manager import State


class SpawnState(State):
    """Высадка героя, после которой начинается забег."""

    def __init__(self, game, slot, character):
        super().__init__(game)
        self.slot = slot
        self.character = character
        self.background = SkyBackground()
        self.level = Level()
        self.animation = create_spawn_animation(
            settings.CHARACTERS_BY_KEY[character]
        )
        # Сцену рисуем отдельно, чтобы потом сдвинуть целиком при тряске
        self._scene = pygame.Surface(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )

    def handle_event(self, event):
        if key_pressed(event, KEYS_CONFIRM + KEYS_BACK):
            self._start_run()

    def update(self, dt):
        self.background.update(dt)
        self.animation.update(dt)
        if self.animation.finished:
            self._start_run()

    def draw(self, surface):
        self.background.draw(self._scene)
        self.level.draw(self._scene)
        self.animation.draw(self._scene)
        surface.fill(settings.DARK)
        surface.blit(self._scene, self.animation.shake_offset())
        ui.draw_text(
            surface,
            "Пробел: пропустить",
            14,
            settings.WHITE,
            bottomright=(
                settings.SCREEN_WIDTH - 14,
                settings.SCREEN_HEIGHT - 12,
            ),
        )

    def _start_run(self):
        self.game.states.change(
            "gameplay",
            slot=self.slot,
            character=self.character,
            background=self.background,
            leftover=self.animation.leftover,
        )
