# -*- coding: utf-8 -*-
"""游戏内 HUD：分数、血量、生命、波次、道具状态"""

import pygame
from ..core.settings import SCREEN_WIDTH, Colors, PLAYER_HP
from ..core.renderer import Renderer


class HUD:
    def __init__(self):
        self.wave_announce_timer = 0
        self.wave_announce_text = ""
        self.combo_display = 0
        self.combo_timer = 0
        self.score_display = 0

    def announce_wave(self, wave_num: int, is_boss: bool):
        if is_boss:
            self.wave_announce_text = f"BOSS 来袭！第 {wave_num} 波"
        else:
            self.wave_announce_text = f"第 {wave_num} 波"
        self.wave_announce_timer = 2000

    def update(self, dt_ms: int, player):
        if self.wave_announce_timer > 0:
            self.wave_announce_timer -= dt_ms

        target = player.score
        diff = target - self.score_display
        if abs(diff) > 1:
            self.score_display += int(diff * 0.15) or (1 if diff > 0 else -1)
        else:
            self.score_display = target

    def draw(self, surface, player, wave_num: int):
        Renderer.draw_text(surface, f"分数 {self.score_display:,}", 12, 10, Colors.UI_GOLD, 18, True)
        Renderer.draw_text(surface, f"波次 {wave_num}", SCREEN_WIDTH - 12, 10, Colors.UI_TEXT, 16, right=True)

        hp_ratio = player.hp / player.max_hp
        bar_x, bar_y = 12, 38
        bar_w, bar_h = 120, 10
        Renderer.draw_hp_bar(surface, bar_x, bar_y, bar_w, bar_h, hp_ratio)
        Renderer.draw_text(surface, f"{player.hp}/{player.max_hp}", bar_x + bar_w + 6, bar_y - 2, Colors.UI_TEXT, 12)

        lives_txt = "♥ " * player.lives
        Renderer.draw_text(surface, lives_txt, 12, 56, Colors.UI_DANGER, 16)

        status_parts = []
        if player.shield_active:
            secs = max(0, player.shield_timer // 1000)
            status_parts.append(f"护盾 {secs}s")
        if player.spread_active:
            secs = max(0, player.spread_timer // 1000)
            status_parts.append(f"散弹 {secs}s")
        if player.bombs > 0:
            status_parts.append(f"炸弹 x{player.bombs}")
        if status_parts:
            status = "  ".join(status_parts)
            Renderer.draw_text(surface, status, 12, 76, Colors.UI_ACCENT, 13)

        if self.wave_announce_timer > 0:
            alpha = min(255, self.wave_announce_timer)
            cx = SCREEN_WIDTH // 2
            cy = 180
            ts = pygame.Surface((300, 50), pygame.SRCALPHA)
            color = Colors.UI_DANGER if "BOSS" in self.wave_announce_text else Colors.UI_ACCENT
            Renderer.draw_text(ts, self.wave_announce_text, 150, 25, (*color[:3],), 26, True, center=True)
            ts.set_alpha(alpha)
            surface.blit(ts, (cx - 150, cy - 25))
