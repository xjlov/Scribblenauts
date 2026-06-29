"""Generate defense PPT for Scribblenauts Mini"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ── color palette ──
BG_DARK = RGBColor(18, 22, 38)
TITLE_GOLD = RGBColor(255, 220, 80)
TEXT_WHITE = RGBColor(240, 240, 250)
TEXT_GRAY = RGBColor(180, 190, 210)
ACCENT_BLUE = RGBColor(100, 180, 255)
ACCENT_GREEN = RGBColor(100, 255, 150)
ACCENT_RED = RGBColor(255, 100, 100)
ACCENT_PURPLE = RGBColor(200, 150, 255)
TABLE_HEADER = RGBColor(40, 45, 70)
TABLE_ROW1 = RGBColor(30, 35, 55)
TABLE_ROW2 = RGBColor(25, 30, 50)

def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_title(slide, text, y=Inches(0.3), size=Pt(44), color=TITLE_GOLD):
    txBox = slide.shapes.add_textbox(Inches(1), y, Inches(11.3), Inches(0.8))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = size
    p.font.color.rgb = color
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    return tf

def add_subtitle(slide, text, y=Inches(1.1), size=Pt(24), color=TEXT_GRAY):
    txBox = slide.shapes.add_textbox(Inches(1), y, Inches(11.3), Inches(0.6))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = size
    p.font.color.rgb = color
    p.alignment = PP_ALIGN.CENTER

def add_body(slide, text, y=Inches(1.8), left=Inches(1.5), width=Inches(10.3), size=Pt(22), color=TEXT_WHITE):
    txBox = slide.shapes.add_textbox(left, y, width, Inches(5))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text.split('\n')):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = size
        p.font.color.rgb = color
        p.space_after = Pt(6)
    return tf

def add_bullet(slide, text, y=Inches(1.8), left=Inches(1.5), size=Pt(20), color=TEXT_WHITE):
    return add_body(slide, text, y, left, Inches(10.3), size, color)

def add_table(slide, headers, rows, x=Inches(1.5), y=Inches(2), col_widths=None):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, x, y, Inches(10.3), Inches(0.4 * n_rows))
    table = table_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = w
    # header
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = TABLE_HEADER
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(18)
            p.font.color.rgb = TITLE_GOLD
            p.font.bold = True
            p.alignment = PP_ALIGN.CENTER
    # rows
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i+1, j)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TABLE_ROW1 if i % 2 == 0 else TABLE_ROW2
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(16)
                p.font.color.rgb = TEXT_WHITE
                p.alignment = PP_ALIGN.CENTER
    return table

def add_card(slide, title, body, x, y, w, h, bg_color=TABLE_HEADER):
    shape = slide.shapes.add_shape(1, x, y, w, h)  # 1 = rectangle
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.fill.background()
    # title
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(22)
    p.font.color.rgb = TITLE_GOLD
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    # body
    p2 = tf.add_paragraph()
    p2.text = body
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT_WHITE
    p2.alignment = PP_ALIGN.CENTER

# ═══════════════════════════════════════
# Slide 1 — Cover
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
set_bg(slide, BG_DARK)
add_title(slide, "Scribblenauts Mini", Inches(2.0), Pt(60), TITLE_GOLD)
add_subtitle(slide, "2D 横版平台解谜游戏", Inches(2.9), Pt(28), TEXT_GRAY)
add_body(slide, "Python + Pygame + Pymunk\n84 词英文词库 · 8 个关卡 · 10 条涌现交互规则\n灵感来自 Warner Bros. 《Scribblenauts》系列",
         Inches(3.8), Inches(2), Inches(9.3), Pt(20), ACCENT_BLUE)

# ═══════════════════════════════════════
# Slide 2 — Background
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "项目背景与灵感")
add_bullet(slide, "🎮 灵感来源：Warner Bros. 5th Cell《Scribblenauts》(NDS, 2009)\n   核心机制：输入英文单词 → 召唤对应物体 → 利用物理 & 化学反应解谜\n\n📝 本项目实现了一个迷你版本：\n   ✅ 84 个英文词条（元素/自然/工具/动物/食物/载具/建筑/人物）\n   ✅ 8 个关卡，每关 1-3 个 NPC 提出不同的难题\n   ✅ Pymunk 2D 物理引擎驱动\n   ✅ 10 条涌现式交互规则（火+木=燃烧、水+火=灭火…）\n   ✅ 数据驱动：词库和关卡用 JSON 配置", Inches(1.8))

# ═══════════════════════════════════════
# Slide 3 — Requirements
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "需求规格 (MoSCoW)")
add_table(slide,
    ["优先级", "功能", "状态"],
    [
        ["Must", "84词词库 + 物品召唤 + Pymunk物理", "✅"],
        ["Must", "10条涌现交互 + 8关 + 3星评价", "✅"],
        ["Must", "6场景状态机 + 存档系统 + 笔记本UI", "✅"],
        ["Should", "WASD移动/跳跃/蓄力跳/二段跳", "✅"],
        ["Should", "E键拾取/攀爬/骑乘/对话 + 狗追猪AI", "✅"],
        ["Should", "粒子特效(火/水/烟尘) + NPC动画 + 主题背景", "✅"],
        ["Could", "音效/BGM / 关卡编辑器 / 移动端移植", "❌"],
    ],
    y=Inches(1.8))

# ═══════════════════════════════════════
# Slide 4 — Architecture
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "技术架构")
add_body(slide, "分层架构（7层，单向依赖，上层→下层）", Inches(1.2), Inches(1.5), Inches(10.3), Pt(20), ACCENT_BLUE)

layers = [
    ("入口层 main.py", "程序入口，设置路径，启动 App"),
    ("应用层 app.py", "主类 + 游戏主循环 (60 FPS)"),
    ("场景管理 scene/", "SceneManager 栈式切换 (push/pop/replace)"),
    ("场景实现 scenes/", "menu / level_select / playing / paused / level_complete / game_over"),
    ("世界对象 world/", "player / npc / item / physics / interaction / scene_object / starite / hazards"),
    ("内容数据 content/", "words / levels / sprite_registry / procedural / sunny_land"),
    ("图形 & 通用 gfx/+core/", "particles / draw / text / paths / easing"),
]
for i, (name, desc) in enumerate(layers):
    y = Inches(2.0 + i * 0.6)
    add_card(slide, name, desc, Inches(2.5), y, Inches(8.3), Inches(0.55),
             RGBColor(30 + i*8, 35 + i*6, 55 + i*6))

# ═══════════════════════════════════════
# Slide 5 — Key Design Decisions
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "关键设计决策")
add_bullet(slide, "1️⃣ 场景栈式切换 — 暂停/恢复不需要销毁重建，push/pop 直接在 Playing 上面压暂停\n   例：[Playing] → push Paused → [Playing, Paused] → pop → [Playing]\n\n2️⃣ 玩家永远 DYNAMIC — 不切换 pymunk body_type，避免物理状态丢失\n   攀爬只设 shape.sensor=True，拾取只改物品的 body_type\n\n3️⃣ JSON 数据驱动 — 关卡和词库与代码分离\n   改一个平台坐标 = 改一行 JSON，重启游戏生效\n   8 关 = 8 个 JSON 文件\n\n4️⃣ 精灵注册表模式 — 84 词条→PNG 路径集中管理\n   sprite_registry.py 维护一个 dict，查 O(1)\n\n5️⃣ 规则表模式 — INTERACTION_RULES 声明式配置\n   加一条交互 = 加一行 Python dict", Inches(1.8))

# ═══════════════════════════════════════
# Slide 6 — Tech Stack
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "技术选型")
add_table(slide,
    ["组件", "选型", "版本", "用途"],
    [
        ["语言", "Python", "3.10+ (实测3.13)", "跨平台、快速开发"],
        ["图形渲染", "Pygame", "2.6+", "窗口/渲染/输入/字体"],
        ["2D 物理", "Pymunk", "6.x+", "Chipmunk2D封装，轻量API"],
        ["数据配置", "JSON", "标准库", "词库+关卡，可读可改"],
        ["打包", "PyInstaller", "6.x", "单文件 .exe"],
        ["素材", "Kenney Assets", "CC0", "300+真实PNG，免费商用"],
    ],
    y=Inches(1.8))

# ═══════════════════════════════════════
# Slide 7 — Item Spawning Flow
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "从输入单词到生成物品")
add_body(slide, '玩家输入 "dog" + Enter\n    ↓\nWordLibrary.get("dog")  →  查 words.json → {name, display, tags, physics, color}\n    ↓\nmake_item_from_word(word_data, pos, physics_world)\n    │\n    ├─ 根据 physics.size="medium" → SIZE_MAP = (56, 56)\n    ├─ 创建 pymunk Body(mass=3.0, DYNAMIC) + Poly 形状(56×56)\n    ├─ 加载精灵: sprite_registry["dog"] → "kenney_animals/PNG/Round/dog.png"\n    │   → pygame.image.load(path) → 等比缩放 → Surface\n    └─ Item(name, display, tags, body, shape, sprite)\n    ↓\n加入 playing.items 列表 → 每帧 update() + render()', Inches(1.8))

# ═══════════════════════════════════════
# Slide 8 — Interaction Engine
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "涌现式交互引擎")
add_table(slide,
    ["规则", "触发", "目标", "效果"],
    [
        ["burn", "tag:flammable", "name:fire", "3秒燃烧后消失"],
        ["extinguish", "name:fire", "name:water", "火消失 + 水花粒子"],
        ["unlock_door", "name:key", "name:door", "门物理体移除"],
        ["chase/flee", "name:cat/mouse", "name:mouse/cat", "追逐/逃跑 (240/300 px/s)"],
        ["fell_tree", "name:axe", "name:tree", "树倒下"],
        ["freeze/melt", "name:water/ice", "name:ice/fire", "状态转换"],
        ["grow_vine", "name:water", "name:vine", "藤蔓变可攀爬"],
    ],
    y=Inches(1.8))
add_body(slide, "每 0.12 秒: Item vs Item 配对 + Item vs SceneObject 碰撞检测 → 匹配规则表 → 执行 + cooldown",
         Inches(5.2), Inches(1.5), Inches(10.3), Pt(18), ACCENT_BLUE)

# ═══════════════════════════════════════
# Slide 9 — NPC Need System
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "NPC 任务系统")
add_table(slide,
    ["条件类型", "说明", "示例"],
    [
        ["task_done", "指定任务对象完成", "老师需要 book_01 完成"],
        ["task_in_area", "任务对象在矩形区域内", "3只猪都在围栏(820,300,280,380)"],
        ["item_near_npc", "物品在NPC 200px内", "船长附近有武器(6选1)"],
        ["reach_pos", "玩家到达矩形", "玩家踏上瞭望塔"],
        ["reach_x", "玩家x坐标超过值", "玩家走到x>920"],
        ["no_hazard", "危险标志=Flase", "门开了(door_locked=False)"],
        ["all", "多重条件同时满足", "开门 + 给苹果"],
    ],
    y=Inches(1.8))
add_body(slide, "多词匹配(names数组): NPC接受多个物品中的任意一个，提高玩家尝试成功率",
         Inches(5.2), Inches(1.5), Inches(10.3), Pt(18), ACCENT_GREEN)

# ═══════════════════════════════════════
# Slide 10 — 8 Levels
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "8 个关卡设计")
add_table(slide,
    ["#", "关卡", "场景主题", "NPC数", "核心障碍", "推荐词数"],
    [
        ["1", "绿色山丘", "school", "2", "塔太高 + 宝箱锁", "3"],
        ["2", "阳光农场", "farm", "2", "猪跑出 + 庄稼旱", "3"],
        ["3", "火焰厨房", "kitchen", "2", "灶台火 + 缺食材", "3"],
        ["4", "遗忘之门", "jungle", "1", "锁门挡路", "3"],
        ["5", "天空之城", "space", "1", "天线极高(低重)", "3"],
        ["6", "海盗宝藏", "pirate", "2", "宝箱+塔+武器", "4"],
        ["7", "冰封山脉", "snow", "2", "柴堆无火+饿", "3"],
        ["8", "马戏大结局", "circus", "3", "狮子入笼+气球蛋糕", "5"],
    ],
    y=Inches(1.8))

# ═══════════════════════════════════════
# Slide 11 — 3-Star System
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "3 星评价系统")
add_table(slide,
    ["星级", "条件", "设计意图"],
    [
        ["1★", "完成全部 NPC 任务", "通关即给星，保底的成就感"],
        ["2★", "通关 + 使用 1 个推荐词", "引导玩家尝试一种推荐解法"],
        ["3★", "通关 + 使用 2+ 个推荐词", "鼓励多解法探索，重玩价值"],
    ],
    y=Inches(2.5))
add_body(slide, "推荐词 = 每关预设的 3-5 个英文单词 (如 L1: ladder, jetpack, key)\nNPC 对话不透露具体单词，玩家需自己尝试",
         Inches(4.5), Inches(1.5), Inches(10.3), Pt(18), ACCENT_GREEN)

# ═══════════════════════════════════════
# Slide 12 — Challenges & Lessons
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "挑战与收获")
add_bullet(slide, "遇到的困难:\n   ❌ Pymunk KINEMATIC↔DYNAMIC 切换时质量/惯量丢失 → E键后角色卡死\n   ❌ 关键词汇不够导致 NPC 需求太单一 → 扩词库到 84 词 + 多词匹配\n   ❌ 手写关卡坐标反复调整 → 改成 JSON 数据驱动\n\n学到的知识:\n   ✅ 游戏引擎集成: Pygame(渲染) + Pymunk(物理) 的配合方式\n   ✅ 状态管理: 栈式场景切换 push/pop 的设计模式\n   ✅ 数据驱动: JSON 分离数据与逻辑的价值\n   ✅ AI 辅助开发: 如何用 AI 加速（也学到了局限性）\n   ✅ 架构设计: 分层解耦的重要性（7 层单向依赖）", Inches(1.8))

# ═══════════════════════════════════════
# Slide 13 — Stats
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "项目统计")
add_table(slide,
    ["指标", "数值"],
    [
        ["Python 源码", "16 文件 / ~3000 行"],
        ["词库规模", "84 个英文单词 / 8 类"],
        ["关卡", "8 个 JSON 文件"],
        ["素材", "Kenney Assets (CC0) / ~300 张 PNG 引用"],
        ["交互规则", "10 条涌现式交互"],
        ["场景", "6 个 (菜单/选关/游玩/暂停/通关/失败)"],
        ["NPC 任务类型", "7 种需求判定方式"],
        ["窗口 & 帧率", "1280×720 / 60 FPS"],
        ["存档", "JSON / 3 槽位 / AppData"],
    ],
    y=Inches(1.8))

# ═══════════════════════════════════════
# Slide 14 — Thanks
# ═══════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(slide, BG_DARK)
add_title(slide, "谢谢！", Inches(2.5), Pt(64), TITLE_GOLD)
add_subtitle(slide, "Q & A", Inches(3.5), Pt(36), TEXT_GRAY)
add_body(slide, "Scribblenauts Mini\nPython + Pygame + Pymunk\n84 词 · 8 关 · 10 条交互 · 3 星评价",
         Inches(4.5), Inches(2), Inches(9.3), Pt(20), ACCENT_BLUE)

# ── Save ──
out = "docs/Scribblenauts_Mini_答辩.pptx"
prs.save(out)
print(f"PPT saved: {out}")
