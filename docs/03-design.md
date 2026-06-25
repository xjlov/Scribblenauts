# Scribblenauts 迷你版 v2.0 - 架构与技术设计

> 文档版本：v2.0 · 编写日期：2026-06-25
> 上版：v0.4（2026-06-25）—— 5 关 Starite 触碰 + 涌现式交互
> 引用：`01-requirements.md`（v2.0）、`02-srs.md`（v0.2）

---

## 1. 技术栈

| 类别 | 选型 | 版本 |
|------|------|------|
| Python | CPython | 3.10+ |
| pygame | SDL2 封装 | 2.6+ |
| pymunk | Box2D 封装 | 6.x+ |
| 中文字体 | Windows 系统字体自动 fallback | microsoftyahei / simhei |
| 配置/存档 | JSON | - |
| 打包 | PyInstaller | 6.x |

---

## 2. 分层架构（v2.0 扩展）

```
┌──────────────────────────────────────────────────────────┐
│ Layer 0: 入口 (src/main.py)                              │
├──────────────────────────────────────────────────────────┤
│ Layer 1: 主循环 (src/game.py)                            │
│   ├─ Game 类（持有所有系统）                             │
│   ├─ StateMachine                                       │
│   └─ SaveManager（NEW）                                 │
├──────────────────────────────────────────────────────────┤
│ Layer 2: 状态层 (src/states/)                            │
│   ├─ State (ABC)                                         │
│   ├─ Menu / LevelSelect / Playing / Paused /             │
│   │   LevelComplete / GameOver                           │
│   └─ 所有状态增加 transition 动画支持（NEW）            │
├──────────────────────────────────────────────────────────┤
│ Layer 3: 系统层 (src/systems/)                           │
│   ├─ WordSystem                                          │
│   ├─ EntityFactory                                       │
│   ├─ PhysicsWorld                                        │
│   ├─ InteractionEngine（扩展 8+ 条规则）                │
│   ├─ ParticleManager（NEW）                              │
│   └─ AnimationController（NEW）                          │
├──────────────────────────────────────────────────────────┤
│ Layer 4: 实体层 (src/entities/)                          │
│   ├─ Player（增加动画帧）                               │
│   ├─ NPC（增加完成动画）                                │
│   ├─ Starite（保持）                                    │
│   ├─ Entity（通用召唤物体）                             │
│   └─ SceneObject（扩展：Wall/Door/Fence/Cage等）        │
├──────────────────────────────────────────────────────────┤
│ Layer 5: UI 层 (src/ui/)（NEW）                          │
│   ├─ Button / Card / Panel 组件                         │
│   ├─ Theme（配色/字体/圆角常量）                       │
│   ├─ Transition（淡入淡出/滑入）                       │
│   └─ ParticleRenderer                                   │
├──────────────────────────────────────────────────────────┤
│ Layer 6: 资源 + 工具 (src/resources/, src/utils/)        │
│   ├─ WordLoader                                          │
│   ├─ SaveManager（NEW）                                  │
│   ├─ paths                                               │
│   └─ fonts                                               │
├──────────────────────────────────────────────────────────┤
│ 横向：config.py（全局常量）                              │
│       theme.py（UI 主题常量）（NEW）                    │
└──────────────────────────────────────────────────────────┘
```

**依赖方向**：上层依赖下层，**单向**。新增 UI 层在实体层之上、状态层之下。

---

## 3. 目录结构（v2.0）

