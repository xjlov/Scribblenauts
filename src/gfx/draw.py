"""图形原语：圆角矩形、阴影、渐变、面板、发光"""
import pygame
import math
from src.core.easing import clamp


def filled_rounded_rect(surface: pygame.Surface, color: tuple, rect: pygame.Rect,
                        radius: int = 8, alpha: int | None = None):
    """绘制实心圆角矩形。alpha 为 None 时直接绘制，否则临时修改 alpha。"""
    if alpha is not None and len(color) == 4:
        color = (*color[:3], alpha)
    pygame.draw.rect(surface, color, rect, border_radius=radius)


def rounded_rect_outline(surface: pygame.Surface, color: tuple, rect: pygame.Rect,
                         radius: int = 8, width: int = 2):
    pygame.draw.rect(surface, color, rect, width, border_radius=radius)


def gradient_vertical(surface: pygame.Surface, rect: pygame.Rect, top_color: tuple, bottom_color: tuple):
    """垂直渐变填充"""
    h = max(1, rect.h)
    for y in range(h):
        t = y / h
        c = (
            int(top_color[0] + (bottom_color[0] - top_color[0]) * t),
            int(top_color[1] + (bottom_color[1] - top_color[1]) * t),
            int(top_color[2] + (bottom_color[2] - top_color[2]) * t),
        )
        pygame.draw.line(surface, c, (rect.x, rect.y + y), (rect.x + rect.w, rect.y + y))


def gradient_horizontal(surface: pygame.Surface, rect: pygame.Rect, left_color: tuple, right_color: tuple):
    w = max(1, rect.w)
    for x in range(w):
        t = x / w
        c = (
            int(left_color[0] + (right_color[0] - left_color[0]) * t),
            int(left_color[1] + (right_color[1] - left_color[1]) * t),
            int(left_color[2] + (right_color[2] - left_color[2]) * t),
        )
        pygame.draw.line(surface, c, (rect.x + x, rect.y), (rect.x + x, rect.y + rect.h))


def shadow(surface: pygame.Surface, rect: pygame.Rect, radius: int = 8, offset: int = 4,
           shadow_color: tuple = (0, 0, 0, 90)):
    """绘制柔和阴影（在 surface 上）"""
    sh = pygame.Surface((rect.w + offset * 2, rect.h + offset * 2), pygame.SRCALPHA)
    pygame.draw.rect(sh, shadow_color, sh.get_rect(), border_radius=radius)
    surface.blit(sh, (rect.x - offset, rect.y - offset))


def panel(surface: pygame.Surface, rect: pygame.Rect, bg_color: tuple = (28, 32, 55, 235),
          border_color: tuple = (80, 95, 145), border_width: int = 2, radius: int = 14):
    """绘制半透明面板 + 边框"""
    panel_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(panel_surf, bg_color, panel_surf.get_rect(), border_radius=radius)
    pygame.draw.rect(panel_surf, border_color, panel_surf.get_rect(), border_width, border_radius=radius)
    surface.blit(panel_surf, rect.topleft)


def glow_circle(surface: pygame.Surface, center: tuple[int, int], radius: int,
                color: tuple, intensity: int = 100):
    """光晕圆（在 surface 上叠加）"""
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -max(1, radius // 8)):
        a = int(intensity * (r / radius) ** 2)
        pygame.draw.circle(glow, (*color[:3], a), (radius, radius), r)
    surface.blit(glow, (center[0] - radius, center[1] - radius), special_flags=pygame.BLEND_RGBA_ADD)


def health_bar(surface: pygame.Surface, rect: pygame.Rect, current: float, maximum: float,
               fg_color: tuple = (230, 70, 90), bg_color: tuple = (60, 60, 80),
               border_color: tuple = (40, 40, 60), radius: int = 6):
    """绘制血条/进度条"""
    pygame.draw.rect(surface, bg_color, rect, border_radius=radius)
    if maximum > 0:
        ratio = clamp(current / maximum, 0.0, 1.0)
        fill = pygame.Rect(rect.x, rect.y, int(rect.w * ratio), rect.h)
        pygame.draw.rect(surface, fg_color, fill, border_radius=radius)
    pygame.draw.rect(surface, border_color, rect, 1, border_radius=radius)


def text_with_outline(surface: pygame.Surface, text: str, size: int, color: tuple,
                      pos: tuple[int, int], center: bool = False, bold: bool = False,
                      outline_color: tuple = (0, 0, 0), outline_width: int = 2):
    """带描边的文字"""
    from src.core.text import render_text
    main = render_text(text, size, color, bold=bold)
    if outline_width > 0:
        outline = render_text(text, size, outline_color, bold=bold)
        x, y = pos
        if center:
            x -= main.get_width() // 2
            y -= main.get_height() // 2
        for dx in range(-outline_width, outline_width + 1):
            for dy in range(-outline_width, outline_width + 1):
                if dx * dx + dy * dy <= outline_width * outline_width:
                    surface.blit(outline, (x + dx, y + dy))
        surface.blit(main, (x, y))
    else:
        x, y = pos
        if center:
            x -= main.get_width() // 2
            y -= main.get_height() // 2
        surface.blit(main, (x, y))


def draw_silhouette_layer(surface: pygame.Surface, color: tuple, base_y: int,
                          height: int, segments: int = 8, seed: int = 0, parallax: float = 0.0,
                          cam_x: float = 0.0):
    """绘制一条山/树剪影带（用作视差中景）"""
    import random
    rng = random.Random(seed)
    points = []
    width = surface.get_width()
    # 起点 (left, base_y)
    points.append((0, base_y))
    # 一系列高度变化的山头
    seg_w = width / segments
    for i in range(segments + 1):
        x = i * seg_w - (cam_x * parallax) % (seg_w * 2)
        x = x % (width + seg_w) - seg_w
        h = int(height * (0.4 + rng.random() * 0.6))
        points.append((x, base_y - h))
    points.append((width, base_y))
    pygame.draw.polygon(surface, color, points)
