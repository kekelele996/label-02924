# -*- coding: utf-8 -*-
"""碰撞检测系统"""

import pygame
from ..core.sound import SoundManager
from .explosion import Explosion
from .items import PowerUp


class CollisionManager:
    def __init__(self):
        self.explosions: list[Explosion] = []

    def reset(self):
        self.explosions.clear()

    def check_player_bullets_vs_enemies(
        self, player_bullets, enemies, items_group, player
    ):
        for bullet in list(player_bullets):
            hit_enemies = pygame.sprite.spritecollide(
                bullet, enemies, False, pygame.sprite.collide_rect_ratio(0.8)
            )
            for enemy in hit_enemies:
                killed = enemy.take_damage(bullet.damage)
                bullet.kill()
                if killed:
                    player.score += enemy.score_value
                    scale = 2.5 if hasattr(enemy, "patrol_dir") else 1.0
                    self.explosions.append(Explosion(enemy.x, enemy.y, scale))
                    SoundManager.play("explosion_big" if scale > 1.5 else "explosion")
                    item_type = enemy.roll_item_drop()
                    if item_type:
                        item = PowerUp(enemy.x, enemy.y, item_type)
                        items_group.add(item)
                    enemy.kill()
                break

    def check_enemy_bullets_vs_player(self, enemy_bullets, player):
        if player.invincible or player.shield_active:
            return False
        hitbox = player.hitbox
        for bullet in list(enemy_bullets):
            if hitbox.colliderect(bullet.rect):
                bullet.kill()
                dead = player.take_damage(bullet.damage)
                if dead:
                    self.explosions.append(Explosion(player.x, player.y, 2.0))
                    return True
        return False

    def check_enemies_vs_player(self, enemies, player):
        if player.invincible or player.shield_active:
            return False
        hitbox = player.hitbox
        for enemy in list(enemies):
            if hitbox.colliderect(enemy.rect.inflate(-8, -8)):
                self.explosions.append(Explosion(enemy.x, enemy.y, 1.0))
                enemy.kill()
                SoundManager.play("explosion")
                dead = player.take_damage(30)
                if dead:
                    self.explosions.append(Explosion(player.x, player.y, 2.0))
                    return True
        return False

    def check_items_vs_player(self, items_group, player):
        from ..core.settings import ItemType
        collected = pygame.sprite.spritecollide(
            player, items_group, True, pygame.sprite.collide_rect_ratio(0.9)
        )
        for item in collected:
            if item.item_type == ItemType.SHIELD:
                player.activate_shield()
            elif item.item_type == ItemType.SPREAD:
                player.activate_spread()
            elif item.item_type == ItemType.BOMB:
                return True
        return False

    def update_explosions(self, dt_ms):
        for exp in self.explosions:
            exp.update(dt_ms)
        self.explosions = [e for e in self.explosions if e.alive]

    def draw_explosions(self, surface):
        for exp in self.explosions:
            exp.draw(surface)