```
Scribblenauts/                  # 项目根目录
├── docs/
│   ├── 01-requirements.md
│   ├── 02-srs.md
│   ├── 03-design.md            # 本文件
│   ├── 04-wbs-schedule.md
│   └── 05-risk-register.md
├── src/
│   ├── main.py
│   ├── game.py                 # Game + StateMachine + SaveManager
│   ├── config.py               # 全局常量
│   ├── theme.py                # UI 主题（NEW）
│   ├── entities/
│   │   ├── player.py           # Maxwell + 动画帧
│   │   ├── npc.py
│   │   ├── star.py             # Starite
│   │   ├── entity.py
│   │   └── scene_object.py     # 扩展场景物体
│   ├── systems/
│   │   ├── word_system.py
│   │   ├── entity_factory.py   # 增强精灵生成
│   │   ├── physics_world.py
│   │   ├── interaction_engine.py  # 13 条规则
│   │   ├── particle_manager.py    # NEW
│   │   └── animation_controller.py # NEW
│   ├── states/
│   │   ├── state.py
│   │   ├── menu_state.py       # 重做：云朵背景 + 按钮
│   │   ├── level_select_state.py  # 重做：缩略图卡片 + 锁
│   │   ├── playing_state.py    # 重做：NPC 驱动 + 粒子
│   │   ├── paused_state.py
│   │   ├── level_complete_state.py # 重做：烟花粒子
│   │   └── game_over_state.py
│   ├── ui/                     # NEW
│   │   ├── __init__.py
│   │   ├── button.py           # Button 组件
│   │   ├── panel.py            # Panel/Card 组件
│   │   ├── transition.py       # 过渡动画
│   │   └── particle_renderer.py
│   ├── resources/
│   │   ├── word_loader.py
│   │   └── save_manager.py     # NEW
│   └── utils/
│       ├── paths.py
│       └── fonts.py
├── assets/
│   ├── words/words.json        # 35 词（词库数据）
│   ├── sprites/                # 精灵素材
│   ├── tiles/                  # 瓦片素材
│   ├── ui/                     # UI 素材
│   └── backgrounds/            # 背景素材
├── 素材/                       # 原始素材包（本地）
├── asset_downloader.py         # 素材下载&整理脚本
└── requirements.txt
```

---

## 4. 核心模块设计

### 4.1 UI 主题系统 (`src/theme.py`) —— NEW

统一管理配色、字体、间距，让所有 UI 组件引用同一套常量。

```python
# 主色调 —— 温暖卡通风格
COLOR_PRIMARY = (255, 180, 50)       # 暖金色
COLOR_SECONDARY = (70, 130, 200)     # 天蓝
COLOR_SUCCESS = (100, 200, 100)      # 绿色
COLOR_DANGER = (220, 70, 70)         # 红色
COLOR_WARNING = (255, 180, 50)       # 橙色

# 背景
COLOR_BG_DARK = (25, 25, 40)
COLOR_BG_MID = (40, 45, 65)
COLOR_BG_LIGHT = (60, 65, 90)

# 文字
COLOR_TEXT_PRIMARY = (240, 240, 245)
COLOR_TEXT_SECONDARY = (180, 185, 200)
COLOR_TEXT_ACCENT = (255, 210, 80)

# UI 组件
COLOR_PANEL_BG = (35, 38, 60, 220)    # 半透明面板
COLOR_BUTTON_NORMAL = (55, 60, 100)
COLOR_BUTTON_HOVER = (80, 90, 150)
COLOR_BUTTON_ACTIVE = (100, 120, 200)
COLOR_CARD_BG = (45, 48, 75)

# 关卡主题色（8 关）
LEVEL_THEMES = [
    (255, 220, 150),   # 1: 暖黄 - 校园
    (150, 220, 120),   # 2: 绿色 - 农场
    (255, 150, 100),   # 3: 橙红 - 厨房
    (80, 160, 80),     # 4: 深绿 - 丛林
    (60, 100, 200),    # 5: 深蓝 - 太空
    (200, 170, 100),   # 6: 金色 - 海盗
    (200, 220, 240),   # 7: 浅蓝 - 雪山
    (220, 150, 220),   # 8: 紫色 - 马戏团
]

# 布局常量
PANEL_RADIUS = 12
BUTTON_RADIUS = 8
CARD_RADIUS = 14
FONT_SIZE_TITLE = 72
FONT_SIZE_HEADING = 36
FONT_SIZE_BODY = 24
FONT_SIZE_SMALL = 16
```

### 4.2 UI 组件系统 (`src/ui/`) —— NEW

#### Button (`ui/button.py`)

```python
class Button:
    """圆角按钮，支持 hover/press 动画 + 文字 + 图标。"""
    def __init__(self, rect, text, font_size, callback,
                 normal_color, hover_color, text_color, radius=8):
        self.rect = rect
        self.text = text
        self.callback = callback
        self.hovered = False
        self.pressed = False
        self._hover_scale = 1.0    # hover 时放大到 1.05
        self._target_scale = 1.0

    def update(self, dt, mouse_pos):
        # 平滑缩放过渡
        ...

    def render(self, screen):
        # 圆角矩形 + 渐变填充 + 文字居中
        ...
```

#### Panel (`ui/panel.py`)

