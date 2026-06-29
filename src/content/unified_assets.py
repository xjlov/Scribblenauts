"""统一精灵 loader —— 整合多包资源

策略：
- 瓦片/角色：Kenney Scribble (platformer 风格)
- 物品/任务：Medieval (精致手绘) + Sunny-land
- HUD：Kenney
- 动物：Sunny-land 真实精灵
"""
import os
import pygame
from src.core.paths import asset_path


_CACHE: dict[str, pygame.Surface | None] = {}


def _load(rel: str) -> pygame.Surface | None:
    if rel in _CACHE:
        return _CACHE[rel]
    path = asset_path(rel)
    if not os.path.exists(path):
        _CACHE[rel] = None
        return None
    try:
        s = pygame.image.load(path).convert_alpha()
        _CACHE[rel] = s
        return s
    except Exception:
        _CACHE[rel] = None
        return None


def _fit(sprite: pygame.Surface, size: tuple[int, int]) -> pygame.Surface:
    """等比缩放到目标尺寸"""
    sw, sh = sprite.get_size()
    target_w, target_h = size
    scale = min(target_w / sw, target_h / sh)
    new_w, new_h = int(sw * scale), int(sh * scale)
    return pygame.transform.scale(sprite, (new_w, new_h))


# === 41 词条 → 真实精灵映射 ===
# 仅保留确认正确的映射。其他全部回退到 procedural.py 程序绘制（质量更好、100%准确）。
# 程序绘制精灵位于 src/gfx/procedural.py 各 draw_* 函数。
WORD_ASSETS = {
    # === 元素 (中世纪 element 系列有真实火水冰风电图) ===
    "fire":   ["medieval/items/element/4.png"],
    "water":  ["medieval/items/element/3.png"],
    "ice":    ["medieval/items/element/2.png"],
    "wind":   ["medieval/items/element/1.png"],
    "electricity": ["medieval/items/element/5.png"],

    # === 仅保留 Kenney 中有准确对应的 ===
    "ladder": ["kenney_scribble_platformer/PNG/Default/tile_ladder.png"],
    "tree":   ["kenney_scribble_platformer/PNG/Default/tile_tree.png"],
    "door":   ["kenney_scribble_platformer/PNG/Default/tile_door.png"],
    "fence":  ["kenney_scribble_platformer/PNG/Default/tile_fence.png"],
    "cage":   ["kenney_scribble_platformer/PNG/Default/tile_fenceHigh.png"],
}


# === 平台瓦片（Kenney Scribble 完整） ===
TILE_ASSETS = {
    "grass":   "kenney_scribble_platformer/PNG/Default/tile_grass.png",
    "dirt":    "kenney_scribble_platformer/PNG/Default/tile_grass.png",
    "stone":   "kenney_scribble_platformer/PNG/Default/tile_stone.png",
    "brick":   "kenney_scribble_platformer/PNG/Default/tile_brick.png",
    "wood":    "kenney_scribble_platformer/PNG/Default/tile_wood.png",
    "sand":    "kenney_scribble_platformer/PNG/Default/tile_sand.png",
    "snow":    "kenney_scribble_platformer/PNG/Default/tile_grass.png",
    "default": "kenney_scribble_platformer/PNG/Default/tile_grass.png",
}


# === 角色（Kenney 4 色 4 形状） ===
CHARACTERS = {
    # 4 种体型（round/hand/square）x 4 种颜色（红/黄/绿/紫）
    "round_red":    "kenney_scribble_platformer/PNG/Default/character_roundRed.png",
    "round_yellow": "kenney_scribble_platformer/PNG/Default/character_roundYellow.png",
    "round_green":  "kenney_scribble_platformer/PNG/Default/character_roundGreen.png",
    "round_purple": "kenney_scribble_platformer/PNG/Default/character_roundPurple.png",
    "square_red":   "kenney_scribble_platformer/PNG/Default/character_squareRed.png",
    "square_yellow":"kenney_scribble_platformer/PNG/Default/character_squareYellow.png",
    "square_green": "kenney_scribble_platformer/PNG/Default/character_squareGreen.png",
    "square_purple":"kenney_scribble_platformer/PNG/Default/character_squarePurple.png",
    "hand_red":     "kenney_scribble_platformer/PNG/Default/character_handRed.png",
    "hand_yellow":  "kenney_scribble_platformer/PNG/Default/character_handYellow.png",
    "hand_green":   "kenney_scribble_platformer/PNG/Default/character_handGreen.png",
    "hand_purple":  "kenney_scribble_platformer/PNG/Default/character_handPurple.png",
}


# === HUD（Kenney） ===
HUD_ASSETS = {
    "heart_full":   "kenney_scribble_platformer/PNG/Default/tile_heart.png",
    "heart_empty":  "kenney_scribble_platformer/PNG/Default/hud_heartEmpty.png" if False else "kenney_scribble_platformer/PNG/Default/tile_heart.png",
    "coin":         "kenney_scribble_platformer/PNG/Default/tile_coin.png",
    "gem":          "kenney_scribble_platformer/PNG/Default/tile_gem.png",
    "star":         "kenney_scribble_platformer/PNG/Default/tile_gem.png",
    "key":          "kenney_scribble_platformer/PNG/Default/tile_key.png",
}


# === API ===
def get_word_sprite(name: str, size: tuple[int, int] = (56, 56)) -> pygame.Surface | None:
    """获取词条精灵"""
    paths = WORD_ASSETS.get(name)
    if not paths:
        return None
    sprite = _load(paths[0])
    if not sprite:
        return None
    return _fit(sprite, size)


def get_tile_sprite(name: str) -> pygame.Surface | None:
    """获取平台瓦片"""
    rel = TILE_ASSETS.get(name, TILE_ASSETS["default"])
    return _load(rel)


def get_character(name: str, size: tuple[int, int] = (60, 60)) -> pygame.Surface | None:
    """获取角色精灵（用于 NPC）"""
    rel = CHARACTERS.get(name)
    if not rel:
        return None
    sprite = _load(rel)
    if not sprite:
        return None
    return _fit(sprite, size)


def get_hud(name: str, size: tuple[int, int] = (32, 32)) -> pygame.Surface | None:
    """获取 HUD 元素"""
    rel = HUD_ASSETS.get(name)
    if not rel:
        return None
    sprite = _load(rel)
    if not sprite:
        return None
    return _fit(sprite, size)


# === NPC 角色映射（按 npc_id 选合适的角色） ===
NPC_CHARACTER_MAP = {
    "teacher":  ("hand_yellow", "老"),
    "chef":     ("round_red", "厨"),
    "farmer1":  ("round_green", "农"),
    "farmer2":  ("round_green", "农"),
    "explorer": ("square_green", "探"),
    "astronaut":("hand_purple", "宇"),
    "captain":  ("square_red", "海"),
    "lookout":  ("round_purple", "瞭"),
    "climber":  ("hand_red", "登"),
    "tamer":    ("square_yellow", "驯"),
    "clown":    ("hand_red", "丑"),
    "audience": ("round_purple", "观"),
    "doctor":   ("round_red", "医"),
    "knight":   ("square_purple", "骑"),
}
