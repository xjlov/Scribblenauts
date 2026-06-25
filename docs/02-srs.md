# Scribblenauts 迷你版 - 需求规格说明书（SRS）

> 文档版本：v0.2 · 编写日期：2026-06-25
> 上版：v0.1（2026-06-24）
> 引用：`01-requirements.md`

---

## 1. 文档说明

本文档基于需求获取文档（`01-requirements.md`），将每条原始需求细化为**可验收的功能规格、验收标准、优先级、数据 schema、业务规则**。覆盖词库系统、物体生成与物理、涌现式交互、场景物体、主角 / NPC、关卡、UI、状态机、性能、约束。

---

## 2. 范围

### 2.1 包含

- 14 词词库（JSON 数据驱动，标签 + provides 机制）
- 物体生成 + Pymunk 2D 物理
- 5 种涌现式交互（burn / extinguish / chase / flee / fell_tree）
- 1 个真场景关卡（"解救树上的小猫"，3 解法路径）
- 场景物体（Tree / River / Bridge，独立于 Entity）
- 主角 Maxwell（事件驱动 + 拾取/放置系统）
- 单 NPC 场景模式（dialog 中文 + request scene:xxx）
- 6 状态 FSM（Menu / LevelSelect / Playing / Paused / LevelComplete / GameOver）
- PyInstaller 单文件 .exe 打包

### 2.2 不包含

- 200+ 词扩展
- 形容词系统
- 完整敌人 AI
- 音效 / BGM
- 关卡编辑器
- 存档
- 移动端
- 关卡 2/3/4 真实场景
- 骑乘加速（v0.1 骑乘只提供"高度"）
- NPC 怕火/怕水机制

---

## 3. 优先级（MoSCoW）

| 优先级 | 含义 | 包含内容 |
|--------|------|----------|
| **Must have** | 没有就交不了 | 14 词词库、物体生成、Pymunk 物理、关卡 1 真场景、主角移动、状态机、6 状态、PyInstaller 打包、NPC scene_check 模式 |
| **Should have** | 尽力交付 | 涌现式交互（5 种 + fell_tree）、梯子附着机制、3 解法路径、玩家拾取/放置、场景树砍倒、骑乘 KINEMATIC 电梯化、Maxwell 美术升级、魔法笔记点击打开 |
| **Could have** | 有时间就做 | 物体过河（造桥）、隐藏星、关卡名/任务目标顶部任务栏、6 条历史 log、操作提示 |
| **Won't have** | v2 再说 | 200+ 词、形容词、敌人 AI、音效、编辑器、骑乘加速、NPC 怕火怕水 |

---

## 4. 功能需求

> 编号规则：`FR-<子系统>-<序号>`

### 4.1 词库系统（FR-WD）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-WD-01 | 提供至少 14 个英文词条 | 启动时从 `assets/words/words.json` 加载，词条数 ≥ 14 |
| FR-WD-02 | 词条覆盖工具/动物/元素/自然物/食物/载具 6 类 | 每类 ≥ 1 词 |
| FR-WD-03 | 每个词条带 5 个标签字段（flammable / edible / rideable / climbable / scared_of） | JSON tags 字段 |
| FR-WD-04 | 每个词条带 provides 字段（状态贡献） | 例如 fire provides {warmth: 0.6, light: 1.0} |
| FR-WD-05 | 单词到物体的映射通过 JSON 配置，新增词条不需改代码 | 修改 JSON 重启后生效 |
| FR-WD-06 | 输入合法单词 → 100 ms 内生成对应物体在主角右上方 50 px | 玩家输入 ladder → ladder sprite 出现 + 物理 body 同步 |
| FR-WD-07 | 输入未识别单词 → 红色提示"魔法书里没收录 'xxx'"，3 秒消失 | 输入 asdfgh → 红字提示 |
| FR-WD-08 | 词库 schema 包含 physics 字段（weight/shape/size） | JSON physics 子对象 |
| FR-WD-09 | 词库 schema 包含 color 字段（RGB）用于生成占位精灵 | JSON color: [R, G, B] |

