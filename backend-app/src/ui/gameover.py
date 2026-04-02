# -*- coding: utf-8 -*-
"""游戏结束界面：显示分数，高分时输入名字"""

import pygame
from ..core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, Colors
from ..core.renderer import Renderer
from ..core.sound import SoundManager
from ..core import storage


class GameOverScreen:
    def __init__(self):
        self.score = 0
        self.wave = 0
        self.is_high_score = False
        self.name_input = ""
        self.name_submitted = False
        self.cursor_blink = 0
        self.fade_alpha = 0
        self.selected = 0

    ITEMS = ["再来一局", "返回主菜单"]

    def setup(self, score: int, wave: int):
        self.score = score
        self.wave = wave
        self.is_high_score = storage.is_high_score(score)
        self.name_input = ""
        self.name_submitted = False
        self.cursor_blink = 0
        self.fade_alpha = 0
        self.selected = 0
        SoundManager.play("game_over")

    def handle_event(self, event) -> str | None:
        if event.type != pygame.KEYDOWN:
            return None

        if self.is_high_score and not self.name_submitted:
            if event.key == pygame.K_RETURN and len(self.name_input) > 0:
                storage.add_score(self.name_input.strip(), self.score, self.wave)
                self.name_submitted = True
                SoundManager.play("menu_confirm")
            elif event.key == pygame.K_BACKSPACE:
                self.name_input = self.name_input[:-1]
            elif event.unicode and len(self.name_input) < 10:
                ch = event.unicode
                if ch.isprintable() and ch != " " or (ch == " " and len(self.name_input) > 0):
                    self.name_input += ch
            return None

        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.ITEMS)
            SoundManager.play("menu_select")
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.ITEMS)
            SoundManager.play("menu_select")
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            SoundManager.play("menu_confirm")
            return ["restart", "menu"][self.selected]
        elif event.key == pygame.K_ESCAPE:
            return "menu"
        return None

    def update(self, dt_ms: int):
        self.fade_alpha = min(255, self.fade_alpha + 6)
        self.cursor_blink += dt_ms

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 5, 15, min(200, self.fade_alpha)))
        surface.blit(overlay, (0, 0))

        cx = SCREEN_WIDTH // 2

        panel_h = 380 if self.is_high_score and not self.name_submitted else 320
        panel = pygame.Rect(cx - 160, 140, 320, panel_h)
        Renderer.draw_panel(surface, panel)

        Renderer.draw_text(surface, "游戏结束", cx, 170, Colors.UI_DANGER, 32, True, center=True)

        y_base = 220
        Renderer.draw_text(surface, f"最终得分", cx, y_base, Colors.UI_TEXT_DIM, 14, center=True)
        Renderer.draw_text(surface, f"{self.score:,}", cx, y_base + 28, Colors.UI_GOLD, 36, True, center=True)
        Renderer.draw_text(surface, f"到达第 {self.wave} 波", cx, y_base + 70, Colors.UI_TEXT_DIM, 14, center=True)

        if self.is_high_score and not self.name_submitted:
            ny = y_base + 100
            Renderer.draw_text(surface, "新纪录！输入你的名字：", cx, ny, Colors.UI_ACCENT, 16, center=True)

            input_y = ny + 30
            input_rect = pygame.Rect(cx - 100, input_y, 200, 34)
            Renderer.draw_panel(surface, input_rect, (10, 12, 35, 240), (*Colors.UI_ACCENT, 150))

            display_text = self.name_input
            if (self.cursor_blink // 500) % 2 == 0:
                display_text += "|"
            Renderer.draw_text(surface, display_text, cx, input_y + 17, Colors.WHITE, 18, center=True)

            Renderer.draw_text(surface, "按回车确认", cx, input_y + 45, Colors.UI_TEXT_DIM, 12, center=True)
            return

        menu_y = y_base + 110
        if self.is_high_score and self.name_submitted:
            Renderer.draw_text(surface, "已保存到排行榜！", cx, menu_y - 10, Colors.UI_SUCCESS, 14, center=True)
            menu_y += 20

        for i, item in enumerate(self.ITEMS):
            y = menu_y + i * 50
            is_sel = i == self.selected
            color = Colors.UI_ACCENT if is_sel else Colors.UI_TEXT_DIM
            size = 22 if is_sel else 18
            if is_sel:
                sr = pygame.Rect(cx - 90, y - 14, 180, 34)
                Renderer.draw_panel(surface, sr, (30, 32, 60, 160), (*Colors.UI_ACCENT, 100))
            Renderer.draw_text(surface, item, cx, y, color, size, is_sel, center=True)