```python
class Panel:
    """半透明毛玻璃面板，带标题和边框。"""
    def __init__(self, rect, title="", radius=12):
        ...

class Card(Panel):
    """关卡卡片：缩略图 + 标题 + 星级 + 锁定态。"""
    def __init__(self, rect, level_data, stars=0, locked=False):
        ...
```

#### Transition (`ui/transition.py`)

```python
class Transition:
    """状态切换过渡动画。"""
    @staticmethod
    def fade_in(screen, duration=0.3):
        """从黑屏淡入。"""

    @staticmethod
    def fade_out(screen, duration=0.3):
        """淡出到黑屏。"""

    @staticmethod
    def slide_in(panel, direction='right', duration=0.3):
        """面板滑入。"""
```

### 4.3 粒子特效系统 (`systems/particle_manager.py`) —— NEW

```python
@dataclass
class Particle:
    x: float; y: float
    vx: float; vy: float
    life: float          # 剩余生命（秒）
    max_life: float
    color: tuple
    radius: float
    shape: str = "circle" # circle / star / square

class ParticleManager:
    """统一管理所有粒子特效。"""
    def __init__(self):
        self.particles: list[Particle] = []

    def emit(self, x, y, count, preset="sparkle"):
        """在 (x,y) 发射粒子。preset 决定颜色/速度/形状。"""

    def emit_summon(self, from_pos, to_pos):
        """召唤特效：金色星尘从魔法书飞到物体位置。"""

    def emit_burn(self, x, y):
        """燃烧粒子：橙色火花向上飘。"""

    def emit_extinguish(self, x, y):
        """灭火粒子：蓝色水花 + 白烟。"""

    def emit_starite_collect(self, x, y):
        """Starite 收集：金色爆炸 + 彩色纸屑。"""

    def emit_damage(self, x, y):
        """受伤粒子：红色心碎。"""

    def update(self, dt):
        """更新所有粒子（运动 + 衰减 + 死粒子清理）。"""

    def render(self, screen):
        """渲染所有粒子。"""

    @property
    def active_count(self):
        return len(self.particles)
```

**粒子预设表**：

| Preset | 颜色 | 速度范围 | 大小 | 形状 | 生命 |
|--------|------|----------|------|------|------|
| sparkle | 金色系 | (-100,100), (-200,-50) | 2-5 | circle | 0.5-1.0s |
| fire | 橙/红色 | (-30,30), (-150,-50) | 3-6 | circle | 0.3-0.8s |
| water | 蓝色系 | (-80,80), (-100,-30) | 2-4 | circle | 0.4-0.6s |
| smoke | 灰色 | (-20,20), (-50,-20) | 4-8 | circle | 0.5-1.0s |
| wood_chip | 棕色 | (-100,100), (-80,-20) | 2-3 | square | 0.3-0.6s |
| confetti | 彩色 | (-150,150), (-200,-100) | 3-5 | square | 1.0-2.0s |
| heart | 红色 | (-50,50), (-100,-80) | 4-6 | star | 0.5-0.8s |
| snow | 白色 | (-20,20), (10,30) | 2-3 | circle | 2.0-4.0s |

### 4.4 动画控制器 (`systems/animation_controller.py`) —— NEW

```python
class AnimationController:
    """管理所有实体的简单动画：弹跳、摆动、脉冲。"""
    def __init__(self):
        self.animations: dict[str, dict] = {}

    def add_bob(self, key, amplitude=3.0, speed=2.0):
        """上下弹跳。"""

    def add_pulse(self, key, min_scale=0.95, max_scale=1.05, speed=3.0):
        """缩放脉冲。"""

    def add_sway(self, key, amplitude=5.0, speed=1.5):
        """左右摆动。"""

    def get_offset(self, key, current_time) -> tuple[float, float]:
        """获取当前偏移量。"""

    def get_scale(self, key, current_time) -> float:
        """获取当前缩放。"""
```

### 4.5 存档系统 (`resources/save_manager.py`) —— NEW

```python
@dataclass
class SaveSlot:
    slot_id: int           # 0, 1, 2
    unlocked_levels: int   # 已解锁关卡数（1-8）
    stars: dict[str, int]  # {level_id: star_count}
    created_at: str
    updated_at: str

class SaveManager:
    SAVE_DIR = "ScribblenautsMini"
    SAVE_FILE = "save.json"

    def __init__(self):
        self.current_slot = 0
        self.slots = self._load_all()

    def get_save_dir(self) -> str:
        """Windows: %APPDATA%/ScribblenautsMini/"""

    def load_slot(self, slot_id) -> SaveSlot: ...
    def save_slot(self, slot) -> None: ...
    def get_unlocked_levels(self) -> int: ...
    def get_stars(self, level_id) -> int: ...
    def complete_level(self, level_id, stars) -> None: ...
    def reset_slot(self, slot_id) -> None: ...
```

