# -*- coding: utf-8 -*-
"""主菜单界面"""

import math
import pygame
from ..core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, Colors, GAME_TITLE
from ..core.renderer import Renderer
from ..core.sound import SoundManager


class MainMenu:
    ITEMS = ["开始游戏", "排行榜", "退出"]

    def __init__(self):
        self.selected = 0
        self.title_y_offset = 0.0
        self.star_cycle = 0.0
        self.fade_alpha = 255
        self.fading_in = True

    def reset(self):
        self.selected = 0
        self.fade_alpha = 255
        self.fading_in = True

    def handle_event(self, event) -> str | None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.ITEMS)
                SoundManager.play("menu_select")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.ITEMS)
                SoundManager.play("menu_select")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                SoundManager.play("menu_confirm")
                return ["start", "leaderboard", "quit"][self.selected]
        return None

    def update(self, dt_ms: int):
        self.title_y_offset += 0.03
        self.star_cycle += 0.02
        if self.fading_in:
            self.fade_alpha = max(0, self.fade_alpha - 8)
            if self.fade_alpha <= 0:
                self.fading_in = False

    def draw(self, surface):
        Renderer.draw_gradient_bg(surface)
        cx = SCREEN_WIDTH // 2

        title_y = 160 + int(6 * math.sin(self.title_y_offset))
        Renderer.draw_text(surface, GAME_TITLE, cx, title_y, Colors.UI_ACCENT, 38, True, center=True)

        sub_y = title_y + 50
        Renderer.draw_text(surface, "SPACE STRIKER", cx, sub_y, Colors.UI_TEXT_DIM, 14, center=True)

        for i, item in enumerate(self.ITEMS):
            y = 340 + i * 60
            is_sel = i == self.selected
            color = Colors.UI_ACCENT if is_sel else Colors.UI_TEXT_DIM
            size = 24 if is_sel else 20

            if is_sel:
                pw = 200
                pr = pygame.Rect(cx - pw // 2, y - 18, pw, 40)
                Renderer.draw_panel(surface, pr, (20, 22, 50, 180), (*Colors.UI_ACCENT, 120))

            Renderer.draw_text(surface, item, cx, y, color, size, is_sel, center=True)

        hint_y = SCREEN_HEIGHT - 50
        Renderer.draw_text(
            surface, "方向键选择  回车确认  M静音",
            cx, hint_y, Colors.UI_TEXT_DIM, 12, center=True,
        )

        deco_y = 560
        for i in range(5):
            bx = int(cx + 120 * math.cos(self.star_cycle + i * 1.26))
            by = int(deco_y + 30 * math.sin(self.star_cycle * 1.5 + i * 1.26))
            alpha = int(80 + 40 * math.sin(self.star_cycle * 2 + i))
            ds = pygame.Surface((6, 6), pygame.SRCALPHA)
            pygame.draw.circle(ds, (*Colors.UI_ACCENT, alpha), (3, 3), 3)
            surface.blit(ds, (bx - 3, by - 3))

        if self.fade_alpha > 0:
            fo = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fo.fill((0, 0, 0, self.fade_alpha))
            surface.blit(fo, (0, 0))
