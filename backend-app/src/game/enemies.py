# -*- coding: utf-8 -*-
"""敌机精灵：普通机、精英机、Boss 机"""

import math
import random
import pygame
from ..core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, EnemyType, ENEMY_STATS,
    Colors, BULLET_ENEMY_DAMAGE, ItemType, ITEM_DROP_WEIGHTS, FRAME_MS,
)
from ..core.renderer import Renderer
from ..core.sound import SoundManager
from .bullets import EnemyBullet


class BaseEnemy(pygame.sprite.Sprite):
    enemy_type = EnemyType.NORMAL

    def __init__(self, x: float, y: float, difficulty_mult: float = 1.0):
        super().__init__()
        stats = ENEMY_STATS[self.enemy_type]
        self.x = x
        self.y = y
        self.hp = int(stats["hp"] * difficulty_mult)
        self.max_hp = self.hp
        self.base_speed = stats["speed"]
        self.speed = stats["speed"] * min(difficulty_mult, 2.0)
        self.size = stats["size"]
        self.score_value = int(stats["score"] * difficulty_mult)
        self.shoot_chance = stats["shoot_chance"] * min(difficulty_mult, 2.0)
        self.item_drop_chance = stats["item_drop_chance"]
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(x), int(y)))
        self.spawn_time = pygame.time.get_ticks()

    def take_damage(self, damage: int) -> bool:
        self.hp -= damage
        if self.hp <= 0:
            self.hp = 0
            return True
        SoundManager.play("hit")
        return False

    def try_shoot(self, bullet_group: pygame.sprite.Group, player_x: float, player_y: float):
        if random.random() < self.shoot_chance:
            dx = player_x - self.x
            dy = player_y - self.y
            dist = max(1, math.hypot(dx, dy))
            speed = 3.5
            vx = dx / dist * speed
            vy = dy / dist * speed
            b = EnemyBullet(self.x, self.y + self.size // 2, vx, vy, BULLET_ENEMY_DAMAGE)
            bullet_group.add(b)

    def roll_item_drop(self) -> str | None:
        if random.random() > self.item_drop_chance:
            return None
        total = sum(ITEM_DROP_WEIGHTS.values())
        r = random.randint(1, total)
        cumulative = 0
        for item_type, weight in ITEM_DROP_WEIGHTS.items():
            cumulative += weight
            if r <= cumulative:
                return item_type
        return ItemType.SHIELD

    def _sync_rect(self):
        self.rect.center = (int(self.x), int(self.y))

    def is_offscreen(self) -> bool:
        return self.y > SCREEN_HEIGHT + self.size + 20


class NormalEnemy(BaseEnemy):
    enemy_type = EnemyType.NORMAL

    def __init__(self, x, y, difficulty_mult=1.0):
        super().__init__(x, y, difficulty_mult)
        self.drift_x = random.uniform(-0.5, 0.5)

    def update(self, dt_ms: int = 0):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        self.y += self.speed * scale
        self.x += self.drift_x * scale
        self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
        self._sync_rect()
        if self.is_offscreen():
            self.kill()

    def draw(self, surface):
        Renderer.draw_enemy_normal(surface, self.x, self.y, self.size)


class EliteEnemy(BaseEnemy):
    enemy_type = EnemyType.ELITE

    def __init__(self, x, y, difficulty_mult=1.0):
        super().__init__(x, y, difficulty_mult)
        self.center_x = x
        self.phase = random.uniform(0, math.pi * 2)
        self.amplitude = random.uniform(40, 80)
        self.freq = random.uniform(0.015, 0.03)
        self.pulse = 0.0

    def update(self, dt_ms: int = 0):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        self.y += self.speed * scale
        self.phase += self.freq * dt_ms
        self.x = self.center_x + self.amplitude * math.sin(self.phase)
        self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
        self.pulse += 0.08 * scale
        self._sync_rect()
        if self.is_offscreen():
            self.kill()

    def draw(self, surface):
        Renderer.draw_enemy_elite(surface, self.x, self.y, self.size, self.pulse)


class BossEnemy(BaseEnemy):
    enemy_type = EnemyType.BOSS

    def __init__(self, x, y, difficulty_mult=1.0):
        super().__init__(x, y, difficulty_mult)
        self.hp = int(30 * difficulty_mult)
        self.max_hp = self.hp
        self.target_y = 100
        self.entering = True
        self.patrol_dir = 1
        self.rotation = 0.0
        self.charge_timer = 0
        self.charge_cooldown = 4000
        self.charging = False
        self.charge_target_y = 0
        self.original_y = self.target_y
        self.shoot_pattern_timer = 0

    def update(self, dt_ms: int = 0):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        self.rotation += 0.8 * scale

        if self.entering:
            self.y += self.speed * scale
            if self.y >= self.target_y:
                self.y = self.target_y
                self.entering = False
            self._sync_rect()
            return

        if self.charging:
            self.y += 3.5 * scale
            if self.y >= self.charge_target_y:
                self.charging = False
                self.y = self.target_y
                self.charge_timer = 0
            self._sync_rect()
            return

        self.x += self.speed * self.patrol_dir * scale
        if self.x >= SCREEN_WIDTH - self.size - 20:
            self.patrol_dir = -1
        elif self.x <= self.size + 20:
            self.patrol_dir = 1

        self.charge_timer += dt_ms
        if self.charge_timer >= self.charge_cooldown:
            self.charging = True
            self.charge_target_y = self.y + 120

        self.shoot_pattern_timer += dt_ms
        self._sync_rect()

    def try_shoot(self, bullet_group, player_x, player_y):
        if self.entering:
            return
        if self.shoot_pattern_timer >= 800:
            self.shoot_pattern_timer = 0
            spread = 5
            for i in range(spread):
                angle = math.radians(60 + i * (60 / (spread - 1)))
                speed = 3.0
                vx = speed * math.cos(angle)
                vy = speed * math.sin(angle)
                b = EnemyBullet(self.x, self.y + self.size // 2, vx, vy, BULLET_ENEMY_DAMAGE)
                bullet_group.add(b)

        if random.random() < self.shoot_chance:
            dx = player_x - self.x
            dy = player_y - self.y
            dist = max(1, math.hypot(dx, dy))
            speed = 4.0
            vx = dx / dist * speed
            vy = dy / dist * speed
            b = EnemyBullet(self.x, self.y + self.size // 2, vx, vy, BULLET_ENEMY_DAMAGE)
            bullet_group.add(b)

    def draw(self, surface):
        Renderer.draw_enemy_boss(surface, self.x, self.y, self.size, self.rotation)
        bar_y = self.y - self.size // 2 - 14
        Renderer.draw_boss_hp_bar(surface, self.x, bar_y, self.size + 20, self.hp / self.max_hp)
