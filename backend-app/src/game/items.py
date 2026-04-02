# -*- coding: utf-8 -*-
"""道具精灵：护盾、散弹、炸弹"""

import pygame
from ..core.settings import SCREEN_HEIGHT, ITEM_SPEED, ITEM_SIZE, ItemType, FRAME_MS
from ..core.renderer import Renderer


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x: float, y: float, item_type: str):
        super().__init__()
        self.x = x
        self.y = y
        self.item_type = item_type
        self.speed = ITEM_SPEED
        self.size = ITEM_SIZE
        self.glow_cycle = 0.0
        self.image = pygame.Surface((self.size * 3, self.size * 3), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(x), int(y)))

    def update(self, dt_ms: int = 0):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        self.y += self.speed * scale
        self.glow_cycle += 0.12 * scale
        self.rect.center = (int(self.x), int(self.y))
        if self.y > SCREEN_HEIGHT + 30:
            self.kill()

    def draw(self, surface):
        Renderer.draw_item(surface, self.x, self.y, self.size, self.item_type, self.glow_cycle)
