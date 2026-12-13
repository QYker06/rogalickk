"""Главное меню."""

import settings
import ui
from background import SkyBackground
from level import draw_ground
from sprites import character_frames
from state_manager import State

DRIFT_SPEED = 25
HERO_SPOTS = (("orion", 150, 1), ("kaira", 780, 1), ("bolt", 870, 1))
BUTTON_LEFT = 340
BUTTON_SIZE = (280, 48)
BUTTON_TOP = 220
BUTTON_STEP = 64


class MainMenuState(State):
    """Стартовый экран с кнопками."""

    def __init__(self, game):
        super().__init__(game)
        self.background = SkyBackground()
        self.heroes = [
            (character_frames(key)["stand"], x) for key, x, _ in HERO_SPOTS
        ]
        self.camera = 0.0
        # Пары: текст кнопки и что она делает. lambda - короткая функция
        actions = (
            ("Играть", lambda: game.states.change("slot_select")),
            ("Управление", lambda: game.states.push("help")),
            ("Выход", game.quit),
        )
        # Создаём кнопки одну под другой
        self.menu = ui.ButtonMenu(
            [
                ui.Button(
                    (
                        BUTTON_LEFT,
                        BUTTON_TOP + index * BUTTON_STEP,
                        *BUTTON_SIZE,
                    ),
                    text,
                    action,
                )
                for index, (text, action) in enumerate(actions)
            ]
        )

    def handle_event(self, event):
        self.menu.handle_event(event)

    def update(self, dt):
        # Фон в меню медленно плывёт
        self.camera += DRIFT_SPEED * dt
        self.background.update(dt)

    def draw(self, surface):
        self.background.draw(surface, self.camera)
        draw_ground(surface)
        for image, x in self.heroes:
            surface.blit(
                image, image.get_rect(midbottom=(x, settings.GROUND_Y))
            )
        center = settings.SCREEN_WIDTH // 2
        ui.draw_title(
            surface, "НЕБЕСНЫЙ РАЗЛОМ", 56, settings.WHITE, (center, 100)
        )
        ui.draw_title(
            surface, "пиксельный рогалик", 20, settings.ACCENT, (center, 150)
        )
        self.menu.draw(surface)
        ui.draw_title(
            surface,
            f"Рекорд: {self.game.saves.best_score}",
            18,
            settings.GOLD,
            (center, 415),
        )
