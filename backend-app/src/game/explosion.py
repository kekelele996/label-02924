# -*- coding: utf-8 -*-
"""爆炸粒子特效"""

import math
import random
import pygame
from ..core.settings import (
    EXPLOSION_PARTICLE_COUNT, EXPLOSION_DURATION, EXPLOSION_MAX_SPEED, Colors,
)


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "radius", "max_radius", "life", "max_life", "color_idx")

    def __init__(self, x, y, vx, vy, radius, life):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.max_radius = radius
        self.life = life
        self.max_life = life
        self.color_idx = 0


EXPLOSION_COLORS = [
    Colors.EXPLOSION_WHITE,
    Colors.EXPLOSION_YELLOW,
    Colors.EXPLOSION_ORANGE,
    Colors.EXPLOSION_RED,
]


class Explosion:
    def __init__(self, x: float, y: float, scale: float = 1.0):
        self.x = x
        self.y = y
        self.particles: list[Particle] = []
        self.alive = True
        self.flash_timer = 40

        count = int(EXPLOSION_PARTICLE_COUNT * scale)
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(0.5, EXPLOSION_MAX_SPEED * scale)
            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)
            radius = random.uniform(2, 5 * scale)
            life = random.uniform(EXPLOSION_DURATION * 0.5, EXPLOSION_DURATION)
            self.particles.append(Particle(x, y, vx, vy, radius, life))

    def update(self, dt_ms: int):
        if self.flash_timer > 0:
            self.flash_timer -= dt_ms

        still_alive = False
        for p in self.particles:
            if p.life <= 0:
                continue
            p.life -= dt_ms
            if p.life <= 0:
                p.life = 0
                continue
            still_alive = True
            p.x += p.vx
            p.y += p.vy
            p.vx *= 0.96
            p.vy *= 0.96

            ratio = p.life / p.max_life
            p.radius = p.max_radius * ratio
            p.color_idx = min(3, int((1 - ratio) * 4))

        self.alive = still_alive

    def draw(self, surface):
        if self.flash_timer > 0:
            fs = pygame.Surface((60, 60), pygame.SRCALPHA)
            alpha = min(255, int(self.flash_timer * 6))
            pygame.draw.circle(fs, (255, 255, 240, alpha), (30, 30), 30)
            surface.blit(fs, (int(self.x) - 30, int(self.y) - 30))

        for p in self.particles:
            if p.life <= 0 or p.radius < 0.5:
                continue
            color = EXPLOSION_COLORS[p.color_idx]
            alpha = min(255, int((p.life / p.max_life) * 255))
            ps = pygame.Surface((int(p.radius * 2 + 2), int(p.radius * 2 + 2)), pygame.SRCALPHA)
            r = max(1, int(p.radius))
            pygame.draw.circle(ps, (*color, alpha), (r + 1, r + 1), r)
            surface.blit(ps, (int(p.x) - r - 1, int(p.y) - r - 1))
