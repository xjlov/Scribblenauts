"""Kenney + Sunny-land + 自定义资源稳定映射

物品精灵完全用程序绘制，平台地面/场景道具用 Kenney 资源，
NPC 用 Kenney 角色（character_round/square）或 sunny-land 动物。
"""
import os
import pygame
from src.core.paths import asset_path

_CACHE: dict[str, pygame.Surface | None] = {}


def get(rel_path: str) -> pygame.Surface | None:
    """加载图片（带缓存）"""
    if rel_path in _CACHE:
        return _CACHE[rel_path]
    path = asset_path(rel_path)
    if os.path.exists(path):
        try:
            surf = pygame.image.load(path).convert_alpha()
            _CACHE[rel_path] = surf
            return surf
        except Exception:
            pass
    _CACHE[rel_path] = None
    return None


def get_tile(name: str) -> pygame.Surface | None:
    """获取 Kenney 主题瓦片 (grass/dirt/sand/snow/stone/brick/crate/water/ladder/chest/key/coin/gem/...)"""
    candidates = [
        f"kenney_scribble_platformer/PNG/Default/Tiles/tile_{name}.png",
        f"kenney_scribble_platformer/PNG/Default/tile_{name}.png",
        f"kenney_scribble_platformer/PNG/Default/{name}.png",
        f"tiles/ground/{name}.png",
    ]
    for c in candidates:
        s = get(c)
        if s:
            return s
    return None


def get_prop(name: str) -> pygame.Surface | None:
    """获取 Kenney 道具（chest/key/coin/gem/heart/flag/bush/tree/ladder/door/fence/crate/box）"""
    return get_tile(name)


def get_kbush() -> pygame.Surface | None:
    return get_prop("bush")


def get_knature() -> dict[str, pygame.Surface | None]:
    """获取 Kenney 自然元素（bush/tree/treeTop/treeTrunk）"""
    return {
        "bush": get_prop("bush"),
        "tree": get_prop("tree"),
        "tree_top": get_prop("treeTop"),
        "tree_trunk": get_prop("treeTrunk"),
        "rock": get_prop("stone"),
        "grass": get_prop("grass"),
        "sand": get_prop("sand"),
        "water": get_prop("water"),
        "brick": get_prop("brick"),
        "stone": get_prop("stone"),
        "snow": get_prop("stone"),
    }


def get_player_sprite(name: str = "p1") -> dict[str, pygame.Surface]:
    """获取玩家精灵帧"""
    frames = {}
    base = f"sprites/player/{name}"
    for st in ["stand", "jump", "duck", "hurt", "front"]:
        s = get(f"{base}_{st}.png")
        if s:
            frames[st] = s
    # 走路帧
    walk_dir = f"sprites/player/{name}_walk/PNG"
    for i in range(1, 12):
        s = get(f"{walk_dir}/{name}_walk{i:02d}.png")
        if s:
            frames[f"walk{i:02d}"] = s
    return frames


def get_npc_sprite(npc_id: str) -> dict[str, pygame.Surface]:
    """获取 NPC 精灵（Kenney character_round* / character_square* 主题色匹配）

    只支持 Red / Green / Yellow / Purple 4 色，按 NPC 角色性格分 round/square 体型。
    """
    # 主题色 + 体型映射（round = 友善, square = 威严）
    color_map = {
        "teacher":   ("Red", "round"),       # 红衣老师
        "chef":      ("Red", "square"),      # 厨师（胖墩方）
        "farmer1":   ("Green", "round"),     # 农夫（友善圆）
        "farmer2":   ("Yellow", "square"),   # 农夫助手
        "explorer":  ("Yellow", "round"),    # 探险家
        "astronaut": ("Purple", "round"),    # 宇航员
        "captain":   ("Red", "square"),      # 海盗船长（威严）
        "lookout":   ("Green", "square"),    # 瞭望员
        "climber":   ("Red", "round"),       # 登山者
        "tamer":     ("Purple", "square"),   # 驯兽师
        "clown":     ("Yellow", "round"),    # 小丑（圆胖）
        "audience":  ("Green", "square"),    # 观众
        "doctor":    ("Green", "round"),     # 医生
        "knight":    ("Purple", "square"),   # 骑士
    }
    mapping = color_map.get(npc_id, ("Yellow", "round"))
    color, variant = mapping
    frames = {}
    sprite_name = f"character_{variant}{color}"
    p = f"kenney_scribble_platformer/PNG/Default/{sprite_name}.png"
    s = get(p)
    if s:
        frames["default"] = s
    # 同时加载备用变体（用另一体型作为后备）
    alt_variant = "square" if variant == "round" else "round"
    alt_name = f"character_{alt_variant}{color}"
    alt_p = f"kenney_scribble_platformer/PNG/Default/{alt_name}.png"
    alt_s = get(alt_p)
    if alt_s:
        frames[f"alt"] = alt_s
    return frames


