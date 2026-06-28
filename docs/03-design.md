# Scribblenauts Mini — 架构与技术设计 v1.0

> 编写日期: 2026-06-28
> 配套文档: `01-requirements.md`

---

## 1. 技术栈

| 组件 | 选型 | 用途 |
|------|------|------|
| Python | 3.10+ (实测 3.13) | 开发语言 |
| Pygame | 2.6+ | 窗口管理、渲染、输入、字体 |
| Pymunk | 6.x+ | 2D 刚体物理 (重力/碰撞/摩擦) |
| JSON | 标准库 | 词库 (`words.json`) + 关卡数据 (`level_0*.json`) |
| 素材 | Kenney Assets (CC0) | 精灵、瓦片、背景图 |

---

## 2. 分层架构

```
入口层    src/main.py              # 设置 path + 启动 App
═══════════════════════════════════════════
应用层    src/app.py               # App 类: 持有所有子系统, 主循环
═══════════════════════════════════════════
场景管理  src/scene/
          ├── scene.py             # Scene 基类 (on_enter/update/draw)
          └── manager.py           # SceneManager (push/pop 栈式切换)
═══════════════════════════════════════════
场景实现  src/scenes/
          ├── menu.py              # 主菜单
          ├── level_select.py      # 关卡选择 (解锁/星级)
          ├── playing.py           # 核心玩法场景 (~1600行)
          ├── paused.py            # 暂停
          ├── level_complete.py    # 通关画面
          └── game_over.py         # 失败画面
═══════════════════════════════════════════
世界对象  src/world/
          ├── player.py            # 玩家 (pymunk物理体 + 状态机)
          ├── npc.py               # NPC (需求检查 + 渲染)
          ├── item.py              # 召唤物品 (物理体+精灵)
          ├── scene_object.py      # 场景物体 (平台/墙/门/树/笼/火/冰/沙)
          ├── hazards.py           # 危险区
          ├── starite.py           # Starite 通关宝石
          ├── interaction.py       # 涌现交互引擎
          └── physics.py           # Pymunk Space 封装
═══════════════════════════════════════════
内容数据  src/content/
          ├── words.py             # WordLibrary 词库加载
          ├── levels.py            # LevelManager JSON 关卡加载
          ├── sprite_registry.py   # 精灵注册表 (词条/瓦片/背景→PNG)
          ├── unified_assets.py    # Kenney Scribble 后备映射
          ├── medieval_assets.py   # 中世纪包映射
          ├── sunny_land.py        # Sunny-land 玩家精灵
          ├── sprites_atlas.py     # 综合精灵查找
          └── themes.py            # 关卡主题色
═══════════════════════════════════════════
图形      src/gfx/
          ├── procedural.py        # 程序精灵绘制 (41 draw_* 函数)
          ├── particles.py         # 粒子系统
          └── draw.py              # 圆角/渐变/面板
═══════════════════════════════════════════
通用      src/core/
          ├── paths.py             # 路径工具 (asset_path/save_path)
          ├── text.py              # 中文字体加载
          └── easing.py            # 缓动函数 (ease_out_cubic等)
═══════════════════════════════════════════
UI       src/ui/
          ├── button.py            # 圆角按钮
          └── card.py              # 关卡选择卡片
═══════════════════════════════════════════
配置      src/config.py            # 全局常量 (尺寸/物理/碰撞类型)
存档      src/save.py              # JSON 存档 (解锁+星级)

数据依赖方向: 上层依赖下层，单向。
```

---

## 3. 核心模块详解

### 3.1 App 主类 (`src/app.py`)

```
App ─┬─ physics (PhysicsWorld)      # pymunk 2D空间
     ├─ particles (ParticleManager) # 粒子特效
     ├─ word_lib (WordLibrary)      # 41词词库
     ├─ level_manager (LevelManager)# 8关加载器
     ├─ save_manager (SaveManager)  # 存档
     └─ scene_manager (SceneManager)# 场景栈
```

**主循环** (每帧):
1. `clock.tick(60)` → dt（限制帧率 + 计算帧时间）
2. `pygame.event.get()` → 事件列表
3. `scene_manager.update(dt, events)` → 调用当前场景 update
4. `scene_manager.apply_pending()` → 处理场景切换请求
5. 清屏 → `scene_manager.draw(screen)` → 渲染
6. `pygame.display.flip()` → 显示

