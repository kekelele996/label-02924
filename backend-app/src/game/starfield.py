# -*- coding: utf-8 -*-
"""视差星空背景"""

import random
import pygame
from ..core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, STAR_LAYERS, FRAME_MS


class Star:
    __slots__ = ("x", "y", "speed", "size", "color")

    def __init__(self, x, y, speed, size, color):
        self.x = x
        self.y = y
        self.speed = speed
        self.size = size
        self.color = color


class Starfield:
    def __init__(self):
        self.stars: list[Star] = []
        for layer in STAR_LAYERS:
            for _ in range(layer["count"]):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                sz = random.uniform(*layer["size_range"])
                self.stars.append(Star(x, y, layer["speed"], sz, layer["color"]))

    def update(self, dt_ms: int = 0):
        scale = dt_ms / FRAME_MS if dt_ms else 1.0
        for s in self.stars:
            s.y += s.speed * scale
            if s.y > SCREEN_HEIGHT + 2:
                s.y = -2
                s.x = random.randint(0, SCREEN_WIDTH)

    def draw(self, surface):
        for s in self.stars:
            if s.size <= 1:
                surface.set_at((int(s.x), int(s.y)), s.color)
            else:
                pygame.draw.circle(surface, s.color, (int(s.x), int(s.y)), int(s.size))
