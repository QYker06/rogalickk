"""Управление по скан-кодам: работает и на русской раскладке."""

import pygame

# Скан-код - физическая клавиша, она не зависит от раскладки
KEYS_LEFT = (pygame.KSCAN_A, pygame.KSCAN_LEFT)
KEYS_RIGHT = (pygame.KSCAN_D, pygame.KSCAN_RIGHT)
KEYS_UP = (pygame.KSCAN_W, pygame.KSCAN_UP)
KEYS_DOWN = (pygame.KSCAN_S, pygame.KSCAN_DOWN)
KEYS_JUMP = (pygame.KSCAN_SPACE, pygame.KSCAN_W, pygame.KSCAN_UP)
KEYS_CONFIRM = (pygame.KSCAN_RETURN, pygame.KSCAN_KP_ENTER, pygame.KSCAN_SPACE)
KEYS_BACK = (pygame.KSCAN_ESCAPE,)
KEYS_PAUSE = (pygame.KSCAN_ESCAPE, pygame.KSCAN_P)
KEYS_DELETE = (pygame.KSCAN_DELETE, pygame.KSCAN_BACKSPACE)
KEYS_FULLSCREEN = (pygame.KSCAN_F11,)
KEYS_SKILL = (pygame.KSCAN_E,)
KEYS_ULTIMATE = (pygame.KSCAN_R,)
KEYS_INTERACT = (pygame.KSCAN_F,)


def key_pressed(event, keys):
    """Проверяет, что событие является нажатием одной из клавиш."""
    # Верно, если клавишу нажали и она есть в нашем списке
    return event.type == pygame.KEYDOWN and event.scancode in keys


class Keyboard:
    """Запоминает удерживаемые клавиши."""

    def __init__(self):
        # set - множество без повторов: тут клавиши, которые сейчас зажаты
        self._held = set()

    def handle_event(self, event):
        """Обновляет набор нажатых клавиш."""
        if event.type == pygame.KEYDOWN:
            self._held.add(event.scancode)
        elif event.type == pygame.KEYUP:
            self._held.discard(event.scancode)
        # Окно свернули: забываем клавиши, чтобы герой не бежал сам
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.clear()

    def is_down(self, keys):
        """Удерживается ли хотя бы одна из клавиш."""
        # any вернёт True, если зажата хотя бы одна клавиша из списка
        return any(key in self._held for key in keys)

    def clear(self):
        """Сбрасывает все клавиши."""
        self._held.clear()
