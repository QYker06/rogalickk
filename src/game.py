"""Главный класс игры и игровой цикл."""

# pygame - библиотека для окна, графики и событий
import pygame

import settings
from controls import KEYS_FULLSCREEN, key_pressed
from save_manager import SaveManager
from state_manager import StateManager
from states import STATES


class Game:
    """Окно, часы, сохранения и менеджер состояний."""

    def __init__(self):
        # Запускаем все модули pygame (экран, шрифты и т.д.)
        pygame.init()
        # Создаём окно. SCALED растягивает картинку при полном экране
        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SCALED
        )
        pygame.display.set_caption(settings.TITLE)
        # Часы: ограничивают FPS и измеряют время кадра
        self.clock = pygame.time.Clock()
        # Объект, который читает и пишет файл сохранений
        self.saves = SaveManager()
        self.running = True
        # Менеджер состояний: меню, забег, пауза и другие экраны
        self.states = StateManager(self)
        # Регистрируем все экраны из словаря STATES
        for name, state_class in STATES.items():
            self.states.register(name, state_class)
        # Игра начинается с главного меню
        self.states.change("main_menu")

    def run(self):
        """Крутит игровой цикл до выхода."""
        # ИГРОВОЙ ЦИКЛ: события -> обновление -> отрисовка
        while self.running:
            # tick держит не больше 60 кадров в секунду и возвращает
            # миллисекунды, поэтому делим на 1000
            elapsed = self.clock.tick(settings.FPS) / 1000
            self._process_events()
            if not self.running:
                break
            # min защищает от огромного шага, если окно зависло
            self.states.update(min(elapsed, settings.MAX_FRAME_TIME))
            self.states.draw(self.screen)
            # Показываем нарисованный кадр на экране
            pygame.display.flip()
        # Закрываем экраны (забег сохранит результат) и выходим
        self.states.shutdown()
        pygame.quit()

    def quit(self):
        """Просит цикл завершиться."""
        self.running = False

    def _process_events(self):
        # Берём все события: клавиши, мышь, закрытие окна
        for event in pygame.event.get():
            # Нажали на крестик окна
            if event.type == pygame.QUIT:
                self.quit()
            elif key_pressed(event, KEYS_FULLSCREEN):
                pygame.display.toggle_fullscreen()
            else:
                self.states.handle_event(event)
            if not self.running:
                return
