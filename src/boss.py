"""Босс Небоглот: древняя рептилия, проглотившая грозового ската.

Бой идёт в три фазы, они зависят от оставшегося здоровья:
ground (земля) -> sky (небо) -> rift (разлом).
"""

import random

import pygame

import settings
from enemy import Enemy, Stingray
from particles import burst
from projectiles import AcidDrop, AcidOrb, Shockwave
from sprites import boss_frames

DUST = (settings.SOIL, settings.GRASS, settings.GRAY)
SHADOW_COLOR = (20, 18, 32, 120)
WARNING_COLOR = (225, 70, 85, 150)
CONTACT_RANGE = 60  # ближе этого босс не подходит, а стоит и бьёт


class Boss(Enemy):
    """Небоглот. Наследует от Enemy здоровье, урон и анимацию."""

    boss = True
    coin_count = settings.BOSS_COINS

    def __init__(self, position, clock):
        self.phase = "ground"  # нужно до super(): от фазы зависят кадры
        super().__init__(settings.BOSS, position, clock, elite=False)
        self.gold = settings.BOSS.gold  # награда не растёт со сложностью
        self.power = clock.damage_multiplier  # сила атак босса
        self.action = None  # текущая атака: None, tail, warn, dive, rest
        self.action_timer = 0.0
        self.attack_timer = settings.BOSS_FIRST_ATTACK
        self.summon_timer = 0.0
        self.has_hit = False

    def load_frames(self, elite):
        return boss_frames(self.phase)

    @property
    def phase_name(self):
        """Название фазы для полоски здоровья."""
        return settings.BOSS_PHASE_NAMES[self.phase]

    @property
    def damage_factor(self):
        """Открытое ядро получает больше урона."""
        if self.phase == "rift":
            return settings.BOSS_RIFT_DAMAGE_TAKEN
        return 1

    @property
    def speedup(self):
        """В фазе разлома таймеры атак идут быстрее."""
        return settings.BOSS_RIFT_SPEEDUP if self.phase == "rift" else 1

    # --- мозг босса ---

    def think(self, dt, world):
        self._update_phase(world)
        self.attack_timer -= dt * self.speedup
        self.action_timer -= dt * self.speedup
        if self.phase == "sky":
            self._think_sky(dt, world)
        else:
            self._touch(world.player)
            self._think_ground(world)

    def _update_phase(self, world):
        """Меняет фазу, когда здоровье падает ниже порога."""
        share = self.hp / self.max_hp
        if self.phase == "ground" and share <= settings.BOSS_SKY_SHARE:
            self._set_phase("sky")
            self.gravity = 0  # теперь летает
            self.summon_timer = 0.0  # сразу зовёт скатов
            world.announce(
                "Небоглот взлетает!", "Следи за тенью на земле", settings.PURPLE
            )
        elif self.phase == "sky" and share <= settings.BOSS_RIFT_SHARE:
            self._set_phase("rift")
            self.gravity = settings.GRAVITY  # падает обратно на землю
            world.announce(
                "Ядро разлома открыто!",
                "Урон по боссу x1.5, но он злее",
                settings.ACCENT,
            )

    def _set_phase(self, phase):
        self.phase = phase
        self.frames = boss_frames(phase)
        self.action = None
        self.attack_timer = settings.BOSS_FIRST_ATTACK / 2

    def _touch(self, player):
        """Касание огромной рептилии ранит."""
        if self.hitbox.colliderect(player.hitbox):
            player.take_damage(self.damage)

    def _think_ground(self, world):
        """Земля и разлом: ходит к игроку, бьёт хвостом, плюётся."""
        player = world.player
        if self.action == "tail":  # замах хвостом: стоит и мигает
            self.velocity.x = 0
            if self.action_timer <= 0:
                self._tail_strike(world)
                self.action = None
            return
        offset = player.position.x - self.position.x
        self.facing = 1 if offset > 0 else -1
        far = abs(offset) > CONTACT_RANGE
        self.velocity.x = self.facing * self.speed if far else 0
        if self.attack_timer > 0:
            return
        self.attack_timer = settings.BOSS_ATTACK_DELAY
        attacks = ["tail", "rain"]
        if self.phase == "rift":
            attacks.append("ring")
        attack = random.choice(attacks)
        if attack == "tail":
            self.action = "tail"
            self.action_timer = settings.TAIL_WINDUP
            self.flash = settings.TAIL_WINDUP / self.speedup
        elif attack == "rain":
            self._acid_rain(world)
        else:
            self._acid_ring(world)

    def _think_sky(self, dt, world):
        """Небо: парит над игроком, пикирует по тени, зовёт скатов."""
        player = world.player
        self.summon_timer -= dt
        if self.summon_timer <= 0:
            self._summon(world)
            self.summon_timer = settings.BOSS_SUMMON_DELAY
        if self.action == "warn":  # завис над тенью и мигает
            self.velocity.update(0, 0)
            if self.action_timer <= 0:
                self.action = "dive"
                self.velocity.update(0, settings.DIVE_SPEED)
                self.has_hit = False
        elif self.action == "dive":  # падает камнем вниз
            if not self.has_hit and self.hitbox.colliderect(player.hitbox):
                self.has_hit = player.take_damage(
                    settings.DIVE_DAMAGE * self.power
                )
            if self.position.y >= settings.GROUND_Y:
                self.velocity.update(0, 0)
                ground = pygame.math.Vector2(
                    self.position.x, settings.GROUND_Y
                )
                burst(world.effects, ground, 40, DUST, 420, 7, 0.7, 900)
                self.action = "rest"
                self.action_timer = settings.DIVE_REST
        elif self.action == "rest":  # отдыхает после удара о землю
            self.velocity.update(0, 0)
            if self.action_timer <= 0:
                self.action = None
        else:
            self._fly_above(player)

    def _fly_above(self, player):
        target = pygame.math.Vector2(
            player.position.x,
            settings.GROUND_Y - settings.BOSS_HOVER_HEIGHT,
        )
        offset = target - self.position
        if offset.length() > 8:
            self.velocity = offset.normalize() * settings.BOSS_FLY_SPEED
        else:
            self.velocity.update(0, 0)
        self.facing = 1 if player.position.x > self.position.x else -1
        # пикирует, только когда долетел до высоты и время пришло
        height = settings.GROUND_Y - self.position.y
        high = height > settings.BOSS_HOVER_HEIGHT / 2
        if self.attack_timer <= 0 and high:
            self.action = "warn"
            self.action_timer = settings.DIVE_WARNING
            self.flash = settings.DIVE_WARNING
            self.attack_timer = settings.BOSS_ATTACK_DELAY

    # --- атаки ---

    def _tail_strike(self, world):
        """Две волны по земле в разные стороны."""
        damage = settings.SHOCKWAVE_DAMAGE * self.power
        for direction in (-1, 1):
            x = self.position.x + direction * self.hitbox.width / 2
            world.enemy_shots.add(Shockwave(x, direction, damage))
        ground = pygame.math.Vector2(self.position.x, settings.GROUND_Y)
        burst(world.effects, ground, 30, DUST, 360, 6, 0.6, 900)

    def _acid_rain(self, world):
        """Капли падают вокруг игрока с разной высоты."""
        damage = settings.RAIN_DAMAGE * self.power
        for _ in range(settings.RAIN_DROPS):
            x = world.player.position.x + random.uniform(
                -settings.RAIN_SPREAD, settings.RAIN_SPREAD
            )
            y = -random.uniform(20, 260)  # выше экрана: падают не разом
            world.enemy_shots.add(AcidDrop(x, y, damage, world.hazards))

    def _acid_ring(self, world):
        """Кольцо шаров во все стороны, в нём есть брешь."""
        damage = settings.RING_DAMAGE * self.power
        gap = random.randrange(settings.RING_SHOTS)  # где начинается брешь
        for index in range(settings.RING_SHOTS):
            # % замыкает круг: брешь может начаться в конце и уйти в начало
            if (index - gap) % settings.RING_SHOTS < settings.RING_GAP:
                continue
            angle = 360 * index / settings.RING_SHOTS
            direction = pygame.math.Vector2(1, 0).rotate(angle)
            world.enemy_shots.add(AcidOrb(self.center, direction, damage))

    def _summon(self, world):
        """Зовёт скатов, если их ещё мало."""
        rays = sum(isinstance(enemy, Stingray) for enemy in world.enemies)
        for number in range(settings.BOSS_SUMMON):
            if rays + number >= settings.BOSS_STINGRAY_LIMIT:
                break
            side = 1 if number % 2 == 0 else -1
            x = self.position.x + side * 140
            world.enemies.add(
                Stingray((x, settings.SPAWN_SKY_Y), world.clock)
            )

    # --- движение и отрисовка ---

    def move(self, dt, platforms):
        """Босс слишком тяжёл для платформ: только земля или полёт."""
        if self.gravity == 0:
            self.position += self.velocity * dt
            self.position.y = min(self.position.y, settings.GROUND_Y)
            self.keep_inside_world()
        else:
            self.move_and_fall(dt, ())

    def draw(self, surface, camera_x):
        """Тень в небесной фазе, затем сам босс без маленькой полоски."""
        if self.phase == "sky":
            warning = self.action == "warn"
            width = self.hitbox.width + (40 if warning else 0)
            shadow = pygame.Surface((width, 18), pygame.SRCALPHA)
            color = WARNING_COLOR if warning else SHADOW_COLOR
            pygame.draw.ellipse(shadow, color, shadow.get_rect())
            surface.blit(
                shadow,
                shadow.get_rect(
                    center=(self.position.x - camera_x, settings.GROUND_Y)
                ),
            )
        image = self.image
        if self.flash > 0:
            image = image.copy()
            image.fill((140, 140, 140), special_flags=pygame.BLEND_RGB_ADD)
        surface.blit(image, self.rect.move(-camera_x, 0))
