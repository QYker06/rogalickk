"""Конечный автомат состояний игры."""


# Общий шаблон экрана. Все экраны наследуются от него
class State:
    """Базовый класс экрана игры."""

    def __init__(self, game):
        # Через game экран получает доступ к сохранениям и менеджеру
        self.game = game

    def exit(self):
        """Вызывается, когда состояние закрывается."""

    def handle_event(self, event):
        """Обрабатывает событие pygame."""

    def update(self, dt):
        """Обновляет логику, dt измеряется в секундах."""

    def draw(self, surface):
        """Рисует состояние."""
        raise NotImplementedError


class StateManager:
    """Хранит стек состояний: верхнее активно, нижние видны под ним."""

    def __init__(self, game):
        self._game = game
        # Словарь: имя экрана -> класс
        self._classes = {}
        # Стек (список): последний элемент - активный экран
        self._stack = []

    def register(self, name, state_class):
        """Регистрирует класс состояния под именем."""
        self._classes[name] = state_class

    def change(self, name, **params):
        """Закрывает все состояния и открывает новое."""
        self.shutdown()
        self.push(name, **params)

    def push(self, name, **params):
        """Открывает состояние поверх текущего."""
        # Создаём объект экрана; **params передаёт именованные аргументы
        self._stack.append(self._classes[name](self._game, **params))

    def pop(self):
        """Закрывает верхнее состояние."""
        # pop убирает последний экран и вызывает его exit()
        self._stack.pop().exit()

    def shutdown(self):
        """Закрывает все состояния."""
        while self._stack:
            self.pop()

    def handle_event(self, event):
        """Передаёт событие активному состоянию."""
        # [-1] - последний элемент списка, то есть верхний экран
        self._stack[-1].handle_event(event)

    def update(self, dt):
        """Обновляет только активное состояние."""
        self._stack[-1].update(dt)

    def draw(self, surface):
        """Рисует стек снизу вверх."""
        # Рисуем все: поэтому под паузой виден замерший забег
        for state in self._stack:
            state.draw(surface)
