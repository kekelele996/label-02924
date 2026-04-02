# -*- coding: utf-8 -*-
"""
图形绘制工具

使用 Pygame 基本几何图形绘制玩家、敌机、子弹、道具、爆炸、UI 等，无外部图片依赖。
"""

import math
import os
import pygame
from .settings import Colors, ItemType

# 内嵌中文字体（Noto Sans CJK SC 静态 OTF，兼容性更好）
_APP_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_FONT_PATHS = (
    os.path.join(_APP_ROOT, "assets", "fonts", "NotoSansCJKsc-Regular.otf"),
    os.path.join(_APP_ROOT, "assets", "fonts", "NotoSansSC-Regular.ttf"),
)


class Renderer:
    _font_cache: dict = {}
    _bg_surface: pygame.Surface | None = None

    @classmethod
    def reset(cls):
        cls._font_cache.clear()
        cls._bg_surface = None

    @staticmethod
    def get_font(size: int, bold: bool = False) -> pygame.font.Font:
        """获取指定大小的字体，优先使用内嵌 Noto Sans CJK SC。"""
        key = (size, bold)
        if key not in Renderer._font_cache:
            font_loaded = False
            for path in _FONT_PATHS:
                if os.path.isfile(path):
                    try:
                        Renderer._font_cache[key] = pygame.font.Font(path, size)
                        font_loaded = True
                        break
                    except Exception:
                        continue
            if not font_loaded:
                try:
                    cjk = "PingFang SC,Microsoft YaHei,SimHei,WenQuanYi Micro Hei,sans-serif"
                    Renderer._font_cache[key] = pygame.font.SysFont(cjk, size, bold=bold)
                except OSError:
                    Renderer._font_cache[key] = pygame.font.Font(None, size)
        return Renderer._font_cache[key]

    @staticmethod
    def draw_text(surface, text, x, y, color, size=16, bold=False, center=False, right=False):
        font = Renderer.get_font(size, bold)
        ts = font.render(str(text), True, color)
        r = ts.get_rect()
        if center:
            r.center = (x, y)
        elif right:
            r.midright = (x, y)
        else:
            r.topleft = (x, y)
        surface.blit(ts, r)
        return r

    @staticmethod
    def draw_gradient_bg(surface):
        if Renderer._bg_surface is None or Renderer._bg_surface.get_size() != surface.get_size():
            w, h = surface.get_size()
            Renderer._bg_surface = pygame.Surface((w, h))
            top, bot = Colors.BG_TOP, Colors.BG_BOTTOM
            for y in range(h):
                ratio = y / h
                c = tuple(int(top[i] + (bot[i] - top[i]) * ratio) for i in range(3))
                pygame.draw.line(Renderer._bg_surface, c, (0, y), (w, y))
        surface.blit(Renderer._bg_surface, (0, 0))

    @staticmethod
    def draw_player(surface, x, y, size, engine_frame=0):
        half = size // 2
        ix, iy = int(x), int(y)

        body = [(ix, iy - half), (ix - half + 4, iy + half - 4), (ix + half - 4, iy + half - 4)]
        pygame.draw.polygon(surface, Colors.PLAYER_BODY, body)
        pygame.draw.polygon(surface, Colors.PLAYER_WING, body, 2)

        lw = [(ix - half + 6, iy + 4), (ix - half - 6, iy + half), (ix - 4, iy + half - 6)]
        rw = [(ix + half - 6, iy + 4), (ix + half + 6, iy + half), (ix + 4, iy + half - 6)]
        pygame.draw.polygon(surface, Colors.PLAYER_WING, lw)
        pygame.draw.polygon(surface, Colors.PLAYER_WING, rw)

        pygame.draw.circle(surface, (150, 230, 255), (ix, iy - 2), 5)
        pygame.draw.circle(surface, (200, 240, 255), (ix, iy - 3), 3)

        fl = 8 + (engine_frame % 6) * 2
        fp = [(ix - 6, iy + half - 4), (ix, iy + half - 4 + fl), (ix + 6, iy + half - 4)]
        pygame.draw.polygon(surface, Colors.PLAYER_ENGINE, fp)
        ifp = [(ix - 3, iy + half - 4), (ix, iy + half - 4 + fl - 4), (ix + 3, iy + half - 4)]
        pygame.draw.polygon(surface, Colors.PLAYER_ENGINE_CORE, ifp)

    @staticmethod
    def draw_shield_bubble(surface, x, y, radius, cycle):
        alpha = int(80 + 40 * math.sin(cycle))
        ss = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
        cx, cy = radius + 2, radius + 2
        pygame.draw.circle(ss, (60, 140, 255, alpha), (cx, cy), radius, 2)
        pygame.draw.circle(ss, (120, 180, 255, alpha // 2), (cx, cy), radius - 3, 1)
        surface.blit(ss, (int(x) - radius - 2, int(y) - radius - 2))

    @staticmethod
    def draw_enemy_normal(surface, x, y, size):
        half = size // 2
        ix, iy = int(x), int(y)
        pts = [
            (ix, iy + half),
            (ix - half, iy - half + 4),
            (ix - half + 6, iy - half),
            (ix + half - 6, iy - half),
            (ix + half, iy - half + 4),
        ]
        pygame.draw.polygon(surface, Colors.ENEMY_NORMAL, pts)
        pygame.draw.polygon(surface, Colors.ENEMY_NORMAL_DARK, pts, 2)
        pygame.draw.circle(surface, (100, 230, 120), (ix, iy), 4)

    @staticmethod
    def draw_enemy_elite(surface, x, y, size, pulse=0.0):
        half = size // 2
        ix, iy = int(x), int(y)
        gs = int(2 * math.sin(pulse))
        pts = []
        for i in range(5):
            a = math.radians(90 + i * 72)
            pts.append((ix + int((half + gs) * math.cos(a)), iy - int((half + gs) * math.sin(a))))
        pygame.draw.polygon(surface, Colors.ENEMY_ELITE, pts)
        pygame.draw.polygon(surface, Colors.ENEMY_ELITE_DARK, pts, 2)
        pygame.draw.circle(surface, (255, 220, 100), (ix, iy), 6)
        pygame.draw.circle(surface, (255, 255, 180), (ix, iy), 3)

    @staticmethod
    def draw_enemy_boss(surface, x, y, size, rotation=0.0):
        half = size // 2
        ix, iy = int(x), int(y)
        pts = []
        for i in range(8):
            a = math.radians(rotation + i * 45)
            pts.append((ix + int(half * math.cos(a)), iy + int(half * math.sin(a))))
        pygame.draw.polygon(surface, Colors.ENEMY_BOSS, pts)
        pygame.draw.polygon(surface, Colors.ENEMY_BOSS_DARK, pts, 3)

        inner = []
        for i in range(6):
            a = math.radians(-rotation * 0.5 + i * 60)
            inner.append((ix + int(half * 0.45 * math.cos(a)), iy + int(half * 0.45 * math.sin(a))))
        pygame.draw.polygon(surface, Colors.ENEMY_BOSS_DETAIL, inner, 2)
        pygame.draw.circle(surface, (255, 100, 110), (ix, iy), 10)
        pygame.draw.circle(surface, (255, 180, 180), (ix, iy), 5)

    @staticmethod
    def draw_boss_hp_bar(surface, x, y, width, ratio):
        h = 6
        ix = int(x) - width // 2
        iy = int(y)
        bg = pygame.Rect(ix, iy, width, h)
        pygame.draw.rect(surface, Colors.HP_BAR_BG, bg)
        hw = max(0, int(width * ratio))
        if hw > 0:
            c = Colors.ENEMY_BOSS if ratio > 0.3 else (255, 60, 30)
            pygame.draw.rect(surface, c, pygame.Rect(ix, iy, hw, h))
        pygame.draw.rect(surface, Colors.ENEMY_BOSS_DETAIL, bg, 1)

    @staticmethod
    def draw_bullet(surface, x, y, size, color, glow_color):
        ix, iy = int(x), int(y)
        gs = pygame.Surface((size * 6, size * 6), pygame.SRCALPHA)
        pygame.draw.circle(gs, (*glow_color, 50), (size * 3, size * 3), size * 3)
        surface.blit(gs, (ix - size * 3, iy - size * 3))
        pygame.draw.circle(surface, color, (ix, iy), size)
        pygame.draw.circle(surface, Colors.WHITE, (ix, iy), max(1, size - 2))

    @staticmethod
    def draw_item(surface, x, y, size, item_type, cycle):
        ix, iy = int(x), int(y)
        gs = int(3 * math.sin(cycle))

        if item_type == ItemType.SHIELD:
            pygame.draw.circle(surface, Colors.ITEM_SHIELD_GLOW, (ix, iy), size + gs + 3, 2)
            pygame.draw.circle(surface, Colors.ITEM_SHIELD, (ix, iy), size)
            pygame.draw.circle(surface, Colors.WHITE, (ix, iy), size // 3)
        elif item_type == ItemType.SPREAD:
            pts = [(ix, iy - size - gs), (ix + size, iy), (ix, iy + size + gs), (ix - size, iy)]
            pygame.draw.polygon(surface, Colors.ITEM_SPREAD, pts)
            pygame.draw.polygon(surface, Colors.ITEM_SPREAD_GLOW, pts, 2)
            pygame.draw.circle(surface, Colors.WHITE, (ix, iy), 3)
        elif item_type == ItemType.BOMB:
            r = size + gs
            pygame.draw.circle(surface, Colors.ITEM_BOMB_GLOW, (ix, iy), r + 4, 2)
            pygame.draw.circle(surface, Colors.ITEM_BOMB, (ix, iy), r)
            pygame.draw.line(surface, (255, 255, 200), (ix - r + 3, iy), (ix + r - 3, iy), 2)
            pygame.draw.line(surface, (255, 255, 200), (ix, iy - r + 3), (ix, iy + r - 3), 2)

    @staticmethod
    def draw_panel(surface, rect, bg=(20, 22, 45, 230), border=(0, 220, 235, 80)):
        p = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(p, bg, p.get_rect(), border_radius=10)
        pygame.draw.rect(p, border, p.get_rect(), 2, border_radius=10)
        surface.blit(p, rect.topleft)

    @staticmethod
    def draw_hp_bar(surface, x, y, width, height, ratio, border_color=Colors.UI_ACCENT_DIM):
        ix, iy = int(x), int(y)
        bg = pygame.Rect(ix, iy, width, height)
        pygame.draw.rect(surface, Colors.HP_BAR_BG, bg, border_radius=3)
        fw = max(0, int(width * max(0, min(1, ratio))))
        if fw > 0:
            c = Colors.HP_BAR_FILL if ratio > 0.3 else Colors.HP_BAR_LOW
            pygame.draw.rect(surface, c, pygame.Rect(ix, iy, fw, height), border_radius=3)
        pygame.draw.rect(surface, border_color, bg, 1, border_radius=3)
