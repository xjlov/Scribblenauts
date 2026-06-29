"""圆角按钮组件 —— hover 缩放 + 颜色渐变"""
import pygame
from src.core.text import get_font
from src.gfx.draw import rounded_rect_outline, panel
from src.theme import COLOR_BUTTON_NORMAL, COLOR_BUTTON_HOVER, COLOR_BUTTON_DISABLED, COLOR_TEXT_PRIMARY, BUTTON_RADIUS


class Button:
    def __init__(self, rect: pygame.Rect, text: str, callback=None,
                 normal_color: tuple = None, hover_color: tuple = None,
                 text_color: tuple = None, font_size: int = 22,
                 radius: int = BUTTON_RADIUS, enabled: bool = True,
                 icon: pygame.Surface | None = None):
        self.rect = rect
        self.text = text
        self.callback = callback
        self.enabled = enabled
        self.radius = radius
        self.icon = icon

        self.normal_color = normal_color or COLOR_BUTTON_NORMAL
        self.hover_color = hover_color or COLOR_BUTTON_HOVER
        self.disabled_color = COLOR_BUTTON_DISABLED
        self.text_color = text_color or COLOR_TEXT_PRIMARY
        self.font = get_font(font_size)
        self.hovered = False
        self.pressed = False
        self._scale = 1.0

    def update(self, dt: float, mouse_pos: tuple):
        mx, my = mouse_pos
        if self.enabled:
            self.hovered = self._scaled_rect().collidepoint(mx, my)
        else:
            self.hovered = False
        target = 1.05 if self.hovered else 1.0
        self._scale += (target - self._scale) * min(dt * 10, 1.0)

    def _scaled_rect(self) -> pygame.Rect:
        w = int(self.rect.w * self._scale)
        h = int(self.rect.h * self._scale)
        return pygame.Rect(self.rect.centerx - w // 2, self.rect.centery - h // 2, w, h)

    def handle_event(self, event: pygame.event.Event):
        if not self.enabled:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._scaled_rect().collidepoint(event.pos):
                self.pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self._scaled_rect().collidepoint(event.pos):
                if self.callback:
                    self.callback()
            self.pressed = False

    def render(self, screen: pygame.Surface):
        rect = self._scaled_rect()
        color = self.disabled_color if not self.enabled else (self.hover_color if self.hovered else self.normal_color)

        # 多层柔和阴影
        for layer in range(3, 0, -1):
            sh_surf = pygame.Surface((rect.w + layer * 4, rect.h + layer * 4), pygame.SRCALPHA)
            pygame.draw.rect(sh_surf, (0, 0, 0, 90 // (4 - layer)), sh_surf.get_rect(), border_radius=self.radius)
            screen.blit(sh_surf, (rect.x - layer * 2, rect.y + layer + 1))

        # hover 时外发光
        if self.hovered and self.enabled:
            glow = pygame.Surface((rect.w + 12, rect.h + 12), pygame.SRCALPHA)
            r, g, b = color[:3]
            pygame.draw.rect(glow, (r, g, b, 80), glow.get_rect(), border_radius=self.radius + 4)
            screen.blit(glow, (rect.x - 6, rect.y - 6))

        # 主体（更鲜亮的渐变）
        # 底部（深色）
        bot_col = (max(0, color[0] - 40), max(0, color[1] - 40), max(0, color[2] - 40))
        pygame.draw.rect(screen, bot_col, rect, border_radius=self.radius)
        # 主色（顶部 70% 区域）
        top_rect = pygame.Rect(rect.x, rect.y, rect.w, int(rect.h * 0.65))
        pygame.draw.rect(screen, color, top_rect,
                        border_top_left_radius=self.radius, border_top_right_radius=self.radius)
        # 顶高光（更明显）
        hl_surf = pygame.Surface((rect.w, rect.h // 2), pygame.SRCALPHA)
        for y in range(rect.h // 2):
            t = y / max(1, rect.h // 2)
            a = int(80 * (1 - t))
            pygame.draw.line(hl_surf, (255, 255, 255, a), (0, y), (rect.w, y))
        screen.blit(hl_surf, (rect.x, rect.y))
        # 顶部细高光线
        pygame.draw.line(screen, (255, 255, 255, 180), (rect.x + self.radius, rect.y + 1),
                        (rect.x + rect.w - self.radius, rect.y + 1), 1)
        # 边框（更亮）
        border = (min(255, color[0] + 60), min(255, color[1] + 60), min(255, color[2] + 60))
        pygame.draw.rect(screen, border, rect, 2, border_radius=self.radius)

        # 按下时的内阴影
        if self.pressed and self.enabled:
            inset = pygame.Surface((rect.w - 4, rect.h - 4), pygame.SRCALPHA)
            pygame.draw.rect(inset, (0, 0, 0, 80), inset.get_rect(), border_radius=self.radius - 2)
            screen.blit(inset, (rect.x + 2, rect.y + 2))

        # 文字（带阴影）
        if self.icon:
            icon_y = rect.centery - self.icon.get_height() // 2
            screen.blit(self.icon, (rect.x + 12, icon_y))
            text_x = rect.x + 12 + self.icon.get_width() + 8
        else:
            text_x = rect.x
        txt = self.font.render(self.text, True, self.text_color)
        # 文字阴影
        shadow_txt = self.font.render(self.text, True, (0, 0, 0, 100))
        if not self.icon:
            tx = rect.centerx - txt.get_width() // 2
        else:
            tx = text_x
        ty = rect.centery - txt.get_height() // 2
        screen.blit(shadow_txt, (tx + 1, ty + 2))
        screen.blit(txt, (tx, ty))
