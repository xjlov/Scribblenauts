"""危险区域管理：伤害 + 冷却"""
import pygame


class Hazard:
    """对玩家造成伤害的区域"""

    def __init__(self, rect: pygame.Rect, kind: str, damage: int = 1, cooldown: float = 0.8):
        self.rect = rect
        self.kind = kind  # "fire", "spike", "pit"
        self.damage = damage
        self.cooldown = cooldown
        self._last_damage: dict = {}
        self.filled = False  # BUG-7 修复：用于挖掘填坑标记

    def check_player(self, player, current_time: float) -> bool:
        if not self.rect.colliderect(player.rect):
            return False
        last = self._last_damage.get(id(player), 0)
        if current_time - last < self.cooldown:
            return False
        self._last_damage[id(player)] = current_time
        return True
