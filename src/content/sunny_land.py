"""Sunny-land 资源加载器 —— 真实玩家/动物/食物/环境精灵"""
import os
import pygame
from src.core.paths import asset_path


_CACHE: dict[str, pygame.Surface | None] = {}


def _load(rel: str, scale: float = 1.0) -> pygame.Surface | None:
    """加载图片，可选缩放"""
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


# === 玩家精灵 ===
def get_player_frames(scale: float = 2.0) -> dict[str, list[pygame.Surface]]:
    """获取玩家所有状态帧"""
    out = {"idle": [], "run": [], "jump": [], "climb": [], "crouch": [], "hurt": []}
    for state in out.keys():
        i = 1
        while True:
            img = _load(f"sunny_land/sprites/player/{state}/player-{state}-{i}.png", scale)
            if img is None:
                break
            out[state].append(img)
            i += 1
    return out


def get_player_idle(scale: float = 2.0) -> pygame.Surface | None:
    return _load("sunny_land/sprites/player/idle/player-idle-1.png", scale)


def get_player_run_frames(scale: float = 2.0) -> list[pygame.Surface]:
    out = []
    i = 1
    while True:
        img = _load(f"sunny_land/sprites/player/run/player-run-{i}.png", scale)
        if img is None:
            break
        out.append(img)
        i += 1
    return out


def get_player_jump_frames(scale: float = 2.0) -> list[pygame.Surface]:
    out = []
    i = 1
    while True:
        img = _load(f"sunny_land/sprites/player/jump/player-jump-{i}.png", scale)
        if img is None:
            break
        out.append(img)
        i += 1
    return out


def get_player_hurt(scale: float = 2.0) -> pygame.Surface | None:
    img = _load("sunny_land/sprites/player/hurt/player-hurt-1.png", scale)
    if img is None:
        # fallback
        img = _load("sunny_land/sprites/player/jump/player-jump-1.png", scale)
    return img


def get_player_climb_frames(scale: float = 2.0) -> list[pygame.Surface]:
    out = []
    i = 1
    while True:
        img = _load(f"sunny_land/sprites/player/climb/player-climb-{i}.png", scale)
        if img is None:
            break
        out.append(img)
        i += 1
    return out


# === 动物精灵 ===
def get_animal_frames(kind: str, scale: float = 2.0) -> list[pygame.Surface]:
    """获取动物所有帧（opossum/eagle/cherry/frog）"""
    out = []
    i = 1
    while True:
        img = _load(f"sunny_land/sprites/{kind}/{kind}-{i}.png", scale)
        if img is None:
            break
        out.append(img)
        i += 1
    return out


def get_opossum_frames(scale: float = 2.0) -> list[pygame.Surface]:
    return get_animal_frames("opossum", scale)


def get_eagle_frames(scale: float = 2.0) -> list[pygame.Surface]:
    out = []
    for i in range(1, 5):
        img = _load(f"sunny_land/sprites/eagle/eagle-attack-{i}.png", scale)
        if img:
            out.append(img)
    return out


def get_cherry_frames(scale: float = 2.0) -> list[pygame.Surface]:
    return get_animal_frames("cherry", scale)


def get_frog_idle_frames(scale: float = 2.0) -> list[pygame.Surface]:
    out = []
    i = 1
    while True:
        img = _load(f"sunny_land/sprites/frog/idle/frog-idle-{i}.png", scale)
        if img is None:
            break
        out.append(img)
        i += 1
    return out


def get_frog_jump_frames(scale: float = 2.0) -> list[pygame.Surface]:
    out = []
    i = 1
    while True:
        img = _load(f"sunny_land/sprites/frog/jump/frog-jump-{i}.png", scale)
        if img is None:
            break
        out.append(img)
        i += 1
    return out


# === 收集品/特效 ===
def get_gem_frames(scale: float = 2.0) -> list[pygame.Surface]:
    return get_animal_frames("gem", scale)


def get_item_feedback_frames(scale: float = 2.0) -> list[pygame.Surface]:
    return get_animal_frames("item-feedback", scale)


