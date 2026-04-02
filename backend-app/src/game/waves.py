# -*- coding: utf-8 -*-
"""波次/关卡管理器"""

import random
import pygame
from ..core.settings import (
    SCREEN_WIDTH, EnemyType, WAVE_SPAWN_INTERVAL, WAVE_REST_TIME, BOSS_WAVE_INTERVAL,
)
from ..core.sound import SoundManager
from .enemies import NormalEnemy, EliteEnemy, BossEnemy


def _build_wave_def(wave_num: int) -> list[str]:
    """根据波次号生成敌机编队列表"""
    if wave_num % BOSS_WAVE_INTERVAL == 0:
        composition = [EnemyType.BOSS]
        normals = min(2 + wave_num // 5, 6)
        for _ in range(normals):
            composition.append(EnemyType.NORMAL)
        return composition

    base_normal = 3 + wave_num
    base_elite = max(0, (wave_num - 2) // 2)
    base_normal = min(base_normal, 12)
    base_elite = min(base_elite, 5)

    composition = []
    for _ in range(base_normal):
        composition.append(EnemyType.NORMAL)
    for _ in range(base_elite):
        composition.append(EnemyType.ELITE)
    random.shuffle(composition)
    return composition


class WaveManager:
    def __init__(self):
        self.wave_num = 0
        self.spawn_queue: list[str] = []
        self.spawn_timer = 0
        self.rest_timer = 0
        self.resting = True
        self.all_enemies_dead = True
        self.wave_active = False
        self.boss_alive = False
        self.difficulty_mult = 1.0
        self.wave_cleared_callback = None

    def reset(self):
        self.wave_num = 0
        self.spawn_queue.clear()
        self.spawn_timer = 0
        self.rest_timer = 0
        self.resting = True
        self.wave_active = False
        self.boss_alive = False
        self.difficulty_mult = 1.0

    def start_next_wave(self):
        self.wave_num += 1
        self.difficulty_mult = 1.0 + (self.wave_num - 1) * 0.15
        self.spawn_queue = _build_wave_def(self.wave_num)
        self.spawn_timer = 0
        self.resting = False
        self.wave_active = True
        self.boss_alive = EnemyType.BOSS in self.spawn_queue

    def update(self, dt_ms: int, enemy_group: pygame.sprite.Group) -> list:
        spawned = []

        if self.resting:
            self.rest_timer += dt_ms
            if self.rest_timer >= WAVE_REST_TIME:
                self.rest_timer = 0
                self.start_next_wave()
            return spawned

        if self.spawn_queue:
            self.spawn_timer += dt_ms
            if self.spawn_timer >= WAVE_SPAWN_INTERVAL:
                self.spawn_timer = 0
                enemy_type = self.spawn_queue.pop(0)
                enemy = self._create_enemy(enemy_type)
                if enemy:
                    enemy_group.add(enemy)
                    spawned.append(enemy)

        if not self.spawn_queue and len(enemy_group) == 0:
            if self.wave_active:
                self.wave_active = False
                self.resting = True
                self.rest_timer = 0
                self.boss_alive = False
                SoundManager.play("wave_clear")
                if self.wave_cleared_callback:
                    self.wave_cleared_callback(self.wave_num)

        return spawned

    def _create_enemy(self, enemy_type: str):
        margin = 60
        x = random.randint(margin, SCREEN_WIDTH - margin)
        y = -40

        if enemy_type == EnemyType.NORMAL:
            return NormalEnemy(x, y, self.difficulty_mult)
        elif enemy_type == EnemyType.ELITE:
            return EliteEnemy(x, y, self.difficulty_mult)
        elif enemy_type == EnemyType.BOSS:
            return BossEnemy(SCREEN_WIDTH // 2, y, self.difficulty_mult)
        return None

    @property
    def is_boss_wave(self) -> bool:
        return self.wave_num > 0 and self.wave_num % BOSS_WAVE_INTERVAL == 0