### 4.6 增强实体工厂 (`systems/entity_factory.py`)

在原有基础上，精灵生成更丰富：

```python
def _generate_sprite(word, size_str) -> pygame.Surface:
    """根据词条的 sprite_hint 生成更好的占位精灵。
    - 不再是简单圆/矩形，加入图标化绘制
    - 例如 fire = 火焰形状（多个小圆叠加）
    - water = 水滴形状
    - key = 钥匙形状
    - 每个词条绘制独特外观
    """
```

为每个词条手写简单的像素绘制函数（~15 行/词条），让 35 个物体各有辨识度。

### 4.7 交互引擎扩展 (`systems/interaction_engine.py`)

从 5 条扩展到 13 条规则：

```python
INTERACTION_RULES = [
    # === 原有 5 条 ===
    {"trigger": {"tag": "flammable"}, "with": {"name": "fire"},
     "action": "burn", "duration": 3.0, "cooldown": 2.0},
    {"trigger": {"name": "fire"}, "with": {"name": "water"},
     "action": "extinguish", "cooldown": 2.0},
    {"trigger": {"name": "mouse"}, "with": {"name": "cat"},
     "action": "flee", "distance": 140, "cooldown": 0.15},
    {"trigger": {"name": "cat"}, "with": {"name": "mouse"},
     "action": "chase", "distance": 140, "cooldown": 0.15},
    {"trigger": {"name": "axe"}, "with": {"name": "tree"},
     "action": "fell_tree", "distance": 120, "cooldown": 1.5},

    # === 新增 8 条 ===
    {"trigger": {"name": "water"}, "with": {"name": "ice"},
     "action": "freeze", "cooldown": 3.0},
    {"trigger": {"name": "ice"}, "with": {"name": "fire"},
     "action": "melt", "cooldown": 2.0},
    {"trigger": {"name": "shovel"}, "with": {"tag": "diggable"},
     "action": "dig", "cooldown": 1.0},
    {"trigger": {"name": "electricity"}, "with": {"tag": "conductive"},
     "action": "shock", "cooldown": 1.5},
    {"trigger": {"name": "wind"}, "with": {"tag": "lightweight"},
     "action": "blow", "distance": 150, "cooldown": 0.2},
    {"trigger": {"name": "key"}, "with": {"name": "door"},
     "action": "unlock", "distance": 80, "cooldown": 1.0},
    {"trigger": {"tag": "edible"}, "with": {"tag": "hungry"},
     "action": "feed", "distance": 60, "cooldown": 2.0},
    {"trigger": {"name": "water"}, "with": {"name": "vine"},
     "action": "grow", "distance": 80, "cooldown": 3.0},
]
```

### 4.8 关卡系统重设计

#### 关卡数据格式（Python dict）

```python
LEVELS = [
    {
        "id": "level_01",
        "name": "校园日",
        "subtitle": "Classroom Rescue",
        "objective": "帮老师拿到高架子上的书",
        "theme_color": (255, 220, 150),
        "gravity": (0, 900),       # 默认重力（太空关改低）
        "scene_objects": {
            "wall_left":   {"type": "wall", "x": 100, "y": 600, "w": 30, "h": 200},
            "wall_right":  {"type": "wall", "x": 1180, "y": 600, "w": 30, "h": 200},
            "bookshelf":   {"type": "platform", "x": 800, "y": 520, "w": 200, "h": 20},
            "desk":        {"type": "platform", "x": 400, "y": 620, "w": 300, "h": 20},
        },
        "starite_pos": (800, 440),  # 书架上方
        "starite_hidden": True,      # 初始隐藏
        "npcs": [
            {
                "id": "teacher",
                "x": 350, "y": 660,
                "display_name": "老师",
                "dialog": "书架太高了，我拿不到上面的教学资料…",
                "request": "scene:book_retrieved",  # 场景标志
            }
        ],
        "hazards": [],
        "recommended_words": ["ladder", "flying_carpet", "jetpack", "rock"],
        "hints": [
            "用 ladder 靠在书架旁爬上去",
            "用 flying_carpet 或 jetpack 飞上去",
            "堆叠 rock 垫脚",
        ],
    },
    # ... 7 个更多关卡
]
```