### 3.2 场景管理 (`src/scene/`)

采用 **栈式场景管理**（Push Model）:
- `push(cls)` → 当前场景暂停，新场景压栈（如: Playing → Paused）
- `pop()` → 弹栈，恢复下面场景（如: Paused → Playing）
- `replace(cls)` → 替换栈顶（如: Playing 重玩）
- `replace_all(cls)` → 清栈，放新场景（如: 回主菜单）

### 3.3 物理系统 (`src/world/physics.py`)

`PhysicsWorld` 封装了 Pymunk `Space`:
- `space.step(dt)` → 每帧推进物理
- `add_static_box(x,y,w,h)` → 静态矩形（地面/平台/墙）
- `add_dynamic_box/circle` → 动态物理体（召唤物品/player）
- `clear_dynamics()` → 关卡切换时清空动态物体
- `query_point(x,y)` → 检测某点是否有形状（用于地面检测）

**碰撞类型** (collision_type):
```
COLL_PLAYER=1  COLL_ENTITY=2  COLL_GROUND=3  COLL_SENSOR=4  COLL_NPC=5
```

### 3.4 玩家 (`src/world/player.py`)

```
Player ─┬─ body (pymunk.Body, DYNAMIC, mass=3.0)
        ├─ shape (pymunk.Poly, 36×60)
        ├─ 状态机: idle→run→jump→fall→hurt→climb→ride→pickup→throw
        ├─ 跳跃: coyote time 0.12s + jump buffer 0.14s + 空中二段跳
        ├─ 攀爬: sensor=True (不碰撞) + 手动W/S上下 + A/D脱离
        ├─ 拾取: entity→KINEMATIC → remove→DYNAMIC→mass→add
        └─ 骑乘: 飞行(jetpack/balloon) / 地面(horse)
```

**关键设计**: Player 永远保持 `pymunk.Body.DYNAMIC`。攀爬时只切换 `shape.sensor=True`（不碰撞但不切换 body_type），避免 pymunk KINEMATIC↔DYNAMIC 切换时的质量和惯性矩丢失。

### 3.5 词库与物品生成 (`src/content/words.py` + `src/world/item.py`)

```
玩家输入 "dog" → WordLibrary.get("dog")
  → 查 words.json → 返回 {name, display, tags, physics, color}
  → make_item_from_word(word_data, pos, physics_world)
    → 创建 pymunk Body + Shape (根据 physics.size/shape)
    → 加载精灵 (sprite_registry → unified → medieval → procedural)
    → 创建 Item 对象
```

**精灵加载优先级**:
1. `sprite_registry.py` — 主要素材 (Kenney animals/platformer/board_icons)
2. `unified_assets.py` — Kenney Scribble 后备
3. `medieval_assets.py` — 中世纪包后备
4. `procedural.py` — 程序绘制 (仅用于无 PNG 的罕见词条)

### 3.6 涌现交互 (`src/world/interaction.py`)

`InteractionEngine.check_interactions(items, dt)` 每 0.12 秒执行一次:
1. **Item vs Item**: 双重循环对所有召唤物配对，按 `INTERACTION_RULES` 规则表逐个匹配 (trigger/with/distance/cooldown)
2. **Item vs SceneObject**: 对每个物品检查是否靠近门/树等场景物体，触发对应规则

规则表用 Python list-of-dict 声明:
```python
{"trigger": {"name": "key"}, "with": {"name": "door"},
 "action": "unlock_door", "distance": 100, "cooldown": 1.0}
```

### 3.7 关卡数据 (`assets/levels/level_01~08.json`)

每个关卡 JSON 包含:
- `platforms`: 平台/建筑/树/墙/围栏的坐标和瓦片类型
- `task_objects`: 书/宝箱/羊/柴堆等任务对象
- `npcs`: NPC 名单 (位置 + 对话 + 胜利条件)
- `starite`: Starite 隐藏位置
- `recommended_words`: 推荐词 (用于 3 星计算)

