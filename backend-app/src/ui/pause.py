# -*- coding: utf-8 -*-
"""暂停界面"""

import pygame
from ..core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, Colors
from ..core.renderer import Renderer
from ..core.sound import SoundManager


class PauseScreen:
    ITEMS = ["继续游戏", "返回主菜单"]

    def __init__(self):
        self.selected = 0

    def reset(self):
        self.selected = 0

    def handle_event(self, event) -> str | None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "resume"
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.ITEMS)
                SoundManager.play("menu_select")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.ITEMS)
                SoundManager.play("menu_select")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                SoundManager.play("menu_confirm")
                return ["resume", "menu"][self.selected]
        return None

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 5, 20, 180))
        surface.blit(overlay, (0, 0))

        cx = SCREEN_WIDTH // 2
        panel = pygame.Rect(cx - 140, 220, 280, 220)
        Renderer.draw_panel(surface, panel)

        Renderer.draw_text(surface, "游戏暂停", cx, 250, Colors.UI_ACCENT, 28, True, center=True)

        for i, item in enumerate(self.ITEMS):
            y = 320 + i * 55
            is_sel = i == self.selected
            color = Colors.UI_ACCENT if is_sel else Colors.UI_TEXT_DIM
            size = 22 if is_sel else 18

            if is_sel:
                sr = pygame.Rect(cx - 90, y - 14, 180, 34)
                Renderer.draw_panel(surface, sr, (30, 32, 60, 160), (*Colors.UI_ACCENT, 100))

            Renderer.draw_text(surface, item, cx, y, color, size, is_sel, center=True)
