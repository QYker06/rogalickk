"""Интерфейс поверх игрового поля."""

import math

import pygame

import settings
import ui
from difficulty import format_time

STATUS_PANEL = (14, 14, 240, 82)
TIMER_PANEL = (375, 14, 210, 82)
SCORE_PANEL = (766, 14, 180, 82)
HP_BAR = (24, 44, 220, 18)
TIER_BAR = (390, 84, 180, 6)
SKILL_BOXES = ((250, 472, 220, 52), (490, 472, 220, 52))
BOSS_PANEL = (220, 104, 520, 44)
BOSS_BAR = (232, 128, 496, 12)
ITEM_BOX = 30
ITEM_GAP = 4
ITEM_COLUMNS = 6
ITEMS_TOPLEFT = (742, 466)
NOTICE_Y = 190


def draw_hud(surface, world, clock, score):
    """Здоровье, золото, таймер сложности, счёт и способности."""
    for panel in (STATUS_PANEL, TIMER_PANEL, SCORE_PANEL):
        ui.draw_panel(surface, pygame.Rect(panel))
    _draw_status(surface, world)
    _draw_timer(surface, clock)
    _draw_score(surface, world, score)
    _draw_skills(surface, world.kit)
    _draw_goal(surface, world)
    _draw_items(surface, world.inventory)
    _draw_notice(surface, world)
    ui.draw_text(
        surface,
        "ЛКМ: атака",
        14,
        settings.WHITE,
        bottomleft=(14, settings.SCREEN_HEIGHT - 32),
    )
    ui.draw_text(
        surface,
        "Esc: пауза",
        14,
        settings.WHITE,
        bottomleft=(14, settings.SCREEN_HEIGHT - 12),
    )


def _draw_bar(surface, rect, share, color):
    """Полоска, заполненная на долю share от 0 до 1."""
    pygame.draw.rect(surface, settings.DARK, rect)
    filled = pygame.Rect(rect)
    filled.width = int(filled.width * max(0.0, min(1.0, share)))
    pygame.draw.rect(surface, color, filled)


def _draw_status(surface, world):
    player = world.player
    data = player.data
    ui.draw_text(surface, data.name, 18, data.color, True, topleft=(24, 20))
    poisoned = player.poison_time > 0
    color = settings.GRASS_DARK if poisoned else settings.RED
    _draw_bar(surface, HP_BAR, player.hp / player.max_hp, color)
    label = f"HP {math.ceil(player.hp)}/{player.max_hp}"
    if poisoned:
        label += "  ЯД"
    ui.draw_text(
        surface,
        label,
        14,
        settings.WHITE,
        True,
        center=pygame.Rect(HP_BAR).center,
    )
    ui.draw_text(
        surface, f"Золото: {player.gold}", 16, settings.GOLD, topleft=(24, 70)
    )
    # заряды есть только у Кайры, у остальных getattr вернёт 0
    stacks = getattr(world.kit, "stacks", 0)
    if stacks:
        ui.draw_title(
            surface, f"Кураж x{stacks}", 16, settings.PINK, (90, 116)
        )


def _draw_timer(surface, clock):
    center = pygame.Rect(TIMER_PANEL).centerx
    ui.draw_text(
        surface,
        format_time(clock.elapsed),
        28,
        settings.WHITE,
        True,
        center=(center, 35),
    )
    ui.draw_text(
        surface, clock.name, 18, clock.color, True, center=(center, 66)
    )
    _draw_bar(surface, TIER_BAR, clock.progress, clock.color)


def _draw_score(surface, world, score):
    center = pygame.Rect(SCORE_PANEL).centerx
    rows = (
        (f"Уровень {world.stage}/{settings.STAGE_COUNT}", settings.WHITE, 33),
        (f"Очки: {score}", settings.ACCENT, 56),
        (f"Врагов: {world.kills}", settings.GRAY, 78),
    )
    for text, color, y in rows:
        ui.draw_text(surface, text, 16, color, center=(center, y))


def _draw_skills(surface, kit):
    data = kit.data
    skills = (
        ("E", data.skill_name, kit.skill_timer, data.skill_cooldown),
        ("R", data.ultimate_name, kit.ultimate_timer, data.ultimate_cooldown),
    )
    # zip соединяет два списка попарно: рамка и описание умения
    for box, (key, name, left, total) in zip(SKILL_BOXES, skills):
        rect = pygame.Rect(box)
        ready = left <= 0
        ui.draw_panel(
            surface, rect, data.color if ready else settings.PANEL_LIGHT
        )
        ui.draw_text(
            surface,
            key,
            26,
            data.color if ready else settings.GRAY,
            True,
            center=(rect.x + 24, rect.centery),
        )
        ui.draw_text(
            surface,
            name,
            15,
            settings.WHITE,
            topleft=(rect.x + 48, rect.y + 9),
        )
        status = "готово" if ready else f"ждать {math.ceil(left)} с"
        ui.draw_text(
            surface,
            status,
            13,
            settings.GREEN if ready else settings.GRAY,
            topleft=(rect.x + 48, rect.y + 30),
        )
        if not ready:
            bar = (rect.x + 4, rect.bottom - 6, rect.width - 8, 3)
            _draw_bar(surface, bar, 1 - left / total, data.color)


def _draw_goal(surface, world):
    """Цель уровня или полоска здоровья босса."""
    if world.boss_fight:
        _draw_boss(surface, world.boss)
        return
    if world.portal is not None:
        text, color = "Цель: войди во врата (F)", settings.PURPLE
    else:
        # Сколько идти до обелиска и в какую сторону
        offset = world.obelisk.rect.centerx - world.player.position.x
        arrow = ">>" if offset > 0 else "<<"
        text = f"Цель: обелиск разлома {arrow} {abs(round(offset / 10))} м"
        color = settings.ACCENT
    ui.draw_text(surface, text, 16, color, True, center=(480, 116))


def _draw_boss(surface, boss):
    ui.draw_panel(surface, pygame.Rect(BOSS_PANEL), settings.RED)
    title = f"{settings.BOSS_NAME}  -  фаза: {boss.phase_name}"
    ui.draw_text(
        surface, title, 15, settings.WHITE, True, center=(480, 116)
    )
    color = settings.ACCENT if boss.phase == "rift" else settings.RED
    _draw_bar(surface, BOSS_BAR, boss.hp / boss.max_hp, color)


def _draw_items(surface, inventory):
    """Значки предметов в правом нижнем углу, рамка - цвет редкости."""
    left, top = ITEMS_TOPLEFT
    step = ITEM_BOX + ITEM_GAP
    for index, (item, count) in enumerate(inventory.items()):
        # divmod: номер строки и номер столбца в сетке
        row, column = divmod(index, ITEM_COLUMNS)
        rect = pygame.Rect(
            left + column * step, top + row * step, ITEM_BOX, ITEM_BOX
        )
        color = settings.RARITY_COLORS[item.rarity]
        ui.draw_panel(surface, rect, color)
        ui.draw_text(surface, item.icon, 12, color, True, center=rect.center)
        if count > 1:
            ui.draw_text(
                surface,
                str(count),
                11,
                settings.GOLD,
                True,
                bottomright=(rect.right - 2, rect.bottom),
            )


def _draw_notice(surface, world):
    """Первое сообщение из очереди: новый предмет, босс, уровень."""
    if not world.notices:
        return
    title, text, color, _ = world.notices[0]
    ui.draw_title(surface, title, 26, color, (480, NOTICE_Y))
    if text:
        ui.draw_text(
            surface, text, 16, settings.WHITE, True, center=(480, NOTICE_Y + 30)
        )
