# -*- coding: utf-8 -*-
"""排行榜界面"""

import pygame
from ..core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, Colors
from ..core.renderer import Renderer
from ..core.sound import SoundManager
from ..core import storage


class LeaderboardScreen:
    def __init__(self):
        self.entries: list[dict] = []
        self.scroll_y = 0

    def load(self):
        self.entries = storage.load_leaderboard()
        self.scroll_y = 0

    def handle_event(self, event) -> str | None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                SoundManager.play("menu_confirm")
                return "menu"
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.scroll_y = max(0, self.scroll_y - 40)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                max_scroll = max(0, len(self.entries) * 42 - 400)
                self.scroll_y = min(max_scroll, self.scroll_y + 40)
        return None

    def update(self, dt_ms: int):
        pass

    def draw(self, surface):
        Renderer.draw_gradient_bg(surface)
        cx = SCREEN_WIDTH // 2

        Renderer.draw_text(surface, "排行榜", cx, 40, Colors.UI_ACCENT, 32, True, center=True)

        panel = pygame.Rect(30, 85, SCREEN_WIDTH - 60, SCREEN_HEIGHT - 140)
        Renderer.draw_panel(surface, panel)

        header_y = 100
        Renderer.draw_text(surface, "排名", 60, header_y, Colors.UI_TEXT_DIM, 14, True)
        Renderer.draw_text(surface, "名称", 120, header_y, Colors.UI_TEXT_DIM, 14, True)
        Renderer.draw_text(surface, "分数", 280, header_y, Colors.UI_TEXT_DIM, 14, True)
        Renderer.draw_text(surface, "波次", 370, header_y, Colors.UI_TEXT_DIM, 14, True)

        pygame.draw.line(surface, (*Colors.UI_ACCENT_DIM, 80), (50, header_y + 22), (SCREEN_WIDTH - 50, header_y + 22))

        if not self.entries:
            Renderer.draw_text(surface, "暂无记录", cx, 260, Colors.UI_TEXT_DIM, 18, center=True)
            Renderer.draw_text(surface, "开始游戏来创建你的第一条记录！", cx, 290, Colors.UI_TEXT_DIM, 13, center=True)
        else:
            clip = pygame.Rect(40, header_y + 25, SCREEN_WIDTH - 80, SCREEN_HEIGHT - 190)
            old_clip = surface.get_clip()
            surface.set_clip(clip)

            for i, entry in enumerate(self.entries):
                y = header_y + 34 + i * 42 - self.scroll_y
                if y < header_y + 20 or y > SCREEN_HEIGHT - 130:
                    continue

                rank_color = Colors.UI_GOLD if i == 0 else (
                    (200, 200, 210) if i == 1 else (
                        (200, 140, 80) if i == 2 else Colors.UI_TEXT
                    )
                )
                rank_labels = ["1st", "2nd", "3rd"]
                rank_text = rank_labels[i] if i < 3 else f"{i + 1}th"

                Renderer.draw_text(surface, rank_text, 65, y, rank_color, 16, i < 3)
                Renderer.draw_text(surface, entry.get("name", "---"), 120, y, Colors.UI_TEXT, 16)
                Renderer.draw_text(surface, f'{entry.get("score", 0):,}', 280, y, Colors.UI_GOLD, 16, True)
                Renderer.draw_text(surface, f'W{entry.get("wave", 0)}', 370, y, Colors.UI_TEXT_DIM, 14)

                date_str = entry.get("date", "")
                if date_str:
                    Renderer.draw_text(surface, date_str, 120, y + 18, Colors.UI_TEXT_DIM, 10)

            surface.set_clip(old_clip)

        Renderer.draw_text(
            surface, "按 ESC 或回车返回",
            cx, SCREEN_HEIGHT - 40, Colors.UI_TEXT_DIM, 13, center=True,
        )
