"""Экран итогов забега: поражение или победа."""

import pygame

import settings
import ui
from background import SkyBackground
from difficulty import format_time
from state_manager import State

PANEL = (260, 40, 440, 460)
INPUT_DELAY = 0.8  # чтобы случайный прыжок не нажал кнопку


class GameOverState(State):
    """Итоги и перезапуск без перезапуска программы."""

    def __init__(
        self,
        game,
        slot,
        character,
        score,
        seconds,
        kills,
        gold,
        new_record,
        victory=False,
        stage=1,
    ):
        super().__init__(game)
        self.background = SkyBackground()
        self.wait = INPUT_DELAY
        self.new_record = new_record
        # Победа и поражение отличаются заголовком и цветом
        if victory:
            self.title, self.color = "ПОБЕДА!", settings.GREEN
        else:
            self.title, self.color = "ЗАБЕГ ОКОНЧЕН", settings.RED
        record = game.saves.slots[slot].high_score
        self.lines = (
            (f"Очки: {score}", settings.WHITE),
            (f"Уровень: {stage}/{settings.STAGE_COUNT}", settings.ACCENT),
            (f"Рекорд слота: {record}", settings.GOLD),
            (f"Время: {format_time(seconds)}", settings.WHITE),
            (f"Врагов побеждено: {kills}", settings.WHITE),
            (f"Золото: {gold}", settings.GOLD),
        )
        # lambda откладывает действие до нажатия кнопки
        actions = (
            (
                "Заново",
                lambda: game.states.change(
                    "spawn", slot=slot, character=character
                ),
            ),
            (
                "Выбрать героя",
                lambda: game.states.change("character_select", slot=slot),
            ),
            ("Главное меню", lambda: game.states.change("main_menu")),
        )
        self.menu = ui.ButtonMenu(
            [
                ui.Button((340, 330 + index * 54, 280, 42), text, action)
                for index, (text, action) in enumerate(actions)
            ]
        )

    def handle_event(self, event):
        # Кнопки начинают работать не сразу
        if self.wait <= 0:
            self.menu.handle_event(event)

    def update(self, dt):
        self.wait -= dt
        self.background.update(dt)

    def draw(self, surface):
        self.background.draw(surface)
        ui.draw_overlay(surface, settings.DARK, 120)
        ui.draw_panel(surface, pygame.Rect(PANEL), self.color)
        ui.draw_title(surface, self.title, 34, self.color, (480, 82))
        if self.new_record:
            ui.draw_title(
                surface, "Новый рекорд!", 20, settings.GREEN, (480, 124)
            )
        for row, (text, color) in enumerate(self.lines):
            ui.draw_text(
                surface, text, 19, color, center=(480, 156 + row * 28)
            )
        self.menu.draw(surface)
