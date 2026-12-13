"""Забег: управление, камера, смена уровней и конец забега."""

import pygame

import settings
from background import SkyBackground
from controls import (
    KEYS_INTERACT,
    KEYS_JUMP,
    KEYS_LEFT,
    KEYS_PAUSE,
    KEYS_RIGHT,
    KEYS_SKILL,
    KEYS_ULTIMATE,
    Keyboard,
    key_pressed,
)
from difficulty import DifficultyClock
from hud import draw_hud
from state_manager import State
from world import World


class GameplayState(State):
    """Основной игровой процесс."""

    def __init__(self, game, slot, character, background=None, leftover=None):
        super().__init__(game)
        self.slot = slot
        self.character = character
        self.background = background or SkyBackground()
        self.leftover = leftover
        self.keyboard = Keyboard()
        self.clock = DifficultyClock()
        # World хранит всех героев, врагов и снаряды
        self.world = World(character, self.clock)
        self.camera_x = 0
        self.death_timer = settings.DEATH_DELAY
        game.saves.start_run(slot, character)
        # запоминаем старый рекорд, чтобы понять, побит ли он
        self.old_record = game.saves.slots[slot].high_score

    @property
    def score(self):
        """Очки за время, врагов и пройденные уровни."""
        time_score = int(self.clock.elapsed) * settings.SCORE_PER_SECOND
        return time_score + self.world.kill_score + self.world.stage_score

    @property
    def aim(self):
        """Курсор мыши в координатах мира, а не экрана."""
        x, y = pygame.mouse.get_pos()
        return pygame.math.Vector2(x + self.camera_x, y)

    def exit(self):
        """При любом выходе из забега сохраняем результат."""
        self.game.saves.finish_run(
            self.slot, self.score, int(self.clock.elapsed)
        )

    def handle_event(self, event):
        self.keyboard.handle_event(event)
        # Escape или P открывают паузу поверх забега
        if key_pressed(event, KEYS_PAUSE):
            self.keyboard.clear()
            self.game.states.push("pause")
        elif self.world.player.is_dead:
            return
        elif key_pressed(event, KEYS_JUMP):
            self.world.player.jump()
        elif key_pressed(event, KEYS_SKILL):
            self.world.kit.use_skill(self.world)
        elif key_pressed(event, KEYS_ULTIMATE):
            self.world.kit.use_ultimate(self.world)
        elif key_pressed(event, KEYS_INTERACT):
            self.world.interact()  # сундук, обелиск или врата

    def update(self, dt):
        # True - False = 1, False - True = -1: получаем направление
        right = self.keyboard.is_down(KEYS_RIGHT)
        left = self.keyboard.is_down(KEYS_LEFT)
        attacking = pygame.mouse.get_pressed()[0]  # [0] - левая кнопка
        self.world.update(dt, right - left, self.aim, attacking)
        if self.world.portal_entered:
            self._next_stage()
            return
        self.background.update(dt)
        self._follow_player()
        # Пока герой жив, идёт время; после гибели ждём и показываем итоги
        if not self.world.player.is_dead:
            self.clock.update(dt)
            return
        self.death_timer -= dt
        if self.death_timer <= 0:
            self._finish()

    def _follow_player(self):
        """Камера держит героя в центре и не выходит за края мира."""
        limit = settings.WORLD_WIDTH - settings.SCREEN_WIDTH
        target = self.world.player.position.x - settings.SCREEN_WIDTH / 2
        self.camera_x = round(max(0, min(target, limit)))

    def _next_stage(self):
        """Герой вошёл во врата: следующий уровень или победа."""
        self.world.stage_score += settings.STAGE_SCORE
        if self.world.stage >= settings.STAGE_COUNT:
            self._finish(victory=True)
            return
        stage = self.world.stage + 1
        self.world.load_stage(stage)
        self.background = SkyBackground(settings.LEVELS[stage - 1].sky)
        self.leftover = None  # капсула высадки осталась на первом уровне

    def _finish(self, victory=False):
        self.game.states.change(
            "game_over",
            slot=self.slot,
            character=self.character,
            score=self.score,
            seconds=int(self.clock.elapsed),
            kills=self.world.kills,
            gold=self.world.player.gold,
            new_record=self.score > self.old_record,
            victory=victory,
            stage=self.world.stage,
        )

    def draw(self, surface):
        self.background.draw(surface, self.camera_x)
        self.world.draw(surface, self.camera_x, self.leftover)
        draw_hud(surface, self.world, self.clock, self.score)
