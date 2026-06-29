"""核心玩法场景"""
import math
import random
import pygame
import pymunk
from src.scene.scene import Scene
from src.core.text import render_text, get_font, draw_text
from src.gfx.particles import ParticleManager
from src.gfx.draw import gradient_vertical, panel
from src.content.themes import get_theme, PARALLAX_LAYERS, DECORATIONS
from src.content.sprites_atlas import get_theme_tile, get_prop, get_decoration_sprite, get_tile, get_theme_sky_overlay, get_cloud_sprite
from src.content.sprite_registry import get_theme_bg
from src.content.sunny_land import get_env_back, get_env_middle, get_env_props, get_env_tile
from src.world.player import Player
from src.world.starite import Starite
from src.world.npc import NPC
from src.world.item import make_item_from_word, Item
from src.world.scene_object import (
    Platform, Building, Mushroom, Hill, Wall, Tree, River, Pit, Door, Fence, Cage,
    FireRing, IceBlock, SandPile, SceneObject, TaskObject,
)
from src.world.hazards import Hazard
from src.world.interaction import InteractionEngine
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_Y, GRAVITY_SPACE, GRAVITY_DEFAULT,
    PLAYER_PICKUP_RANGE, MAX_ENTITIES, ENTITY_DESPAWN_OFFSCREEN,
)
from src.theme import COLOR_TEXT_PRIMARY, COLOR_TEXT_ACCENT, COLOR_SUCCESS, COLOR_DANGER


