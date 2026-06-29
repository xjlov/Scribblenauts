"""关卡卡片组件"""
import math
import pygame
from src.core.text import get_font, render_text
from src.gfx.draw import panel, gradient_vertical
from src.theme import COLOR_CARD_BG, COLOR_CARD_LOCKED, COLOR_STAR_GOLD, COLOR_STAR_GRAY


class Card:
    """关卡选择卡片"""

    def __init__(self, rect: pygame.Rect, level_data: dict, index: int,
                 stars: int = 0, locked: bool = False, on_click=None):
        self.rect = rect
        self.level_data = level_data
        self.index = index
        self.stars = stars
        self.locked = locked
        self.on_click = on_click
        self._hovered = False
        self._scale = 1.0
        self.font_name = get_font(18)
        self.font_sub = get_font(12)
        self.font_num = get_font(28, bold=True)

    def update(self, dt: float, mouse_pos: tuple):
        if self.locked:
            self._hovered = False
            target = 1.0
        else:
            self._hovered = self._scaled_rect().collidepoint(mouse_pos)
            target = 1.05 if self._hovered else 1.0
        self._scale += (target - self._scale) * min(dt * 10, 1.0)

    def _scaled_rect(self) -> pygame.Rect:
        w = int(self.rect.w * self._scale)
        h = int(self.rect.h * self._scale)
        return pygame.Rect(self.rect.centerx - w // 2, self.rect.centery - h // 2, w, h)

    def handle_event(self, event: pygame.event.Event):
        if self.locked:
            return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._scaled_rect().collidepoint(event.pos):
                if self.on_click:
                    self.on_click(self.index)

    def render(self, screen: pygame.Surface):
        rect = self._scaled_rect()

        # 阴影（hover 时更深）
        shadow_alpha = 200 if self._hovered else 120
        shadow_offset = 8 if self._hovered else 4
        # 多层阴影营造柔和光感
        for layer in range(3, 0, -1):
            sh_surf = pygame.Surface((rect.w + layer * 6, rect.h + layer * 6), pygame.SRCALPHA)
            pygame.draw.rect(sh_surf, (0, 0, 0, shadow_alpha // (4 - layer)), sh_surf.get_rect(), border_radius=16)
            screen.blit(sh_surf, (rect.x - layer * 3, rect.y - layer * 3 + shadow_offset))

        # 背景
        if self.locked:
            pygame.draw.rect(screen, COLOR_CARD_LOCKED, rect, border_radius=14)
            pygame.draw.rect(screen, (60, 60, 75), rect, 2, border_radius=14)
            # 暗色斜纹
            for i in range(-rect.h, rect.w + rect.h, 12):
                pygame.draw.line(screen, (45, 45, 55), (rect.x + i, rect.y),
                                (rect.x + i + rect.h, rect.y + rect.h), 1)
        else:
            # 主题色渐变
            theme = self.level_data.get("theme", "school")
            from src.content.themes import get_theme
            t = get_theme(self.index)
            sky_top = t["sky"][0]
            sky_bot = t["sky"][1]
            # hover 时变亮
            if self._hovered:
                sky_top = (min(255, sky_top[0] + 25), min(255, sky_top[1] + 25), min(255, sky_top[2] + 25))
                sky_bot = (min(255, sky_bot[0] + 25), min(255, sky_bot[1] + 25), min(255, sky_bot[2] + 25))
            # 整个卡片渐变背景
            top_surf = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            for y in range(rect.h):
                t2 = y / max(1, rect.h)
                c = (int(sky_top[0] * (1 - t2) + sky_bot[0] * t2),
                     int(sky_top[1] * (1 - t2) + sky_bot[1] * t2),
                     int(sky_top[2] * (1 - t2) + sky_bot[2] * t2))
                pygame.draw.line(top_surf, c, (0, y), (rect.w, y))
            screen.blit(top_surf, (rect.x, rect.y))
            # 下半加深（信息区）
            overlay = pygame.Surface((rect.w, rect.h // 2), pygame.SRCALPHA)
            for y in range(rect.h // 2):
                a = int(80 * (y / (rect.h // 2)))
                pygame.draw.line(overlay, (0, 0, 20, a), (0, y), (rect.w, y))
            screen.blit(overlay, (rect.x, rect.y + rect.h // 2))
            # 顶部高光
            hl = pygame.Surface((rect.w, 24), pygame.SRCALPHA)
            for y in range(24):
                a = int(60 * (1 - y / 24))
                pygame.draw.line(hl, (255, 255, 255, a), (0, y), (rect.w, y))
            screen.blit(hl, (rect.x, rect.y))
            # 边框（hover 时高亮）
            border_col = (180, 220, 255) if self._hovered else (100, 120, 170)
            border_w = 3 if self._hovered else 2
            pygame.draw.rect(screen, border_col, rect, border_w, border_radius=14)
            # hover 时外发光
            if self._hovered:
                glow = pygame.Surface((rect.w + 16, rect.h + 16), pygame.SRCALPHA)
                pygame.draw.rect(glow, (180, 220, 255, 50), glow.get_rect(), border_radius=18, width=4)
                screen.blit(glow, (rect.x - 8, rect.y - 8))

        # 关卡编号 - 圆形徽章
        num_text = f"{self.index + 1:02d}"
        badge_x = rect.x + 26
        badge_y = rect.y + 26
        # 徽章阴影
        pygame.draw.circle(screen, (0, 0, 0, 80), (badge_x + 2, badge_y + 2), 18)
        # 徽章背景
        badge_col = (255, 215, 90) if not self.locked else (90, 90, 100)
        pygame.draw.circle(screen, badge_col, (badge_x, badge_y), 18)
        # 徽章高光
        pygame.draw.circle(screen, (255, 250, 220), (badge_x - 4, badge_y - 4), 6)
        pygame.draw.circle(screen, badge_col, (badge_x, badge_y), 18, 2)
        num_surf = self.font_num.render(num_text, True, (50, 30, 20) if not self.locked else (180, 180, 190))
        screen.blit(num_surf, (badge_x - num_surf.get_width() // 2,
                               badge_y - num_surf.get_height() // 2))

        # 关卡名
        name = self.level_data.get("name", f"Level {self.index + 1}")
        name_surf = self.font_name.render(name, True, (255, 255, 255) if not self.locked else (140, 140, 150))
        # 描边
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) == 1:
                    out = self.font_name.render(name, True, (0, 0, 0, 180))
                    screen.blit(out, (rect.x + 12 + dx, rect.y + rect.h - 50 + dy))
        screen.blit(name_surf, (rect.x + 12, rect.y + rect.h - 50))

        # 副标题
        sub = self.level_data.get("subtitle", "")
        sub_surf = self.font_sub.render(sub, True, (220, 230, 245) if not self.locked else (110, 110, 120))
        screen.blit(sub_surf, (rect.x + 12, rect.y + rect.h - 28))

        # 锁/星
        if self.locked:
            # 锁图标 - 更精致
            lock_cx, lock_cy = rect.centerx, rect.centery - 8
            # 锁阴影
            pygame.draw.rect(screen, (0, 0, 0, 100), (lock_cx - 13, lock_cy - 3, 26, 20), border_radius=3)
            # 锁体
            pygame.draw.rect(screen, (220, 200, 100), (lock_cx - 13, lock_cy - 4, 26, 20), border_radius=3)
            pygame.draw.rect(screen, (180, 140, 30), (lock_cx - 13, lock_cy - 4, 26, 20), 1, border_radius=3)
            # 高光
            pygame.draw.line(screen, (255, 250, 200), (lock_cx - 11, lock_cy - 2), (lock_cx - 11, lock_cy + 14), 2)
            # 锁孔
            pygame.draw.circle(screen, (60, 40, 20), (lock_cx, lock_cy + 4), 3)
            pygame.draw.rect(screen, (60, 40, 20), (lock_cx - 1, lock_cy + 6, 2, 6))
            # 锁弧
            pygame.draw.arc(screen, (220, 200, 100), (lock_cx - 9, lock_cy - 14, 18, 16), math.pi, 2 * math.pi, 3)
            pygame.draw.arc(screen, (255, 240, 180), (lock_cx - 8, lock_cy - 13, 16, 14), math.pi + 0.2, math.pi + 1.2, 1)
        else:
            # 星星 - 更精致
            star_y = rect.y + rect.h - 80
            total_w = 60
            start_x = rect.centerx - total_w // 2 + 4
            for i in range(3):
                sx = start_x + i * 22
                col = COLOR_STAR_GOLD if i < self.stars else COLOR_STAR_GRAY
                # 星星阴影
                self._draw_star(screen, sx + 1, star_y + 2, 8, (0, 0, 0, 100))
                # 星星本体
                self._draw_star(screen, sx, star_y, 8, col)
                # 星星高光
                if i < self.stars:
                    hi = (255, 255, 240)
                    pygame.draw.circle(screen, hi, (sx - 2, star_y - 2), 2)

    def _draw_star(self, surf, cx, cy, r, color):
        import math
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r // 2
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, (max(0, color[0] - 60), max(0, color[1] - 60), max(0, color[2] - 60)), pts, 1)