### 3.8 精灵注册表 (`src/content/sprite_registry.py`)

统一管理所有 PNG→词条的映射:
- `W` 字典: 41 个词条→素材路径 (kenney_animals/board_icons/platformer 等)
- `_TILES` 字典: 瓦片类型→素材路径 (grass/dirt/stone/sand/snow/brick/crate)
- `_BG` 字典: 主题→背景图路径
- 所有函数 (ld/fit/get_tile_sprite/get_theme_bg) 带结果缓存

---

## 4. 数据流: 通关主循环

```
[关卡开始] on_enter(level_index)
  │
  ├─ 加载 JSON → 创建物理地面 + 平台 + 场景物体
  ├─ 创建 Player + 加入物理空间
  ├─ 加载 NPC + 任务对象
  └─ 初始化 InteractionEngine
  │
[每帧] update(dt, events)
  │
  ├─ 处理按键事件 (TAB/E/WASD/数字键/R)
  ├─ Player.update(dt, keys)  → 移动/跳跃/攀爬/骑乘
  ├─ 物品更新 → 出屏回收
  ├─ physics.step(dt)          → 物理模拟
  ├─ particles.update(dt)      → 粒子生命周期
  ├─ 狗追猪 AI
  ├─ NPC wander
  ├─ 危险检测 (火/水/坑)
  ├─ 教程推进
  ├─ 涌现交互检查
  ├─ 任务对象交互 (钥匙碰宝箱/水碰庄稼/玩家碰书 等)
  ├─ NPC 需求检查 (check_need → 满足→mark_complete)
  ├─ [全部 NPC 完成?] → Starite.show()
  ├─ [Starite可见 + 玩家触碰?] → Starite.collect()
  │       → 0.8秒后计算星级 → save_manager.complete()
  │       → replace_all(LevelComplete)
  └─ 消息清理
  │
[每帧] draw(screen)
  │
  ├─ 背景图
  ├─ 场景物体 (平台/建筑/树/蘑菇)
  ├─ 物品
  ├─ NPC
  ├─ Starite
  ├─ Player (带 squash 动画)
  ├─ 粒子
  ├─ HUD (顶栏/HP心形/NPC进度/提示)
  ├─ 笔记本 UI (如果打开)
  └─ 消息气泡
```

---

## 5. 设计模式

| 模式 | 位置 | 说明 |
|------|------|------|
| 栈式状态 | `SceneManager` | push/pop 实现暂停/恢复 |
| 策略表 | `INTERACTION_RULES` | 涌现交互可配置 |
| 策略表 | `NPC.check_need` | 11 种胜利条件类型 |
| 工厂 | `make_item_from_word` | 词数据→Item |
| 注册表 | `sprite_registry` | 词条→PNG 映射 |
| 模板方法 | `Scene` 基类 | on_enter/update/draw |
| 数据驱动 | JSON 关卡文件 | 改坐标不改代码 |

---

## 6. 素材来源

全部素材来自 Kenney Assets (CC0 公共领域):
- `kenney_animals` — 30 种动物精灵 (dog/horse/pig/goat/duck...)
- `kenney_platformer` — 平台游戏瓦片 (grass/brick/fence/door/ladder...)
- `kenney_board_icons` — 255 个桌面游戏图标 (fire/apple/book/key/sword...)
- `platformer_pack` — Platformer Art Complete Pack (三段瓦片: Left/Mid/Right)
- `kenney_scribble_platformer` — 手绘风格道具 (balloon/ui 等)
- `kenney_vehicles` — 像素载具 (tractor 等)
- `kenney_buildings` — 建筑瓦片 (houseBeige/Dark/Gray 三段 + 屋顶)
- `kenney_mushrooms` — 蘑菇平台 (shroomBrown/Red Left/Mid/Right)
- `kenney_platformer_chars` — 冒险家角色动画 (stand/walk/jump/cheer)
- `redhair_pack` — Redhair Boy NPC 精灵 (idle/run/jump)
- `medieval_fantasy` — 中世纪幻想包 (元素/武器/宝箱)
- `backgrounds` — 8 张主题背景图
- `sprites` — 散件精灵 (钥匙 keyRed 等)
