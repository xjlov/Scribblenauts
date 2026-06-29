"""文字渲染：自动 fallback 中文字体"""
import os
import pygame

# 缓存避免反复创建
_FONT_CACHE: dict[tuple, pygame.font.Font] = {}

# Windows 内置中文字体优先顺序
_CHINESE_FONTS = [
    "microsoftyaheiui", "microsoftyahei", "simhei", "simsun",
    "msyh", "dengxian", "fangsong", "kaiti", "notosanscjksc",
]


def _find_chinese_font_path() -> str | None:
    """尝试找到系统支持中文的 TTF"""
    if os.name == "nt":
        windir = os.environ.get("WINDIR", r"C:\Windows")
        fonts_dir = os.path.join(windir, "Fonts")
        if os.path.isdir(fonts_dir):
            for f in os.listdir(fonts_dir):
                lname = f.lower()
                if any(k in lname for k in ("yahei", "msyh", "simhei", "simsun")) and f.lower().endswith((".ttc", ".ttf")):
                    return os.path.join(fonts_dir, f)
    return None


_CHINESE_FONT_PATH = None
_initialized = False


def _ensure_init():
    global _CHINESE_FONT_PATH, _initialized
    if _initialized:
        return
    _initialized = True
    _CHINESE_FONT_PATH = _find_chinese_font_path()


def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    _ensure_init()
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    if _CHINESE_FONT_PATH:
        font = pygame.font.Font(_CHINESE_FONT_PATH, size)
    else:
        font = pygame.font.SysFont(None, size, bold=bold)
    if bold:
        font.set_bold(True)
    _FONT_CACHE[key] = font
    return font


def render_text(text: str, size: int, color: tuple, bold: bool = False,
                antialias: bool = True) -> pygame.Surface:
    font = get_font(size, bold=bold)
    return font.render(text, antialias, color)


def draw_text(surface: pygame.Surface, text: str, size: int, color: tuple,
              pos: tuple[int, int], center: bool = False, bold: bool = False,
              shadow: tuple | None = None, shadow_offset: int = 2):
    surf = render_text(text, size, color, bold=bold)
    if shadow is not None:
        sh = render_text(text, size, shadow, bold=bold)
        x, y = pos
        if center:
            x -= sh.get_width() // 2
            y -= sh.get_height() // 2
        surface.blit(sh, (x + shadow_offset, y + shadow_offset))
    x, y = pos
    if center:
        x -= surf.get_width() // 2
        y -= surf.get_height() // 2
    surface.blit(surf, (x, y))
    return surf.get_rect(x=x, y=y)
