"""中世纪奇幻包精灵映射 —— 41 词条全部用真实 PNG

用 `2d misc/medieval-fantasy` 里的 items 映射到 41 词条。
每个词条都有：static sprite + 可能的 animation frames
"""
import os
import pygame
from src.core.paths import asset_path


_CACHE: dict[str, pygame.Surface | None] = {}


def _load(rel: str, scale: float = 1.0) -> pygame.Surface | None:
    key = f"{rel}@{scale:.2f}"
    if key in _CACHE:
        return _CACHE[key]
    path = asset_path(rel)
    if not os.path.exists(path):
        _CACHE[key] = None
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
        if scale != 1.0:
            w, h = img.get_size()
            img = pygame.transform.scale(img, (int(w * scale), int(h * scale)))
        _CACHE[key] = img
        return img
    except Exception:
        _CACHE[key] = None
        return None


# === 41 词条 → medieval 包路径映射 ===
# 注意：仅保留确认正确的映射。中世纪包的 numbered items 不匹配词条名，
# 所以大部分词条靠 procedural.py 的程序绘制（质量更好、更准确）。
WORD_MEDIEVAL_MAP = {
    # === 元素 (中世纪 element 系列有真实对应) ===
    "fire":   ["medieval/items/element/4.png"],  # 火
    "water":  ["medieval/items/element/3.png"],  # 水
    "ice":    ["medieval/items/element/2.png"],  # 冰
    "wind":   ["medieval/items/element/1.png"],  # 风
    "electricity": ["medieval/items/element/5.png"],  # 电
}


def get_word_sprite(name: str, size: tuple[int, int] = (56, 56)) -> pygame.Surface | None:
    """获取词条精灵（带尺寸适配）"""
    paths = WORD_MEDIEVAL_MAP.get(name)
    if not paths:
        return None
    sprite = _load(paths[0])
    if not sprite:
        return None
    # 缩放到目标尺寸
    sw, sh = sprite.get_size()
    scale = min(size[0] / sw, size[1] / sh) * 1.5  # 留点余量
    new_w, new_h = int(sw * scale), int(sh * scale)
    return pygame.transform.scale(sprite, (new_w, new_h))


def get_word_frames(name: str, size: tuple[int, int] = (56, 56), n_frames: int = 4) -> list[pygame.Surface]:
    """获取词条动画帧"""
    paths = WORD_MEDIEVAL_MAP.get(name, [])
    if not paths:
        return []
    frames = []
    for i in range(min(n_frames, len(paths))):
        sprite = _load(paths[i])
        if not sprite:
            continue
        sw, sh = sprite.get_size()
        scale = min(size[0] / sw, size[1] / sh) * 1.5
        new_w, new_h = int(sw * scale), int(sh * scale)
        frames.append(pygame.transform.scale(sprite, (new_w, new_h)))
    return frames if frames else []


# === 完整 symbols/emblem 系列（给 NPC） ===
def get_symbol_frame(idx: int, size: tuple[int, int] = (60, 60)) -> pygame.Surface | None:
    """获取 emblem 系列的指定索引帧（用于 NPC 头像）"""
    sprite = _load(f"medieval/items/emblem/{idx % 6 + 1}.png")
    if not sprite:
        return None
    sw, sh = sprite.get_size()
    scale = min(size[0] / sw, size[1] / sh) * 1.5
    new_w, new_h = int(sw * scale), int(sh * scale)
    return pygame.transform.scale(sprite, (new_w, new_h))


# === 食物/药水/符号 各种额外 ===
def get_food() -> pygame.Surface | None:
    return _load("medieval/items/food-&-potion/food.png")


def get_potion() -> pygame.Surface | None:
    return _load("medieval/items/food-&-potion/potion.png")


# === HUD 元素 ===
def get_heart_full() -> pygame.Surface | None:
    return _load("medieval/hud/full-heart.png")


def get_heart_empty() -> pygame.Surface | None:
    return _load("medieval/hud/empty-heart.png")