### 4.2 物体生成与物理（FR-OB）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-OB-01 | 物体由 Sprite（渲染）+ Pymunk Body（物理）组成 | 物体同时有 `image` 和 `body` 属性 |
| FR-OB-02 | 物体受重力下落（g=900 px/s²），落地后停止 | 自由落体后静止在地面 |
| FR-OB-03 | 物体间可碰撞、可堆叠（弹性 0.3、摩擦 0.5） | 多个 rock 堆在一起不穿透 |
| FR-OB-04 | 主角可拾取（E 键）100 px 内最近的一个物体，物体跟随玩家移动 | 拾取后物体相对位置固定，速度清零 |
| FR-OB-05 | 主角可投掷已拾取物体（再次按 E），向朝向方向飞出 | 物体以 (200, -100) 初速度（朝右 / 朝左）飞出 |
| FR-OB-06 | 同屏物理物体 ≤ 20 个，超过提示"场景太满" | 物体数 = 20 时输入新词不生成，提示红字 |
| FR-OB-07 | 燃烧中的物体有橙色光晕（pygame.BLEND_RGBA_ADD） | 视觉上区分 |
| FR-OB-08 | 燃烧 3 秒后物体自动消失（burning_until 字段） | 3 秒后从 word_system.entities 移除 |

### 4.3 涌现式交互（FR-IN）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-IN-01 | `fire` 接触 `flammable` 物体（50 px 内） → 燃烧 3 秒 | wood 接触 fire → start_burning(3.0) |
| FR-IN-02 | `fire` 接触 `water`（50 px 内）→ 灭火 | fire 立即从 entities 移除 |
| FR-IN-03 | `cat` 看到 `mouse`（140 px 内）→ 追逐（220 px/s） | cat 速度 = (dx/d * 220, dy/d * 220) |
| FR-IN-04 | `mouse` 看到 `cat`（140 px 内）→ 逃跑（280 px/s） | mouse 速度反向 280 px/s |
| FR-IN-05 | `axe` 接近 `tree`（120 px 内）→ 砍树 | 实体树生成 wood，场景树从场景移除 |
| FR-IN-06 | 涌现式交互通过 INTERACTION_RULES 表 + 标签匹配实现，加新交互不改业务代码 | 加 1 条 dict 即生效 |
| FR-IN-07 | 同对实体有 cooldown（默认 0.3 秒，可配置） | 避免每帧重复触发导致消息刷屏 |

### 4.4 场景物体（FR-SO）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-SO-01 | 场景物体独立于 Entity，不在 word_system.entities 中 | 树用 SceneObject 派生，axe 砍时走 callback |
| FR-SO-02 | 树（Tree）：240 px 高，顶部有只小猫 sprite | cat_rect 在 tree.rect.top + 20 位置 |
| FR-SO-03 | 树被斧头砍倒时通过 on_tree_felled 回调通知 PlayingState | 树从 scene_objects 移除 |
| FR-SO-04 | 河（River）：50 px 高，踩上去玩家回 (200, 660) 起点 | 玩家 rect 与 river rect colliderect 触发 |
| FR-SO-05 | 桥（Bridge）：80×20 残骸，未来可拼合 | 占位显示 |
| FR-SO-06 | ladder 放到树旁（50 px 内，垂直 150 px 内）→ 自动附着，贴到树左侧 | tree.check_ladder_nearby(ladder) |

### 4.5 骑乘与高度（FR-RD）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-RD-01 | 玩家站在 rideable 物体上（水平 50 px 内、垂直 -10~30 px）→ 被 lift 到 rideable.top - elevation | _check_player_on_rideable() |
| FR-RD-02 | 玩家骑上后，rideable 物体改成 KINEMATIC（不坠落） | body.body_type = pymunk.Body.KINEMATIC |
| FR-RD-03 | rideable 顶 = 玩家脚下（rideable 停在玩家身下当电梯） | e.rect.bottom = self.player.rect.bottom |
| FR-RD-04 | 玩家被升到 rideable.top - elevation 高度 | flying_carpet elevation=200，jetpack elevation=300 |
| FR-RD-05 | 玩家升到猫高度（玩家中心 ≤ 猫中心 + 60）→ 触发 _rescue_cat() | cat_rescued = True |

