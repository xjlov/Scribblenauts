"""UI 主题 —— 8 关主题色 + 调色板"""
# === 主色板 ===
COLOR_PRIMARY = (255, 180, 50)
COLOR_PRIMARY_DARK = (210, 130, 30)
COLOR_SECONDARY = (70, 140, 220)
COLOR_SUCCESS = (90, 200, 110)
COLOR_DANGER = (220, 70, 70)
COLOR_WARNING = (255, 150, 60)

# === 背景 ===
COLOR_BG_DARK = (18, 22, 38)
COLOR_BG_MID = (32, 38, 58)
COLOR_BG_LIGHT = (50, 58, 80)
COLOR_BG_OVERLAY = (8, 10, 22, 200)

# === 文字 ===
COLOR_TEXT_PRIMARY = (245, 245, 250)
COLOR_TEXT_SECONDARY = (180, 188, 210)
COLOR_TEXT_ACCENT = (255, 215, 90)
COLOR_TEXT_DARK = (25, 28, 45)
COLOR_TEXT_MUTED = (130, 140, 165)

# === UI 组件 ===
COLOR_PANEL_BG = (28, 32, 55, 235)
COLOR_PANEL_BORDER = (80, 95, 145)
COLOR_PANEL_HEADER = (40, 46, 80)
COLOR_BUTTON_NORMAL = (60, 75, 120)
COLOR_BUTTON_HOVER = (95, 115, 175)
COLOR_BUTTON_ACTIVE = (125, 150, 215)
COLOR_BUTTON_DISABLED = (55, 55, 70)
COLOR_CARD_BG = (38, 44, 72)
COLOR_CARD_BORDER = (70, 85, 130)
COLOR_CARD_LOCKED = (32, 32, 48)

# === 状态色 ===
COLOR_HP_FULL = (230, 70, 90)
COLOR_HP_EMPTY = (60, 60, 80)
COLOR_STAR_GOLD = (255, 200, 60)
COLOR_STAR_GRAY = (60, 60, 80)

# === 布局 ===
PANEL_RADIUS = 14
BUTTON_RADIUS = 10
CARD_RADIUS = 16
HUD_HEIGHT = 40
HUD_PADDING = 14

# === 字体 ===
FONT_SIZE_TITLE = 72
FONT_SIZE_HEADING = 36
FONT_SIZE_BODY = 24
FONT_SIZE_SMALL = 16
FONT_SIZE_HUGE = 96

# === 8 关主题色 (sky_top, sky_bot, accent) ===
LEVEL_THEMES = [
    {"id": "school",   "sky": [(180, 210, 255), (240, 220, 200)], "accent": (255, 200, 90),  "name": "校园日"},
    {"id": "farm",     "sky": [(155, 220, 175), (240, 230, 170)], "accent": (200, 255, 120), "name": "阳光农场"},
    {"id": "kitchen",  "sky": [(255, 180, 130), (255, 220, 180)], "accent": (255, 130, 70),  "name": "厨房危机"},
    {"id": "jungle",   "sky": [(120, 190, 130), (200, 230, 160)], "accent": (60, 160, 80),   "name": "丛林探险"},
    {"id": "space",    "sky": [(8, 10, 35), (40, 20, 80)],        "accent": (120, 200, 255), "name": "太空站"},
    {"id": "pirate",   "sky": [(110, 200, 240), (255, 220, 170)], "accent": (220, 170, 80),  "name": "海盗湾"},
    {"id": "snow",     "sky": [(200, 220, 240), (250, 250, 255)], "accent": (220, 235, 250), "name": "雪山救援"},
    {"id": "circus",   "sky": [(255, 200, 230), (255, 230, 200)], "accent": (240, 120, 200), "name": "马戏团"},
]
