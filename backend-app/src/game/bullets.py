# -*- coding: utf-8 -*-
"""子弹精灵：玩家子弹与敌方子弹"""

import pygame
from ..core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BULLET_SIZE, Colors, FRAME_MS,
)
from ..core.renderer import Renderer


class PlayerBullet(pygame.sprite.Sprite):
    def __init__(self, x: float, y: float, vx: float, vy: float, damage: int):
        super().__init__()
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.size = BULLET_SIZE
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(x), int(y)))

    def update(self, dt_ms: int = 0):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        self.x += self.vx * scale
        self.y += self.vy * scale
        self.rect.center = (int(self.x), int(self.y))
        if (self.y < -20 or self.y > SCREEN_HEIGHT + 20 or
                self.x < -20 or self.x > SCREEN_WIDTH + 20):
            self.kill()

    def draw(self, surface):
        Renderer.draw_bullet(surface, self.x, self.y, self.size,
                             Colors.BULLET_PLAYER, Colors.BULLET_PLAYER_GLOW)


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x: float, y: float, vx: float, vy: float, damage: int):
        super().__init__()
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.size = BULLET_SIZE + 1
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(x), int(y)))

    def update(self, dt_ms: int = 0):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        self.x += self.vx * scale
        self.y += self.vy * scale
        self.rect.center = (int(self.x), int(self.y))
        if (self.y < -20 or self.y > SCREEN_HEIGHT + 20 or
                self.x < -20 or self.x > SCREEN_WIDTH + 20):
            self.kill()

    def draw(self, surface):
        Renderer.draw_bullet(surface, self.x, self.y, self.size,
                             Colors.BULLET_ENEMY, Colors.BULLET_ENEMY_GLOW)