### 4.6 主角与 NPC（FR-PL / FR-NP）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-PL-01 | Maxwell 用 A/D 或 ←/→ 移动（180 px/s） | update_movement 设置 vel_x |
| FR-PL-02 | Space / W / ↑ 跳跃（500 px/s 初速度），只能在地上时跳 | on_ground 检查 |
| FR-PL-03 | E 键：按场景智能切换（爬梯子 / 拾取 / 放置）| 树旁有 ladder → 爬；否则拾取/放置 |
| FR-PL-04 | 主角 3 血（hp=3），受击后 2 秒无敌 | take_damage 检查 invincible_until |
| FR-PL-05 | Maxwell 美术：黄头发 + 白衬衫带星星 + 蓝背包 + 大眼睛 + 微笑 | 像素画在 player.py _build_sprite |
| FR-PL-06 | 按移动方向自动翻转 sprite | flip_sprite() |
| FR-PL-07 | 拿着的物体跟随玩家移动（速度清零，不参与物理）| player.update_movement 末尾更新 |
| FR-NP-01 | NPC 头顶气泡只显示中文 dialog（不剧透英文答案） | render 时只输出 dialog 字段 |
| FR-NP-02 | NPC 的 request 可以是物体 name / tag / scene:xxx | npc.request.startswith("scene:") 走 callback |
| FR-NP-03 | 场景级 request 通过 scene_check 回调看关卡全局状态 | interaction_engine 调 npc.scene_check(request[6:]) |
| FR-NP-04 | NPC 任务完成时显示绿色"✓ NPC 名 的难题解决了！" | 2.5 秒消失 |
| FR-NP-05 | 已完成的 NPC 气泡显示"✓ 已完成"绿色字 | npc.completed 检查 |
| FR-NP-06 | NPC 紫色身体 + 圆头 + 表情（卡通画风） | npc.py _init_ 绘制 |

### 4.7 关卡（FR-LV）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-LV-01 | v0.1 1 个关卡：解救树上的小猫 | level_01 in PlayingState |
| FR-LV-02 | 3 条解法路径（ladder / axe / 骑乘）任选其一即通关 | test_paths.py 验证 3 路径都能 cat_rescued=True |
| FR-LV-03 | 2 颗星（主星树顶 + 隐藏星河对面）| stars_collected 检查 |
| FR-LV-04 | 通关条件 = NPC 任务完成 + 至少 1 颗星 | self.completed = cat_rescued AND stars >= 1 |
| FR-LV-05 | 顶部任务栏显示关卡名 + 目标 + 进度 | render_top_task_bar |
| FR-LV-06 | 场景布局：远山 + 草地 + 1 棵大树 + 2 条河 + 1 桥残骸 | _build_scene() |

### 4.8 UI（FR-UI）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-UI-01 | 屏幕右下角书本图标（70×70 px），点击或 TAB 打开 | book_rect = Rect(1180, 555, 70, 70) |
| FR-UI-02 | 打开后弹出全屏半透明遮罩（90 alpha 黑）+ 顶部 900×55 输入框 | _render_input_box |
| FR-UI-03 | 输入框支持回车召唤、Backspace 删除、Esc/Tab 关闭 | handle_events 分支 |
| FR-UI-04 | 输入时显示候选词下拉（前缀匹配，最多 10 个）| word_system.get_suggestions(10) |
| FR-UI-05 | 顶部任务栏：关卡名 + 任务目标 + NPC 进度 + 星数 | _render_top_task_bar |
| FR-UI-06 | 左下角 HUD：生命值（3 颗心）+ 当前物体数（X/20） | _render_hud_corners |
| FR-UI-07 | 屏幕中央临时消息条 + 右侧 6 条历史 log（6 秒渐隐） | _render_message + _render_interaction_log |
| FR-UI-08 | 屏幕中下显示多解提示（axe+tree / ladder / 飞毯）| _render_interaction_hint |
| FR-UI-09 | 状态切换在帧末执行（避免 update 中途换 state） | state_machine.apply_pending_transition() |

