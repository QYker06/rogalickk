"""Игровой мир: все объекты уровня и правила боя."""

import math
import random

import pygame

import settings
import ui
from boss import Boss
from effects import FloatingText, LightningEffect, SlashEffect
from heroes import create_kit
from interactables import Chest, Obelisk, Portal
from items import Inventory, random_item, roll_rarity
from level import Level
from particles import burst
from pickups import Coin, Medkit
from player import Player
from projectiles import Bullet
from spawner import Spawner

BLOOD = (settings.GREEN, settings.GRASS_DARK, settings.PURPLE)
BLAST = (settings.ORANGE, settings.GOLD, settings.WHITE)
HERO_PIECES = (settings.RED, settings.WHITE, settings.ORANGE)
FIRE = (settings.GOLD, settings.ORANGE, settings.WHITE)
NOTICE_LIMIT = 3  # сколько сообщений может ждать очереди


class World:
    """Хранит группы спрайтов и обрабатывает столкновения."""

    def __init__(self, character_key, clock):
        self.clock = clock
        data = settings.CHARACTERS_BY_KEY[character_key]
        self.inventory = Inventory()  # предметы живут дольше одного уровня
        self.player = Player(data, settings.PLAYER_START_X, self.inventory)
        self.kit = create_kit(self.player)
        # Group - это "корзина" спрайтов, которые обновляются вместе
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_shots = pygame.sprite.Group()
        self.turrets = pygame.sprite.Group()
        self.pickups = pygame.sprite.Group()
        self.effects = pygame.sprite.Group()
        self.hazards = pygame.sprite.Group()  # кислотные лужи
        self.interactables = pygame.sprite.Group()  # сундуки, обелиск, врата
        self.kills = 0
        self.kill_score = 0
        self.stage_score = 0  # очки за пройденные уровни
        self.notices = []  # очередь сообщений: [заголовок, текст, цвет, время]
        self._echoes = []  # отложенные удары эхо-затвора: [время, враг, урон]
        self._sun_angle = 0.0
        self._sun_hits = {}  # враг -> через сколько солнце обожжёт снова
        self._death_shown = False
        self.load_stage(1)

    @property
    def stage(self):
        """Номер текущего уровня."""
        return self.clock.stage

    @property
    def boss_fight(self):
        """Идёт ли бой с боссом."""
        return self.boss is not None and self.boss.alive()

    def load_stage(self, number):
        """Строит уровень заново. Герой, золото и предметы остаются."""
        self.clock.stage = number
        self.level = Level(settings.LEVELS[number - 1])
        self.platforms = self.level.platforms
        for group in (
            self.enemies,
            self.bullets,
            self.enemy_shots,
            self.turrets,
            self.pickups,
            self.effects,
            self.hazards,
            self.interactables,
        ):
            group.empty()  # empty убирает из группы все спрайты
        self.spawner = Spawner()
        self.boss = None
        self.portal = None
        self.portal_entered = False
        self._echoes.clear()
        self._sun_hits.clear()
        player = self.player
        player.position.update(settings.PLAYER_START_X, settings.GROUND_Y)
        player.velocity.update(0, 0)
        player.sync_image()
        self.obelisk = Obelisk(settings.OBELISK_X)
        self.interactables.add(self.obelisk)
        self._place_chests()
        self.announce(
            f"Уровень {number}: {self.level.data.name}",
            "Найди обелиск разлома",
        )

    def _place_chests(self):
        """Расставляет 8-10 сундуков в случайных местах."""
        start, end = settings.CHEST_ZONE
        spots = [
            (x, settings.GROUND_Y)
            for x in range(start, end, settings.CHEST_GROUND_STEP)
        ]
        # ещё сундуки могут стоять на платформах, но не у обелиска
        spots += [
            (platform.rect.centerx, platform.rect.top)
            for platform in self.platforms
            if platform.rect.centerx < end
        ]
        random.shuffle(spots)  # перемешиваем места
        count = random.randint(*settings.CHEST_COUNT)
        chosen = []
        for x, y in spots:
            if len(chosen) == count:
                break
            # all верно, если новое место далеко от всех выбранных
            if all(
                abs(x - other_x) > settings.CHEST_SPACING or y != other_y
                for other_x, other_y in chosen
            ):
                chosen.append((x, y))
        for spot in chosen:
            self.interactables.add(Chest(self._random_chest(), spot))

    @staticmethod
    def _random_chest():
        roll = random.random()
        if roll < settings.RELIC_CHANCE:
            return settings.RELIC_CHEST
        if roll < settings.RELIC_CHANCE + settings.FORTIFIED_CHANCE:
            return settings.FORTIFIED_CHEST
        return settings.RUSTY_CHEST

    def update(self, dt, direction, aim, attacking):
        """Один кадр всего мира."""
        # Погибший герой не ходит и не стреляет
        if not self.player.is_dead:
            self.player.move(direction)
            self.kit.update(dt, self, aim, attacking)
            self.player.update(dt, self.platforms)
        # Пока идёт бой с боссом, обычные враги не появляются
        if not self.boss_fight:
            self.spawner.update(dt, self)
        self.enemies.update(dt, self)  # вызывает update у каждого врага
        self.turrets.update(dt, self)
        self.bullets.update(dt)
        self.enemy_shots.update(dt)
        self.pickups.update(dt, self)
        self.effects.update(dt)
        self.hazards.update(dt)
        self.interactables.update(dt)
        self._update_echoes(dt)
        self._update_suns(dt)
        self._update_notices(dt)
        self._check_bullets()
        self._check_enemy_shots()
        self._check_hazards()
        self._check_phoenix()
        self._check_death()

    # --- клавиша F ---

    def nearest_interactable(self):
        """Ближайший объект рядом с героем, с которым можно что-то сделать."""
        reach_x, reach_y = settings.INTERACT_RANGE
        best = None
        for thing in self.interactables:
            if not thing.active(self):
                continue
            distance = abs(thing.rect.centerx - self.player.position.x)
            height = abs(thing.rect.bottom - self.player.position.y)
            if distance < reach_x and height < reach_y:
                best, reach_x = thing, distance
        return best

    def interact(self):
        """Нажатие F."""
        thing = self.nearest_interactable()
        if thing and not self.player.is_dead:
            thing.use(self)

    def give_item(self, item, position):
        """Кладёт предмет в инвентарь и сообщает об этом."""
        self.inventory.add(item)
        if item.key == "energy_bar":  # новый запас здоровья сразу полный
            self.player.heal(settings.ITEM_MAX_HP)
        color = settings.RARITY_COLORS[item.rarity]
        self.add_text(position, item.name, color)
        rarity = settings.RARITY_NAMES[item.rarity]
        self.announce(item.name, f"{item.text} ({rarity})", color)

    def summon_boss(self):
        """Обелиск активирован: с неба падает Небоглот."""
        x = self.obelisk.rect.centerx + settings.BOSS_SPAWN_OFFSET
        self.boss = Boss((x, settings.BOSS_DROP_Y), self.clock)
        self.enemies.add(self.boss)
        self.announce(
            f"{settings.BOSS_NAME} пробудился!",
            "Перепрыгивай волны и уходи от кислоты",
            settings.RED,
        )

    def _boss_defeated(self, boss):
        """Награда за босса: предмет не ниже необычного и врата."""
        burst(self.effects, boss.center, 120, BLOOD + FIRE, 520, 8, 1.4, 500)
        self.announce(
            f"{settings.BOSS_NAME} повержен!",
            "Врата открыты: подойди и нажми F",
            settings.GOLD,
        )
        # шансы укреплённого сундука: обычных предметов там нет
        item = random_item(roll_rarity(settings.FORTIFIED_CHEST.weights))
        self.give_item(item, boss.center)
        x = self.obelisk.rect.centerx + settings.PORTAL_OFFSET
        self.portal = Portal((x, settings.GROUND_Y))
        self.interactables.add(self.portal)

    # --- атаки игрока ---

    def shoot(self, origin, direction, damage, speed, color, critical=False):
        """Создаёт пулю."""
        self.bullets.add(
            Bullet(origin, direction, damage, speed, color, critical)
        )

    def melee(self, origin, direction, damage):
        """Удар клинком в секторе перед героем. Сбивает и кислоту."""
        angle = math.degrees(math.atan2(direction.y, direction.x))
        self.effects.add(SlashEffect(origin, angle, settings.SLASH_RANGE))
        # Перебор группы безопасен: pygame отдаёт копию списка
        for enemy in self.enemies:
            reach = settings.SLASH_RANGE + enemy.hitbox.width / 2
            if self._in_sector(origin, direction, enemy.center, reach):
                self.damage_enemy(enemy, damage)
        for shot in self.enemy_shots:
            if shot.cuttable and self._in_sector(
                origin, direction, shot.position, settings.SLASH_RANGE
            ):
                shot.kill()

    @staticmethod
    def _in_sector(origin, direction, target, reach):
        offset = target - origin
        distance = offset.length()
        if distance > reach:
            return False
        if distance < settings.SLASH_CLOSE:
            return True
        # скалярное произведение равно косинусу угла между векторами
        limit = math.cos(math.radians(settings.SLASH_ARC / 2))
        return direction.dot(offset / distance) >= limit

    def damage_in_radius(self, center, radius, damage):
        """Урон всем врагам внутри круга."""
        for enemy in self.enemies:
            if center.distance_to(enemy.center) <= radius:
                self.damage_enemy(enemy, damage)

    def explode(self, center, radius, damage):
        """Взрыв: частицы и урон по кругу."""
        burst(self.effects, center, 60, BLAST, 460, 7, 0.6)
        self.damage_in_radius(center, radius, damage)

    def damage_enemy(
        self, enemy, damage, critical=False, procs=True, color=None
    ):
        """Ранит врага и, если он погиб, выдаёт награду.

        procs=False у ударов от самих предметов (молния, эхо, солнце),
        чтобы предметы не запускали друг друга бесконечно.
        """
        if not enemy.alive():
            return
        # Линза охотника: шанс удвоить урон
        if procs and random.random() < self.inventory.crit_chance:
            damage *= 2
            critical = True
        damage *= enemy.damage_factor
        if color is None:
            color = settings.GOLD if critical else settings.WHITE
        self.add_text(
            (enemy.position.x, enemy.rect.top), str(round(damage)), color
        )
        if enemy.take_damage(damage):
            self.kill_enemy(enemy)
        if procs:
            self._trigger_items(enemy, damage)

    def _trigger_items(self, enemy, damage):
        """Эффекты предметов при попадании."""
        inventory = self.inventory
        if enemy.alive() and random.random() < inventory.poison_chance:
            share = settings.ITEM_POISON_SHARE / settings.ITEM_POISON_TIME
            enemy.poison(damage * share, settings.ITEM_POISON_TIME)
        if inventory.tesla_damage and random.random() < settings.TESLA_CHANCE:
            self._tesla(enemy, damage * inventory.tesla_damage)
        if inventory.echo_share and enemy.alive():
            self._echoes.append(
                [settings.ECHO_DELAY, enemy, damage * inventory.echo_share]
            )

    def _tesla(self, source, damage):
        """Молния бьёт ближайших врагов рядом с целью."""
        start = source.center
        # sorted с key: сортируем врагов по расстоянию до цели
        targets = sorted(
            (
                enemy
                for enemy in self.enemies
                if enemy is not source
                and start.distance_to(enemy.center) < settings.TESLA_RANGE
            ),
            key=lambda enemy: start.distance_to(enemy.center),
        )
        for target in targets[: settings.TESLA_TARGETS]:
            self.effects.add(LightningEffect(start, target.center))
            self.damage_enemy(
                target, damage, procs=False, color=settings.ACCENT
            )

    def _update_echoes(self, dt):
        """Эхо-затвор: повторяет удар чуть позже."""
        for echo in self._echoes:
            echo[0] -= dt
        ready = [echo for echo in self._echoes if echo[0] <= 0]
        self._echoes = [echo for echo in self._echoes if echo[0] > 0]
        for _, enemy, damage in ready:
            self.damage_enemy(
                enemy, damage, procs=False, color=settings.PURPLE
            )

    def sun_positions(self):
        """Где сейчас карманные солнца: равномерно на круге вокруг героя."""
        count = self.inventory.suns
        orbit = pygame.math.Vector2(settings.SUN_ORBIT, 0)
        step = 360 / max(1, count)  # угол между соседними солнцами
        return [
            self.player.center + orbit.rotate(self._sun_angle + step * n)
            for n in range(count)
        ]

    def _update_suns(self, dt):
        self._sun_angle = (self._sun_angle + settings.SUN_SPEED * dt) % 360
        # уменьшаем паузы; list() нужен, потому что словарь меняется
        for enemy in list(self._sun_hits):
            self._sun_hits[enemy] -= dt
            if self._sun_hits[enemy] <= 0:
                del self._sun_hits[enemy]
        if self.player.is_dead:
            return
        damage = self.player.data.damage * settings.SUN_DAMAGE
        for position in self.sun_positions():
            for enemy in self.enemies:
                touch = enemy.hitbox.inflate(
                    settings.SUN_SIZE * 2, settings.SUN_SIZE * 2
                )
                if enemy not in self._sun_hits and touch.collidepoint(
                    position
                ):
                    self._sun_hits[enemy] = settings.SUN_HIT_DELAY
                    self.damage_enemy(
                        enemy, damage, procs=False, color=settings.ORANGE
                    )

    def kill_enemy(self, enemy):
        """Убирает врага и выдаёт награду."""
        enemy.kill()
        self.kills += 1
        self.kill_score += enemy.score
        self.kit.on_kill()
        burst(self.effects, enemy.center, 22, BLOOD, 260, 6, 0.6, 600)
        gold = round(enemy.gold * self.inventory.gold_multiplier)
        count = enemy.coin_count
        for number in range(count):
            # делим золото на монеты без потерь
            value = (gold + number) // count
            if value:
                self.pickups.add(Coin(enemy.center, value))
        # random() даёт число от 0 до 1: так задаётся шанс
        if random.random() < settings.MEDKIT_CHANCE:
            self.pickups.add(Medkit(enemy.center))
        if enemy.boss:
            self._boss_defeated(enemy)

    def nearest_enemy(self, point, radius):
        """Ближайший враг в радиусе или None."""
        best = None
        for enemy in self.enemies:
            distance = point.distance_to(enemy.center)
            # Нашли ближе: запоминаем и сужаем радиус поиска
            if distance < radius:
                best, radius = enemy, distance
        return best

    def add_text(self, position, text, color):
        """Всплывающая надпись."""
        self.effects.add(FloatingText(position, text, color))

    def announce(self, title, text="", color=settings.WHITE):
        """Крупное сообщение посреди экрана, встаёт в очередь."""
        self.notices.append([title, text, color, settings.NOTICE_TIME])
        del self.notices[:-NOTICE_LIMIT]  # старые лишние выбрасываем

    def _update_notices(self, dt):
        if self.notices:
            self.notices[0][3] -= dt
            if self.notices[0][3] <= 0:
                self.notices.pop(0)

    # --- столкновения ---

    def _check_bullets(self):
        # Столкновения: каждую пулю сравниваем с каждым врагом
        for bullet in self.bullets:
            for enemy in self.enemies:
                if bullet.rect.colliderect(enemy.hitbox):
                    self.damage_enemy(enemy, bullet.damage, bullet.critical)
                    bullet.kill()
                    break  # одна пуля ранит только одного

    def _check_enemy_shots(self):
        for shot in self.enemy_shots:
            if shot.rect.colliderect(self.player.hitbox):
                # Яд накладывается, только если удар прошёл
                if self.player.take_damage(shot.damage) and shot.poisons:
                    self.player.poison()
                shot.kill()

    def _check_hazards(self):
        """Кислотная лужа отравляет, пока в ней стоишь."""
        if self.player.is_dead:
            return
        for puddle in self.hazards:
            if puddle.rect.colliderect(self.player.hitbox):
                self.player.poison()

    def _check_phoenix(self):
        """Перо феникса сгорает и спасает от смерти."""
        if self.player.is_dead and self.inventory.count("phoenix_feather"):
            self.inventory.remove("phoenix_feather")
            self.player.revive()
            burst(self.effects, self.player.center, 70, FIRE, 420, 7, 1.0)
            self.announce(
                "Перо феникса сгорело",
                "Ты воскрес с половиной здоровья",
                settings.ORANGE,
            )

    def _check_death(self):
        if self.player.is_dead and not self._death_shown:
            self._death_shown = True
            burst(
                self.effects,
                self.player.center,
                80,
                HERO_PIECES,
                380,
                7,
                1.4,
                700,
            )

    # --- отрисовка ---

    def draw(self, surface, camera_x, decor=None):
        """Рисует мир со сдвигом камеры."""
        self.level.draw(surface, camera_x)
        if decor:  # например, открытая капсула после высадки
            image, rect = decor
            surface.blit(image, rect.move(-camera_x, 0))
        self._draw_group(surface, self.interactables, camera_x)
        self._draw_group(surface, self.hazards, camera_x)
        self._draw_group(surface, self.turrets, camera_x)
        self._draw_group(surface, self.pickups, camera_x)
        for enemy in self.enemies:
            enemy.draw(surface, camera_x)
        if not self.player.is_dead and self.player.visible:
            surface.blit(
                self.player.image, self.player.rect.move(-camera_x, 0)
            )
        self._draw_suns(surface, camera_x)
        self._draw_group(surface, self.bullets, camera_x)
        self._draw_group(surface, self.enemy_shots, camera_x)
        self._draw_group(surface, self.effects, camera_x)
        self._draw_prompt(surface, camera_x)

    def _draw_suns(self, surface, camera_x):
        if self.player.is_dead:
            return
        for position in self.sun_positions():
            center = (round(position.x - camera_x), round(position.y))
            pygame.draw.circle(
                surface, settings.ORANGE, center, settings.SUN_SIZE
            )
            pygame.draw.circle(
                surface, settings.GOLD, center, settings.SUN_SIZE - 3
            )

    def _draw_prompt(self, surface, camera_x):
        """Подсказка над объектом, с которым можно что-то сделать."""
        thing = self.nearest_interactable()
        if thing is None or self.player.is_dead:
            return
        text, color = thing.prompt(self)
        x, y = thing.rect.midtop
        ui.draw_text(
            surface, text, 15, color, True, midbottom=(x - camera_x, y - 6)
        )

    @staticmethod
    def _draw_group(surface, group, camera_x):
        for sprite in group:
            surface.blit(sprite.image, sprite.rect.move(-camera_x, 0))
