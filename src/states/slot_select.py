"""Выбор одного из трёх сохранений."""

import pygame

import settings
import ui
from background import SkyBackground
from controls import (
    KEYS_BACK,
    KEYS_CONFIRM,
    KEYS_DELETE,
    KEYS_LEFT,
    KEYS_RIGHT,
    key_pressed,
)
from difficulty import format_time
from sprites import character_frames
from state_manager import State

CARD_LEFT = 60
CARD_STEP = 290
CARD_TOP = 125
CARD_SIZE = (260, 280)
DELETE_TOP = 420
BUTTON_HEIGHT = 40


class SlotSelectState(State):
    """Три карточки сохранений."""

    def __init__(self, game):
        super().__init__(game)
        self.background = SkyBackground()
        self.selected = 0
        # Номер слота, для которого ждём повторного нажатия 'Удалить'
        self.confirm_delete = None
        self.cards = [
            pygame.Rect(CARD_LEFT + index * CARD_STEP, CARD_TOP, *CARD_SIZE)
            for index in range(settings.SAVE_SLOT_COUNT)
        ]
        # index=index запоминает номер слота отдельно для каждой кнопки
        self.delete_buttons = [
            ui.Button(
                (card.x + 40, DELETE_TOP, card.width - 80, BUTTON_HEIGHT),
                "Удалить",
                lambda index=index: self._delete(index),
            )
            for index, card in enumerate(self.cards)
        ]
        self.back = ui.Button(
            (380, 478, 200, BUTTON_HEIGHT), "Назад", self._go_back
        )
        self.portraits = {
            data.key: character_frames(data.key)["stand"]
            for data in settings.CHARACTERS
        }

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            for index, card in enumerate(self.cards):
                if card.collidepoint(event.pos):
                    self._select(index)
        if self.back.clicked(event):
            self._go_back()
            return
        for index, button in enumerate(self.delete_buttons):
            if self.game.saves.slots[index] and button.clicked(event):
                self._delete(index)
                return
        for index, card in enumerate(self.cards):
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == ui.LEFT_BUTTON
                and card.collidepoint(event.pos)
            ):
                self._open(index)
                return
        self._handle_keys(event)

    def _handle_keys(self, event):
        count = settings.SAVE_SLOT_COUNT
        if key_pressed(event, KEYS_LEFT):
            self._select((self.selected - 1) % count)
        elif key_pressed(event, KEYS_RIGHT):
            self._select((self.selected + 1) % count)
        elif key_pressed(event, KEYS_CONFIRM):
            self._open(self.selected)
        elif key_pressed(event, KEYS_DELETE):
            self._delete(self.selected)
        elif key_pressed(event, KEYS_BACK):
            self._go_back()

    def _select(self, index):
        if index != self.selected:
            self.selected = index
            self.confirm_delete = None

    def _open(self, index):
        self.game.saves.open_slot(index)
        self.game.states.change("character_select", slot=index)

    def _delete(self, index):
        if not self.game.saves.slots[index]:
            return
        # Первое нажатие спрашивает 'Точно?', второе удаляет
        if self.confirm_delete == index:
            self.game.saves.delete_slot(index)
            self.confirm_delete = None
        else:
            self.selected = index
            self.confirm_delete = index

    def _go_back(self):
        self.game.states.change("main_menu")

    def update(self, dt):
        self.background.update(dt)

    def draw(self, surface):
        self.background.draw(surface)
        ui.draw_title(
            surface, "Выбор сохранения", 36, settings.WHITE, (480, 65)
        )
        for index, card in enumerate(self.cards):
            self._draw_card(surface, index, card)
        self.back.draw(surface, False)

    def _draw_card(self, surface, index, card):
        active = index == self.selected
        ui.draw_panel(
            surface, card, settings.ACCENT if active else settings.PANEL_LIGHT
        )
        ui.draw_text(
            surface,
            f"Слот {index + 1}",
            24,
            settings.WHITE,
            True,
            center=(card.centerx, card.y + 30),
        )
        # None означает пустой слот
        slot = self.game.saves.slots[index]
        if slot is None:
            ui.draw_text(
                surface,
                "Пусто",
                22,
                settings.GRAY,
                center=(card.centerx, card.centery),
            )
            ui.draw_text(
                surface,
                "Новая игра",
                18,
                settings.GREEN,
                center=(card.centerx, card.centery + 40),
            )
            return
        portrait = self.portraits.get(slot.last_character)
        if portrait:
            surface.blit(
                portrait,
                portrait.get_rect(center=(card.centerx, card.y + 105)),
            )
        lines = (
            (f"Рекорд: {slot.high_score}", settings.GOLD),
            (f"Лучшее время: {format_time(slot.best_time)}", settings.WHITE),
            (f"Забегов: {slot.runs}", settings.WHITE),
        )
        for row, (text, color) in enumerate(lines):
            ui.draw_text(
                surface,
                text,
                17,
                color,
                center=(card.centerx, card.y + 180 + row * 30),
            )
        button = self.delete_buttons[index]
        confirming = self.confirm_delete == index
        button.text = "Точно?" if confirming else "Удалить"
        button.draw(surface, confirming)