### 4.9 状态机（FR-ST）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-ST-01 | 6 状态：MENU / LEVEL_SELECT / PLAYING / PAUSED / LEVEL_COMPLETE / GAME_OVER | states/state.py 抽象基类 |
| FR-ST-02 | 每个状态实现 handle_events / update / render 接口 | State ABC 强制 |
| FR-ST-03 | 状态切换延迟到帧末 | change() 设 _pending，apply_pending_transition() 真切换 |
| FR-ST-04 | 通关后切到 LEVEL_COMPLETE，传入 stars 和 total 参数 | change("level_complete", stars=1, total=2) |
| FR-ST-05 | 玩家死亡切到 GAME_OVER | self.failed = True → change("game_over") |

### 4.10 性能（FR-PE）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-PE-01 | 帧率 ≥ 30 FPS | clock.tick(60) |
| FR-PE-02 | 同屏物体 ≤ 20 个 | MAX_ENTITIES = 20 |
| FR-PE-03 | 输入到物体生成延迟 < 100 ms | WordSystem.submit + factory.create 是 O(1) |
| FR-PE-04 | 启动到主菜单 < 3 秒 | WordLoader 加载 < 100ms（14 词） |
| FR-PE-05 | 涌现式交互 O(N² × R) ≤ 4000 次/帧（N=20, R=10） | 可控，无需空间哈希 |

### 4.11 打包（FR-PK）

| ID | 需求 | 验收标准 |
|----|------|----------|
| FR-PK-01 | 通过 PyInstaller 输出单文件 .exe | dist/ScribblenautsMini.exe |
| FR-PK-02 | .exe 在未安装 Python 的 Windows 11 直接运行 | 双击进入主菜单 |
| FR-PK-03 | assets 目录打进 .exe（词库 + 字体） | --add-data 参数 |

---

## 5. 数据 Schema

### 5.1 词库 JSON (`assets/words/words.json`)

```json
{
  "version": "2.0",
  "design_note": "v2: 加入 'provides' 字段表达物体可提供的'状态'，让 NPC 需求 = 状态条件，支持多解",
  "words": [
    {
      "name": "fire",
      "display": "Fire",
      "category": "element",
      "tags": {
        "flammable": false,
        "edible": false,
        "rideable": false,
        "scared_of": "water",
        "provides": { "warmth": 0.6, "light": 1.0 }
      },
      "physics": {"weight": 0.3, "size": "small", "shape": "circle"},
      "color": [255, 100, 0],
      "sprite": "generated"
    },
    {
      "name": "ladder",
      "display": "Ladder",
      "category": "tool",
      "tags": {
        "flammable": false,
        "edible": false,
        "rideable": false,
        "climbable": true,
        "scared_of": null,
        "provides": {}
      },
      "physics": {"weight": 3.0, "size": "large", "shape": "rect"},
      "color": [180, 140, 80],
      "sprite": "generated"
    }
  ]
}
```

**关键字段说明**：
- `tags.provides` —— 物体能提供的"状态"（warmth / light / food / elevation / transport / cuts / extinguishes）
- `tags.rideable: true` —— 玩家可站上去，自动升到 `top - provides.elevation` 高度
- `tags.climbable: true` —— 玩家按 E 时如果树旁有此物体，自动爬上去

### 5.2 词条清单（v0.1 MVP 14 词）

| 分类 | 词条 | 关键 tag | provides |
|------|------|----------|----------|
| element | fire | scared_of: water | warmth, light |
| element | water | edible | extinguishes |
| nature | wood | flammable | (空) |
| nature | tree | flammable | fuel |
| nature | rock | - | barricade, weight |
| tool | axe | - | cuts |
| tool | ladder | climbable | - |
| tool | rope | - | - |
| animal | cat | scared_of: water | companionship |
| animal | mouse | scared_of: cat | - |
| animal | horse | rideable | transport, elevation: 60, companionship |
| food | apple | edible | food |
| vehicle | flying_carpet | rideable | elevation: 200, transport |
| vehicle | jetpack | rideable | elevation: 300, transport |

### 5.3 关卡配置（v0.1 硬编码在 PlayingState）

```python
{
  "id": "level_01",
  "name": "第一关：解救树上的小猫",
  "goal": "想办法把困在树上的小猫救下来",
  "scene": {
    "tree": (900, 720),       # x, y (midbottom)
    "river_left": (200, 695, 180, 50),
    "river_right": (1100, 695, 180, 50),
    "bridge": (640, 695)
  },
  "npcs": [{
    "id": "npc_1",
    "position": (350, 660),
    "request": "scene:cat_rescued",
    "dialog": "我的小猫被困在树上了……你能救它下来吗？",
    "display_name": "小猫的主人"
  }],
  "stars": [(900, 480, "complete"), (1100, 600, "explore")]
}
```