class PlayingScene(Scene):
    """核心玩法：玩家 + 物理 + 召唤 + 涌现交互 + NPC + Starite"""

    def on_enter(self, level_index: int = 0, **kw):
        self.level_index = level_index
        self.lv = self.app.level_manager.get(level_index)
        if not self.lv:
            self.replace_all(self.app.scenes["menu"])
            return

        # 重置物理
        self.app.physics.clear_dynamics()
        self.app.physics.clear_statics()
        self.app.physics.set_gravity(self.lv.get("gravity", GRAVITY_DEFAULT))

        # 平台（必须先初始化 scene_objects 列表）
        self.scene_objects: list[SceneObject] = []
        # 危险
        self.hazards: list[Hazard] = []
        self.scene_flags: dict = {}

        # 地面 — 单层物理盒 [y:660, y+60:720]，视觉tile铺上面
        ground = self.lv.get("ground", {"y": GROUND_Y, "tile": "grass"})
        self._ground_y = ground["y"]
        # 物理地面：一条宽盒子
        self.app.physics.add_static_box(640, ground["y"] + 30, 2000, 60, friction=0.7)
        self.app.physics.add_static_box(0, ground["y"] + 30, 60, 800, friction=0.5)
        self.app.physics.add_static_box(1280, ground["y"] + 30, 60, 800, friction=0.5)
        # 视觉地面tile（solid=False, 铺在整个1280宽度上）
        ground_obj = Platform(640, ground["y"] + 30, 2000, 60,
                             tile=ground["tile"], theme_color=(120, 180, 100))
        ground_obj.solid = False
        self.scene_objects.append(ground_obj)
        # 关卡地形：只有高于地面的平台才加物理(solid=True)
        for p in self.lv.get("platforms", []):
            so = self._make_scene_object(p)
            if so:
                # 离地面高度>50px的平台需要物理体
                ptop = p["y"] - p.get("h", 60) // 2
                # 只有明显高于地面(y<540)的平台需要物理，地面附近的用主地面盒
                if ptop < ground["y"] - 120:
                    self._setup_so_physics(so)
                else:
                    so.solid = False
                self.scene_objects.append(so)
        # 危险
        self.hazards: list[Hazard] = []
        self.scene_flags: dict = {}
        for h in self.lv.get("hazards", []):
            kind = h.get("type", "")
            rect = pygame.Rect(h["x"] - h["w"] // 2, h["y"] - h["h"] // 2, h["w"], h["h"])
            if kind == "fire_ring":
                haz = Hazard(rect, "fire", damage=1, cooldown=0.8)
                self.hazards.append(haz)
                # 关联 fire_ring 场景物体
                for so in self.scene_objects:
                    if so.obj_type == "fire_ring":
                        self.scene_flags["fire_active"] = True
                        break
            elif kind == "river":
                haz = Hazard(rect, "water", damage=0, cooldown=999)
                self.hazards.append(haz)
            elif kind == "pit":
                haz = Hazard(rect, "pit", damage=0, cooldown=999)
                self.hazards.append(haz)
            elif kind == "door":
                self.scene_flags["door_locked"] = True
            elif kind == "cage":
                self.scene_flags["cage_open"] = True
        # 场景物体里有门就设 door_locked
        for so in self.scene_objects:
            if so.obj_type == "door" and so.locked:
                self.scene_flags["door_locked"] = True
                break

        # 玩家
        self.player = Player(self.app.physics)
        self.player.add_to_space()

        # 任务对象
        self.task_objects: dict[str, TaskObject] = {}
        for td in self.lv.get("task_objects", []):
            tid = td.get("id", f"{td['kind']}_{len(self.task_objects)}")
            t = TaskObject(td["x"], td["y"], td["kind"], 40, 40, td.get("label", ""))
            t.task_id = tid
            self.task_objects[tid] = t
            self.scene_objects.append(t)

        # 物品
        self.items: list[Item] = []

        # Starite
        star = self.lv.get("starite", {"x": 640, "y": 400, "hidden": True})
        self.starite = Starite(star["x"], star["y"], self.app.physics)
        if not star.get("hidden", True):
            self.starite.show()

        # NPC
        self.npcs: list[NPC] = []
        for nd in self.lv.get("npcs", []):
            npc = NPC(nd["id"], nd["x"], nd["y"], nd["name"],
                       nd["dialog"], nd.get("need", {"type": "flag_set"}))
            # 给每个 NPC 一个随机移动目标
            import random as _r
            npc.spawn_x = nd["x"]
            npc.spawn_y = nd["y"]
            # BUG-11 修复：找到 NPC 脚下的平台并限制 wander 范围
            npc.wander_xmin, npc.wander_xmax = 0, 1280
            for p in self.lv.get("platforms", []):
                px, py, pw, ph = p["x"], p["y"], p["w"], p["h"]
                # 检查 NPC 是否在此平台上（或附近）
                p_left, p_right = px - pw // 2, px + pw // 2
                p_top, p_bottom = py - ph // 2, py + ph // 2
                if (p_left - 40 < nd["x"] < p_right + 40 and
                    p_top - 60 < nd["y"] < p_bottom + 60 and
                    p.get("obj", "platform") == "platform"):
                    npc.wander_xmin = p_left + 20
                    npc.wander_xmax = p_right - 20
                    break
            npc.wander_range = _r.randint(60, 120)
            npc.wander_target_x = nd["x"] + _r.randint(-npc.wander_range, npc.wander_range)
            npc.wander_target_y = nd["y"]
            npc.wander_timer = _r.uniform(1.0, 3.0)
            self.npcs.append(npc)

        # 交互
        self.interaction = InteractionEngine(on_event=self._on_interaction)
        self.interaction._physics = self.app.physics
        self.interaction.set_scene(self.scene_objects, self.scene_flags, self.hazards)

        self._tut_step = 0
        self._tut_t = 0.0
        self._tut_msgs = [
            (0.5, "按 TAB 打开魔法本", (255, 220, 80)),
            (3.5, "输入英文单词召唤物体", (180, 230, 255)),
            (7.0, "WASD 移动, Space 跳, E 互动", (200, 255, 200)),
        ]

        # 关卡开场动画
        self._intro_t = 0.0
        self._intro_dur = 1.4
        self._intro_zoom = 1.3
        self._jump_pressed = False

        # 笔记本 UI 状态
        self._book_open = False
        self._book_text = ""
        self._book_suggestions: list[str] = []
        self._book_sug_idx = 0
        self._book_cur_blink = 0.0
        self._book_cur_on = True

        # 提示
        self._msgs: list[tuple] = []  # (text, color, expire_time)

        # 过渡
        self._alpha = 255

        # 视差装饰
        self._decor_layer = random.Random(hash(self.lv["id"]) & 0xFFFF)
        # 主题背景图缓存
        self._theme_background_cache: dict = {}
        # 动态云朵系统
        self._clouds: list[dict] = []
        theme_id = self.lv.get("theme", "school")
        # 不同主题使用不同云朵数量/速度
        cloud_configs = {
            "school":  (5, (10, 25)),    # 校园：5 朵，慢速
            "farm":    (6, (8, 20)),     # 农场：6 朵
            "kitchen": (3, (5, 12)),     # 厨房：少云（室内感）
            "jungle":  (7, (12, 28)),    # 丛林：多云
            "space":   (2, (3, 8)),      # 太空：少云（星空为主）
            "pirate":  (5, (15, 35)),    # 海盗：快云
            "snow":    (4, (6, 15)),     # 雪山：少云
            "circus":  (8, (20, 45)),    # 马戏团：多动感云
        }
        cloud_count, speed_range = cloud_configs.get(theme_id, (5, (10, 25)))
        rng_clouds = random.Random(hash(self.lv["id"]) ^ 0xC10D5)
        for i in range(cloud_count):
            sprite_name = rng_clouds.choice(["cartoon_big", "cartoon_small", "kenney_a"])
            # 云朵尺寸：kenney 小（直接用），cartoon 缩小
            if "kenney" in sprite_name:
                scale = rng_clouds.uniform(0.6, 1.0)
            else:
                scale = rng_clouds.uniform(0.25, 0.55)
            self._clouds.append({
                "sprite": sprite_name,
                "x": rng_clouds.uniform(-300, 1280),
                "y": rng_clouds.uniform(30, 260),
                "speed": rng_clouds.uniform(*speed_range),
                "scale": scale,
                "alpha": rng_clouds.randint(180, 240),
                "flip": rng_clouds.random() < 0.5,
            })
        # 教程完成
        self.app.tutorial_done = True

    def _make_scene_object(self, p: dict) -> SceneObject | None:
        kind = p.get("obj", "platform")
        theme = p.get("theme", (120, 180, 110))
        try:
            if kind == "platform":
                return Platform(p["x"], p["y"], p["w"], p["h"], p.get("tile", "grass"), theme)
            elif kind == "wall":
                return Wall(p["x"], p["y"], p["w"], p["h"])
            elif kind == "tree":
                return Tree(p["x"], p["y"], p.get("w", 80), p.get("h", 140), theme)
            elif kind == "river":
                return River(p["x"], p["y"], p.get("w", 200), p.get("h", 50))
            elif kind == "pit":
                return Pit(p["x"], p["y"], p.get("w", 120), p.get("h", 60))
            elif kind == "door":
                return Door(p["x"], p["y"], p.get("w", 60), p.get("h", 120))
            elif kind == "fence":
                return Fence(p["x"], p["y"], p.get("w", 60), p.get("h", 100), theme_color=theme)
            elif kind == "cage":
                return Cage(p["x"], p["y"], p.get("w", 200), p.get("h", 100))
            elif kind == "fire_ring":
                return FireRing(p["x"], p["y"], p.get("w", 80), p.get("h", 50))
            elif kind == "ice_block":
                return IceBlock(p["x"], p["y"], p.get("w", 80), p.get("h", 80))
            elif kind == "sand_pile":
                return SandPile(p["x"], p["y"], p.get("w", 60), p.get("h", 40))
            elif kind == "building":
                return Building(p["x"], p["y"], p["w"], p["h"],
                              color=p.get("color","beige"),
                              roof_color=p.get("roof","red"))
            elif kind == "mushroom":
                return Mushroom(p["x"], p["y"], p["w"], p["h"],
                              color=p.get("color","brown"))
            elif kind == "hill":
                return Hill(p["x"], p["y"], p["w"], p["h"],
                          tile=p.get("tile","grass"), theme_color=p.get("theme",(80,150,50)))
        except Exception as e:
            print(f"[WARN] Failed to make scene object: {e}")
        return None

    def _setup_so_physics(self, so: SceneObject):
        if so.solid:
            so.add_physics(self.app.physics)
        else:
            # 仍需要视觉，但不需要物理体
            pass

    def _on_interaction(self, action, a, b):
        if action == "burn":
            self.app.particles.emit_burn(a.pos[0], a.pos[1])
        elif action == "extinguish":
            self.app.particles.emit_extinguish(a.pos[0], a.pos[1])
        elif action == "unlock_door":
            self._msg("Door unlocked!", COLOR_SUCCESS)
        elif action == "fell_tree":
            self._msg("Tree felled!", COLOR_SUCCESS)
        elif action in ("freeze", "melt"):
            self._msg(f"{a.display} → {b.display}", (180, 220, 255))

    def on_exit(self):
        self.app.particles.clear()

    def _msg(self, text, color, duration=2.0):
        expire = pygame.time.get_ticks() / 1000.0 + duration
        self._msgs.append((text, color, expire))

    def update(self, dt, events):
        # 死亡检查
        if self.player.dead:
            self.push(self.app.scenes["game_over"], level_index=self.level_index)
            return

        for e in events:
            if e.type == pygame.QUIT:
                self.app.running = False
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    if self._book_open:
                        self._book_open = False
                        self._book_text = ""
                        self._book_suggestions = []
                        continue
                    self.push(self.app.scenes["paused"])
                    return
                if self._book_open:
                    if e.key == pygame.K_RETURN:
                        self._spawn_item()
                        continue
                    elif e.key == pygame.K_BACKSPACE:
                        self._book_text = self._book_text[:-1]
                        self._update_suggestions()
                        continue
                    elif e.key == pygame.K_UP:
                        self._book_sug_idx = max(0, self._book_sug_idx - 1)
                        continue
                    elif e.key == pygame.K_DOWN:
                        self._book_sug_idx = min(max(0, len(self._book_suggestions) - 1), self._book_sug_idx + 1)
                        continue
                    elif e.key in (pygame.K_TAB, pygame.K_b):
                        self._book_open = False
                        self._book_text = ""
                        self._book_suggestions = []
                        continue
                    # 接受字母输入（通过 e.key 或 e.unicode）
                    char = None
                    if hasattr(e, 'unicode') and e.unicode and e.unicode.isprintable():
                        ch = e.unicode.lower()
                        if ch.isalpha() and len(ch) == 1:
                            char = ch
                    if char is None and pygame.K_a <= e.key <= pygame.K_z:
                        char = chr(e.key)
                    if char:
                        if len(self._book_text) < 20:
                            self._book_text += char
                            self._update_suggestions()
                        continue
                    # 其他键忽略
                    continue
                if e.key == pygame.K_TAB or (e.key == pygame.K_b and not self._book_open):
                    self._book_open = True
                    self._book_text = ""
                    self._book_suggestions = []
                elif e.key in (pygame.K_w, pygame.K_UP, pygame.K_SPACE):
                    # 跳跃按下事件
                    self._jump_pressed = True
                elif e.key == pygame.K_e and not self._book_open and not self.player.dead:
                    self._action()
                elif e.key == pygame.K_r:
                    # 重启当前关
                    self.replace(self.__class__, level_index=self.level_index)
                    return
                elif e.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                    # 数字键快速选候选词
                    if self._book_open and self._book_suggestions:
                        idx = e.key - pygame.K_1
                        if idx < len(self._book_suggestions):
                            self._book_text = self._book_suggestions[idx]
                            self._update_suggestions()
            # 鼠标点击交互（拾取物品 / 对话 NPC / 看 task object）
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not self._book_open:
                self._click_interact(e.pos)

        # 玩家移动
        if not self._book_open and not self.player.dead:
            keys = pygame.key.get_pressed()
            self.player.update(dt, {
                "left": keys[pygame.K_a] or keys[pygame.K_LEFT],
                "right": keys[pygame.K_d] or keys[pygame.K_RIGHT],
                "jump_pressed": getattr(self, "_jump_pressed", False),
                "jump_held": keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE],
                "down": keys[pygame.K_s] or keys[pygame.K_DOWN],
                "up": keys[pygame.K_w] or keys[pygame.K_UP],
            }, particles=self.app.particles)
            self._jump_pressed = False

        # 物品更新 + 清理
        for it in self.items[:]:
            it.update(dt)
            if not it.alive:
                if it.body in self.app.physics.space.bodies:
                    self.app.physics.space.remove(it.body, it.shape)
                self.items.remove(it)
                continue
            # 出屏回收
            if it.body.position.y > SCREEN_HEIGHT + 300 or it.body.position.x < -200 or it.body.position.x > 1500:
                if not it.being_carried:
                    self.app.particles.emit(it.body.position.x, it.body.position.y, 5, "smoke")
                    self.app.physics.space.remove(it.body, it.shape)
                    self.items.remove(it)

        # 物理
        self.app.physics.step(dt)
        self.app.particles.update(dt)

        # ── 狗追羊：狗慢慢走近羊，羊吓得往围栏方向跑 ──
        for it in self.items:
            if not it.alive or it.being_carried or it.name != "dog":
                continue
            # 找最近的未完成羊（只看水平距离，狗羊地面高度差约20px忽略）
            best_t = None
            best_hdist = 500
            for tid, t in self.task_objects.items():
                if t.completed or t.task_kind not in ("sheep","pig"):
                    continue
                hdist = abs(it.body.position.x - t.x)
                if hdist < best_hdist:
                    best_hdist = hdist
                    best_t = t
            if best_t is None:
                continue
            # 狗走向羊（手动位移）
            dx = best_t.x - it.body.position.x
            if abs(dx) > 40:
                it.body.position = (it.body.position.x + (1 if dx > 0 else -1) * 70 * dt,
                                     it.body.position.y)
            # 羊逃离狗（水平距离 < 250 就逃，向右=围栏方向，停在围栏内）
            if best_hdist < 250:
                best_t.x += 200 * dt
                best_t.x = max(50, min(1080, best_t.x))  # 不超过围栏右边界

        # NPC 更新：待机 wander（慢慢在 spawn 附近走）
        for npc in self.npcs:
            npc.update(dt)
            if not npc.completed:
                npc.wander_timer -= dt
                if npc.wander_timer <= 0:
                    npc.wander_timer = random.uniform(1.5, 3.5)
                    xmin = getattr(npc, 'wander_xmin', 0)
                    xmax = getattr(npc, 'wander_xmax', 1280)
                    raw_target = npc.spawn_x + random.randint(-npc.wander_range, npc.wander_range)
                    npc.wander_target_x = max(xmin, min(xmax, raw_target))
                dx = npc.wander_target_x - npc.x
                if abs(dx) > 3:
                    npc.facing = 1 if dx > 0 else -1
                    speed = 40
                    nx = npc.x + npc.facing * speed * dt
                    # BUG-11 修复：钳制到平台边界
                    xmin = getattr(npc, 'wander_xmin', 0)
                    xmax = getattr(npc, 'wander_xmax', 1280)
                    npc.x = max(xmin, min(xmax, nx))
                    npc.set_state("walk")
                else:
                    npc.set_state("idle")
            else:
                npc.set_state("celebrate")
        # 场景物体更新
        for so in self.scene_objects:
            so.update(dt)
        # Starite
        self.starite.update(dt)

        # 危险
        now = pygame.time.get_ticks() / 1000.0
        for haz in self.hazards:
            if haz.check_player(self.player, now):
                if haz.kind == "fire":
                    self.app.particles.emit_damage(self.player.pos[0], self.player.pos[1] - 30)
                    if self.player.take_damage(1):
                        return
                elif haz.kind == "water":
                    # 推回起点
                    self.player.body.position = (200, self._ground_y - 80)
                    self.player.body.velocity = (0, 0)
                elif haz.kind == "pit":
                    if haz.filled:
                        continue  # BUG-7 修复：已填平的坑不弹出玩家
                    self.player.body.position = (200, self._ground_y - 80)
                    self.player.body.velocity = (0, 0)
            # 物品危险检测
            for it in self.items:
                if not it.alive:
                    continue
                if haz.rect.colliderect(it.rect):
                    if haz.kind == "fire" and it.name != "fire":
                        it.start_burning(2.0)
                        self.app.particles.emit_burn(it.pos[0], it.pos[1])

        # 教程推进
        self._tut_t += dt
        if self._tut_step < len(self._tut_msgs):
            t, msg, col = self._tut_msgs[self._tut_step]
            if self._tut_t >= t:
                self._msg(msg, col, duration=4.0)
                self._tut_step += 1

        # 交互
        self.interaction.check_interactions(self.items, dt)
        # 触发 fire_active 标志
        active_fire = any(so.obj_type == "fire_ring" and so.active and not getattr(so, "extinguished", False)
                          for so in self.scene_objects)
        self.scene_flags["fire_active"] = active_fire
        # 笼子开启状态
        any_cage_open = any(so.obj_type == "cage" and so.locked and so.active
                            for so in self.scene_objects)
        self.scene_flags["cage_open"] = any_cage_open

        # 任务对象交互：玩家碰撞 / 物品在附近
        for tid, t in self.task_objects.items():
            if t.completed:
                continue
            kind = t.task_kind
            if kind == "book":
                # 玩家碰到就算拿到
                if self.player.rect.colliderect(t.get_rect()):
                    t.completed = True
                    self._msg("拿到书了！", COLOR_SUCCESS, 2.0)
                    self.app.particles.emit(t.x, t.y, 15, "spark")
            elif kind in ("sheep","pig"):
                # 玩家推：朝面对方向推
                if self.player.rect.colliderect(t.get_rect().inflate(6, 6)):
                    t.x += self.player.facing * 60 * dt
                    t.x = max(50, min(1080, t.x))
            elif kind == "lion":
                # 玩家推狮子：朝面对方向推
                if self.player.rect.colliderect(t.get_rect().inflate(8, 8)):
                    t.x += self.player.facing * 50 * dt
                    t.x = max(50, min(1240, t.x))
                # 狮子被推到 cage 区域（SceneObject 无 rect，手动算）
                cage = next((so for so in self.scene_objects if so.obj_type == "cage"), None)
                cage_rect = pygame.Rect(cage.x - cage.width//2, cage.y - cage.height//2, cage.width, cage.height) if cage else None
                if cage_rect and cage_rect.collidepoint(t.x, t.y):
                    t.completed = True
                    cage.locked = False
                    cage._alpha_v = 0
                    self.scene_flags["cage_open"] = False
                    self._msg("狮子回笼了！", COLOR_SUCCESS, 2.0)
                    self.app.particles.emit(t.x, t.y, 20, "spark")
            elif kind == "fire_pile":
                # BUG-5 修复：用水/冰灭火（L3 厨房），不是用火点燃
                for it in self.items:
                    if not it.alive:
                        continue
                    if it.name in ("water", "ice") and it.rect.colliderect(t.get_rect()):
                        t.completed = True
                        self._msg("火灭了！", COLOR_SUCCESS, 2.0)
                        self.app.particles.emit_extinguish(t.x, t.y)
                        # 熄灭场景中的火圈
                        for so in self.scene_objects:
                            if so.obj_type == "fire_ring":
                                so.extinguished = True
                                so.active = False
                        break
            elif kind == "hay":
                # 同 fire_pile
                for it in self.items:
                    if not it.alive:
                        continue
                    if it.name in ("fire", "heated_rock") and it.rect.colliderect(t.get_rect()):
                        t.completed = True
                        self._msg("柴堆点着了！", COLOR_SUCCESS, 2.0)
                        self.app.particles.emit(t.x, t.y, 25, "fire")
                        break
            elif kind == "chest":
                # 玩家放 key 在宝箱上
                for it in self.items:
                    if not it.alive:
                        continue
                    if it.name == "key" and it.rect.colliderect(t.get_rect()):
                        t.completed = True
                        self._msg("宝箱打开了！", COLOR_SUCCESS, 2.0)
                        self.app.particles.emit(t.x, t.y, 20, "star")
                        # 不kill key — NPC可能还需要检查物品
                        break
            elif kind == "balloon":
                # 玩家抓到气球
                if self.player.rect.colliderect(t.get_rect()):
                    t.completed = True
                    self._msg("拿到气球！", COLOR_SUCCESS, 2.0)
                    self.app.particles.emit(t.x, t.y, 20, "star")
            elif kind == "cake":
                if self.player.rect.colliderect(t.get_rect()):
                    t.completed = True
                    self._msg("拿到蛋糕！", COLOR_SUCCESS, 2.0)
                    self.app.particles.emit(t.x, t.y, 20, "star")
            elif kind == "antenna":
                # 玩家碰到天线（飞行到达）
                if self.player.rect.colliderect(t.get_rect()):
                    t.completed = True
                    self._msg("天线修好了！", COLOR_SUCCESS, 2.0)
                    self.app.particles.emit(t.x, t.y, 20, "spark")
            elif kind == "target":
                # 庄稼地 → 必须用 water/ice 接触；普通 target → 玩家碰到即完成
                completed = False
                if t.label == "庄稼地":
                    for it in self.items:
                        if not it.alive:
                            continue
                        if it.name in ("water", "ice") and it.rect.colliderect(t.get_rect()):
                            completed = True
                            break
                else:
                    if self.player.rect.colliderect(t.get_rect()):
                        completed = True
                if completed:
                    t.completed = True
                    self._msg("庄稼浇好了！" if t.label == "庄稼地" else "到达！", COLOR_SUCCESS, 2.0)
                    self.app.particles.emit(t.x, t.y, 15, "spark")

        # NPC 需求检查 + 部分进度反馈
        for npc in self.npcs:
            if npc.completed:
                continue
            # 对 all 类型的 need，检查每个子条件给出实时进度
            need = npc.need
            if need.get("type") == "all":
                total = len(need.get("conditions", []))
                done = 0
                for c in need["conditions"]:
                    if npc._check_single(c, self.player, self.items, self.scene_flags, self.task_objects):
                        done += 1
                prev_done = getattr(npc, "_partial_done", 0)
                if done != prev_done:
                    npc._partial_done = done
                    if done > 0 and done < total:
                        self._msg(f"{npc.name}: 对了！还需其他 ({done}/{total})", (255, 200, 100), duration=2.0)

            if npc.check_need(self.player, self.items, self.scene_flags, self.task_objects):
                npc.mark_complete()
                self._msg(f"{npc.name} 完成！", COLOR_SUCCESS, duration=2.0)
                self.app.particles.emit(npc.x, npc.y - 40, 20, "spark")
                if all(n.completed for n in self.npcs):
                    if self.starite.state == Starite.HIDDEN:
                        self.starite.show()
                        self._msg("Starite 出现了！", COLOR_TEXT_ACCENT, duration=3.0)
                        self.app.particles.emit(self.starite.x, self.starite.y, 30, "spark")

        # 收集 Starite
        if self.starite.is_collectible():
            star_rect = pygame.Rect(self.starite.x - 38, self.starite.y - 38, 76, 76)
            if star_rect.colliderect(self.player.rect):
                self.starite.collect()
                self.app.particles.emit_collect(self.starite.x, self.starite.y)
                self._msg("Level Complete!", COLOR_TEXT_ACCENT, duration=2.5)
                # 短暂延迟后进入通关画面
                self._star_collected = True
                self._star_t = 0.0

        if getattr(self, "_star_collected", False):
            self._star_t += dt
            if self._star_t >= 0.8:
                # 星级: 1★=完成NPC / 2★=用1个推荐词 / 3★=用2+个推荐词
                used = {it.name for it in self.items if it.alive}
                rec = set(self.lv.get("recommended_words", []))
                rec_used_count = len(rec & used)
                if rec_used_count >= 2:
                    stars = 3
                elif rec_used_count >= 1:
                    stars = 2
                else:
                    stars = 1
                self.app.save_manager.complete(self.lv["id"], stars)
                self.replace_all(self.app.scenes["level_complete"], level_index=self.level_index, stars=stars)
                return

        # 消息清理
        self._msgs = [m for m in self._msgs if now < m[2]]
        # 笔记本光标
        if self._book_open:
            self._book_cur_blink += dt
            if self._book_cur_blink > 0.5:
                self._book_cur_blink = 0
                self._book_cur_on = not self._book_cur_on

        # 漂浮视差
        if self._alpha > 0:
            self._alpha = max(0, self._alpha - 350 * dt)

        # 动态云朵移动
        for c in self._clouds:
            c["x"] += c["speed"] * dt
            # 出屏后回到左边
            if c["x"] > 1500:
                c["x"] = -300
                c["y"] = random.uniform(20, 280)
        # 开场动画计时
        if self._intro_t < self._intro_dur:
            self._intro_t += dt
            t = min(1.0, self._intro_t / self._intro_dur)
            # 缓动
            from src.core.easing import ease_out_cubic
            self._intro_zoom = 1.3 - 0.3 * ease_out_cubic(t)

    def _update_suggestions(self):
        self._book_suggestions = self.app.word_lib.suggestions(self._book_text, 6)
        self._book_sug_idx = 0

    def _spawn_item(self):
        word = self._book_text.strip().lower()
        if not word:
            return
        wd = self.app.word_lib.get(word)
        if not wd:
            self._msg(f"'{word}' 不在词库中", COLOR_DANGER, 2.0)
            self._book_text = ""
            self._update_suggestions()
            return
        if len(self.items) >= MAX_ENTITIES:
            self._msg("物品太多，先回收一些", COLOR_DANGER, 2.0)
            self._book_text = ""
            self._update_suggestions()
            return
        # 在玩家附近生成
        px, py = self.player.pos
        d = 1 if self.player.facing_right else -1
        spawn_pos = (px + 30 * d, py - 40)
        item = make_item_from_word(wd, spawn_pos, self.app.physics)
        self.items.append(item)
        self._msg(f"召唤 {item.display}！", COLOR_SUCCESS, 1.5)
        self.app.particles.emit_summon(self.player.pos, spawn_pos)
        self._book_text = ""
        self._book_suggestions = []
        self._book_open = False

    def _action(self):
        """E 键 / 点击：拾取/放下/攀爬/骑乘/互动"""
        p = self.player

        # 1. 攀爬中：E 键 = 跳下
        if p.climbing_entity:
            p.stop_climb()
            self._msg("跳下梯子", (200, 200, 200), 1.0)
            return

        # 2. 手持物品：E 键 = 放下（不是扔出）
        if p.carried_entity:
            it = p.carried_entity
            # 如果是 climbable，提示需要放下才能用
            if it.tags.get("climbable"):
                p.drop(place=True)
                self._msg(f"放下 {it.display}，靠近按 E 攀爬", (200, 230, 255), 2.5)
            else:
                p.drop(place=True)
                self._msg(f"放下 {it.display}", COLOR_SUCCESS, 1.0)
            return

        # 3. 骑乘中：E 键 = 下马
        if p.riding_entity:
            p.dismount()
            return

        # 4. 找可攀爬的物品（梯子/藤蔓等）- 必须在物品下方或紧邻
        for it in self.items:
            if not it.alive or it.being_carried:
                continue
            if not it.tags.get("climbable"):
                continue
            # 检查 x 距离（梯子正下方 ±40 像素）
            dx = abs(it.body.position.x - p.body.position.x)
            dy = it.body.position.y - p.body.position.y
            # 玩家在梯子下方 150 像素内
            if dx < 60 and -150 < dy < 60:
                p.start_climb(it)
                self._msg(f"攀爬 {it.display}！W/S 上下，E 跳下", COLOR_SUCCESS, 2.5)
                return
            # 玩家在梯子旁边（侧面 60 像素）
            if dx < 80 and abs(dy) < 80:
                p.start_climb(it)
                self._msg(f"攀爬 {it.display}！W/S 上下，E 跳下", COLOR_SUCCESS, 2.5)
                return

        # 5. 找骑乘物品
        for it in self.items:
            if not it.alive or it.being_carried:
                continue
            if not it.tags.get("rideable"):
                continue
            d = math.hypot(it.body.position.x - p.body.position.x,
                           it.body.position.y - p.body.position.y)
            if d < 80:
                p.mount(it)
                self._msg(f"骑乘 {it.display}！", COLOR_SUCCESS, 1.5)
                return

        # 6. 找可拾取的物品
        best = None
        best_d = 120
        for it in self.items:
            if not it.alive or it.being_carried:
                continue
            d = math.hypot(it.body.position.x - p.body.position.x,
                           it.body.position.y - p.body.position.y)
            if d < best_d:
                best = it
                best_d = d
        if best:
            p.pickup(best)
            self._msg(f"拾取 {best.display}！E 放下", COLOR_SUCCESS, 1.5)
            self.app.particles.emit(best.body.position.x, best.body.position.y, 8, "spark")
            return

        # 7. NPC 对话
        for npc in self.npcs:
            if npc.completed:
                continue
            d = math.hypot(npc.x - p.body.position.x, npc.y - p.body.position.y)
            if d < 150:
                self._msg(f"【{npc.name}】 {npc.dialog}", (200, 230, 255), 3.5)
                return

        # 8. 没有可互动的东西——静默（NPC已告诉玩家该做什么）

    def _handle_book_click(self, pos):
        """笔记本 UI 内的点击：选候选词"""
        if not self._book_suggestions:
            return
        # 候选词区域
        bx, by = 320, 110
        for i, sug in enumerate(self._book_suggestions[:6]):
            y = by + i * 32
            if pygame.Rect(bx + 20, y, 600, 28).collidepoint(pos):
                self._book_text = sug
                self._update_suggestions()
                return

    def _click_interact(self, pos):
        """点击世界中的物品/NPC/task object 来互动"""
        # 转屏幕坐标到世界坐标
        # 玩家在屏幕中心？没有，相机是固定的（cam=0）
        wx, wy = pos
        # 找最近的物品/NPC/task
        best = None
        best_d = 200  # 点击最大距离
        best_type = None
        for it in self.items:
            if not it.alive:
                continue
            d = math.hypot(it.body.position.x - wx, it.body.position.y - wy)
            if d < best_d:
                best = it
                best_d = d
                best_type = "item"
        for npc in self.npcs:
            d = math.hypot(npc.x - wx, npc.y - wy)
            if d < best_d:
                best = npc
                best_d = d
                best_type = "npc"
        for tid, t in self.task_objects.items():
            d = math.hypot(t.x - wx, t.y - wy)
            if d < best_d:
                best = t
                best_d = d
                best_type = "task"
        if best is None:
            return
        if best_type == "item":
            if self.player.carried_entity is None and not best.being_carried:
                self.player.pickup(best)
                self._msg(f"拾取 {best.display}！", COLOR_SUCCESS, 1.5)
        elif best_type == "npc":
            if not best.completed:
                self._msg(f"【{best.name}】 {best.dialog}", (200, 230, 255), 3.5)
        elif best_type == "task":
            if not best.completed:
                self._msg(f"看到 [{best.label}] - 召唤物体接触", (255, 220, 100), 2.5)

    def draw(self, screen: pygame.Surface):
        # === 书本开启时的顶部指示器（始终显示） ===
        if self._book_open:
            ind_w = 280
            ind_x = 1280 - ind_w - 14
            ind_y = 50
            ind = pygame.Surface((ind_w, 36), pygame.SRCALPHA)
            pygame.draw.rect(ind, (40, 30, 20, 200), ind.get_rect(), border_radius=8)
            pygame.draw.rect(ind, (200, 150, 60), ind.get_rect(), 2, border_radius=8)
            status = f"📖 书本已开 | {self._book_text or '（输入中）'}"
            txt = get_font(16, bold=True).render(status, True, (255, 240, 180))
            ind.blit(txt, ((ind_w - txt.get_width()) // 2, 8))
            screen.blit(ind, (ind_x, ind_y))

        # === 开场动画（缩放） ===
        if self._intro_t < self._intro_dur:
            # 缩放画
            sw, sh = int(1280 * self._intro_zoom), int(720 * self._intro_zoom)
            # 创建临时 surface 缩放绘制
            small = pygame.Surface((1280, 720))
            self._draw_world(small)
            scaled = pygame.transform.scale(small, (sw, sh))
            screen.fill((0, 0, 0))
            screen.blit(scaled, ((1280 - sw) // 2, (720 - sh) // 2))
            # 关卡名淡入
            t = self._intro_t / self._intro_dur
            if t < 0.5:
                title_alpha = int(255 * (t * 2))
            else:
                title_alpha = int(255 * (1 - (t - 0.5) * 2))
            title_alpha = max(0, min(255, title_alpha))
            title_surf = get_font(60, bold=True).render(self.lv.get("name", ""), True, (255, 220, 80))
            title_surf.set_alpha(title_alpha)
            screen.blit(title_surf, (640 - title_surf.get_width() // 2, 280))
            sub_surf = get_font(24).render(self.lv.get("subtitle", ""), True, (240, 240, 250))
            sub_surf.set_alpha(title_alpha)
            screen.blit(sub_surf, (640 - sub_surf.get_width() // 2, 360))
            # 黑色淡入淡出
            if t < 0.3:
                black_alpha = int(255 * (1 - t / 0.3))
            elif t > 0.8:
                black_alpha = int(255 * ((t - 0.8) / 0.2))
            else:
                black_alpha = 0
            if black_alpha > 0:
                ov = pygame.Surface((1280, 720))
                ov.fill((0, 0, 0))
                ov.set_alpha(min(255, max(0, black_alpha)))
                screen.blit(ov, (0, 0))
            # 书本已开：额外画一个完整大小的书（盖在 intro 上面）
            if self._book_open:
                self._draw_book(screen)
            return

        # === 正常绘制 ===
        self._draw_world(screen)

    def _draw_world(self, screen: pygame.Surface):
        # === 背景 ===
        self._draw_background(screen)

        # === 场景物体 ===
        for so in self.scene_objects:
            so.render(screen)

        # === 物品 ===
        for it in self.items:
            it.render(screen)

        # === NPC ===
        for npc in self.npcs:
            npc.render(screen, particles=self.app.particles)

        # === Starite ===
        self.starite.render(screen)

        # === 玩家 ===
        self.player.render(screen, particles=self.app.particles)

        # === 粒子 ===
        self.app.particles.render(screen)

        # === HUD ===
        self._draw_hud(screen)

        # === 消息 ===
        for i, (t, c, _) in enumerate(self._msgs[-5:]):
            self._draw_msg(screen, t, c, i)

        # === 笔记本 ===
        if self._book_open:
            self._draw_book(screen)

        # === 淡入 ===
        if self._alpha > 0:
            overlay = pygame.Surface((1280, 720))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(int(self._alpha))
            screen.blit(overlay, (0, 0))

    def _draw_background(self, screen):
        theme_id = self.lv.get("theme", "school")
        bg = self._theme_background_cache.get(theme_id)
        if bg is None:
            bg = get_theme_bg(theme_id)
            self._theme_background_cache[theme_id] = bg
        if bg:
            screen.blit(bg, (0, 0))
        else:
            theme = get_theme(self.level_index)
            gradient_vertical(screen, pygame.Rect(0, 0, 1280, 720), theme["sky"][0], theme["sky"][1])
        # 天空叠加色调（让背景图与天空色融合）
        sky_overlay = get_theme_sky_overlay(theme_id)
        if sky_overlay:
            top_rgba, bot_rgba = sky_overlay
            overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
            for y in range(720):
                t = y / 720
                r = int(top_rgba[0] * (1 - t) + bot_rgba[0] * t)
                g = int(top_rgba[1] * (1 - t) + bot_rgba[1] * t)
                b = int(top_rgba[2] * (1 - t) + bot_rgba[2] * t)
                a = int(top_rgba[3] * (1 - t) + bot_rgba[3] * t)
                pygame.draw.line(overlay, (r, g, b, a), (0, y), (1280, y))
            screen.blit(overlay, (0, 0))
        # 动态云朵（太空关禁用云朵，用星空替代）
        if theme_id != "space":
            for c in self._clouds:
                surf = get_cloud_sprite(c["sprite"], c["scale"])
                if surf is None:
                    continue
                if c["flip"]:
                    surf = pygame.transform.flip(surf, True, False)
                surf = surf.copy()
                surf.set_alpha(c["alpha"])
                cx = int(c["x"])
                cy = int(c["y"])
                screen.blit(surf, (cx - surf.get_width() // 2, cy - surf.get_height() // 2))

    def _draw_parallax(self, screen):
        theme_id = self.lv.get("theme", "school")

        # 尝试用 Sunny-land 真实视差背景（仅在自然主题）
        if theme_id in ("school", "farm", "kitchen", "jungle", "pirate", "snow"):
            # 中景：Sunny-land middle（限制最大高度，叠加在天空上）
            middle = get_env_middle()
            if middle:
                mw, mh = middle.get_size()
                scale = 1280 / mw
                scaled = pygame.transform.scale(middle, (int(mw * scale), int(mh * scale)))
                # 限制最大高度为 200
                if scaled.get_height() > 200:
                    factor = 200 / scaled.get_height()
                    scaled = pygame.transform.scale(scaled, (int(scaled.get_width() * factor), 200))
                scaled.set_alpha(180)
                # 放在地平线位置
                horizon_y = 720 - scaled.get_height() - 40
                screen.blit(scaled, (0, horizon_y))

        layers = PARALLAX_LAYERS.get(theme_id, PARALLAX_LAYERS["school"])
        cam_x = 0
        for layer in layers:
            t = layer.get("speed", 0)
            ox = -cam_x * t
            # 跳过 "rect" 类型层（之前是绘制色块山，已用真实背景图替代，
            # 继续画会出现奇怪的彩色方块覆盖在背景上）
            if layer["type"] == "rect":
                continue
            elif layer["type"] == "stars":
                count = layer.get("count", 80)
                rng = random.Random(layer.get("seed", 7) if "seed" in layer else int(theme_id.__hash__()) & 0xFFFF)
                for _ in range(count):
                    sx = rng.randint(0, 1280)
                    sy = rng.randint(0, 400)
                    br = rng.randint(1, 3)
                    tw = math.sin(pygame.time.get_ticks() * 0.001 + sx) * 0.5 + 0.5
                    a = int(150 + 100 * tw)
                    s = pygame.Surface((br * 4, br * 4), pygame.SRCALPHA)
                    pygame.draw.circle(s, (255, 255, 220, a), (s.get_width() // 2, s.get_height() // 2), br)
                    # 部分星星加十字光芒
                    if br >= 2:
                        pygame.draw.line(s, (255, 255, 220, a // 2),
                                        (0, s.get_height() // 2), (s.get_width(), s.get_height() // 2), 1)
                        pygame.draw.line(s, (255, 255, 220, a // 2),
                                        (s.get_width() // 2, 0), (s.get_width() // 2, s.get_height()), 1)
                    screen.blit(s, (sx - s.get_width() // 2, sy - s.get_height() // 2))
            elif layer["type"] == "planet":
                x = int(1280 * layer["x"])
                y = int(720 * layer["y"])
                r = layer["r"]
                color = layer["color"]
                # 行星外发光
                glow_r = int(r * 1.3)
                glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
                for rr in range(glow_r, r, -2):
                    a = int(40 * (1 - (rr - r) / (glow_r - r)))
                    pygame.draw.circle(glow, (*color, a), (glow_r, glow_r), rr)
                screen.blit(glow, (x - glow_r, y - glow_r), special_flags=pygame.BLEND_RGBA_ADD)
                # 土星环（如有）
                if layer.get("rings"):
                    pygame.draw.ellipse(screen, (*color, 180), (x - r * 1.6, y - r * 0.2, r * 3.2, r * 0.4), 3)
                    pygame.draw.ellipse(screen, (255, 230, 180, 100), (x - r * 1.4, y - r * 0.15, r * 2.8, r * 0.3), 2)
                # 行星本体（渐变球）
                for rr in range(r, 0, -1):
                    t = 1 - rr / r
                    # 3D 球效果
                    c = (int(color[0] * (0.4 + t * 0.6)),
                         int(color[1] * (0.4 + t * 0.6)),
                         int(color[2] * (0.4 + t * 0.6)))
                    pygame.draw.circle(screen, c, (x, y), rr)
                # 高光
                pygame.draw.circle(screen, (255, 255, 240), (x - r // 3, y - r // 3), r // 4)
                pygame.draw.circle(screen, (255, 255, 255), (x - r // 3, y - r // 3), r // 8)
                # 暗部（右下）
                pygame.draw.circle(screen, (0, 0, 0, 80), (x + r // 4, y + r // 4), r // 3)
            elif layer["type"] == "tree_silhouette":
                # 远景树剪影
                color = layer["color"]
                y_base = int(720 * layer["y_frac"])
                count = layer.get("count", 5)
                seed = layer.get("seed", 99)
                rng = random.Random(seed)
                jagged = layer.get("jagged", False)
                for i in range(count):
                    tx = (i * (1280 // count) + rng.randint(-30, 30) + int(ox) * 50) % 1380 - 50
                    th = rng.randint(60, 130)
                    tw = rng.randint(30, 60)
                    # 树形
                    if jagged:
                        # 针叶树（三层三角）
                        for tier in range(3):
                            tw_t = tw * (3 - tier) // 3 + 10
                            ty = y_base - tier * (th // 3)
                            pts = [(tx - tw_t, ty), (tx + tw_t, ty), (tx, ty - th // 3)]
                            pygame.draw.polygon(screen, color, pts)
                        # 树干
                        pygame.draw.rect(screen, color, (tx - 3, y_base - 5, 6, 15))
                    else:
                        # 圆冠树
                        pygame.draw.rect(screen, color, (tx - 4, y_base - th // 2, 8, th // 2))
                        pygame.draw.circle(screen, color, (tx, y_base - th // 2 - 10), th // 3)
                        pygame.draw.circle(screen, color, (tx - tw // 3, y_base - th // 3), th // 4)
                        pygame.draw.circle(screen, color, (tx + tw // 3, y_base - th // 3), th // 4)
            elif layer["type"] == "smoke_wisp":
                color = layer["color"]
                y_base = int(720 * layer["y_frac"])
                count = layer.get("count", 4)
                seed = layer.get("seed", 99)
                rng = random.Random(seed)
                for i in range(count):
                    tx = (i * (1280 // count) + rng.randint(-30, 30)) % 1380 - 50
                    for j in range(3):
                        sz = 30 - j * 8
                        cy = y_base - j * 18 - rng.randint(-5, 5)
                        s = pygame.Surface((sz * 2, sz * 2), pygame.SRCALPHA)
                        alpha = int((60 - j * 15) * (0.5 + 0.5 * math.sin(pygame.time.get_ticks() * 0.001 + i + j)))
                        pygame.draw.circle(s, (*color, alpha), (sz, sz), sz)
                        screen.blit(s, (tx - sz, cy - sz))
            elif layer["type"] == "water_shimmer":
                y_base = int(720 * layer["y_frac"])
                count = layer.get("count", 8)
                seed = layer.get("seed", 99)
                rng = random.Random(seed)
                phase = pygame.time.get_ticks() * 0.003
                for i in range(count):
                    tx = (i * (1280 // count) + rng.randint(-30, 30) + int(phase * 30 + i * 40)) % 1380 - 50
                    sz = rng.randint(8, 16)
                    alpha = int(150 + 80 * math.sin(phase + i))
                    s = pygame.Surface((sz * 2, sz // 2), pygame.SRCALPHA)
                    pygame.draw.ellipse(s, (*layer["color"], alpha), s.get_rect())
                    screen.blit(s, (tx - sz, y_base + rng.randint(-5, 5)))
            elif layer["type"] == "tent_stripe":
                # 马戏团条纹
                y_base = int(720 * layer["y_frac"])
                count = layer.get("count", 3)
                seed = layer.get("seed", 99)
                rng = random.Random(seed)
                colors = layer.get("colors", [(255, 90, 90), (255, 255, 240)])
                for i in range(count):
                    tx = i * (1280 // count) + 100
                    tw = 80
                    th = 100
                    # 圆锥顶
                    pts = [(tx, y_base - th), (tx - tw // 2, y_base), (tx + tw // 2, y_base)]
                    pygame.draw.polygon(screen, colors[i % 2], pts)
                    pygame.draw.polygon(screen, colors[(i + 1) % 2], [(tx - tw // 4, y_base - th // 2),
                                                                     (tx + tw // 4, y_base - th // 2),
                                                                     (tx, y_base - th)])
                    # 旗杆
                    pygame.draw.rect(screen, (140, 100, 60), (tx - 2, y_base - th - 20, 4, 20))
                    # 旗
                    pts_flag = [(tx + 2, y_base - th - 20), (tx + 22, y_base - th - 15), (tx + 2, y_base - th - 10)]
                    pygame.draw.polygon(screen, (255, 80, 80), pts_flag)
            elif layer["type"] == "nebula":
                # 星云
                x = int(1280 * layer["x"])
                y = int(720 * layer["y"])
                r = layer["r"]
                color = layer["color"]
                alpha = layer.get("alpha", 50)
                neb = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                for rr in range(r, 0, -5):
                    a = int(alpha * (rr / r) ** 2)
                    pygame.draw.circle(neb, (*color, a), (r, r), rr)
                screen.blit(neb, (x - r, y - r), special_flags=pygame.BLEND_RGBA_ADD)

    def _draw_floating(self, screen, d):
        x, y = int(d["x"]), int(d["y"])
        sz = d["size"]
        if d["type"] == "cloud":
            self._draw_cloud(screen, x, y, int(80 * sz))
        elif d["type"] == "leaf":
            # 摆动的叶子
            sway = math.sin(d["phase"] + d["x"] * 0.02) * 3
            surf = pygame.Surface((16, 12), pygame.SRCALPHA)
            # 叶子形状
            pts = [(0, 6), (4, 0), (12, 0), (16, 6), (12, 12), (4, 12)]
            pygame.draw.polygon(surf, (110, 180, 70), pts)
            # 暗侧
            pts2 = [(0, 6), (4, 0), (8, 0), (8, 12), (4, 12)]
            pygame.draw.polygon(surf, (80, 140, 50), pts2)
            # 叶脉
            pygame.draw.line(surf, (60, 100, 40), (0, 6), (16, 6), 1)
            pygame.draw.line(surf, (60, 100, 40), (4, 2), (4, 10), 1)
            pygame.draw.line(surf, (60, 100, 40), (12, 2), (12, 10), 1)
            rot = pygame.transform.rotate(surf, sway * 8)
            screen.blit(rot, (x - rot.get_width() // 2, y - rot.get_height() // 2))
        elif d["type"] == "snowflake":
            # 6 角雪花（更精致）
            r = int(7 * sz)
            s = pygame.Surface((r * 3, r * 3), pygame.SRCALPHA)
            cx, cy = s.get_width() // 2, s.get_height() // 2
            # 中心
            pygame.draw.circle(s, (240, 245, 255, 230), (cx, cy), r // 2)
            # 6 主臂
            for i in range(6):
                a = i * math.pi / 3 + pygame.time.get_ticks() * 0.0005
                ex = cx + math.cos(a) * r
                ey = cy + math.sin(a) * r
                pygame.draw.line(s, (240, 245, 255, 220), (cx, cy), (int(ex), int(ey)), 2)
                # 分支
                for b in [-0.4, 0.4]:
                    bx = cx + math.cos(a) * r * 0.6
                    by = cy + math.sin(a) * r * 0.6
                    ang2 = a + b
                    ex2 = bx + math.cos(ang2) * r * 0.3
                    ey2 = by + math.sin(ang2) * r * 0.3
                    pygame.draw.line(s, (240, 245, 255, 180), (int(bx), int(by)), (int(ex2), int(ey2)), 1)
            screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))
        elif d["type"] == "star_small":
            r = int(4 * sz)
            pts = []
            cx, cy = x, y
            for i in range(10):
                ang = -math.pi / 2 + i * math.pi / 5
                rad = r if i % 2 == 0 else r // 2
                pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
            twinkle = 0.7 + math.sin(d["phase"] * 3) * 0.3
            col = (int(255 * twinkle), int(230 * twinkle), int(120 * twinkle))
            # 描边
            pygame.draw.polygon(screen, (180, 140, 60), pts)
            pygame.draw.polygon(screen, col, [(p[0] - 0.5, p[1] - 0.5) for p in pts])
            # 光晕
            if twinkle > 0.9:
                glow = pygame.Surface((r * 6, r * 6), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*col, int(80 * twinkle)), (r * 3, r * 3), r * 2)
                screen.blit(glow, (cx - r * 3, cy - r * 3), special_flags=pygame.BLEND_RGBA_ADD)
        elif d["type"] == "balloon":
            sway = math.sin(d["phase"]) * 2
            r = int(8 * sz)
            # 阴影
            pygame.draw.circle(screen, (140, 30, 30), (x + int(sway) + 2, y + 2), r)
            # 球
            pygame.draw.circle(screen, (255, 100, 100), (x + int(sway), y), r)
            pygame.draw.circle(screen, (180, 30, 30), (x + int(sway), y), r, 1)
            # 高光
            pygame.draw.circle(screen, (255, 200, 200), (x + int(sway) - 3, y - 3), r // 3)
            # 线
            pygame.draw.line(screen, (40, 40, 40), (x + int(sway) - 3, y + r), (x, y + r + 8), 1)
            pygame.draw.line(screen, (40, 40, 40), (x + int(sway) + 3, y + r), (x, y + r + 8), 1)
        elif d["type"] == "bird":
            # 拍翅膀（更精细）
            flap = math.sin(d["phase"] * 4) * 4
            # 身体
            pygame.draw.ellipse(screen, (60, 80, 100), (x - 5, y - 2, 10, 5))
            # 双翅
            pygame.draw.arc(screen, (40, 60, 80), (x - 14, y - 4 + flap, 14, 8), 0, math.pi, 2)
            pygame.draw.arc(screen, (40, 60, 80), (x, y - 4 - flap, 14, 8), 0, math.pi, 2)
            # 头
            pygame.draw.circle(screen, (60, 80, 100), (x + 6, y - 1), 3)
            # 嘴
            pygame.draw.polygon(screen, (220, 150, 50), [(x + 9, y - 1), (x + 12, y), (x + 9, y + 1)])
        elif d["type"] == "smoke":
            s = pygame.Surface((24, 24), pygame.SRCALPHA)
            alpha = int(150 + 60 * math.sin(d["phase"]))
            pygame.draw.circle(s, (180, 180, 180, alpha), (12, 12), 10)
            pygame.draw.circle(s, (220, 220, 220, alpha // 2), (12, 12), 6)
            screen.blit(s, (x - 12, y - 12))
        elif d["type"] == "comet":
            tail = 30 + int(math.sin(d["phase"] * 5) * 5)
            # 拖尾渐变
            for i in range(tail):
                t = i / tail
                alpha = int(255 * (1 - t))
                col = (255, 255, 200, alpha)
                pygame.draw.line(screen, col, (x - i, y + int(i * 0.1)),
                                (x - i - 1, y + int(i * 0.1) + 1), 2)
            # 头部光晕
            glow = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 255, 200, 150), (8, 8), 7)
            screen.blit(glow, (x - 8, y - 8), special_flags=pygame.BLEND_RGBA_ADD)
            pygame.draw.circle(screen, (255, 255, 220), (x, y), 3)
            pygame.draw.circle(screen, (255, 255, 255), (x, y), 1)
        elif d["type"] == "confetti_dot":
            colors = [(255, 100, 200), (100, 200, 255), (255, 220, 100), (180, 100, 255), (120, 220, 130)]
            c = colors[hash((int(d["x"]), int(d["y"]))) % len(colors)]
            # 摇摆旋转
            rot = pygame.time.get_ticks() * 0.1 + d["phase"]
            sz = 4
            s = pygame.Surface((sz * 2, sz), pygame.SRCALPHA)
            pygame.draw.rect(s, c, (0, 0, sz * 2, sz))
            r = pygame.transform.rotate(s, math.sin(rot) * 30)
            screen.blit(r, (x - r.get_width() // 2, y - r.get_height() // 2))

    def _draw_cloud(self, screen, x, y, w):
        h = w // 3
        # 阴影
        pygame.draw.ellipse(screen, (180, 180, 210, 80), (x + 3, y + 3, w, h))
        # 主体
        pygame.draw.ellipse(screen, (255, 255, 255, 240), (x, y, w, h))
        pygame.draw.ellipse(screen, (255, 255, 255, 240), (x + w * 0.2, y - h * 0.3, w * 0.5, h * 0.8))
        pygame.draw.ellipse(screen, (255, 255, 255, 240), (x + w * 0.5, y - h * 0.2, w * 0.4, h * 0.7))
        # 描边
        pygame.draw.ellipse(screen, (200, 215, 240), (x, y, w, h), 1)
        # 高光
        pygame.draw.ellipse(screen, (255, 255, 255, 180), (x + w * 0.25, y - h * 0.2, w * 0.3, h * 0.4))

    def _draw_hud(self, screen):
        # 顶栏（更精致）
        bar = pygame.Surface((1280, 44), pygame.SRCALPHA)
        pygame.draw.rect(bar, (10, 12, 28, 210), bar.get_rect())
        screen.blit(bar, (0, 0))
        # 顶栏底线
        pygame.draw.line(screen, (100, 120, 180), (0, 44), (1280, 44), 1)
        pygame.draw.line(screen, (255, 255, 255, 60), (0, 0), (1280, 0), 1)
        # 关卡名（带阴影）
        name_text = self.lv.get("name", "")
        name_surf = get_font(22, bold=True).render(name_text, True, (240, 240, 250))
        name_shadow = get_font(22, bold=True).render(name_text, True, (0, 0, 0))
        screen.blit(name_shadow, (18, 11))
        screen.blit(name_surf, (16, 9))
        # 关卡图标
        pygame.draw.circle(screen, (255, 220, 100), (8, 20), 5)
        pygame.draw.circle(screen, (0, 0, 0), (8, 20), 5, 1)
        # 目标（带背景）
        obj = self.lv.get("objective", "")
        obj_surf = get_font(14).render(obj, True, (220, 225, 240))
        obj_bg = pygame.Surface((obj_surf.get_width() + 16, 22), pygame.SRCALPHA)
        pygame.draw.rect(obj_bg, (40, 50, 80, 180), obj_bg.get_rect(), border_radius=11)
        obj_x = 640 - obj_bg.get_width() // 2
        screen.blit(obj_bg, (obj_x, 10))
        obj_shadow = get_font(14).render(obj, True, (0, 0, 0))
        screen.blit(obj_shadow, (640 - obj_surf.get_width() // 2 + 1, 18))
        screen.blit(obj_surf, (640 - obj_surf.get_width() // 2, 17))
        # 目标提示(不在顶部显示推荐词——玩家通过NPC对话自己发现)
        obj = self.lv.get("objective", "")
        obj_surf = get_font(14).render(obj, True, (190, 200, 220))
        screen.blit(obj_surf, (640 - obj_surf.get_width() // 2, 12))
        # NPC 进度（右侧，带图标）
        npc_total = len(self.npcs)
        npc_done = sum(1 for n in self.npcs if n.completed)
        npc_col = COLOR_SUCCESS if npc_done == npc_total else (255, 200, 80)
        # NPC 图标
        icon_x = 1050
        pygame.draw.circle(screen, npc_col, (icon_x, 22), 8)
        pygame.draw.circle(screen, (0, 0, 0), (icon_x, 22), 8, 1)
        pygame.draw.circle(screen, (255, 255, 200), (icon_x, 22), 4)
        # 进度文字
        npc_text = f"{npc_done}/{npc_total}"
        npc_surf = get_font(16, bold=True).render(npc_text, True, npc_col)
        screen.blit(npc_surf, (icon_x + 14, 13))
        # 物品数
        item_text = f"物品 {len(self.items)}/{MAX_ENTITIES}"
        item_surf = get_font(12).render(item_text, True, (180, 200, 220))
        screen.blit(item_surf, (icon_x, 35))
        # 底栏
        bar2 = pygame.Surface((1280, 32), pygame.SRCALPHA)
        pygame.draw.rect(bar2, (10, 12, 28, 210), bar2.get_rect())
        screen.blit(bar2, (0, 688))
        pygame.draw.line(screen, (100, 120, 180), (0, 688), (1280, 688), 1)
        # 控制提示（分类显示，更清晰）
        controls = [
            ("TAB/B", "笔记本"),
            ("E", "互动"),
            ("WASD", "移动"),
            ("Space", "跳"),
            ("ESC", "暂停"),
            ("R", "重玩"),
        ]
        cx = 16
        for key, action in controls:
            # 按键背景
            key_surf = get_font(11, bold=True).render(key, True, (255, 240, 180))
            key_w = max(38, key_surf.get_width() + 12)
            key_bg = pygame.Surface((key_w, 18), pygame.SRCALPHA)
            pygame.draw.rect(key_bg, (60, 70, 110, 220), key_bg.get_rect(), border_radius=4)
            pygame.draw.rect(key_bg, (140, 160, 220), key_bg.get_rect(), 1, border_radius=4)
            screen.blit(key_bg, (cx, 695))
            screen.blit(key_surf, (cx + (key_w - key_surf.get_width()) // 2, 697))
            # 描述
            act_surf = get_font(11).render(action, True, (200, 210, 230))
            screen.blit(act_surf, (cx + key_w + 4, 698))
            cx += key_w + 4 + act_surf.get_width() + 14

        # 近距离 "E 互动" 提示（玩家头上）
        self._draw_nearby_prompt(screen)

        # HP 心形（用真实HUD精灵）
        from src.content.sprite_registry import get_hud
        heart_full = get_hud("heart_full")
        heart_empty = get_hud("heart_empty")
        for i in range(3):
            hx = 1250 - i * 28
            hy = 4
            h = heart_full if i < self.player.hp else heart_empty
            if h:
                s = pygame.transform.scale(h, (20, 20))
            else:
                s = pygame.Surface((20, 20), pygame.SRCALPHA)
                col = (220, 50, 80) if i < self.player.hp else (60, 60, 80)
                pygame.draw.circle(s, col, (10, 8), 8)
                pygame.draw.circle(s, col, (4, 4), 6)
                pygame.draw.circle(s, col, (16, 4), 6)
            screen.blit(s, (hx, hy))

    def _draw_nearby_prompt(self, screen):
        """在玩家头上显示 E 互动提示"""
        p = self.player

        # 攀爬中：显示 W/S/E
        if p.climbing_entity:
            bob = math.sin(pygame.time.get_ticks() * 0.005) * 3
            prompt_y = p.body.position.y - 80 + bob
            prompt_x = p.body.position.x
            text = "W/S 上下  |  E 跳下"
            font = get_font(15, bold=True)
            surf = font.render(text, True, (100, 255, 200))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if abs(dx) + abs(dy) == 1:
                        out = font.render(text, True, (0, 0, 0))
                        screen.blit(out, (int(prompt_x - surf.get_width() // 2 + dx), int(prompt_y + dy)))
            screen.blit(surf, (int(prompt_x - surf.get_width() // 2), int(prompt_y)))
            return

        # 手持物品：E = 放下
        if p.carried_entity:
            bob = math.sin(pygame.time.get_ticks() * 0.005) * 3
            prompt_y = p.body.position.y - 70 + bob
            prompt_x = p.body.position.x
            text = f"[E] 放下 {p.carried_entity.display}"
            font = get_font(15, bold=True)
            surf = font.render(text, True, (255, 220, 100))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if abs(dx) + abs(dy) == 1:
                        out = font.render(text, True, (0, 0, 0))
                        screen.blit(out, (int(prompt_x - surf.get_width() // 2 + dx), int(prompt_y + dy)))
            screen.blit(surf, (int(prompt_x - surf.get_width() // 2), int(prompt_y)))
            return

        # 找最近的物品（按 E 互动类型）
        # 优先级：可攀爬 > 可骑乘 > 普通物品 > NPC > task
        best_action = None
        best_name = ""
        best_d = 200

        # 可攀爬
        for it in self.items:
            if not it.alive or it.being_carried:
                continue
            if not it.tags.get("climbable"):
                continue
            dx = abs(it.body.position.x - p.body.position.x)
            dy = it.body.position.y - p.body.position.y
            d = math.hypot(dx, dy)
            if d < 120 and (dx < 40 or abs(dy) < 80):
                if d < best_d:
                    best_d = d
                    best_action = "climb"
                    best_name = it.display
                    break

        # 可骑乘
        if not best_action:
            for it in self.items:
                if not it.alive or it.being_carried:
                    continue
                if not it.tags.get("rideable"):
                    continue
                d = math.hypot(it.body.position.x - p.body.position.x,
                               it.body.position.y - p.body.position.y)
                if d < 80 and d < best_d:
                    best_d = d
                    best_action = "ride"
                    best_name = it.display

        # 普通物品
        if not best_action:
            for it in self.items:
                if not it.alive or it.being_carried:
                    continue
                d = math.hypot(it.body.position.x - p.body.position.x,
                               it.body.position.y - p.body.position.y)
                if d < 100 and d < best_d:
                    best_d = d
                    best_action = "pickup"
                    best_name = it.display

        # NPC
        if not best_action:
            for npc in self.npcs:
                if npc.completed:
                    continue
                d = math.hypot(npc.x - p.body.position.x, npc.y - p.body.position.y)
                if d < 130 and d < best_d:
                    best_d = d
                    best_action = "talk"
                    best_name = npc.name

        # task object — 不再显示E提示, 玩家通过召唤物品交互
        if best_action is None:
            return

        # 画提示
        action_texts = {
            "climb": f"攀爬 {best_name}（W/S 上下）",
            "ride": f"骑乘 {best_name}",
            "pickup": f"拾取 {best_name}",
            "talk": f"对话 {best_name}",
            "look": f"看 {best_name}",
        }
        action_text = action_texts.get(best_action, "")

        bob = math.sin(pygame.time.get_ticks() * 0.005) * 3
        prompt_y = p.body.position.y - 70 + bob
        prompt_x = p.body.position.x
        text = f"[E] {action_text}"
        font = get_font(15, bold=True)
        col = (100, 255, 200) if best_action == "climb" else (255, 250, 200)
        surf = font.render(text, True, col)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) == 1:
                    out = font.render(text, True, (0, 0, 0))
                    screen.blit(out, (int(prompt_x - surf.get_width() // 2 + dx), int(prompt_y + dy)))
        screen.blit(surf, (int(prompt_x - surf.get_width() // 2), int(prompt_y)))

    def _draw_heart(self, screen, cx, cy, r, color):
        import math
        # 阴影
        pygame.draw.circle(screen, (0, 0, 0, 80), (cx - r // 2 + 1, cy - r // 2 + 1), r // 2 + 1)
        pygame.draw.circle(screen, (0, 0, 0, 80), (cx + r // 2 + 1, cy - r // 2 + 1), r // 2 + 1)
        # 主体
        pygame.draw.circle(screen, color, (cx - r // 2, cy - r // 2), r // 2 + 1)
        pygame.draw.circle(screen, color, (cx + r // 2, cy - r // 2), r // 2 + 1)
        pts = [(cx - r, cy), (cx, cy + r), (cx + r, cy)]
        pygame.draw.polygon(screen, color, pts)
        # 高光
        if color[0] > 100:  # 只在亮色（未失血）时画高光
            hl = (255, 200, 200)
            pygame.draw.circle(screen, hl, (cx - r // 2 - 1, cy - r // 2 - 1), r // 3)

    def _draw_msg(self, screen, text, color, idx):
        # 屏幕中央堆叠
        font = get_font(20, bold=True)
        surf = font.render(text, True, color)
        w, h = surf.get_width() + 24, surf.get_height() + 12
        x = 640 - w // 2
        y = 200 - idx * 44
        bg = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(bg, (18, 22, 40, 220), bg.get_rect(), border_radius=12)
        pygame.draw.rect(bg, (color[0], color[1], color[2], 100), bg.get_rect(), 2, border_radius=12)
        screen.blit(bg, (x, y))
        screen.blit(surf, (x + 12, y + 6))

    def _draw_book(self, screen):
        # 半透明覆盖 + Kenney UI像素面板背景
        ov = pygame.Surface((1280, 720)); ov.fill((8, 5, 18)); ov.set_alpha(180); screen.blit(ov, (0, 0))
        pw, ph = 800, 500
        px, py = 1280//2 - pw//2, 720//2 - ph//2
        # 用Kenney像素UI面板tile做背景(4角+边框)
        from src.core.paths import asset_path
        import os
        panel_p = asset_path("kenney_ui_pixel/kenney_ui-pack-pixel-adventure/Tiles/Large tiles/Thick outline/tile_0001.png")
        panel_tile = None
        if os.path.exists(panel_p):
            try: panel_tile = pygame.image.load(panel_p).convert_alpha()
            except: pass
        if panel_tile:
            tw, th = panel_tile.get_size()
            for tx in range(0, pw, tw):
                for ty in range(0, ph, th):
                    screen.blit(panel_tile, (px+tx, py+ty))
        else:
            page = pygame.Surface((pw, ph), pygame.SRCALPHA)
            pygame.draw.rect(page, (60, 40, 20), page.get_rect(), 5, border_radius=12)
            screen.blit(page, (px, py))
        # 标题
        title = get_font(36, bold=True).render("魔法笔记本", True, (255, 220, 80))
        for dx in (-2,0,2):
            for dy in (-2,0,2):
                if dx*dx+dy*dy<=4: screen.blit(get_font(36, bold=True).render("魔法笔记本", True, (40,25,60)), (px+pw//2-title.get_width()//2+dx, py+20+dy))
        screen.blit(title, (px+pw//2-title.get_width()//2, py+20))
        # 输入框
        ir = pygame.Rect(px+30, py+80, pw-60, 56)
        pygame.draw.rect(screen, (20,15,8), ir, border_radius=12)
        pygame.draw.rect(screen, (200,150,70), ir, 4, border_radius=12)
        display_text = self._book_text if self._book_text else "输入英文单词召唤物体..."
        text_color = (255,250,230) if self._book_text else (140,120,90)
        txt = get_font(28, bold=True).render(display_text, True, text_color)
        screen.blit(txt, (ir.x+16, ir.y+12))
        if self._book_cur_on and self._book_text:
            cursor_x = ir.x+16+txt.get_width()
            pygame.draw.line(screen, (255,220,80), (cursor_x, ir.y+10), (cursor_x, ir.y+46), 3)
        # 候选词带按钮图标
        for i, sug in enumerate(self._book_suggestions[:6]):
            y = py + 170 + i * 38
            bg2 = pygame.Surface((pw-80, 34), pygame.SRCALPHA)
            col = (255,240,120) if i==self._book_sug_idx else (220,210,180)
            if i==self._book_sug_idx:
                pygame.draw.rect(bg2, (100,75,30,220), bg2.get_rect(), border_radius=8)
            screen.blit(bg2, (px+40, y))
            num_surf = get_font(18, bold=True).render(f"{i+1}.", True, (200,150,60))
            screen.blit(num_surf, (px+50, y+8))
            sug_surf = get_font(20, bold=True).render(sug, True, col)
            screen.blit(sug_surf, (px+80, y+6))
        tips = get_font(16).render("Enter 召唤 | ↑↓ 选择 | 1-6 快速选 | Tab 关闭", True, (200,170,100))
        screen.blit(tips, (px+pw//2-tips.get_width()//2, py+ph-30))
