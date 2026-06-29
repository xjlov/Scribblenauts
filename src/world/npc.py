"""NPC —— Kenney 角色精灵（主题色匹配） + 完整动画状态机

状态：idle / walk / celebrate / hurt
"""
import math
import colorsys
import random
import pygame
from src.core.text import render_text, get_font
from src.content.sprites_atlas import get_npc_sprite


class NPC:
    """NPC：和主角同款程序绘制风格 + 动画 + 表情 + 完成庆祝"""

    def __init__(self, npc_id: str, x: float, y: float, name: str, dialog: str, need: dict):
        self.npc_id = npc_id
        self.x = x
        self.y = y
        self.name = name
        self.dialog = dialog
        self.need = need
        self.completed = False

        # 动画
        self.state = "idle"
        self.anim_time = 0.0
        self.walk_frame = 0
        self.walk_timer = 0.0
        self.bob_phase = hash(npc_id) % 100 * 0.1
        self.celebrate_t = 0.0
        self.hurt_t = 0.0
        self.pulse_t = 0.0
        self.walk_target = None  # 走路时目标
        self.facing = 1  # 1 右 -1 左

        # 体型 + 颜色（按 npc_id 哈希稳定）
        rng = random.Random(hash(npc_id) & 0xFFFF)
        self._body_type = rng.randint(0, 2)  # 0 瘦 1 圆 2 矮
        self._outfit = self._pick_outfit(npc_id)
        self._hair_style = rng.randint(0, 2)  # 头发样式

    def _pick_outfit(self, npc_id: str) -> dict:
        """按 npc_id 选一套服饰（毛色、衣色、裤色、发型）"""
        # 不同 NPC 预设不同主题色
        presets = {
            "teacher":   {"skin": (255, 220, 180), "shirt": (180, 140, 100), "pants": (60, 50, 80), "hair": (120, 80, 50)},
            "chef":      {"skin": (255, 220, 180), "shirt": (255, 255, 255), "pants": (60, 50, 80), "hair": (60, 30, 20)},
            "farmer1":   {"skin": (220, 180, 140), "shirt": (140, 100, 70), "pants": (60, 50, 80), "hair": (60, 40, 30)},
            "farmer2":   {"skin": (240, 200, 160), "shirt": (90, 130, 90), "pants": (60, 50, 80), "hair": (40, 30, 25)},
            "explorer":  {"skin": (230, 200, 160), "shirt": (100, 140, 80), "pants": (60, 50, 80), "hair": (80, 60, 40)},
            "astronaut": {"skin": (240, 220, 200), "shirt": (255, 255, 255), "pants": (255, 255, 255), "hair": (100, 100, 100)},
            "captain":   {"skin": (220, 180, 140), "shirt": (160, 50, 40), "pants": (60, 50, 80), "hair": (50, 30, 20)},
            "lookout":   {"skin": (240, 200, 160), "shirt": (80, 100, 140), "pants": (60, 50, 80), "hair": (100, 70, 50)},
            "climber":   {"skin": (230, 200, 160), "shirt": (180, 60, 50), "pants": (60, 50, 80), "hair": (70, 50, 30)},
            "tamer":     {"skin": (220, 180, 140), "shirt": (110, 80, 60), "pants": (60, 50, 80), "hair": (90, 60, 40)},
            "clown":     {"skin": (255, 220, 180), "shirt": (255, 220, 80), "pants": (220, 30, 30), "hair": (220, 30, 30)},
            "audience":  {"skin": (220, 180, 140), "shirt": (60, 120, 200), "pants": (60, 50, 80), "hair": (60, 40, 20)},
            "doctor":    {"skin": (240, 220, 200), "shirt": (255, 255, 255), "pants": (60, 50, 80), "hair": (60, 40, 30)},
            "knight":    {"skin": (220, 180, 140), "shirt": (160, 160, 180), "pants": (60, 50, 80), "hair": (40, 30, 20)},
        }
        if npc_id in presets:
            return presets[npc_id]
        # 默认用 HSV 哈希
        h = (hash(npc_id) % 360) / 360
        r, g, b = colorsys.hsv_to_rgb(h, 0.4, 0.85)
        skin = (255, 220, 180)
        shirt = (int(r * 255), int(g * 255), int(b * 255))
        r, g, b = colorsys.hsv_to_rgb(h, 0.4, 0.4)
        pants = (int(r * 255), int(g * 255), int(b * 255))
        r, g, b = colorsys.hsv_to_rgb(h, 0.5, 0.35)
        hair = (int(r * 255), int(g * 255), int(b * 255))
        return {"skin": skin, "shirt": shirt, "pants": pants, "hair": hair}

    def set_state(self, new_state: str):
        if self.state != new_state:
            self.state = new_state
            self.anim_time = 0.0

    # ===== 需求检查（通用 victory 条件）=====
    def check_need(self, player, items, scene_flags, task_objects=None) -> bool:
        if self.completed:
            return True
        ntype = self.need.get("type", "")
        if ntype == "reach_pos":
            rx, ry, rw, rh = self.need["rect"]
            return player.rect.colliderect(pygame.Rect(rx, ry, rw, rh))
        if ntype == "reach_area":
            cx, cy, r = self.need["circle"]
            px, py = player.pos
            return math.hypot(px - cx, py - cy) < r
        if ntype == "item_near_npc":
            return self._item_near_check(self.need, items)
        if ntype == "item_count_anywhere":
            n = self.need.get("count", 1)
            target_name = self.need.get("name", "")
            return sum(1 for it in items if it.alive and it.name == target_name) >= n
        if ntype == "no_hazard":
            return not scene_flags.get(self.need.get("flag", ""), True)
        if ntype == "flag_set":
            return scene_flags.get(self.need.get("flag", ""), False)
        if ntype == "reach_pos_above":
            return player.pos[1] < self.need.get("y_max", 200)
        if ntype == "reach_x":
            return player.pos[0] > self.need.get("x_min", 0)
        if ntype == "all":
            for c in self.need.get("conditions", []):
                if not self._check_single(c, player, items, scene_flags, task_objects):
                    return False
            return True
        if ntype == "task_done":
            if task_objects is None:
                return False
            tid = self.need.get("task_id", "")
            t = task_objects.get(tid)
            return t is not None and t.completed
        if ntype == "task_in_area":
            if task_objects is None:
                return False
            tid = self.need.get("task_id", "")
            rx, ry, rw, rh = self.need["rect"]
            t = task_objects.get(tid)
            if t is None:
                return False
            return pygame.Rect(rx, ry, rw, rh).collidepoint(t.x, t.y)
        if ntype == "task_done_with_nearby":
            if task_objects is None:
                return False
            tid = self.need.get("task_id", "")
            target_name = self.need.get("name", "")
            t = task_objects.get(tid)
            if t is None or not t.completed:
                return False
            return self._item_near_check({"name": target_name, "range": 200}, items)
        return False

    def _check_single(self, c, player, items, scene_flags, task_objects=None) -> bool:
        ct = c.get("type", "")
        if ct == "reach_pos":
            rx, ry, rw, rh = c["rect"]
            return player.rect.colliderect(pygame.Rect(rx, ry, rw, rh))
        if ct == "reach_area":
            cx, cy, r = c["circle"]
            px, py = player.pos
            return math.hypot(px - cx, py - cy) < r
        if ct == "reach_x":
            return player.pos[0] > c.get("x_min", 0)
        if ct == "reach_pos_above":
            return player.pos[1] < c.get("y_max", 200)
        if ct == "item_near_npc":
            return self._item_near_check(c, items)
        if ct == "item_count_anywhere":
            n = c.get("count", 1)
            target_name = c.get("name", "")
            return sum(1 for it in items if it.alive and it.name == target_name) >= n
        if ct == "item_count":
            return sum(1 for it in items if it.alive and it.name == c.get("name", "")) >= c.get("count", 1)
        if ct == "no_hazard":
            return not scene_flags.get(c.get("flag", ""), True)
        if ct == "flag_set":
            return scene_flags.get(c.get("flag", ""), False)
        if ct == "task_in_area":
            if task_objects is None:
                return False
            tid = c.get("task_id", "")
            rx, ry, rw, rh = c["rect"]
            t = task_objects.get(tid)
            if t is None:
                return False
            return pygame.Rect(rx, ry, rw, rh).collidepoint(t.x, t.y)
        if ct == "task_done":
            if task_objects is None:
                return False
            tid = c.get("task_id", "")
            t = task_objects.get(tid)
            return t is not None and t.completed
        if ct == "task_done_with_nearby":
            if task_objects is None:
                return False
            tid = c.get("task_id", "")
            t = task_objects.get(tid)
            if t is None or not t.completed:
                return False
            return self._item_near_check(c, items)
        return False

    def _item_near_check(self, c, items) -> bool:
        nx, ny = self.x, self.y
        r = c.get("range", 150)
        target_name = c.get("name", "")
        target_names = c.get("names", [])  # 数组匹配, 任一个命中即通过
        target_tag = c.get("tag", "")
        for it in items:
            if not it.alive:
                continue
            if target_names:
                if it.name not in target_names:
                    continue
            elif target_name and it.name != target_name:
                continue
            if target_tag and not it.tags.get(target_tag):
                continue
            if math.hypot(it.body.position.x - nx, it.body.position.y - ny) < r:
                return True
        return False

    def mark_complete(self):
        if not self.completed:
            self.completed = True
            self.set_state("celebrate")
            self.celebrate_t = 2.0
            self.pulse_t = 1.0

    def update(self, dt: float):
        self.anim_time += dt
        if self.celebrate_t > 0:
            self.celebrate_t = max(0, self.celebrate_t - dt)
        if self.hurt_t > 0:
            self.hurt_t = max(0, self.hurt_t - dt)
        if self.pulse_t > 0:
            self.pulse_t = max(0, self.pulse_t - dt * 1.5)

    def get_bubble_text(self) -> str:
        if self.completed:
            return "太感谢了！"
        return self.dialog

    def render(self, screen: pygame.Surface, camera_offset: tuple = (0, 0), particles=None):
        cx, cy = camera_offset
        now = pygame.time.get_ticks() / 1000.0
        bob = math.sin(now * 2.5 + self.bob_phase) * 3
        if self.celebrate_t > 0: bob -= abs(math.sin(self.celebrate_t * 8)) * 22
        nx = self.x - cx; ny = self.y - cy + bob

        # redhairBoy 精灵
        from src.core.paths import asset_path
        import os
        def _nld(rel):
            p = asset_path(rel)
            if not os.path.exists(p): return None
            return pygame.image.load(p).convert_alpha()
        base = "redhair_pack/Transparent PNG"
        if self.state == "walk":
            n = int(self.anim_time * 6) % 6 + 1
            spr = _nld(f"{base}/running/frame-{n}.png")
        elif self.state == "celebrate":
            n = 1 if int(self.celebrate_t * 8) % 2 == 0 else 2
            spr = _nld(f"{base}/idle/frame-{n}.png")
        else:
            spr = _nld(f"{base}/idle/frame-1.png")
        if spr is None:
            spr = _nld(f"{base}/idle/frame-1.png")
        if spr is None: return

        sw, sh = 36, 60
        scaled = pygame.transform.scale(spr, (sw, sh))
        if self.facing < 0: scaled = pygame.transform.flip(scaled, True, False)

        # 阴影
        shadow = pygame.Surface((sw+6, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0,0,0,110), shadow.get_rect())
        screen.blit(shadow, (nx-(sw+6)//2, ny+sh//2-2))
        screen.blit(scaled, (nx - sw//2, ny - sh//2))

        # 完成时绿色脉冲光（头顶）
        if self.pulse_t > 0 and particles:
            glow_r = int(40 * self.pulse_t + 20)
            glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            for r in range(glow_r, 0, -4):
                a = int(80 * (r / glow_r) * self.pulse_t)
                pygame.draw.circle(glow, (100, 255, 100, a), (glow_r, glow_r), r)
            screen.blit(glow, (nx - glow_r, ny - sh // 2 - glow_r),
                       special_flags=pygame.BLEND_RGBA_ADD)
            # 撒彩纸
            if int(now * 6) % 2 == 0:
                for _ in range(3):
                    cx2 = nx + random.randint(-15, 15)
                    cy2 = ny - sh // 2 - 5 - random.randint(0, 10)
                    col = random.choice([(255, 100, 100), (100, 200, 255),
                                         (255, 220, 100), (180, 100, 255)])
                    pygame.draw.rect(screen, col, (cx2, cy2, 3, 3))

        # 头顶名字
        font = get_font(13, bold=True)
        name_surf = font.render(self.name, True, (255, 255, 255))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) == 1:
                    out = font.render(self.name, True, (0, 0, 0))
                    screen.blit(out, (int(nx - name_surf.get_width() // 2 + dx),
                                     int(ny - sh // 2 - 22 + dy)))
        screen.blit(name_surf, (int(nx - name_surf.get_width() // 2),
                                int(ny - sh // 2 - 22)))

        # 气泡
        self._render_bubble(screen, nx, ny - sh // 2 - 30)

    def _render_procedural(self, screen, nx, ny, body_w, body_h):
        """回退：程序绘制 NPC（Kenney 精灵缺失时用）"""
        head_r = body_w // 2 - 2
        head_x = int(nx)
        head_y = int(ny - body_h // 2 - 2)
        head_rr = int(head_r)
        self._draw_hair(screen, head_x, head_y, head_rr, behind=True)
        pygame.draw.rect(screen, self._outfit["skin"],
                        (head_x - 3, head_y + head_rr - 2, 6, 4))
        pygame.draw.circle(screen, self._outfit["skin"], (head_x, head_y), head_rr)
        pygame.draw.circle(screen, (max(0, self._outfit["skin"][0] - 40),
                                    max(0, self._outfit["skin"][1] - 40),
                                    max(0, self._outfit["skin"][2] - 40)),
                          (head_x, head_y), head_rr, 1)
        self._draw_hair(screen, head_x, head_y, head_rr, behind=False)
        eye_x_off = 3 * self.facing
        pygame.draw.circle(screen, (255, 255, 255),
                           (head_x + eye_x_off - 3, head_y - 1), 2)
        pygame.draw.circle(screen, (255, 255, 255),
                           (head_x + eye_x_off + 3, head_y - 1), 2)
        pygame.draw.circle(screen, (30, 30, 30),
                           (head_x + eye_x_off - 3 + self.facing, head_y - 1), 1)
        pygame.draw.circle(screen, (30, 30, 30),
                           (head_x + eye_x_off + 3 + self.facing, head_y - 1), 1)
        pygame.draw.line(screen, (160, 80, 80),
                         (head_x - 3, head_y + 5),
                         (head_x + 3, head_y + 5), 1)

        body_top = head_y + head_rr - 2
        body_x = int(nx - body_w // 2)
        shirt_h = body_h // 2 + 2
        pygame.draw.rect(screen, self._outfit["shirt"],
                         (body_x, body_top, body_w, shirt_h), border_radius=5)
        pygame.draw.rect(screen, (max(0, self._outfit["shirt"][0] - 40),
                                    max(0, self._outfit["shirt"][1] - 40),
                                    max(0, self._outfit["shirt"][2] - 40)),
                         (body_x, body_top, body_w, shirt_h), 1, border_radius=5)
        pygame.draw.polygon(screen, (max(0, self._outfit["shirt"][0] - 50),
                                        max(0, self._outfit["shirt"][1] - 50),
                                        max(0, self._outfit["shirt"][2] - 50)),
                           [(head_x, body_top), (head_x - 4, body_top + 6), (head_x + 4, body_top + 6)])
        pygame.draw.rect(screen, (max(0, self._outfit["shirt"][0] - 80),
                                    max(0, self._outfit["shirt"][1] - 80),
                                    max(0, self._outfit["shirt"][2] - 80)),
                         (body_x, body_top + shirt_h, body_w, 3))
        pants_h = body_h - shirt_h + 2
        pants_top = body_top + shirt_h
        pygame.draw.rect(screen, self._outfit["pants"],
                         (body_x, pants_top, body_w, pants_h), border_radius=3)
        pygame.draw.line(screen, (max(0, self._outfit["pants"][0] - 30),
                                   max(0, self._outfit["pants"][1] - 30),
                                   max(0, self._outfit["pants"][2] - 30)),
                         (nx, pants_top), (nx, pants_top + pants_h - 4), 1)
        pygame.draw.rect(screen, (40, 25, 15),
                         (body_x + 3, body_h - 6, 8, 4))
        pygame.draw.rect(screen, (40, 25, 15),
                         (body_x + body_w - 11, body_h - 6, 8, 4))


    def _draw_hair(self, screen, hx, hy, hr, behind: bool):
        """画头发"""
        col = self._outfit["hair"]
        col_dark = (max(0, col[0] - 40), max(0, col[1] - 40), max(0, col[2] - 40))
        if self._hair_style == 0:
            # 短发
            if behind:
                pygame.draw.circle(screen, col, (hx, hy - 1), int(hr * 1.05))
            else:
                # 前面刘海
                pts = [
                    (hx - hr, hy),
                    (hx - hr + 1, hy - hr - 2),
                    (hx, hy - hr - 4),
                    (hx + hr - 1, hy - hr - 2),
                    (hx + hr, hy),
                ]
                pygame.draw.polygon(screen, col, pts)
                pygame.draw.polygon(screen, col_dark, pts, 1)
        elif self._hair_style == 1:
            # 圆胖头（覆盖整个头）
            pygame.draw.circle(screen, col, (hx, hy - 2), int(hr * 1.1))
            pygame.draw.circle(screen, col_dark, (hx, hy - 2), int(hr * 1.1), 1)
        else:
            # 长发
            if behind:
                pts = [
                    (hx - hr - 1, hy + 4),
                    (hx - hr, hy - 2),
                    (hx - hr + 1, hy - hr),
                    (hx, hy - hr - 4),
                    (hx + hr - 1, hy - hr),
                    (hx + hr, hy - 2),
                    (hx + hr + 1, hy + 4),
                    (hx + hr + 2, hy + hr + 4),
                    (hx + hr, hy + hr),
                    (hx - hr, hy + hr),
                    (hx - hr - 1, hy + hr + 4),
                ]
                pygame.draw.polygon(screen, col, pts)
            else:
                # 刘海
                pts = [
                    (hx - hr, hy),
                    (hx - hr + 1, hy - hr),
                    (hx, hy - hr - 2),
                    (hx + hr - 1, hy - hr),
                    (hx + hr, hy),
                ]
                pygame.draw.polygon(screen, col, pts)

    def _render_bubble(self, screen, cx, ty):
        text = self.get_bubble_text()
        font = get_font(13)
        max_w = 240
        lines = self._wrap_text(text, font, max_w)
        lh = font.get_height() + 2
        bw = max(font.size(l)[0] for l in lines) + 24
        bh = len(lines) * lh + 18
        bx = int(cx - bw // 2)
        by = int(ty - bh - 6)

        bg_col = (60, 130, 80, 240) if self.completed else (30, 35, 60, 240)
        border_col = (130, 220, 150) if self.completed else (90, 110, 160)
        bubble = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(bubble, bg_col, bubble.get_rect(), border_radius=10)
        pygame.draw.rect(bubble, border_col, bubble.get_rect(), 2, border_radius=10)
        pygame.draw.polygon(bubble, bg_col, [(bw // 2 - 6, bh), (bw // 2 + 6, bh), (bw // 2, bh + 8)])
        pygame.draw.polygon(bubble, border_col,
                            [(bw // 2 - 6, bh), (bw // 2, bh + 8), (bw // 2 + 6, bh)], 2)
        screen.blit(bubble, (bx, by))
        for i, line in enumerate(lines):
            surf = font.render(line, True, (240, 240, 250))
            screen.blit(surf, (bx + 12, by + 9 + i * lh))

    def _wrap_text(self, text, font, max_w):
        lines = []
        cur = ""
        for ch in text:
            if font.size(cur + ch)[0] > max_w and cur:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        if cur:
            lines.append(cur)
        return lines or [text]