# === 主题装饰精灵（背景用） ===
def get_decoration_sprite(name: str) -> pygame.Surface | None:
    """获取装饰精灵（sunny_land / Kenney）"""
    candidates = [
        f"sunny_land/environment/props/{name}.png",
        f"kenney_scribble_platformer/PNG/Default/{name}.png",
        f"sprites/items/{name}.png",
    ]
    for c in candidates:
        s = get(c)
        if s:
            return s
    return None


# === 主题匹配精灵（Kenney theme-matched tiles） ===
THEME_TILES = {
    "school": {
        "ground": "brick",
        "platform": "block",
        "secondary": "stone",
        "accent": "grass",
    },
    "farm": {
        "ground": "grass",
        "platform": "grass",
        "secondary": "dirt",
        "accent": "bush",
    },
    "kitchen": {
        "ground": "brick",
        "platform": "brick",
        "secondary": "block",
        "accent": "crate",
    },
    "jungle": {
        "ground": "grass",
        "platform": "grass",
        "secondary": "stone",
        "accent": "tree",
    },
    "space": {
        "ground": "stone",
        "platform": "block",
        "secondary": "stone",
        "accent": "gem",
    },
    "pirate": {
        "ground": "sand",
        "platform": "sand",
        "secondary": "wood",
        "accent": "chest",
    },
    "snow": {
        "ground": "stone",
        "platform": "stone",
        "secondary": "stone",
        "accent": "tree",
    },
    "circus": {
        "ground": "grass",
        "platform": "block",
        "secondary": "grass",
        "accent": "crate",
    },
}


# === 关卡背景（按主题） ===
# 注意：避免使用低分辨率的 townbg / forestbg 视差条（拉伸后会变成"奇怪方块"）
# 优先使用 misc/ 下的全画幅背景图
THEME_BACKGROUNDS = {
    "school":  ["assets/backgrounds/misc/school.png"],
    "farm":    ["assets/backgrounds/misc/sunsetintheswamp.png"],
    "kitchen": ["assets/backgrounds/misc/Menu.png"],
    "jungle":  ["assets/backgrounds/parallax/forestbg-layer5.png"],
    "space":   ["assets/backgrounds/misc/wizardtower.png"],
    "pirate":  ["assets/backgrounds/misc/cloudsinthedesert.png"],
    "snow":    ["assets/backgrounds/misc/coldmountain.png"],
    "circus":  ["assets/backgrounds/misc/Menu.png"],
}


# === 主题天空渐变色（用于覆盖在背景图上，让天空统一） ===
THEME_SKY_OVERLAY = {
    "school":  ((180, 210, 255, 70), (240, 220, 200, 50)),  # 浅蓝→暖
    "farm":    ((180, 220, 255, 60), (255, 220, 170, 40)),  # 黄昏
    "kitchen": ((255, 200, 170, 60), (255, 230, 200, 40)),  # 暖橙
    "jungle":  ((150, 220, 180, 60), (200, 230, 160, 30)),  # 绿
    "space":   ((8, 10, 35, 100), (40, 20, 80, 80)),        # 深紫蓝
    "pirate":  ((110, 200, 240, 50), (255, 220, 170, 40)),  # 海蓝
    "snow":    ((200, 220, 240, 60), (250, 250, 255, 30)),  # 冰白
    "circus":  ((255, 195, 225, 60), (255, 230, 200, 40)),  # 粉
}


def get_theme_tile(theme_id: str, role: str = "ground") -> pygame.Surface | None:
    """获取主题瓦片（ground/platform/secondary/accent）"""
    mapping = THEME_TILES.get(theme_id, THEME_TILES["school"])
    tile_name = mapping.get(role, "grass")
    return get_tile(tile_name)


def get_theme_background(theme_id: str) -> pygame.Surface | None:
    """获取主题背景图"""
    paths = THEME_BACKGROUNDS.get(theme_id, [])
    for p in paths:
        if os.path.exists(p):
            try:
                return pygame.image.load(p).convert_alpha()
            except Exception:
                continue
    return None


def get_theme_sky_overlay(theme_id: str) -> tuple | None:
    """获取主题天空叠加色 ((top_rgba), (bot_rgba))"""
    return THEME_SKY_OVERLAY.get(theme_id)


# === 动态云朵 ===
CLOUD_SPRITES = {
    "cartoon_big": "assets/backgrounds/clouds/cloud-1.png",   # 大卡通云
    "cartoon_small": "assets/backgrounds/clouds/cloud-2.png", # 小卡通云
    "kenney_a": "assets/kenney_scribble_platformer/PNG/Default/background_cloudA.png",  # 瘦长云
    "kenney_b": "assets/kenney_scribble_platformer/PNG/Default/background_cloudB.png",  # 细云
}


def get_cloud_sprite(name: str = "cartoon_big", scale: float = 1.0) -> pygame.Surface | None:
    """获取云朵精灵"""
    path = CLOUD_SPRITES.get(name)
    if not path or not os.path.exists(path):
        return None
    try:
        surf = pygame.image.load(path).convert_alpha()
        if scale != 1.0:
            w, h = surf.get_size()
            surf = pygame.transform.scale(surf, (int(w * scale), int(h * scale)))
        return surf
    except Exception:
        return None
    return None