#### NPC 需求完成 → Starite 出现流程

```mermaid
flowchart TD
    Start[关卡开始] --> CheckNPC{NPC 全完成?}
    CheckNPC --否--> Update[每帧检查 NPC]
    Update --> CheckNPC
    CheckNPC --是--> Spawn[Starite 出现动画]
    Spawn --> Show[Starite 可见 + 可收集]
    Show --> Touch{玩家触碰?}
    Touch --是--> Collect[收集动画 + 粒子]
    Collect --> Complete[通关]
```

### 4.9 PlayingState 核心循环 (v2.0)

```python
class PlayingState(State):
    def __init__(self, game, level):
        # 场景 + 实体 + Starite(隐藏) + NPCs + 粒子
        self.starite_visible = False  # NPC 全完成才变 True
        self.particles = ParticleManager()
        self.animations = AnimationController()
        self.transition_alpha = 255   # 淡入

    def update(self, dt):
        # 1. 过渡动画
        # 2. 玩家移动
        # 3. NPC 需求检查 → 全完成 → 显示 Starite
        # 4. 场景物体碰撞检测
        # 5. 物理步进
        # 6. 涌现式交互
        # 7. 粒子更新
        # 8. 动画更新

    def render(self, screen):
        # 1. 背景（主题色渐变 + 装饰）
        # 2. 场景物体
        # 3. 实体 + 粒子
        # 4. Starite
        # 5. 玩家
        # 6. UI 层（HUD + 消息 + 魔法笔记）
        # 7. 过渡遮罩
```

---

## 5. 数据流

### 5.1 完整游戏循环 (v2.0)

```mermaid
flowchart TD
    Start([Game.run]) --> Init[pygame.init + 创建系统]
    Init --> LoadSave[加载存档]
    LoadSave --> Menu[MenuState: 继续/新游戏/退出]
    Menu --新游戏--> Reset[重置存档]
    Menu --继续--> LevelSelect
    Reset --> LevelSelect
    LevelSelect --> Playing[PlayingState: 加载关卡数据]
    Playing --> NPC_Check{所有 NPC 完成?}
    NPC_Check --否--> Playing
    NPC_Check --是--> ShowStar[显示 Starite + 特效]
    ShowStar --> Touch{触碰 Starite?}
    Touch --否--> Playing
    Touch --是--> CollectAnim[收集动画 + 粒子爆炸]
    CollectAnim --> Save[SaveManager.save]
    Save --> Complete[LevelCompleteState: 烟花 + 星级]
    Complete --> Next{还有下一关?}
    Next --是--> Playing
    Next --否--> Menu
    Playing --ESC--> Paused
    Paused --继续--> Playing
    Paused --退出--> LevelSelect
    Playing --HP=0--> GameOver
    GameOver --重试--> Playing
    GameOver --退出--> LevelSelect
```

### 5.2 粒子系统数据流

```mermaid
flowchart LR
    Event[游戏事件] --> PM[ParticleManager.emit]
    PM --> Add[添加 Particle 到列表]
    Add --> Update[每帧 update: 位置+速度*dt, life-=dt]
    Update --> Dead{life <= 0?}
    Dead --是--> Remove[移除死粒子]
    Dead --否--> Render[render: 按位置/颜色/大小绘制]
    Remove --> Render
    Render --> Screen[屏幕]
```

---

## 6. 核心技术点

### 6.1 NPC 需求系统增强

```python
class NPC(pygame.sprite.Sprite):
    def __init__(self, ...):
        self.need_type = need_type  # "tag" | "scene" | "item_count"
        self.need_target = need_target
        self.need_count = need_count  # item_count 类型需要 N 个物体
        self._provided_items = set()  # 已提供的物体 ID

    def check_need(self, entities, scene_state) -> bool:
        if self.need_type == "scene":
            return scene_state.get(self.need_target, False)
        elif self.need_type == "item_count":
            # 需要 N 个匹配物体同时存在
            matching = [e for e in entities if self._matches(e)]
            return len(matching) >= self.need_count
        else:  # tag
            return any(self._matches(e) for e in entities
                       if self.distance_to(e) <= self.need_radius)
```

