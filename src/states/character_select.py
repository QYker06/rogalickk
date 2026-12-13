"""Выбор персонажа перед забегом."""

import pygame

import settings
import ui
from background import SkyBackground
from controls import (
    KEYS_BACK,
    KEYS_CONFIRM,
    KEYS_LEFT,
    KEYS_RIGHT,
    key_pressed,
)
from sprites import character_frames
from state_manager import State

CARD_LEFT = 40
CARD_STEP = 300
CARD_TOP = 76
CARD_SIZE = (280, 172)
DETAILS = (40, 262, 880, 202)
PORTRAIT_SCALE = 6
ANIMATION_STEP = 0.18
POSES = ("stride", "stand", "close", "stand")
TEXT_LEFT = 292
TEXT_WIDTH = 610


class CharacterSelectState(State):
    """Карточки героев, описание и кнопка «Готов»."""

    def __init__(self, game, slot):
        super().__init__(game)
        self.slot = slot
        self.background = SkyBackground()
        self.time = 0.0
        self.portraits = [
            character_frames(data.key, PORTRAIT_SCALE)
            for data in settings.CHARACTERS
        ]
        self.cards = [
            pygame.Rect(CARD_LEFT + index * CARD_STEP, CARD_TOP, *CARD_SIZE)
            for index in range(len(settings.CHARACTERS))
        ]
        # По умолчанию выбран тот, кем играли в прошлый раз
        last = game.saves.slots[slot].last_character
        keys = [data.key for data in settings.CHARACTERS]
        self.selected = keys.index(last) if last in keys else 0
        self.back = ui.Button((40, 480, 200, 44), "Назад", self._go_back)
        self.ready = ui.Button((620, 480, 300, 44), "ГОТОВ!", self._start)

    def handle_event(self, event):
        if self.back.clicked(event):
            self._go_back()
            return
        if self.ready.clicked(event):
            self._start()
            return
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == ui.LEFT_BUTTON
        ):
            for index, card in enumerate(self.cards):
                if card.collidepoint(event.pos):
                    self.selected = index
        count = len(settings.CHARACTERS)
        if key_pressed(event, KEYS_LEFT):
            self.selected = (self.selected - 1) % count
        elif key_pressed(event, KEYS_RIGHT):
            self.selected = (self.selected + 1) % count
        elif key_pressed(event, KEYS_CONFIRM):
            self._start()
        elif key_pressed(event, KEYS_BACK):
            self._go_back()

    def _start(self):
        key = settings.CHARACTERS[self.selected].key
        # Кнопка 'Готов': переходим к анимации высадки
        self.game.states.change("spawn", slot=self.slot, character=key)

    def _go_back(self):
        self.game.states.change("slot_select")

    def update(self, dt):
        self.time += dt
        self.background.update(dt)

    def draw(self, surface):
        self.background.draw(surface)
        ui.draw_title(surface, "Выбери героя", 34, settings.WHITE, (480, 38))
        for index, card in enumerate(self.cards):
            self._draw_card(surface, index, card)
        self._draw_details(surface, settings.CHARACTERS[self.selected])
        self.back.draw(surface, False)
        self.ready.draw(surface, True)

    def _draw_card(self, surface, index, card):
        data = settings.CHARACTERS[index]
        active = index == self.selected
        ui.draw_panel(
            surface, card, data.color if active else settings.PANEL_LIGHT
        )
        pose = "stand"
        if active:
            # Выбранный герой шагает: номер кадра зависит от времени
            pose = POSES[int(self.time / ANIMATION_STEP) % len(POSES)]
        image = self.portraits[index][pose]
        surface.blit(
            image, image.get_rect(midbottom=(card.centerx, card.bottom - 36))
        )
        ui.draw_text(
            surface,
            data.name,
            22,
            data.color if active else settings.GRAY,
            True,
            center=(card.centerx, card.bottom - 18),
        )

    def _draw_details(self, surface, data):
        panel = pygame.Rect(DETAILS)
        ui.draw_panel(surface, panel)
        ui.draw_text(
            surface, data.role, 18, data.color, True, topleft=(56, 276)
        )
        stats = (
            f"Здоровье: {data.hp}",
            f"Скорость: {data.speed}",
            f"Урон: {data.damage}",
            f"Атак/сек: {data.attack_rate}",
        )
        for row, text in enumerate(stats):
            ui.draw_text(
                surface, text, 16, settings.WHITE, topleft=(56, 314 + row * 30)
            )
        entries = (
            ("Пассивка", data.passive),
            (
                f"E: {data.skill_name} ({data.skill_cooldown} с)",
                data.skill_text,
            ),
            (
                f"R: {data.ultimate_name} ({data.ultimate_cooldown} с)",
                data.ultimate_text,
            ),
        )
        y = 276
        for title, text in entries:
            ui.draw_text(
                surface, title, 17, settings.GOLD, True, topleft=(TEXT_LEFT, y)
            )
            y = (
                ui.draw_wrapped(
                    surface,
                    text,
                    15,
                    settings.WHITE,
                    (TEXT_LEFT, y + 22),
                    TEXT_WIDTH,
                )
                + 16
            )
