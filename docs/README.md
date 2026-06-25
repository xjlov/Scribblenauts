# Scribblenauts 迷你版 v2.0

> 基于 Python + pygame + pymunk 的创意解谜小游戏
> **输入英文单词召唤物体，利用涌现式交互解决 NPC 难题**

---

## 项目简介

Scribblenauts 迷你版是一个 2D 创意解谜游戏，灵感来自 5th Cell 的《Scribblenauts》系列。玩家操控主角 Maxwell，使用魔法笔记本**输入英文单词**召唤物体，让物体根据**物理规则和标签**自动发生反应（如火+木=燃烧、猫+鼠=追逐），解决 NPC 的难题通关。

**v2.0 全新升级**：8 个 Scribblenauts 风格关卡、35+ 词库、粒子特效、存档系统、全面 UI 美化。

---

## 特性

- **输入召唤**：输入英文单词，35+ 词库涵盖工具/动物/元素/载具/食物/自然物
- **涌现式交互**：13 种交互规则，火+木=燃烧、水+火=灭火、猫+鼠=追逐、钥匙+门=开锁...
- **Scribblenauts 关卡**：8 个主题关卡（校园/农场/厨房/丛林/太空/海盗/雪山/马戏团）
- **NPC 任务系统**：每关 1-3 个 NPC，完成需求解锁 Starite
- **多解设计**：每关至少 3 种独立解法
- **2D 物理**：基于 pymunk（Box2D 封装），物体掉落、堆叠、推动
- **粒子特效**：召唤/燃烧/灭火/通关/受伤粒子
- **存档系统**：3 槽位，关卡进度自动保存
- **6 状态 FSM**：Menu / LevelSelect / Playing / Paused / LevelComplete / GameOver
- **数据驱动**：词库 JSON 配置，新增词条不改代码

---

## 快速开始

### 从源码运行

要求：**Python 3.10+**

```bash
git clone <repo-url>
cd Scribblenauts
pip install -r requirements.txt
python src/main.py
```

---

## 操作

| 按键 | 行为 |
|------|------|
| A / D 或 ← / → | 移动 Maxwell |
| Space 或 W / ↑ | 跳跃 |
| E | 拾取/投掷物体 / 爬梯子 |
| TAB | 打开/关闭魔法笔记本 |
| 字母键 | 在笔记本中输入英文单词 |
| Enter | 召唤物体 |
| Backspace | 删除字符 |
| ESC | 暂停/继续 |

---

## 涌现式交互

| 规则 | 触发 | 反应 |
|------|------|------|
| 燃烧 | 可燃物 + 火 | 3 秒燃烧后消失 |
| 灭火 | 火 + 水 | 火立即消失 |
| 追逐 | 猫 + 鼠 | 猫追鼠 |
| 逃跑 | 鼠 + 猫 | 鼠逃跑 |
| 砍树 | 斧头 + 树 | 树倒下 |
| 冻结 | 水 + 冰 | 水变冰 |
| 融化 | 冰 + 火 | 冰变水 |
| 挖掘 | 铲子 + 沙/雪 | 消失 |
| 导电 | 电 + 水/金属 | 连锁伤害 |
| 吹飞 | 风 + 轻物体 | 物体吹飞 |
| 开门 | 钥匙 + 门 | 门消失 |
| 喂食 | 食物 + 饥饿 | 吃掉 |
| 生长 | 水 + 藤蔓 | 藤蔓变长 |

---

## 技术栈

- **Python** 3.10+
- **pygame** 2.x
- **pymunk** 6.x+
- **PyInstaller** 6.x（打包）
- JSON 数据驱动

---

## 项目结构

```
Scribblenauts/                  # 项目根目录
├── README.md
├── requirements.txt
├── docs/                       # 项目管理文档
│   ├── 01-requirements.md      # 需求获取
│   ├── 02-srs.md               # 需求规格
│   └── 03-design.md            # 架构设计
├── src/
│   ├── main.py                 # 入口
│   ├── game.py                 # Game + StateMachine + SaveManager
│   ├── config.py               # 全局常量
│   ├── theme.py                # UI 主题（v2.0 NEW）
│   ├── entities/
│   │   ├── player.py           # Maxwell
│   │   ├── npc.py              # NPC + 需求系统
│   │   ├── star.py             # Starite
│   │   ├── entity.py           # 通用召唤物体
│   │   └── scene_object.py    # 场景物体（11种）
│   ├── systems/
│   │   ├── word_system.py      # 词库系统
│   │   ├── entity_factory.py   # 实体工厂（35词精灵）
│   │   ├── physics_world.py    # Pymunk 封装
│   │   ├── interaction_engine.py  # 13条交互规则
│   │   ├── particle_manager.py    # 粒子特效（v2.0 NEW）
│   │   └── animation_controller.py # 动画系统（v2.0 NEW）
│   ├── states/
│   │   ├── state.py            # 抽象基类
│   │   ├── menu_state.py       # 主菜单（重做）
│   │   ├── level_select_state.py # 关卡选择（重做）
│   │   ├── playing_state.py    # 核心玩法（重做）
│   │   ├── paused_state.py     # 暂停（优化）
│   │   ├── level_complete_state.py # 通关（重做）
│   │   └── game_over_state.py  # 失败（重做）
│   ├── ui/                     # UI 组件（v2.0 NEW）
│   │   ├── button.py           # 圆角按钮
│   │   ├── panel.py            # 面板/卡片
│   │   └── transition.py       # 过渡动画
│   └── resources/
│       ├── word_loader.py      # 词库加载
│       └── save_manager.py     # 存档系统（v2.0 NEW）
├── assets/
│   ├── words/words.json        # 35 词词库
│   ├── sprites/                # 精灵素材
│   ├── tiles/                  # 瓦片素材
│   ├── ui/                     # UI 素材
│   └── backgrounds/            # 背景素材
└── 素材/                       # 原始素材包（本地）
```

---

## 关卡一览

| # | 关卡 | 场景 | NPC | 推荐词 |
|---|------|------|-----|--------|
| 1 | 校园日 | 教室 | 老师需要拿书架上的书 | ladder, flying_carpet, jetpack, rock |
| 2 | 农场帮手 | 农场 | 农夫需要赶羊+浇水 | dog, sheep, water, bucket |
| 3 | 厨房危机 | 厨房 | 厨师需要灭火+食材 | water, ice, sand, apple, cake |
| 4 | 丛林探险 | 丛林 | 探险家需要过坑+河 | ladder, rock, boat, flying_carpet |
| 5 | 太空站 | 太空(低重力) | 宇航员需要修天线 | jetpack, balloon, ladder |
| 6 | 海盗湾 | 海盗船 | 船长+瞭望员 | key, axe, ladder, flying_carpet |
| 7 | 雪山救援 | 雪山 | 登山者需要温暖+食物 | fire, wood, apple, cake |
| 8 | 马戏团 | 马戏团 | 驯兽师+小丑+观众 | key, dog, balloon, cake, ladder |

---

## 文档

- [需求获取报告](01-requirements.md)
- [需求规格说明书](02-srs.md)
- [架构与技术设计](03-design.md)

---

## License

MIT