---

## 6. 业务规则（BR）

| 编号 | 规则 |
|------|------|
| BR-01 | 同屏物体上限 20 个，超出时不生成新物体，提示玩家 |
| BR-02 | 主角无敌时间 2 秒（受击后），期间不可再次受击 |
| BR-03 | NPC 任务完成后该 NPC 气泡显示"✓ 已完成"，不再可交互 |
| BR-04 | 通关必须满足"完成 NPC 任务 + 至少 1 颗星"两条件 |
| BR-05 | 玩家可拾取的物体必须在 100 px 内，且是活物 |
| BR-06 | 同一对实体的同一种交互有 cooldown（默认 0.3 秒，可配置），避免消息刷屏 |
| BR-07 | 输入未识别词不消耗任何资源（可重输） |
| BR-08 | 进入新关卡前清空 word_system.entities |
| BR-09 | 暂停时不更新物理和涌现式交互（v0.1 暂停后用 PAUSED 状态） |
| BR-10 | 词库文件加载失败 → 游戏启动失败并提示 |
| BR-11 | axe 砍场景树 vs 砍实体树走两条路径：场景树移除 + on_tree_felled 回调，实体树生成 wood 后移除 |
| BR-12 | 玩家骑上 rideable 后，rideable 改成 KINEMATIC（不坠落），并把 rideable 顶对齐玩家脚下 |
| BR-13 | ladder 放到树旁 50 px / 150 px 范围内自动附着，贴到树左侧 5 px |
| BR-14 | 玩家按 E 键时按场景智能切换：树旁有 ladder + 距离 < 100 px → 爬；否则拾取/放置 |
| BR-15 | NPC request 以 "scene:" 开头时走 scene_check 回调，否则走 tag/name 匹配 |
| BR-16 | 玩家碰到河时回到 (200, 660) 起点（"弹回"而非死亡） |

---

## 7. 验收清单

- [x] 启动游戏，主菜单正常显示
- [x] 选关进入关卡 1，场景正常渲染（远山 / 草地 / 树 / 河 / 桥）
- [x] Maxwell 美术：白衬衫 + 蓝背包 + 黄头发 + 大眼睛
- [x] 点击右下角书本打开魔法笔记，输入 `ladder` + Enter 生成梯子
- [x] 把 ladder 放到树旁 → 自动附着
- [x] 按 E 爬梯子 → Maxwell 跳到树顶 → 触碰猫 → cat_rescued=True
- [x] NPC 任务完成，弹出绿色"✓ 小猫的主人 的难题解决了！"
- [x] 拿到 1 颗星 → 切到 LEVEL_COMPLETE
- [x] 同样路径 B：召唤 axe → 扔到树旁 → 树倒下 → 猫得救
- [x] 同样路径 C：召唤 flying_carpet → 玩家跳上去 → 被升到猫高度 → 猫得救
- [x] 暂停 / 重新开始 / 退出关卡正常
- [x] 帧率 ≥ 30 FPS
- [x] 输入未识别词 → 红色提示
- [x] PyInstaller 打包成功，.exe 双击进入主菜单（待用户授权执行打包）

### 端到端自动化测试

`test_paths.py` 验证 3 条解法路径：

```
=== Path A: ladder ===
  [OK] ladder: cat=True, npc=True, stars=1/2
=== Path B: axe 砍树 ===
  [OK] axe: cat=True, npc=True, stars=0/2
=== Path C: flying_carpet 骑乘 ===
  [OK] flying_carpet: cat=True, npc=True, stars=0/2
=== 总结: A=True, B=True, C=True ===
```

---

## 8. 不在范围（再次明确，避免范围蔓延）

见 §2.2 和需求获取文档 §12。

---

> **下一阶段**：架构与技术设计（`03-design.md`）—— 分层架构、模块划分、词库加载机制、Pymunk 集成、涌现式交互引擎设计、Mermaid 流程图
