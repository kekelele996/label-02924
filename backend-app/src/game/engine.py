# -*- coding: utf-8 -*-
"""
游戏主引擎

负责状态机、主循环、事件分发及全局协调。
状态：MENU → PLAYING ⇄ PAUSED，PLAYING → GAME_OVER，LEADERBOARD 可来自 MENU。
"""

import logging
import pygame
from ..core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE, GameState, Colors, ItemType,
)
from ..core.renderer import Renderer
from ..core.sound import SoundManager
from .player import Player
from .waves import WaveManager
from .collision import CollisionManager
from .starfield import Starfield
from .explosion import Explosion
from ..ui.menu import MainMenu
from ..ui.hud import HUD
from ..ui.pause import PauseScreen
from ..ui.gameover import GameOverScreen
from ..ui.leaderboard_ui import LeaderboardScreen

_logger = logging.getLogger(__name__)


class Game:
    def __init__(self):
        pygame.init()
        SoundManager.init()

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()

        self.state = GameState.MENU
        self.running = True

        self.player = Player()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()

        self.wave_manager = WaveManager()
        self.wave_manager.wave_cleared_callback = self._on_wave_cleared
        self.collision_manager = CollisionManager()
        self.starfield = Starfield()

        self.menu = MainMenu()
        self.hud = HUD()
        self.pause_screen = PauseScreen()
        self.gameover_screen = GameOverScreen()
        self.leaderboard_screen = LeaderboardScreen()

        self.auto_fire = True
        self.bomb_flash_timer = 0

    def run(self):
        while self.running:
            dt_ms = self.clock.tick(FPS)
            dt_ms = min(dt_ms, 50)
            self._handle_events()
            self._update(dt_ms)
            self._draw()
            pygame.display.flip()

        pygame.quit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                SoundManager.toggle_mute()
                continue

            if self.state == GameState.MENU:
                action = self.menu.handle_event(event)
                if action == "start":
                    self._start_game()
                elif action == "leaderboard":
                    self.leaderboard_screen.load()
                    self.state = GameState.LEADERBOARD
                elif action == "quit":
                    self.running = False

            elif self.state == GameState.PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.pause_screen.reset()
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_b:
                        if self.player.bombs > 0:
                            self.player.bombs -= 1
                            self._use_bomb()

            elif self.state == GameState.PAUSED:
                action = self.pause_screen.handle_event(event)
                if action == "resume":
                    self.state = GameState.PLAYING
                elif action == "menu":
                    self.state = GameState.MENU
                    self.menu.reset()

            elif self.state == GameState.GAME_OVER:
                action = self.gameover_screen.handle_event(event)
                if action == "restart":
                    self._start_game()
                elif action == "menu":
                    self.state = GameState.MENU
                    self.menu.reset()

            elif self.state == GameState.LEADERBOARD:
                action = self.leaderboard_screen.handle_event(event)
                if action == "menu":
                    self.state = GameState.MENU

    def _update(self, dt_ms: int):
        self.starfield.update(dt_ms)

        if self.state == GameState.MENU:
            self.menu.update(dt_ms)

        elif self.state == GameState.PLAYING:
            self._update_gameplay(dt_ms)

        elif self.state == GameState.PAUSED:
            pass

        elif self.state == GameState.GAME_OVER:
            self.gameover_screen.update(dt_ms)

        elif self.state == GameState.LEADERBOARD:
            self.leaderboard_screen.update(dt_ms)

    def _update_gameplay(self, dt_ms: int):
        keys = pygame.key.get_pressed()
        self.player.update(dt_ms, keys)

        if self.auto_fire or keys[pygame.K_SPACE]:
            self.player.try_shoot(pygame.time.get_ticks(), self.player_bullets)

        self.wave_manager.update(dt_ms, self.enemies)

        for bullet in self.player_bullets:
            bullet.update(dt_ms)
        for bullet in self.enemy_bullets:
            bullet.update(dt_ms)
        for enemy in self.enemies:
            enemy.update(dt_ms)
            enemy.try_shoot(self.enemy_bullets, self.player.x, self.player.y)
        for item in self.items:
            item.update(dt_ms)

        self.collision_manager.check_player_bullets_vs_enemies(
            self.player_bullets, self.enemies, self.items, self.player
        )

        player_dead = self.collision_manager.check_enemy_bullets_vs_player(
            self.enemy_bullets, self.player
        )
        if not player_dead:
            player_dead = self.collision_manager.check_enemies_vs_player(
                self.enemies, self.player
            )

        bomb_collected = self.collision_manager.check_items_vs_player(
            self.items, self.player
        )
        if bomb_collected:
            self.player.bombs += 1
            SoundManager.play("item_pickup")

        self.collision_manager.update_explosions(dt_ms)
        self.hud.update(dt_ms, self.player)

        if self.bomb_flash_timer > 0:
            self.bomb_flash_timer -= dt_ms

        if player_dead or not self.player.alive_flag:
            self.state = GameState.GAME_OVER
            _logger.info("游戏结束: 分数=%d, 波次=%d", self.player.score, self.wave_manager.wave_num)
            self.gameover_screen.setup(self.player.score, self.wave_manager.wave_num)

    def _draw(self):
        Renderer.draw_gradient_bg(self.screen)
        self.starfield.draw(self.screen)

        if self.state == GameState.MENU:
            self.menu.draw(self.screen)

        elif self.state in (GameState.PLAYING, GameState.PAUSED):
            self._draw_gameplay()
            if self.state == GameState.PAUSED:
                self.pause_screen.draw(self.screen)

        elif self.state == GameState.GAME_OVER:
            self._draw_gameplay()
            self.gameover_screen.draw(self.screen)

        elif self.state == GameState.LEADERBOARD:
            self.leaderboard_screen.draw(self.screen)

    def _draw_gameplay(self):
        for item in self.items:
            item.draw(self.screen)
        for bullet in self.player_bullets:
            bullet.draw(self.screen)
        for bullet in self.enemy_bullets:
            bullet.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        self.player.draw(self.screen)
        self.collision_manager.draw_explosions(self.screen)
        self.hud.draw(self.screen, self.player, self.wave_manager.wave_num)

        if self.bomb_flash_timer > 0:
            alpha = min(200, int(self.bomb_flash_timer * 3))
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 255, 255, alpha))
            self.screen.blit(flash, (0, 0))

    def _start_game(self) -> None:
        """重置游戏并进入 PLAYING 状态。"""
        self.player.reset()
        self.player_bullets.empty()
        self.enemy_bullets.empty()
        self.enemies.empty()
        self.items.empty()
        self.wave_manager.reset()
        self.collision_manager.reset()
        self.bomb_flash_timer = 0
        self.state = GameState.PLAYING
        self.hud.announce_wave(1, False)

    def _use_bomb(self):
        SoundManager.play("bomb")
        self.bomb_flash_timer = 300
        for enemy in list(self.enemies):
            self.player.score += enemy.score_value // 2
            self.collision_manager.explosions.append(Explosion(enemy.x, enemy.y, 1.2))
        self.enemies.empty()
        self.enemy_bullets.empty()

    def _on_wave_cleared(self, wave_num: int) -> None:
        """波次清理回调，通知 HUD 显示下一波公告。"""
        self.hud.announce_wave(wave_num + 1, self.wave_manager.is_boss_wave)
