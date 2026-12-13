"""Умения героев: атака, способность E и ультимейт R."""

import random

import settings
from effects import SlashEffect
from turret import HeavyTurret, Turret

SKY_DROP_Y = -20


class HeroKit:
    """Базовый набор умений. Следит за перезарядками.

    Наследники переопределяют attack, skill и ultimate.
    """

    def __init__(self, player):
        self.player = player
        self.data = player.data
        self.attack_timer = 0.0
        self.skill_timer = 0.0
        self.ultimate_timer = 0.0
        self.aim = player.center  # точка, куда смотрит прицел

    def update(self, dt, world, aim, attacking):
        """Уменьшает таймеры и стреляет, пока зажата кнопка мыши."""
        self.aim = aim
        # Таймеры показывают, сколько секунд ещё ждать
        self.attack_timer -= dt
        self.skill_timer = max(0.0, self.skill_timer - dt)
        self.ultimate_timer = max(0.0, self.ultimate_timer - dt)
        if attacking:
            self.player.facing = 1 if aim.x >= self.player.position.x else -1
            if self.attack_timer <= 0:
                self.attack(world)
                # пауза между атаками: 1 / количество атак в секунду
                bonus = self.player.inventory.attack_speed_multiplier
                self.attack_timer = 1 / (self.attack_speed() * bonus)

    def attack_speed(self):
        """Сколько атак в секунду."""
        return self.data.attack_rate

    def aim_direction(self):
        """Единичный вектор от героя к прицелу."""
        offset = self.aim - self.player.center
        if offset.length() == 0:
            offset.x = self.player.facing
        return offset.normalize()

    def use_skill(self, world):
        """Кнопка E: срабатывает, если перезарядка закончилась."""
        if self.skill_timer <= 0:
            self.skill(world)
            self.skill_timer = self.data.skill_cooldown

    def use_ultimate(self, world):
        """Кнопка R."""
        if self.ultimate_timer <= 0:
            self.ultimate(world)
            self.ultimate_timer = self.data.ultimate_cooldown

    def attack(self, world):
        """Обычная атака."""
        raise NotImplementedError

    def skill(self, world):
        """Простая способность."""
        raise NotImplementedError

    def ultimate(self, world):
        """Ультимейт."""
        raise NotImplementedError

    def on_kill(self):
        """Вызывается после убийства врага."""


class OrionKit(HeroKit):
    """Астронавт: пистолеты, рывок и шквал."""

    def __init__(self, player):
        super().__init__(player)
        self.shots = 0
        self.barrage_left = 0
        self.barrage_timer = 0.0

    def attack(self, world):
        self.shots += 1
        # Пассивка Ориона: остаток равен 0 на каждом 6-м выстреле
        critical = self.shots % settings.ORION_CRIT_EVERY == 0
        damage = self.data.damage * (2 if critical else 1)
        self._fire(world, self.aim_direction(), damage, critical)

    def skill(self, world):
        self.player.start_dash(
            settings.DASH_DISTANCE, settings.DASH_PROTECTION
        )

    def ultimate(self, world):
        self.barrage_left = settings.BARRAGE_SHOTS
        self.barrage_timer = 0.0

    def update(self, dt, world, aim, attacking):
        super().update(dt, world, aim, attacking)
        if self.barrage_left <= 0:
            return
        self.barrage_timer -= dt
        if self.barrage_timer <= 0:
            spread = random.uniform(
                -settings.BARRAGE_SPREAD, settings.BARRAGE_SPREAD
            )
            # rotate чуть поворачивает вектор: получается разброс
            direction = self.aim_direction().rotate(spread)
            self._fire(world, direction, self.data.damage, False)
            self.barrage_left -= 1
            self.barrage_timer = settings.BARRAGE_TIME / settings.BARRAGE_SHOTS

    def _fire(self, world, direction, damage, critical):
        color = settings.GOLD if critical else settings.ACCENT
        world.shoot(
            self.player.center,
            direction,
            damage,
            settings.BULLET_SPEED,
            color,
            critical,
        )


class KairaKit(HeroKit):
    """Мечница: удары клинком, разрез бури и тысяча клинков."""

    def __init__(self, player):
        super().__init__(player)
        self.stacks = 0  # заряды пассивки "Кураж"
        self.stack_timer = 0.0
        self.dash_victims = set()  # кого уже задел разрез
        self.dashing = False
        self.blades_left = 0
        self.blades_timer = 0.0

    def attack_speed(self):
        bonus = 1 + settings.RAGE_BONUS * self.stacks
        return self.data.attack_rate * bonus

    def attack(self, world):
        world.melee(self.player.center, self.aim_direction(), self.data.damage)

    def skill(self, world):
        self.player.start_dash(
            settings.STORM_DASH_DISTANCE, settings.DASH_TIME * 2
        )
        self.dashing = True
        self.dash_victims.clear()

    def ultimate(self, world):
        self.blades_left = settings.BLADES_HITS
        self.blades_timer = 0.0
        self.player.protect(settings.BLADES_TIME)

    def on_kill(self):
        # Пассивка Кайры: добавляем заряд, но не больше максимума
        self.stacks = min(self.stacks + 1, settings.RAGE_MAX_STACKS)
        self.stack_timer = settings.RAGE_TIME

    def update(self, dt, world, aim, attacking):
        super().update(dt, world, aim, attacking)
        self.stack_timer -= dt
        if self.stack_timer <= 0:
            self.stacks = 0
        if self.dashing:
            self._cut_through(world)
        if self.blades_left > 0:
            self._strike_around(dt, world)

    def _cut_through(self, world):
        area = self.player.hitbox.inflate(60, 20)
        for enemy in world.enemies:
            if enemy not in self.dash_victims and area.colliderect(
                enemy.hitbox
            ):
                self.dash_victims.add(enemy)
                world.damage_enemy(enemy, settings.STORM_DASH_DAMAGE)
        self.dashing = self.player.dash_time > 0

    def _strike_around(self, dt, world):
        self.blades_timer -= dt
        if self.blades_timer > 0:
            return
        self.blades_left -= 1
        self.blades_timer = settings.BLADES_TIME / settings.BLADES_HITS
        angle = random.uniform(0, 360)
        world.effects.add(
            SlashEffect(self.player.center, angle, settings.BLADES_RADIUS)
        )
        world.damage_in_radius(
            self.player.center,
            settings.BLADES_RADIUS,
            settings.BLADES_DAMAGE,
        )


class BoltKit(HeroKit):
    """Инженер: гвоздомёт, турель и посылка с неба."""

    def __init__(self, player):
        super().__init__(player)
        self.turrets = []

    def attack(self, world):
        world.shoot(
            self.player.center,
            self.aim_direction(),
            self.data.damage,
            settings.NAIL_SPEED,
            settings.WHITE,
        )

    def skill(self, world):
        # alive() - метод спрайта: True, пока он состоит в группе
        self.turrets = [turret for turret in self.turrets if turret.alive()]
        turret = Turret(self.player.position)
        self.turrets.append(turret)
        world.turrets.add(turret)
        if len(self.turrets) > settings.TURRET_LIMIT:
            self.turrets.pop(0).kill()  # убираем самую старую

    def ultimate(self, world):
        world.turrets.add(HeavyTurret((self.aim.x, SKY_DROP_Y)))


# Словарь: ключ героя -> класс его умений
KITS = {"orion": OrionKit, "kaira": KairaKit, "bolt": BoltKit}


def create_kit(player):
    """Выбирает набор умений по ключу персонажа."""
    return KITS[player.data.key](player)
