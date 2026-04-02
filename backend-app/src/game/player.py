# -*- coding: utf-8 -*-
"""玩家飞机精灵"""

import pygame
from ..core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_SPEED, PLAYER_HP, PLAYER_LIVES,
    PLAYER_SHOOT_DELAY, PLAYER_SIZE, PLAYER_INVINCIBLE_TIME,
    PLAYER_HITBOX_SHRINK, SPREAD_DURATION, SHIELD_DURATION, ItemType,
    Colors, BULLET_SPEED, BULLET_SIZE, BULLET_PLAYER_DAMAGE,
    SPREAD_BULLET_COUNT, SPREAD_ANGLE, FRAME_MS,
)
from ..core.renderer import Renderer
from ..core.sound import SoundManager
from .bullets import PlayerBullet
import math


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = PLAYER_SIZE
        self.image = pygame.Surface((self.size + 16, self.size + 20), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 40

        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)

        self.hp = PLAYER_HP
        self.max_hp = PLAYER_HP
        self.lives = PLAYER_LIVES
        self.score = 0
        self.speed = PLAYER_SPEED

        self.shoot_delay = PLAYER_SHOOT_DELAY
        self.last_shot_time = 0
        self.engine_frame = 0

        self.invincible = False
        self.invincible_timer = 0
        self.blink_on = True

        self.shield_active = False
        self.shield_timer = 0
        self.shield_cycle = 0.0

        self.spread_active = False
        self.spread_timer = 0

        self.bombs = 0
        self.alive_flag = True

    @property
    def hitbox(self) -> pygame.Rect:
        s = PLAYER_HITBOX_SHRINK
        return self.rect.inflate(-s * 2, -s * 2)

    def take_damage(self, damage: int) -> bool:
        if self.invincible or self.shield_active:
            return False
        self.hp -= damage
        SoundManager.play("player_hit")
        if self.hp <= 0:
            self.hp = 0
            self.lives -= 1
            if self.lives > 0:
                self.hp = self.max_hp
                self.invincible = True
                self.invincible_timer = PLAYER_INVINCIBLE_TIME
                return False
            else:
                self.alive_flag = False
                return True
        self.invincible = True
        self.invincible_timer = PLAYER_INVINCIBLE_TIME
        return False

    def activate_shield(self):
        self.shield_active = True
        self.shield_timer = SHIELD_DURATION
        SoundManager.play("item_pickup")

    def activate_spread(self):
        self.spread_active = True
        self.spread_timer = SPREAD_DURATION
        SoundManager.play("item_pickup")

    def update(self, dt_ms: int, keys_pressed):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        dx, dy = 0, 0
        if keys_pressed[pygame.K_LEFT] or keys_pressed[pygame.K_a]:
            dx = -self.speed
        if keys_pressed[pygame.K_RIGHT] or keys_pressed[pygame.K_d]:
            dx = self.speed
        if keys_pressed[pygame.K_UP] or keys_pressed[pygame.K_w]:
            dy = -self.speed
        if keys_pressed[pygame.K_DOWN] or keys_pressed[pygame.K_s]:
            dy = self.speed

        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707

        self.x = max(self.size // 2 + 8, min(SCREEN_WIDTH - self.size // 2 - 8, self.x + dx * scale))
        self.y = max(self.size // 2 + 8, min(SCREEN_HEIGHT - self.size // 2 - 8, self.y + dy * scale))

        self.rect.center = (int(self.x), int(self.y))
        self.engine_frame += 1

        if self.invincible:
            self.invincible_timer -= dt_ms
            if self.invincible_timer <= 0:
                self.invincible = False
                self.blink_on = True
            else:
                self.blink_on = (self.invincible_timer // 80) % 2 == 0

        if self.shield_active:
            self.shield_timer -= dt_ms
            self.shield_cycle += 0.1
            if self.shield_timer <= 0:
                self.shield_active = False

        if self.spread_active:
            self.spread_timer -= dt_ms
            if self.spread_timer <= 0:
                self.spread_active = False

    def try_shoot(self, current_time: int, bullet_group: pygame.sprite.Group):
        if current_time - self.last_shot_time < self.shoot_delay:
            return
        self.last_shot_time = current_time

        if self.spread_active:
            SoundManager.play("shoot_spread")
            for i in range(SPREAD_BULLET_COUNT):
                angle_offset = (i - SPREAD_BULLET_COUNT // 2) * SPREAD_ANGLE
                rad = math.radians(-90 + angle_offset)
                vx = BULLET_SPEED * math.cos(rad)
                vy = BULLET_SPEED * math.sin(rad)
                b = PlayerBullet(self.x, self.y - self.size // 2, vx, vy, BULLET_PLAYER_DAMAGE)
                bullet_group.add(b)
        else:
            SoundManager.play("shoot")
            b = PlayerBullet(self.x, self.y - self.size // 2, 0, -BULLET_SPEED, BULLET_PLAYER_DAMAGE)
            bullet_group.add(b)

    def draw(self, surface):
        if self.invincible and not self.blink_on:
            return
        Renderer.draw_player(surface, self.x, self.y, self.size, self.engine_frame)
        if self.shield_active:
            Renderer.draw_shield_bubble(surface, self.x, self.y, self.size // 2 + 10, self.shield_cycle)

    def reset(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 60
        self.rect.center = (int(self.x), int(self.y))
        self.hp = self.max_hp
        self.lives = PLAYER_LIVES
        self.score = 0
        self.invincible = False
        self.shield_active = False
        self.spread_active = False
        self.bombs = 0
        self.alive_flag = True
        self.engine_frame = 0