def get_enemy_death_frames(scale: float = 2.0) -> list[pygame.Surface]:
    return get_animal_frames("enemy-death", scale)


# === 环境层 ===
def get_env_back(scale: float = 1.0) -> pygame.Surface | None:
    return _load("sunny_land/environment/layers/back.png", scale)


def get_env_middle(scale: float = 1.0) -> pygame.Surface | None:
    return _load("sunny_land/environment/layers/middle.png", scale)


def get_env_props(scale: float = 1.0) -> pygame.Surface | None:
    return _load("sunny_land/environment/props/props.png", scale)


def get_env_tile(name: str, scale: float = 1.0) -> pygame.Surface | None:
    """获取环境 props 里的物体（bush/crate/door/face-block 等）"""
    return _load(f"sunny_land/environment/props/{name}.png", scale)


# === Tileset 平台瓦片（16x16 程序化拼接） ===
# Sunny-land tileset 的平台由多个 16x16 瓦片拼接而成：
#   - 顶部行 (row 1)：含草/石/雪 等顶部装饰
#   - 后续行 (row 2+)：柱身的不同段
#   - 不同 col 表示不同平台形状（单柱/双柱/三柱等）

def get_tileset_tile(col: int, row: int, size: int = 16) -> pygame.Surface | None:
    """从 sunny-land tileset 裁剪指定 (col, row) 的 16x16 瓦片"""
    tileset = _load("sunny_land/environment/layers/tileset.png")
    if tileset is None:
        return None
    sx = col * size
    sy = row * size
    if sx + size > tileset.get_width() or sy + size > tileset.get_height():
        return None
    clip = pygame.Surface((size, size), pygame.SRCALPHA)
    clip.blit(tileset, (0, 0), (sx, sy, size, size))
    return clip


# 平台组合瓦片（top 顶部 / body 中段 / bottom 底部）
# 注释：sunny-land tileset 没有所有主题的完整平台瓦片，
# 大多数主题共用草顶 + 泥身风格（与原 sunny-land 美术一致）
PLATFORM_TILE_MAP = {
    # 草地（绿色草顶 + 棕色泥身）
    "grass":  {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
    # 沙地（用同一套草顶 + 泥身）
    "sand":   {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
    # 雪地（用同一套草顶 + 泥身）
    "snow":   {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
    # 洞穴/石头（用同一套草顶 + 泥身）
    "stone":  {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
    "cave":   {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
    # 紫色（用同一套草顶 + 泥身）
    "purple": {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
    # 砖块（用同一套草顶 + 泥身）
    "brick":  {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
    # 木箱（用同一套草顶 + 泥身）
    "crate":  {"top_row": 1, "body_rows": [2], "top_col": 1, "body_col": 13},
}


def get_platform_top_tile(tile_name: str) -> pygame.Surface | None:
    """获取平台顶部瓦片（16x16，含装饰顶）"""
    cfg = PLATFORM_TILE_MAP.get(tile_name, PLATFORM_TILE_MAP["grass"])
    return get_tileset_tile(cfg["top_col"], cfg["top_row"])


def get_platform_body_tile(tile_name: str, body_index: int = 0) -> pygame.Surface | None:
    """获取平台柱身瓦片（16x16，body_index 用于多柱身变体）"""
    cfg = PLATFORM_TILE_MAP.get(tile_name, PLATFORM_TILE_MAP["grass"])
    rows = cfg["body_rows"]
    if not rows:
        return None
    row = rows[body_index % len(rows)]
    return get_tileset_tile(cfg["body_col"], row)


def get_platform_pillar_for_tile(tile_name: str) -> dict:
    """返回平台瓦片组：{top, body1, body2}（可能为 None）"""
    return {
        "top":   get_platform_top_tile(tile_name),
        "body1": get_platform_body_tile(tile_name, 0),
        "body2": get_platform_body_tile(tile_name, 1),
    }


# === 缓存清除 ===
def clear_cache():
    _CACHE.clear()
