"""8 关主题色 + 视差背景配置"""
from src.theme import LEVEL_THEMES


def get_theme(level_index: int) -> dict:
    """获取第 N 关主题（循环）"""
    if 0 <= level_index < len(LEVEL_THEMES):
        return LEVEL_THEMES[level_index]
    return LEVEL_THEMES[0]


# 视差层配置（每关 4-5 层）—— 增强对比和层次
PARALLAX_LAYERS = {
    "school": [
        {"type": "rect", "color": (190, 210, 235), "y_frac": 0.65, "h_frac": 0.18, "speed": 0.05, "seed": 11},
        {"type": "rect", "color": (155, 180, 215), "y_frac": 0.78, "h_frac": 0.14, "speed": 0.15, "seed": 22},
        {"type": "rect", "color": (120, 150, 190), "y_frac": 0.88, "h_frac": 0.12, "speed": 0.30, "seed": 33},
        {"type": "tree_silhouette", "color": (90, 130, 170), "y_frac": 0.60, "speed": 0.08, "count": 6, "seed": 44},
    ],
    "farm": [
        {"type": "rect", "color": (170, 215, 145), "y_frac": 0.62, "h_frac": 0.18, "speed": 0.05, "seed": 1},
        {"type": "rect", "color": (135, 195, 110), "y_frac": 0.76, "h_frac": 0.14, "speed": 0.15, "seed": 2},
        {"type": "rect", "color": (95, 160, 75), "y_frac": 0.86, "h_frac": 0.12, "speed": 0.30, "seed": 3},
        {"type": "tree_silhouette", "color": (70, 130, 60), "y_frac": 0.58, "speed": 0.10, "count": 5, "seed": 5},
    ],
    "kitchen": [
        {"type": "rect", "color": (215, 145, 110), "y_frac": 0.65, "h_frac": 0.15, "speed": 0.05, "seed": 4},
        {"type": "rect", "color": (180, 110, 85), "y_frac": 0.78, "h_frac": 0.12, "speed": 0.15, "seed": 5},
        {"type": "rect", "color": (140, 80, 60), "y_frac": 0.88, "h_frac": 0.10, "speed": 0.30, "seed": 6},
        {"type": "smoke_wisp", "color": (200, 180, 170), "y_frac": 0.55, "speed": 0.10, "count": 4, "seed": 7},
    ],
    "jungle": [
        {"type": "rect", "color": (75, 150, 80), "y_frac": 0.50, "h_frac": 0.25, "speed": 0.05, "seed": 7},
        {"type": "rect", "color": (50, 115, 60), "y_frac": 0.68, "h_frac": 0.18, "speed": 0.15, "seed": 8},
        {"type": "rect", "color": (35, 85, 45), "y_frac": 0.83, "h_frac": 0.13, "speed": 0.30, "seed": 9},
        {"type": "tree_silhouette", "color": (25, 60, 35), "y_frac": 0.45, "speed": 0.10, "count": 8, "seed": 10, "jagged": True},
    ],
    "space": [
        {"type": "stars", "count": 140, "speed": 0.03},
        {"type": "planet", "x": 0.85, "y": 0.22, "r": 50, "color": (200, 100, 80), "rings": True},
        {"type": "planet", "x": 0.15, "y": 0.35, "r": 28, "color": (120, 180, 220)},
        {"type": "planet", "x": 0.45, "y": 0.12, "r": 14, "color": (255, 220, 130)},
        {"type": "nebula", "x": 0.3, "y": 0.45, "r": 120, "color": (180, 80, 200), "alpha": 60},
        {"type": "nebula", "x": 0.7, "y": 0.55, "r": 100, "color": (80, 120, 220), "alpha": 50},
    ],
    "pirate": [
        {"type": "rect", "color": (215, 185, 120), "y_frac": 0.62, "h_frac": 0.18, "speed": 0.05, "seed": 12},
        {"type": "rect", "color": (175, 140, 85), "y_frac": 0.76, "h_frac": 0.14, "speed": 0.15, "seed": 13},
        {"type": "rect", "color": (130, 95, 55), "y_frac": 0.86, "h_frac": 0.12, "speed": 0.30, "seed": 14},
        {"type": "water_shimmer", "y_frac": 0.78, "color": (240, 220, 170), "speed": 0.20, "count": 8, "seed": 15},
    ],
    "snow": [
        {"type": "rect", "color": (195, 215, 235), "y_frac": 0.62, "h_frac": 0.18, "speed": 0.05, "seed": 15},
        {"type": "rect", "color": (160, 190, 220), "y_frac": 0.76, "h_frac": 0.14, "speed": 0.15, "seed": 16},
        {"type": "rect", "color": (135, 165, 200), "y_frac": 0.86, "h_frac": 0.12, "speed": 0.30, "seed": 17},
        {"type": "tree_silhouette", "color": (90, 120, 160), "y_frac": 0.55, "speed": 0.10, "count": 6, "seed": 18, "jagged": True},
    ],
    "circus": [
        {"type": "rect", "color": (255, 195, 225), "y_frac": 0.62, "h_frac": 0.18, "speed": 0.05, "seed": 18},
        {"type": "rect", "color": (245, 160, 210), "y_frac": 0.76, "h_frac": 0.14, "speed": 0.15, "seed": 19},
        {"type": "rect", "color": (230, 130, 195), "y_frac": 0.86, "h_frac": 0.12, "speed": 0.30, "seed": 20},
        {"type": "tent_stripe", "y_frac": 0.55, "colors": [(255, 90, 90), (255, 255, 240)], "speed": 0.10, "count": 3, "seed": 21},
    ],
}

# 关卡漂浮装饰
DECORATIONS = {
    "school": ["cloud", "cloud", "cloud", "balloon", "balloon"],
    "farm": ["cloud", "cloud", "tree_small", "flower", "flower"],
    "kitchen": ["cloud", "smoke", "smoke", "cloud"],
    "jungle": ["leaf", "leaf", "leaf", "bird", "bird"],
    "space": ["star_small", "star_small", "star_small", "comet"],
    "pirate": ["cloud", "cloud", "bird", "cloud"],
    "snow": ["snowflake", "snowflake", "snowflake", "snowflake"],
    "circus": ["balloon", "balloon", "confetti_dot", "star_small", "confetti_dot"],
}
