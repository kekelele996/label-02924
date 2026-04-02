# -*- coding: utf-8 -*-
"""
全局游戏设置与常量

包含屏幕尺寸、FPS、颜色、敌机/道具参数、波次配置等。
"""

import os

# 显示与运行
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 720
FPS = 60
FRAME_MS = 1000 / FPS  # 参考帧间隔(ms)，用于 delta-time 缩放以保持帧率无关的速度
GAME_TITLE = "星际飞行大战"

# 路径（core/ 的父级为 src/，再父级为 backend-app）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
LEADERBOARD_FILE = os.path.join(DATA_DIR, "leaderboard.json")


class GameState:
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    LEADERBOARD = "leaderboard"


class Colors:
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)

    BG_TOP = (5, 5, 25)
    BG_BOTTOM = (15, 10, 40)

    PLAYER_BODY = (0, 220, 235)
    PLAYER_WING = (0, 180, 200)
    PLAYER_ENGINE = (255, 150, 50)
    PLAYER_ENGINE_CORE = (255, 255, 150)

    ENEMY_NORMAL = (60, 210, 80)
    ENEMY_NORMAL_DARK = (40, 160, 55)
    ENEMY_ELITE = (255, 180, 40)
    ENEMY_ELITE_DARK = (220, 140, 20)
    ENEMY_BOSS = (220, 40, 50)
    ENEMY_BOSS_DARK = (160, 20, 30)
    ENEMY_BOSS_DETAIL = (255, 80, 90)

    BULLET_PLAYER = (0, 240, 255)
    BULLET_PLAYER_GLOW = (100, 255, 255)
    BULLET_ENEMY = (255, 60, 100)
    BULLET_ENEMY_GLOW = (255, 120, 150)

    ITEM_SHIELD = (60, 140, 255)
    ITEM_SHIELD_GLOW = (120, 180, 255)
    ITEM_SPREAD = (255, 160, 30)
    ITEM_SPREAD_GLOW = (255, 200, 100)
    ITEM_BOMB = (255, 50, 60)
    ITEM_BOMB_GLOW = (255, 120, 120)

    EXPLOSION_WHITE = (255, 255, 240)
    EXPLOSION_YELLOW = (255, 230, 80)
    EXPLOSION_ORANGE = (255, 150, 40)
    EXPLOSION_RED = (255, 60, 30)

    UI_TEXT = (220, 225, 235)
    UI_TEXT_DIM = (140, 145, 160)
    UI_ACCENT = (0, 220, 235)
    UI_ACCENT_DIM = (0, 150, 170)
    UI_GOLD = (255, 215, 50)
    UI_DANGER = (255, 70, 70)
    UI_SUCCESS = (70, 220, 100)

    STAR_BRIGHT = (220, 225, 240)
    STAR_DIM = (120, 125, 145)
    STAR_FAINT = (70, 75, 90)

    HP_BAR_BG = (40, 20, 25)
    HP_BAR_FILL = (70, 200, 90)
    HP_BAR_LOW = (255, 70, 50)


PLAYER_SPEED = 5
PLAYER_HP = 100
PLAYER_LIVES = 3
PLAYER_SHOOT_DELAY = 150
PLAYER_SIZE = 36
PLAYER_INVINCIBLE_TIME = 2000
PLAYER_HITBOX_SHRINK = 6

BULLET_SPEED = 8
BULLET_PLAYER_DAMAGE = 1
BULLET_ENEMY_DAMAGE = 15
BULLET_SIZE = 4
SPREAD_BULLET_COUNT = 5
SPREAD_ANGLE = 12


class EnemyType:
    NORMAL = "normal"
    ELITE = "elite"
    BOSS = "boss"


ENEMY_STATS = {
    EnemyType.NORMAL: {
        "hp": 1,
        "speed": 2.5,
        "size": 28,
        "score": 100,
        "shoot_chance": 0,
        "item_drop_chance": 0.08,
    },
    EnemyType.ELITE: {
        "hp": 3,
        "speed": 2.0,
        "size": 36,
        "score": 300,
        "shoot_chance": 0.012,
        "item_drop_chance": 0.15,
    },
    EnemyType.BOSS: {
        "hp": 30,
        "speed": 1.5,
        "size": 72,
        "score": 1000,
        "shoot_chance": 0.03,
        "item_drop_chance": 0.5,
    },
}


class ItemType:
    SHIELD = "shield"
    SPREAD = "spread"
    BOMB = "bomb"


ITEM_SPEED = 2.0
ITEM_SIZE = 16
SHIELD_DURATION = 5000
SPREAD_DURATION = 6000

ITEM_DROP_WEIGHTS = {
    ItemType.SHIELD: 40,
    ItemType.SPREAD: 35,
    ItemType.BOMB: 25,
}

WAVE_SPAWN_INTERVAL = 700
WAVE_REST_TIME = 2500
BOSS_WAVE_INTERVAL = 5

EXPLOSION_PARTICLE_COUNT = 14
EXPLOSION_DURATION = 500
EXPLOSION_MAX_SPEED = 3.5

STAR_LAYERS = [
    {"count": 40, "speed": 0.5, "size_range": (1, 1), "color": Colors.STAR_FAINT},
    {"count": 25, "speed": 1.2, "size_range": (1, 2), "color": Colors.STAR_DIM},
    {"count": 15, "speed": 2.2, "size_range": (2, 3), "color": Colors.STAR_BRIGHT},
]

MAX_LEADERBOARD_ENTRIES = 10
