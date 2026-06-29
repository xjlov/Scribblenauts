"""程序化精灵生成：41 词条全部用真实 PNG (medieval-fantasy 包)"""
import math
import random
import pygame
from src.core.easing import clamp
from src.content.medieval_assets import get_word_sprite, get_word_frames
from src.content.sunny_land import (
    get_opossum_frames, get_eagle_frames, get_cherry_frames,
    get_frog_idle_frames, get_gem_frames, get_env_tile,
)


# 尺寸表
SIZE_MAP = {
    "small":  (40, 40),
    "medium": (56, 56),
    "large":  (76, 76),
    "huge":   (96, 96),
}

# === 通用辅助 ===
def _blit(canvas, sprite, x, y, center=True):
    if center:
        x -= sprite.get_width() // 2
        y -= sprite.get_height() // 2
    canvas.blit(sprite, (x, y))


def _new_canvas(w: int, h: int) -> pygame.Surface:
    return pygame.Surface((w, h), pygame.SRCALPHA)


def _draw_eyes(surf, cx, cy, eye_w=4, eye_h=6, color=(20, 20, 30), spacing=8):
    pygame.draw.ellipse(surf, color, (cx - spacing - eye_w // 2, cy - eye_h // 2, eye_w, eye_h))
    pygame.draw.ellipse(surf, color, (cx + spacing - eye_w // 2, cy - eye_h // 2, eye_w, eye_h))


def _draw_outline_rect(surf, rect, fill, outline, width=2):
    pygame.draw.rect(surf, outline, rect, width, border_radius=4)
    pygame.draw.rect(surf, fill, rect.inflate(-width * 2, -width * 2))


# ═══════════════════════════════════════
# 元素类
# ═══════════════════════════════════════

def draw_fire(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    sway = math.sin(phase * 6) * 3
    sway2 = math.sin(phase * 9 + 1.0) * 1.5
    # 底部基座（深红，发热感）
    pygame.draw.ellipse(s, (110, 20, 0), (w * 0.10, h * 0.55 + sway, w * 0.80, h * 0.40))
    # 外焰（暗红）
    pygame.draw.ellipse(s, (180, 40, 10), (w * 0.05, h * 0.30 + sway, w * 0.9, h * 0.65))
    # 中焰（橙）
    pygame.draw.ellipse(s, (250, 130, 20), (w * 0.15, h * 0.18 + sway2, w * 0.7, h * 0.55))
    # 内焰（黄）
    pygame.draw.ellipse(s, (255, 220, 80), (w * 0.30, h * 0.10 + sway, w * 0.4, h * 0.40))
    # 高光
    pygame.draw.ellipse(s, (255, 250, 210), (w * 0.42, h * 0.15 + sway2, w * 0.15, h * 0.18))
    # 火苗尖端
    pts = [(w * 0.45, h * 0.05 + sway), (w * 0.50, h * 0.15 + sway2), (w * 0.55, h * 0.05 + sway)]
    pygame.draw.polygon(s, (255, 230, 120), pts)
    return s


def draw_water(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 大水滴
    cx, cy = w // 2, int(h * 0.55)
    r = int(min(w, h) * 0.32)
    pts = [(cx, cy - r * 1.5), (cx - r, cy - r * 0.3), (cx - r * 0.7, cy + r * 0.7),
           (cx + r * 0.7, cy + r * 0.7), (cx + r, cy - r * 0.3)]
    # 外层深蓝
    pygame.draw.polygon(s, (30, 90, 200), pts)
    # 内部浅蓝
    inner = [(cx, cy - r * 1.3), (cx - r * 0.8, cy - r * 0.3), (cx - r * 0.55, cy + r * 0.55),
             (cx + r * 0.55, cy + r * 0.55), (cx + r * 0.8, cy - r * 0.3)]
    pygame.draw.polygon(s, (60, 140, 235), inner)
    # 大高光
    pygame.draw.ellipse(s, (180, 220, 255), (cx - r * 0.5, cy - r * 0.6, r * 0.5, r * 0.7))
    # 小高光
    pygame.draw.ellipse(s, (240, 250, 255), (cx - r * 0.3, cy - r * 0.4, r * 0.2, r * 0.25))
    # 波浪线
    for i, dy in enumerate([0.85, 0.92]):
        yo = int(h * dy)
        amp = 3 + int(math.sin(phase * 3 + i) * 1)
        for x in range(int(w * 0.15), int(w * 0.85), 4):
            yo2 = yo + int(math.sin((x + phase * 50) * 0.3) * amp)
            pygame.draw.circle(s, (60, 150, 240), (x, yo2), 1)
    return s


def draw_ice(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.4)
    pts = []
    for i in range(6):
        ang = -math.pi / 2 + i * math.pi / 3 + math.sin(phase * 2) * 0.05
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    pygame.draw.polygon(s, (200, 230, 255), pts)
    pygame.draw.polygon(s, (120, 180, 230), pts, 3)
    # 内高光
    pygame.draw.ellipse(s, (255, 255, 255), (cx - r * 0.4, cy - r * 0.5, r * 0.5, r * 0.4))
    return s


def draw_wind(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    for i, (r, alpha) in enumerate([(0.4, 220), (0.28, 180), (0.18, 140)]):
        rad = int(min(w, h) * r)
        ang_off = math.sin(phase * 4 + i) * 0.5
        # 画旋转的旋臂
        for a in range(3):
            angle = a * (2 * math.pi / 3) + ang_off
            x1 = cx + math.cos(angle) * rad * 0.3
            y1 = cy + math.sin(angle) * rad * 0.3
            x2 = cx + math.cos(angle) * rad
            y2 = cy + math.sin(angle) * rad
            pygame.draw.line(s, (200, 230, 255, alpha), (x1, y1), (x2, y2), 4)
        pygame.draw.circle(s, (220, 240, 255, alpha), (cx, cy), max(2, int(rad * 0.3)))
    return s


def draw_electricity(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 闪电形状
    cx, cy = w // 2, h // 2
    points = [(cx, int(h * 0.1))]
    x, y = cx, int(h * 0.1)
    for i in range(6):
        x += random.randint(-int(w * 0.15), int(w * 0.15)) + int(math.sin(phase * 8 + i) * 3)
        y += int(h * 0.13)
        points.append((x, y))
    # 黄色辉光
    for offset, color, width in [(6, (255, 230, 80, 60), 10), (3, (255, 240, 150, 120), 6), (0, (255, 255, 220, 255), 3)]:
        pts = [(p[0] + offset, p[1]) for p in points]
        pygame.draw.lines(s, color, False, pts, width)
    return s


# ═══════════════════════════════════════
# 自然物
# ═══════════════════════════════════════

def draw_wood(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 木桩
    r = int(min(w, h) * 0.35)
    cx, cy = w // 2, h // 2
    pygame.draw.circle(s, (130, 90, 50), (cx, cy), r)
    pygame.draw.circle(s, (90, 60, 30), (cx, cy), r, 3)
    # 年轮
    for rad_frac in [0.7, 0.5, 0.3]:
        pygame.draw.circle(s, (100, 70, 40), (cx, cy), int(r * rad_frac), 1)
    pygame.draw.circle(s, (60, 40, 20), (cx, cy), 3)
    return s


def draw_tree(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx = w // 2
    sway = math.sin(phase * 1.5) * 2
    # 树干
    trunk_w = int(w * 0.18)
    trunk_h = int(h * 0.4)
    pygame.draw.rect(s, (110, 70, 40), (cx - trunk_w // 2, h - trunk_h, trunk_w, trunk_h))
    pygame.draw.rect(s, (70, 40, 20), (cx - trunk_w // 2, h - trunk_h, trunk_w, trunk_h), 2)
    # 树冠
    canopy_r = int(min(w, h) * 0.4)
    for i, (r, color) in enumerate([(1.0, (60, 140, 50)), (0.85, (80, 170, 60)), (0.6, (110, 200, 80))]):
        ox = sway * (i + 1) * 0.5
        pygame.draw.circle(s, color, (cx + int(ox), int(h * 0.32)), int(canopy_r * r))
    return s


def draw_rock(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2 + 4
    r = int(min(w, h) * 0.35)
    pts = [
        (cx - r, cy + r * 0.4), (cx - r * 0.8, cy - r * 0.6), (cx - r * 0.2, cy - r),
        (cx + r * 0.4, cy - r * 0.8), (cx + r, cy - r * 0.2), (cx + r * 0.9, cy + r * 0.5),
        (cx + r * 0.3, cy + r * 0.7), (cx - r * 0.5, cy + r * 0.6),
    ]
    pygame.draw.polygon(s, (140, 140, 150), pts)
    pygame.draw.polygon(s, (90, 90, 100), pts, 2)
    # 高光
    pygame.draw.polygon(s, (200, 200, 210), [(cx - r * 0.3, cy - r * 0.5), (cx - r * 0.5, cy - r * 0.1), (cx - r * 0.1, cy - r * 0.2)])
    return s


def draw_heated_rock(w, h, phase=0.0) -> pygame.Surface:
    s = draw_rock(w, h, phase)
    # 红色灼热叠加
    overlay = pygame.Surface((w, h), pygame.SRCALPHA)
    glow = int(80 + 40 * math.sin(phase * 4))
    overlay.fill((255, 80, 30, glow), special_flags=pygame.BLEND_RGBA_MULT)
    s.blit(overlay, (0, 0))
    # 裂缝光
    for _ in range(3):
        x = random.randint(int(w * 0.3), int(w * 0.7))
        y = random.randint(int(h * 0.3), int(h * 0.7))
        pygame.draw.circle(s, (255, 220, 100), (x, y), 2)
    return s


def draw_sand(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2 + 4
    r = int(min(w, h) * 0.4)
    # 沙堆
    pygame.draw.circle(s, (220, 200, 130), (cx, cy + r * 0.2), r)
    pygame.draw.circle(s, (180, 150, 80), (cx, cy + r * 0.2), r, 2)
    # 沙粒点
    for _ in range(15):
        x = cx + random.randint(-r, r)
        y = cy + r * 0.2 + random.randint(-r // 2, r // 2)
        pygame.draw.circle(s, (170, 140, 80), (x, y), 1)
    return s


def draw_snow(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.4)
    pts = []
    for i in range(6):
        ang = i * math.pi / 3 + phase * 0.5
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    pygame.draw.polygon(s, (240, 250, 255), pts)
    pygame.draw.polygon(s, (180, 210, 240), pts, 2)
    pygame.draw.circle(s, (255, 255, 255), (cx - r * 0.3, cy - r * 0.3), int(r * 0.25))
    return s


def draw_vine(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 弯曲的藤
    for i in range(8):
        t = i / 7
        y = int(h * 0.1 + t * h * 0.8)
        x = w // 2 + int(math.sin(t * 4 + phase) * w * 0.25)
        r = max(2, int(6 - t * 3))
        pygame.draw.circle(s, (60, 150, 50), (x, y), r)
    # 叶子
    for i in range(3):
        t = 0.3 + i * 0.2
        y = int(h * 0.1 + t * h * 0.8)
        x = w // 2 + int(math.sin(t * 4 + phase) * w * 0.25)
        leaf_pts = [(x, y), (x + 10, y - 4), (x + 12, y + 4)]
        pygame.draw.polygon(s, (90, 200, 70), leaf_pts)
    return s


def draw_flower(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2 - 4
    petal_r = int(min(w, h) * 0.18)
    # 5 片花瓣
    for i in range(5):
        ang = i * (2 * math.pi / 5) - math.pi / 2 + math.sin(phase * 2) * 0.05
        x = cx + math.cos(ang) * petal_r
        y = cy + math.sin(ang) * petal_r
        pygame.draw.circle(s, (255, 120, 200), (int(x), int(y)), petal_r)
    # 花心
    pygame.draw.circle(s, (255, 220, 90), (cx, cy), petal_r // 2)
    # 茎
    pygame.draw.rect(s, (80, 160, 80), (cx - 2, cy + petal_r, 4, h - cy - petal_r))
    return s


# ═══════════════════════════════════════
# 工具
# ═══════════════════════════════════════

def draw_axe(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 木柄（深色侧）
    pygame.draw.rect(s, (90, 60, 30), (w * 0.4 + 2, h * 0.15, w * 0.15, h * 0.7))
    pygame.draw.rect(s, (140, 90, 50), (w * 0.4, h * 0.15, w * 0.15, h * 0.7))
    pygame.draw.rect(s, (60, 40, 20), (w * 0.4, h * 0.15, w * 0.15, h * 0.7), 1)
    # 木纹
    for i in range(3):
        pygame.draw.line(s, (100, 70, 40), (w * 0.4 + 3, h * 0.2 + i * h * 0.2),
                        (w * 0.4 + w * 0.15 - 3, h * 0.2 + i * h * 0.2), 1)
    # 斧头（阴影）
    head_pts = [(w * 0.45, h * 0.2), (w * 0.85, h * 0.15), (w * 0.9, h * 0.45), (w * 0.5, h * 0.4)]
    pygame.draw.polygon(s, (140, 140, 160), head_pts)
    # 斧头（亮）
    head_hi = [(w * 0.47, h * 0.22), (w * 0.83, h * 0.17), (w * 0.88, h * 0.43), (w * 0.52, h * 0.38)]
    pygame.draw.polygon(s, (200, 200, 220), head_hi)
    pygame.draw.polygon(s, (90, 90, 110), head_pts, 2)
    # 斧刃高光（金属感）
    pygame.draw.line(s, (255, 255, 255), (w * 0.84, h * 0.18), (w * 0.89, h * 0.43), 2)
    pygame.draw.line(s, (220, 220, 240), (w * 0.82, h * 0.20), (w * 0.87, h * 0.40), 1)
    return s


def draw_ladder(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    rail_w = max(3, int(w * 0.12))
    # 两根立柱（深色阴影）
    pygame.draw.rect(s, (100, 70, 30), (w * 0.15 + 2, h * 0.05 + 1, rail_w, h * 0.9))
    pygame.draw.rect(s, (100, 70, 30), (w * 0.85 - rail_w + 2, h * 0.05 + 1, rail_w, h * 0.9))
    # 两根立柱（亮色）
    pygame.draw.rect(s, (170, 130, 70), (w * 0.15, h * 0.05, rail_w, h * 0.9))
    pygame.draw.rect(s, (170, 130, 70), (w * 0.85 - rail_w, h * 0.05, rail_w, h * 0.9))
    # 亮侧
    pygame.draw.rect(s, (200, 160, 100), (w * 0.15, h * 0.05, 2, h * 0.9))
    pygame.draw.rect(s, (200, 160, 100), (w * 0.85 - rail_w, h * 0.05, 2, h * 0.9))
    # 描边
    pygame.draw.rect(s, (70, 45, 20), (w * 0.15, h * 0.05, rail_w, h * 0.9), 1)
    pygame.draw.rect(s, (70, 45, 20), (w * 0.85 - rail_w, h * 0.05, rail_w, h * 0.9), 1)
    # 横档
    n_rungs = 5
    for i in range(n_rungs):
        y = h * 0.1 + h * 0.8 * i / (n_rungs - 1)
        # 阴影
        pygame.draw.rect(s, (100, 70, 30), (w * 0.15 + rail_w, int(y) + 1, w * 0.7 - rail_w * 2, 4))
        # 主色
        pygame.draw.rect(s, (170, 130, 70), (w * 0.15 + rail_w, int(y), w * 0.7 - rail_w * 2, 3))
        # 高光
        pygame.draw.rect(s, (200, 160, 100), (w * 0.15 + rail_w, int(y), w * 0.7 - rail_w * 2, 1))
    return s


def draw_rope(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 螺旋绳
    cx, cy = w // 2, h // 2
    n_coils = 6
    for i in range(n_coils):
        y = int(h * 0.1 + i * h * 0.13)
        pygame.draw.line(s, (200, 170, 110), (w * 0.2, y), (w * 0.8, y + int(math.sin(i + phase) * 2)), 5)
    # 两端
    pygame.draw.circle(s, (180, 150, 90), (int(w * 0.2), int(h * 0.1)), 4)
    pygame.draw.circle(s, (180, 150, 90), (int(w * 0.8), int(h * 0.9)), 4)
    return s


def draw_key(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 钥匙头（圆环）
    cx, cy = int(w * 0.32), int(h * 0.45)
    r = int(min(w, h) * 0.22)
    # 阴影
    pygame.draw.circle(s, (180, 140, 30), (cx, cy), r + 1)
    pygame.draw.circle(s, (240, 200, 60), (cx, cy), r)
    pygame.draw.circle(s, (180, 140, 30), (cx, cy), r, 2)
    pygame.draw.circle(s, (60, 50, 30), (cx, cy), r // 2)
    # 高光
    pygame.draw.arc(s, (255, 230, 130), (cx - r + 3, cy - r + 2, r * 2 - 6, r - 2), math.pi + 0.4, math.pi + 1.4, 2)
    # 钥匙杆（带高光）
    pygame.draw.rect(s, (200, 160, 30), (cx + r, int(h * 0.4) + 1, int(w * 0.6), 5))
    pygame.draw.rect(s, (250, 220, 80), (cx + r, int(h * 0.4), int(w * 0.6), 2))
    pygame.draw.rect(s, (180, 140, 30), (cx + r, int(h * 0.4), int(w * 0.6), 5), 1)
    # 齿
    pygame.draw.rect(s, (200, 160, 30), (int(w * 0.75), int(h * 0.45) + 1, 4, 8))
    pygame.draw.rect(s, (240, 200, 60), (int(w * 0.75), int(h * 0.45), 4, 8))
    pygame.draw.rect(s, (200, 160, 30), (int(w * 0.85), int(h * 0.45) + 1, 4, 12))
    pygame.draw.rect(s, (240, 200, 60), (int(w * 0.85), int(h * 0.45), 4, 12))
    return s


def draw_shovel(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 木柄
    pygame.draw.rect(s, (130, 90, 50), (w * 0.46, h * 0.1, w * 0.08, h * 0.55))
    # 铲头
    head_pts = [(w * 0.4, h * 0.65), (w * 0.6, h * 0.65), (w * 0.65, h * 0.92), (w * 0.35, h * 0.92)]
    pygame.draw.polygon(s, (160, 160, 180), head_pts)
    pygame.draw.polygon(s, (90, 90, 110), head_pts, 2)
    return s


def draw_hammer(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 柄
    pygame.draw.rect(s, (140, 90, 50), (w * 0.46, h * 0.45, w * 0.08, h * 0.5))
    # 锤头
    pygame.draw.rect(s, (130, 130, 150), (w * 0.2, h * 0.25, w * 0.6, h * 0.25))
    pygame.draw.rect(s, (80, 80, 100), (w * 0.2, h * 0.25, w * 0.6, h * 0.25), 2)
    return s


def draw_bucket(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 桶身（梯形）
    pts = [(w * 0.2, h * 0.3), (w * 0.8, h * 0.3), (w * 0.7, h * 0.9), (w * 0.3, h * 0.9)]
    pygame.draw.polygon(s, (180, 180, 200), pts)
    pygame.draw.polygon(s, (110, 110, 130), pts, 3)
    # 提手
    pygame.draw.arc(s, (110, 110, 130), (w * 0.3, h * 0.05, w * 0.4, h * 0.4), 0, math.pi, 3)
    # 桶内（深色）
    pygame.draw.rect(s, (40, 50, 80), (w * 0.22, h * 0.3, w * 0.56, 4))
    return s


# ═══════════════════════════════════════
# 动物
# ═══════════════════════════════════════

def draw_cat(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, int(h * 0.55)
    r = int(min(w, h) * 0.32)
    # 头（圆）
    pygame.draw.ellipse(s, (220, 150, 90), (cx - r, cy - r, r * 2, r * 2))
    # 耳朵
    ear_pts_l = [(cx - r * 0.7, cy - r * 0.7), (cx - r * 0.3, cy - r * 0.5), (cx - r * 0.5, cy - r * 1.1)]
    ear_pts_r = [(cx + r * 0.7, cy - r * 0.7), (cx + r * 0.3, cy - r * 0.5), (cx + r * 0.5, cy - r * 1.1)]
    pygame.draw.polygon(s, (220, 150, 90), ear_pts_l)
    pygame.draw.polygon(s, (220, 150, 90), ear_pts_r)
    pygame.draw.polygon(s, (240, 180, 150), [(p[0] * 0.95 + cx * 0.05, p[1] * 0.95 + cy * 0.05) for p in ear_pts_l])
    # 眼睛
    _draw_eyes(s, cx, cy - 4, eye_w=4, eye_h=6, color=(40, 180, 80), spacing=6)
    # 鼻子
    pygame.draw.polygon(s, (200, 100, 100), [(cx, cy + 2), (cx - 3, cy + 5), (cx + 3, cy + 5)])
    # 嘴
    pygame.draw.arc(s, (60, 30, 30), (cx - 6, cy + 4, 12, 8), math.pi, 2 * math.pi, 1)
    # 胡须
    for dy in (-2, 2):
        pygame.draw.line(s, (60, 30, 30), (cx - r * 0.5, cy + dy), (cx - r, cy + dy - 2), 1)
        pygame.draw.line(s, (60, 30, 30), (cx + r * 0.5, cy + dy), (cx + r, cy + dy - 2), 1)
    return s


def draw_dog(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, int(h * 0.5)
    r = int(min(w, h) * 0.3)
    # 头
    pygame.draw.ellipse(s, (180, 130, 80), (cx - r, cy - r * 0.9, r * 2, r * 1.8))
    # 耳朵（垂耳）
    pygame.draw.ellipse(s, (130, 90, 50), (cx - r * 1.2, cy - r * 0.5, r * 0.6, r * 1.3))
    pygame.draw.ellipse(s, (130, 90, 50), (cx + r * 0.6, cy - r * 0.5, r * 0.6, r * 1.3))
    # 嘴
    pygame.draw.ellipse(s, (220, 180, 150), (cx - r * 0.5, cy + r * 0.1, r, r * 0.6))
    pygame.draw.circle(s, (40, 30, 30), (cx, cy + r * 0.3), 3)
    # 眼睛
    _draw_eyes(s, cx, cy - r * 0.2, eye_w=4, eye_h=5, color=(30, 30, 30), spacing=8)
    return s


def draw_mouse(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.22)
    # 身体
    pygame.draw.ellipse(s, (160, 160, 170), (cx - r, cy - r * 0.7, r * 2, r * 1.4))
    # 头
    pygame.draw.circle(s, (180, 180, 190), (cx, cy - r * 0.7), int(r * 0.8))
    # 耳朵
    pygame.draw.circle(s, (220, 150, 170), (cx - r * 0.4, cy - r * 1.3), int(r * 0.35))
    pygame.draw.circle(s, (220, 150, 170), (cx + r * 0.4, cy - r * 1.3), int(r * 0.35))
    # 眼睛
    pygame.draw.circle(s, (30, 30, 30), (cx - 3, cy - r * 0.6), 2)
    pygame.draw.circle(s, (30, 30, 30), (cx + 3, cy - r * 0.6), 2)
    # 尾巴
    pygame.draw.lines(s, (200, 180, 180), False,
                      [(cx + r, cy + r * 0.2), (cx + r * 1.4, cy), (cx + r * 1.6, cy - r * 0.5)], 2)
    return s


def draw_horse(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.32)
    # 身体
    pygame.draw.ellipse(s, (160, 110, 60), (cx - r, cy - r * 0.5, r * 2, r))
    # 头
    pygame.draw.ellipse(s, (170, 120, 70), (cx + r * 0.6, cy - r * 1.1, r * 0.5, r * 1.2))
    # 鬃毛
    pygame.draw.polygon(s, (90, 50, 20), [(cx + r * 0.55, cy - r * 1.4), (cx + r * 0.4, cy - r * 0.6), (cx + r * 0.7, cy - r * 0.6)])
    # 腿
    for ox in [-r * 0.6, -r * 0.2, r * 0.2, r * 0.6]:
        pygame.draw.rect(s, (130, 90, 50), (cx + ox - 3, cy + r * 0.4, 6, r * 0.6))
    # 眼睛
    pygame.draw.circle(s, (30, 20, 20), (cx + r * 0.85, cy - r * 0.7), 2)
    return s


def draw_bird(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.3)
    flap = math.sin(phase * 8) * 0.3
    # 身体
    pygame.draw.ellipse(s, (80, 160, 230), (cx - r * 0.7, cy - r * 0.4, r * 1.4, r * 0.8))
    # 翅膀
    wing_pts_l = [(cx - r * 0.6, cy - r * 0.2), (cx - r * 1.2, cy - r * (0.6 + flap)), (cx - r * 0.4, cy - r * 0.6)]
    wing_pts_r = [(cx + r * 0.6, cy - r * 0.2), (cx + r * 1.2, cy - r * (0.6 + flap)), (cx + r * 0.4, cy - r * 0.6)]
    pygame.draw.polygon(s, (60, 130, 200), wing_pts_l)
    pygame.draw.polygon(s, (60, 130, 200), wing_pts_r)
    # 嘴
    pygame.draw.polygon(s, (255, 180, 50), [(cx + r * 0.6, cy - r * 0.1), (cx + r, cy), (cx + r * 0.6, cy + r * 0.1)])
    # 眼睛
    pygame.draw.circle(s, (20, 20, 20), (cx + r * 0.3, cy - r * 0.1), 2)
    return s


def draw_fish(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.3)
    # 身体
    pygame.draw.ellipse(s, (100, 180, 220), (cx - r, cy - r * 0.5, r * 1.6, r))
    # 尾
    pygame.draw.polygon(s, (80, 140, 180), [(cx + r * 0.5, cy), (cx + r, cy - r * 0.5), (cx + r, cy + r * 0.5)])
    # 鳍
    pygame.draw.polygon(s, (140, 200, 230), [(cx - r * 0.2, cy - r * 0.5), (cx + r * 0.2, cy - r * 0.5), (cx, cy - r * 0.9)])
    # 眼
    pygame.draw.circle(s, (255, 255, 255), (cx - r * 0.5, cy - r * 0.1), 4)
    pygame.draw.circle(s, (20, 20, 20), (cx - r * 0.5, cy - r * 0.1), 2)
    return s


def draw_sheep(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.28)
    # 蓬松身体（多个圆）
    for i, (ox, oy, rad) in enumerate([(0, 0, r), (-r * 0.5, -r * 0.2, r * 0.7), (r * 0.5, -r * 0.2, r * 0.7),
                                       (-r * 0.3, r * 0.3, r * 0.7), (r * 0.3, r * 0.3, r * 0.7), (0, -r * 0.4, r * 0.6)]):
        pygame.draw.circle(s, (240, 240, 240), (cx + int(ox), cy + int(oy)), int(rad))
    # 头
    pygame.draw.ellipse(s, (80, 60, 50), (cx - r * 0.9, cy - r * 0.4, r * 0.7, r * 0.8))
    # 眼睛
    pygame.draw.circle(s, (20, 20, 20), (cx - r * 0.6, cy - r * 0.2), 2)
    return s


# ═══════════════════════════════════════
# 食物
# ═══════════════════════════════════════

def draw_apple(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2 + 4
    r = int(min(w, h) * 0.34)
    # 阴影侧（深红）
    pygame.draw.circle(s, (180, 30, 30), (cx - r * 0.3, cy), r)
    pygame.draw.circle(s, (180, 30, 30), (cx + r * 0.3, cy), r)
    pygame.draw.rect(s, (180, 30, 30), (cx - r * 0.8, cy - r * 0.4, r * 1.6, r * 1.2))
    # 苹果身（亮红）
    pygame.draw.circle(s, (220, 50, 50), (cx - r * 0.3, cy - 1), int(r * 0.95))
    pygame.draw.circle(s, (220, 50, 50), (cx + r * 0.3, cy - 1), int(r * 0.95))
    pygame.draw.rect(s, (220, 50, 50), (cx - r * 0.8, cy - r * 0.4, r * 1.6, r * 1.2))
    # 高光
    pygame.draw.ellipse(s, (255, 200, 200), (cx - r * 0.5, cy - r * 0.5, r * 0.4, r * 0.5))
    pygame.draw.ellipse(s, (255, 240, 240), (cx - r * 0.55, cy - r * 0.55, r * 0.18, r * 0.22))
    # 茎
    pygame.draw.rect(s, (100, 70, 40), (cx - 2, cy - r - 4, 4, 8))
    pygame.draw.circle(s, (140, 100, 60), (cx, cy - r - 4), 2)
    # 叶
    pygame.draw.ellipse(s, (80, 160, 60), (cx + 4, cy - r - 2, 12, 6))
    pygame.draw.ellipse(s, (130, 200, 90), (cx + 6, cy - r - 1, 8, 4))
    # 叶脉
    pygame.draw.line(s, (50, 100, 40), (cx + 6, cy - r), (cx + 14, cy - r + 1), 1)
    # 描边
    pygame.draw.circle(s, (140, 20, 20), (cx - r * 0.3, cy), r, 1)
    pygame.draw.circle(s, (140, 20, 20), (cx + r * 0.3, cy), r, 1)
    return s


def draw_cake(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx = w // 2
    # 三层（增加阴影和细节）
    pygame.draw.rect(s, (220, 150, 180), (cx - w * 0.4, h * 0.2, w * 0.8, h * 0.2))  # 顶阴影
    pygame.draw.rect(s, (200, 120, 160), (cx - w * 0.3, h * 0.4, w * 0.6, h * 0.25))  # 中阴影
    pygame.draw.rect(s, (200, 110, 150), (cx - w * 0.4, h * 0.65, w * 0.8, h * 0.25))  # 底阴影
    # 主层
    pygame.draw.rect(s, (255, 200, 220), (cx - w * 0.4 + 2, h * 0.2 + 2, w * 0.8 - 4, h * 0.2 - 4))
    pygame.draw.rect(s, (255, 230, 150), (cx - w * 0.3 + 2, h * 0.4 + 2, w * 0.6 - 4, h * 0.25 - 4))
    pygame.draw.rect(s, (240, 150, 180), (cx - w * 0.4 + 2, h * 0.65 + 2, w * 0.8 - 4, h * 0.25 - 4))
    # 奶油滴（顶层）
    for i in range(5):
        x = cx - w * 0.35 + i * w * 0.18
        pygame.draw.circle(s, (255, 220, 235), (int(x), int(h * 0.4 - 1)), 3)
    # 糖珠（顶层）
    for i in range(4):
        x = cx - w * 0.3 + i * w * 0.2
        pygame.draw.circle(s, (255, 250, 200), (int(x), int(h * 0.28)), 2)
        pygame.draw.circle(s, (200, 240, 255), (int(x + 6), int(h * 0.32)), 2)
    # 边框
    pygame.draw.rect(s, (180, 100, 130), (cx - w * 0.4, h * 0.2, w * 0.8, h * 0.2), 2)
    pygame.draw.rect(s, (180, 130, 60), (cx - w * 0.3, h * 0.4, w * 0.6, h * 0.25), 2)
    pygame.draw.rect(s, (180, 80, 110), (cx - w * 0.4, h * 0.65, w * 0.8, h * 0.25), 2)
    # 蜡烛
    pygame.draw.rect(s, (255, 200, 80), (cx - 3, h * 0.05, 6, h * 0.18))
    pygame.draw.rect(s, (255, 255, 150), (cx - 2, h * 0.05, 4, h * 0.18))
    # 烛光（闪烁）
    flicker = 0.5 + 0.5 * math.sin(phase * 12)
    pygame.draw.circle(s, (255, 130, 50), (cx, h * 0.05), 5)
    pygame.draw.circle(s, (255, 200, 80), (cx, h * 0.05), 3)
    pygame.draw.circle(s, (255, 250, 200), (cx, h * 0.05), int(2 * flicker))
    return s


def draw_bread(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 椭圆面包
    pygame.draw.ellipse(s, (210, 160, 90), (w * 0.1, h * 0.3, w * 0.8, h * 0.5))
    pygame.draw.ellipse(s, (160, 110, 50), (w * 0.1, h * 0.3, w * 0.8, h * 0.5), 2)
    # 切口
    for i in range(3):
        x = w * 0.3 + i * w * 0.15
        pygame.draw.line(s, (140, 90, 40), (x, h * 0.4), (x, h * 0.7), 2)
    return s


def draw_milk(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 瓶子
    pygame.draw.rect(s, (240, 240, 250), (w * 0.3, h * 0.25, w * 0.4, h * 0.65))
    pygame.draw.rect(s, (200, 200, 220), (w * 0.35, h * 0.1, w * 0.3, h * 0.15))
    # 标签
    pygame.draw.rect(s, (255, 255, 255), (w * 0.32, h * 0.5, w * 0.36, h * 0.25))
    pygame.draw.rect(s, (100, 100, 120), (w * 0.32, h * 0.5, w * 0.36, h * 0.25), 1)
    pygame.draw.line(s, (100, 100, 120), (w * 0.35, h * 0.6), (w * 0.65, h * 0.6), 1)
    pygame.draw.line(s, (100, 100, 120), (w * 0.35, h * 0.65), (w * 0.65, h * 0.65), 1)
    return s


# ═══════════════════════════════════════
# 载具
# ═══════════════════════════════════════

def draw_boat(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx = w // 2
    sway = math.sin(phase * 2) * 2
    # 船体
    pts = [(w * 0.1, h * 0.55 + sway), (w * 0.9, h * 0.55 + sway), (w * 0.8, h * 0.85), (w * 0.2, h * 0.85)]
    pygame.draw.polygon(s, (140, 90, 50), pts)
    pygame.draw.polygon(s, (80, 50, 20), pts, 2)
    # 桅杆
    pygame.draw.rect(s, (130, 80, 40), (cx - 3, h * 0.15, 6, h * 0.45))
    # 帆
    pygame.draw.polygon(s, (250, 250, 250), [(cx + 3, h * 0.2), (cx + w * 0.35, h * 0.5), (cx + 3, h * 0.5)])
    pygame.draw.polygon(s, (180, 180, 200), [(cx + 3, h * 0.2), (cx + w * 0.35, h * 0.5), (cx + 3, h * 0.5)], 1)
    return s


def draw_balloon(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx = w // 2
    sway = math.sin(phase * 1.5) * 3
    # 球
    r = int(min(w, h) * 0.35)
    # 底部三角形装饰（气球底结）
    pygame.draw.polygon(s, (180, 30, 30), [
        (cx + int(sway) - 5, int(h * 0.68)),
        (cx + int(sway) + 5, int(h * 0.68)),
        (cx + int(sway), int(h * 0.74))
    ])
    # 主球（深色外）
    pygame.draw.ellipse(s, (180, 30, 30), (cx - r + int(sway), int(h * 0.1), r * 2, int(h * 0.6)))
    # 主球亮
    pygame.draw.ellipse(s, (255, 80, 80), (cx - r + 4 + int(sway), int(h * 0.1) + 4, r * 2 - 8, int(h * 0.6) - 8))
    # 描边
    pygame.draw.ellipse(s, (120, 20, 20), (cx - r + int(sway), int(h * 0.1), r * 2, int(h * 0.6)), 2)
    # 大高光
    pygame.draw.ellipse(s, (255, 220, 220), (cx - r * 0.5 + int(sway), int(h * 0.16), r * 0.5, r * 0.5))
    # 小高光
    pygame.draw.ellipse(s, (255, 250, 250), (cx - r * 0.4 + int(sway), int(h * 0.18), r * 0.2, r * 0.18))
    # 线
    pygame.draw.line(s, (40, 40, 40), (cx - r * 0.3 + int(sway), int(h * 0.74)), (cx, int(h * 0.85)), 1)
    pygame.draw.line(s, (40, 40, 40), (cx + r * 0.3 + int(sway), int(h * 0.74)), (cx, int(h * 0.85)), 1)
    # 篮
    pygame.draw.rect(s, (140, 100, 60), (cx - r * 0.4, int(h * 0.83), r * 0.8, int(h * 0.12)))
    pygame.draw.rect(s, (90, 60, 30), (cx - r * 0.4, int(h * 0.83), r * 0.8, int(h * 0.12)), 1)
    # 篮筐纹路
    for i in range(3):
        pygame.draw.line(s, (90, 60, 30), (cx - r * 0.4 + 1 + i * (r * 0.8 / 3), int(h * 0.83)),
                        (cx - r * 0.4 + 1 + i * (r * 0.8 / 3), int(h * 0.95)), 1)
    return s


def draw_flying_carpet(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx = w // 2
    cy = h // 2
    sway = math.sin(phase * 1.5) * 3
    # 地毯
    pts = [(w * 0.05, cy + 4 + sway), (w * 0.95, cy + 4 + sway), (w * 0.85, cy + 20 + sway), (w * 0.15, cy + 20 + sway)]
    pygame.draw.polygon(s, (200, 100, 200), pts)
    pygame.draw.polygon(s, (130, 50, 130), pts, 2)
    # 流苏
    for x in range(int(w * 0.15), int(w * 0.85), 8):
        pygame.draw.line(s, (240, 200, 240), (x, cy + 20 + sway), (x, cy + 24 + sway), 1)
    # 图案
    pygame.draw.circle(s, (255, 220, 80), (cx, cy + 8 + sway), 6)
    pygame.draw.circle(s, (200, 50, 50), (cx, cy + 8 + sway), 6, 1)
    return s


def draw_jetpack(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx = w // 2
    # 双管
    for ox in [-w * 0.18, w * 0.12]:
        pygame.draw.rect(s, (100, 150, 200), (cx + ox, h * 0.15, w * 0.12, h * 0.55))
        pygame.draw.rect(s, (50, 100, 150), (cx + ox, h * 0.15, w * 0.12, h * 0.55), 2)
    # 喷口
    for ox in [-w * 0.18, w * 0.12]:
        pygame.draw.rect(s, (60, 60, 80), (cx + ox, h * 0.7, w * 0.12, 8))
    # 火焰
    flicker = 0.3 + 0.2 * math.sin(phase * 12)
    for ox in [-w * 0.18, w * 0.12]:
        flame_pts = [(cx + ox, h * 0.78), (cx + ox + w * 0.12, h * 0.78), (cx + ox + w * 0.06, h * 0.78 + h * 0.2 * flicker)]
        pygame.draw.polygon(s, (255, 180, 50), flame_pts)
        pygame.draw.polygon(s, (255, 240, 150), [(cx + ox + 2, h * 0.78), (cx + ox + w * 0.12 - 2, h * 0.78), (cx + ox + w * 0.06, h * 0.78 + h * 0.1 * flicker)])
    # 背带
    pygame.draw.line(s, (80, 80, 100), (cx - w * 0.25, h * 0.2), (cx + w * 0.3, h * 0.6), 3)
    pygame.draw.line(s, (80, 80, 100), (cx + w * 0.25, h * 0.2), (cx - w * 0.05, h * 0.6), 3)
    return s


# ═══════════════════════════════════════
# 建筑
# ═══════════════════════════════════════

def draw_door(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 门框
    pygame.draw.rect(s, (90, 60, 30), (w * 0.05, h * 0.1, w * 0.9, h * 0.9), 4)
    # 门板
    pygame.draw.rect(s, (140, 100, 60), (w * 0.1, h * 0.15, w * 0.8, h * 0.85))
    pygame.draw.rect(s, (90, 60, 30), (w * 0.1, h * 0.15, w * 0.8, h * 0.85), 2)
    # 门板纹路
    pygame.draw.line(s, (90, 60, 30), (w * 0.5, h * 0.15), (w * 0.5, h), 2)
    # 把手
    pygame.draw.circle(s, (240, 200, 60), (w * 0.78, h * 0.55), 5)
    pygame.draw.circle(s, (180, 140, 30), (w * 0.78, h * 0.55), 5, 1)
    return s


def draw_fence(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 横梁
    pygame.draw.rect(s, (150, 110, 60), (w * 0.05, h * 0.3, w * 0.9, 5))
    pygame.draw.rect(s, (150, 110, 60), (w * 0.05, h * 0.65, w * 0.9, 5))
    # 竖柱
    n_posts = 5
    for i in range(n_posts):
        x = w * 0.1 + i * w * 0.8 / (n_posts - 1)
        # 尖头
        pts = [(x - 5, h * 0.15), (x, h * 0.05), (x + 5, h * 0.15)]
        pygame.draw.polygon(s, (160, 120, 70), pts)
        pygame.draw.rect(s, (160, 120, 70), (x - 4, h * 0.15, 8, h * 0.8))
    return s


def draw_cage(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    # 铁栏
    n_bars = 6
    for i in range(n_bars):
        x = w * 0.1 + i * w * 0.8 / (n_bars - 1)
        pygame.draw.rect(s, (100, 100, 110), (x - 2, h * 0.1, 4, h * 0.8))
    # 横梁
    pygame.draw.rect(s, (80, 80, 90), (w * 0.05, h * 0.1, w * 0.9, 4))
    pygame.draw.rect(s, (80, 80, 90), (w * 0.05, h * 0.86, w * 0.9, 4))
    # 锁
    pygame.draw.rect(s, (60, 60, 70), (w * 0.7, h * 0.4, 20, 16))
    pygame.draw.circle(s, (200, 180, 60), (w * 0.78, h * 0.5), 3)
    return s


# ═══════════════════════════════════════
# 人物
# ═══════════════════════════════════════

def draw_doctor(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.3)
    # 头
    pygame.draw.circle(s, (250, 210, 170), (cx, cy - r * 0.5), int(r * 0.55))
    # 身体（白大褂）
    pygame.draw.rect(s, (255, 255, 255), (cx - r * 0.7, cy + r * 0.1, r * 1.4, r * 0.8))
    pygame.draw.rect(s, (150, 150, 170), (cx - r * 0.7, cy + r * 0.1, r * 1.4, r * 0.8), 2)
    # 红十字
    pygame.draw.rect(s, (220, 50, 50), (cx - 4, cy + r * 0.3, 8, 16))
    pygame.draw.rect(s, (220, 50, 50), (cx - 8, cy + r * 0.4, 16, 6))
    # 眼睛
    _draw_eyes(s, cx, cy - r * 0.5, eye_w=3, eye_h=4, color=(30, 30, 30), spacing=6)
    return s


def draw_chef(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.3)
    # 头
    pygame.draw.circle(s, (250, 220, 180), (cx, cy - r * 0.5), int(r * 0.55))
    # 厨师帽
    pygame.draw.rect(s, (255, 255, 255), (cx - r * 0.4, cy - r * 1.3, r * 0.8, r * 0.5))
    pygame.draw.circle(s, (255, 255, 255), (cx, cy - r * 1.3), int(r * 0.4))
    # 身体
    pygame.draw.rect(s, (250, 250, 250), (cx - r * 0.7, cy + r * 0.1, r * 1.4, r * 0.8))
    pygame.draw.rect(s, (180, 180, 180), (cx - r * 0.7, cy + r * 0.1, r * 1.4, r * 0.8), 2)
    # 眼睛
    _draw_eyes(s, cx, cy - r * 0.4, eye_w=3, eye_h=4, color=(30, 30, 30), spacing=6)
    return s


def draw_knight(w, h, phase=0.0) -> pygame.Surface:
    s = _new_canvas(w, h)
    cx, cy = w // 2, h // 2
    r = int(min(w, h) * 0.3)
    # 头（头盔）
    pygame.draw.rect(s, (180, 180, 200), (cx - r * 0.5, cy - r * 0.9, r, r * 1.0))
    pygame.draw.rect(s, (100, 100, 120), (cx - r * 0.5, cy - r * 0.9, r, r * 1.0), 2)
    # 眼缝
    pygame.draw.rect(s, (30, 30, 30), (cx - r * 0.3, cy - r * 0.5, r * 0.6, r * 0.15))
    # 身体（铠甲）
    pygame.draw.rect(s, (160, 160, 180), (cx - r * 0.7, cy + r * 0.1, r * 1.4, r * 0.8))
    pygame.draw.rect(s, (90, 90, 110), (cx - r * 0.7, cy + r * 0.1, r * 1.4, r * 0.8), 2)
    # 十字
    pygame.draw.rect(s, (255, 220, 80), (cx - 4, cy + r * 0.3, 8, 16))
    pygame.draw.rect(s, (255, 220, 80), (cx - 8, cy + r * 0.4, 16, 6))
    return s


# ═══════════════════════════════════════
# 注册表
# ═══════════════════════════════════════

WORD_DRAWERS = {
    # elements
    "fire": draw_fire, "water": draw_water, "ice": draw_ice, "wind": draw_wind, "electricity": draw_electricity,
    # nature
    "wood": draw_wood, "tree": draw_tree, "rock": draw_rock, "heated_rock": draw_heated_rock,
    "sand": draw_sand, "snow": draw_snow, "vine": draw_vine, "flower": draw_flower,
    # tools
    "axe": draw_axe, "ladder": draw_ladder, "rope": draw_rope, "key": draw_key,
    "shovel": draw_shovel, "hammer": draw_hammer, "bucket": draw_bucket,
    # animals
    "cat": draw_cat, "dog": draw_dog, "mouse": draw_mouse, "horse": draw_horse,
    "bird": draw_bird, "fish": draw_fish, "sheep": draw_sheep,
    # food
    "apple": draw_apple, "cake": draw_cake, "bread": draw_bread, "milk": draw_milk,
    # vehicles
    "boat": draw_boat, "balloon": draw_balloon, "flying_carpet": draw_flying_carpet, "jetpack": draw_jetpack,
    # buildings
    "door": draw_door, "fence": draw_fence, "cage": draw_cage,
    # people
    "doctor": draw_doctor, "chef": draw_chef, "knight": draw_knight,
}


def get_word_sprite(name: str, size: tuple[int, int] = (56, 56), phase: float = 0.0) -> pygame.Surface:
    """获取词条精灵：sprite_registry → unified → medieval → 程序绘制"""
    # 1. sprite_registry
    from src.content.sprite_registry import get_word_sprite as reg_get
    r = reg_get(name, size)
    if r is not None:
        return r
    # 2. unified_assets
    from src.content.unified_assets import get_word_sprite as get_unified
    u = get_unified(name, size)
    if u is not None:
        return u
    # 3. medieval (direct, no recursion)
    from src.content.medieval_assets import get_word_sprite as med_get
    m = med_get(name, size)
    if m is not None:
        return m
    # 4. fallback
    s = _new_canvas(*size)
    pygame.draw.rect(s, (200, 100, 100), s.get_rect(), border_radius=4)
    return s


def get_word_sprite_from_medieval(name: str, size: tuple[int, int] = (56, 56)) -> pygame.Surface | None:
    """从 medieval 包获取精灵"""
    from src.content.medieval_assets import get_word_sprite as medieval_get
    return medieval_get(name, size)


# === Sunny-land 真实精灵映射 ===
_SUNNY_LAND_MAP = {
    # 动物 → opossum
    "cat": "opossum", "dog": "opossum", "mouse": "opossum",
    "sheep": "opossum", "horse": "opossum",
    # 鸟 → eagle
    "bird": "eagle",
    # 鱼/小动物 → frog
    "fish": "frog",
    # 食物 → cherry
    "apple": "cherry", "cake": "cherry", "bread": "cherry", "milk": "cherry",
    # 收集 → gem
    "coinGold": "gem",
}


def _get_sunny_land_sprite(name: str, size: tuple[int, int], frame: int = 0) -> pygame.Surface | None:
    """获取 Sunny-land 真实精灵（如果存在）"""
    target = _SUNNY_LAND_MAP.get(name)
    if not target:
        return None
    if target == "opossum":
        frames = get_opossum_frames(2.5)
    elif target == "eagle":
        frames = get_eagle_frames(2.5)
    elif target == "cherry":
        frames = get_cherry_frames(2.5)
    elif target == "frog":
        frames = get_frog_idle_frames(2.5)
    elif target == "gem":
        frames = get_gem_frames(2.5)
    else:
        return None
    if not frames:
        return None
    sprite = frames[frame % len(frames)]
    # 缩放到目标尺寸（保持比例）
    sw, sh = sprite.get_size()
    target_w, target_h = size
    # 等比缩放到能放进 size
    scale = min(target_w / sw, target_h / sh)
    new_w, new_h = int(sw * scale), int(sh * scale)
    return pygame.transform.scale(sprite, (new_w, new_h))


def get_animated_frames(name: str, size: tuple[int, int] = (56, 56), n_frames: int = 4) -> list[pygame.Surface]:
    """为带动画的词条预渲染多帧：medieval + 简单摆动"""
    # 1. medieval 帧
    medieval_frames = get_word_frames(name, size, n_frames=min(6, n_frames))
    if medieval_frames:
        return medieval_frames
    # 2. Sunny-land 帧
    if name in _SUNNY_LAND_MAP:
        target = _SUNNY_LAND_MAP[name]
        if target == "opossum":
            frames = get_opossum_frames(2.5)
        elif target == "eagle":
            frames = get_eagle_frames(2.5)
        elif target == "cherry":
            frames = get_cherry_frames(2.5)
        elif target == "frog":
            frames = get_frog_idle_frames(2.5)
        elif target == "gem":
            frames = get_gem_frames(2.5)
        else:
            frames = []
        if frames:
            out = []
            for i in range(n_frames):
                sprite = frames[i % len(frames)]
                sw, sh = sprite.get_size()
                scale = min(size[0] / sw, size[1] / sh)
                new_size = (int(sw * scale), int(sh * scale))
                out.append(pygame.transform.scale(sprite, new_size))
            return out
    # 3. 程序绘制（带相位动画）
    animated = {"fire", "water", "wind", "electricity", "tree", "vine", "flower", "balloon",
                "flying_carpet", "jetpack", "boat", "heated_rock"}
    if name not in animated:
        return [get_word_sprite(name, size)]
    return [get_word_sprite(name, size, phase=i / n_frames * math.pi * 2) for i in range(n_frames)]


def all_word_names() -> list[str]:
    return list(WORD_DRAWERS.keys())