### 6.2 场景危险系统

```python
class Hazard:
    """场景危险：伤害玩家或影响物体的区域。"""
    def __init__(self, rect, hazard_type, damage=1, cooldown=1.0):
        self.rect = rect
        self.type = hazard_type  # "fire" | "spike" | "water" | "pit"
        self.damage = damage
        self.cooldown = cooldown
        self._last_damage_time = {}

    def check_player(self, player, current_time):
        if self.rect.colliderect(player.rect):
            if current_time - self._last_damage_time.get(id(player), 0) >= self.cooldown:
                player.take_damage(current_time)
                self._last_damage_time[id(player)] = current_time
                return True
        return False
```

### 6.3 背景渲染系统

每关的背景由多个图层组成：

```python
def render_background(screen, level, time_elapsed):
    """根据关卡主题渲染多层背景。"""
    # Layer 0: 天空渐变（主题色）
    # Layer 1: 远山/建筑剪影（视差滚动）
    # Layer 2: 云朵/星星（缓慢移动）
    # Layer 3: 中景装饰（树/房子剪影）
    # Layer 4: 地面
```

---

## 7. 设计模式（v2.0 新增）

| 模式 | 位置 | 解决的问题 |
|------|------|-----------|
| **组件模式** | `ui/` | Button/Panel/Card 复用 |
| **对象池** | `ParticleManager` | 粒子频繁创建/销毁，用池减少 GC |
| **观察者** | `on_npc_complete` / `on_starite_collect` | NPC 完成 → 触发 Starite 出现 |
| **策略** | `INTERACTION_RULES` 表 | 涌现式交互可配置 |
| **状态模式** | `states/` | 不变 |
| **Memento** | `SaveManager` | 存档 = 游戏状态快照 |

---

## 8. 关键算法

### 8.1 粒子更新（O(N)，N ≤ 200）

```python
def update(self, dt):
    i = 0
    while i < len(self.particles):
        p = self.particles[i]
        p.x += p.vx * dt
        p.y += p.vy * dt
        p.vy += 200 * dt    # 轻微重力
        p.life -= dt
        if p.life <= 0:
            self.particles[i] = self.particles[-1]
            self.particles.pop()
        else:
            i += 1
```

### 8.2 背景视差滚动

```python
def render_parallax(screen, layers, camera_x):
    for layer in layers:
        offset = camera_x * layer.parallax_factor
        screen.blit(layer.surface, (layer.x - offset, layer.y))
```

### 8.3 按钮平滑动画

```python
def update(self, dt):
    # 用 lerp 平滑过渡 hover scale
    target = 1.08 if self.hovered else 1.0
    self._scale += (target - self._scale) * min(dt * 10, 1.0)
```

---

## 9. 实现顺序（按优先级）

| 阶段 | 内容 | 预估时间 |
|------|------|----------|
| Phase 1 | UI 主题 + Button/Panel 组件 + Transition | 1h |
| Phase 2 | ParticleManager + AnimationController | 1h |
| Phase 3 | 词库扩展到 35 词 + 精灵绘制 | 1.5h |
| Phase 4 | 交互引擎扩展到 13 条规则 | 0.5h |
| Phase 5 | 场景物体扩展 (Wall/Door/Fence/Cage 等) | 1h |
| Phase 6 | 8 个 Scribblenauts 风格关卡 | 2h |
| Phase 7 | SaveManager + 存档 UI | 1h |
| Phase 8 | 重做所有状态（Menu/LevelSelect/Playing/Complete/Over） | 2h |
| Phase 9 | 背景渲染 + 粒子集成 + 动画集成 | 1.5h |
| Phase 10 | 调试 + 平衡 + 截图 | 1h |

**总计**：~12.5 小时（约 2-3 个工作日）

---

## 10. 端到端测试

运行 `python src/main.py`，验证：
1. 主菜单有云朵背景 + 浮动标题
2. 新游戏 → 关卡 1 可进入，关卡 2-8 锁定
3. 关卡 1：NPC 老师说需要书 → 召唤 ladder → Starite 出现 → 触碰通关
4. 通关界面有烟花粒子 + 星星飞入
5. 返回关卡选择：关卡 2 解锁，关卡 1 显示星星
6. 退出重启 → 继续游戏恢复进度
7. 8 关各至少 1 种解法已验证
8. 帧率 ≥ 30 FPS
