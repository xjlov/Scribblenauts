"""主菜单场景"""
import math
import random
import pygame
from src.scene.scene import Scene
from src.ui.button import Button
from src.gfx.draw import gradient_vertical
from src.core.text import render_text, get_font
from src.theme import COLOR_PRIMARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_ACCENT


class MenuScene(Scene):
    def on_enter(self, **kw):
        w2 = 640
        self.buttons = [
            Button(pygame.Rect(w2 - 140, 380, 280, 56),
                   "▶ 继续游戏", callback=self._on_continue,
                   normal_color=(50, 130, 75), hover_color=(80, 180, 110)),
            Button(pygame.Rect(w2 - 140, 450, 280, 56),
                   "✦ 新游戏", callback=self._on_new_game,
                   normal_color=(70, 130, 200), hover_color=(110, 170, 240)),
            Button(pygame.Rect(w2 - 140, 520, 280, 56),
                   "✕ 退出", callback=self._on_quit,
                   normal_color=(180, 60, 60), hover_color=(220, 90, 90)),
        ]
        self._t = 0.0
        self._stars = [(random.randint(0, 1280), random.randint(0, 250),
                        random.uniform(0.5, 1.5), random.uniform(0, 6.28)) for _ in range(60)]
        self._clouds = [
            {"x": random.randint(0, 1280), "y": random.randint(30, 250),
             "w": random.randint(60, 140), "speed": random.uniform(8, 25)}
            for _ in range(7)
        ]
        # 背景漂浮元素（羽毛/气球/星）
        self._bg_floaters = []
        for _ in range(8):
            self._bg_floaters.append({
                "x": random.randint(0, 1280),
                "y": random.randint(300, 650),
                "type": random.choice(["leaf", "balloon", "star"]),
                "speed": random.uniform(15, 35),
                "size": random.uniform(0.8, 1.4),
                "phase": random.uniform(0, 6.28),
            })
        self._alpha = 255

    def _on_continue(self):
        if self.app.save_manager.unlocked > 1:
            self.replace_all(self.app.scenes["level_select"])
        else:
            self._on_new_game()

    def _on_new_game(self):
        self.app.save_manager.reset(0)
        self.replace_all(self.app.scenes["level_select"])

    def _on_quit(self):
        self.app.running = False

    def on_exit(self):
        pass

    def update(self, dt, events):
        for e in events:
            if e.type == pygame.QUIT:
                self.app.running = False
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                self._on_new_game()
            for btn in self.buttons:
                btn.handle_event(e)
        self._alpha = max(0, self._alpha - 400 * dt)
        self._t += dt
        mouse = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(dt, mouse)
        # 云移动
        for c in self._clouds:
            c["x"] += c["speed"] * dt
            if c["x"] > 1340:
                c["x"] = -c["w"]
                c["y"] = random.randint(30, 250)
        # 背景漂浮物移动
        for f in self._bg_floaters:
            f["x"] += f["speed"] * dt
            if f["x"] > 1340:
                f["x"] = -50
                f["y"] = random.randint(300, 650)
        # 继续按钮可用性
        has_save = self.app.save_manager.unlocked > 1
        self.buttons[0].enabled = has_save

    def draw(self, screen: pygame.Surface):
        # 渐变天空（更丰富的渐变：紫蓝→粉橙）
        for y in range(720):
            t = y / 720
            # 顶部（深紫蓝）→ 中部（粉）→ 底部（暖黄）
            if t < 0.5:
                t2 = t / 0.5
                r = int(60 + (255 - 60) * t2)
                g = int(80 + (180 - 80) * t2)
                b = int(160 + (200 - 160) * t2)
            else:
                t2 = (t - 0.5) / 0.5
                r = int(255 + (255 - 255) * t2)
                g = int(180 + (220 - 180) * t2)
                b = int(200 + (180 - 200) * t2)
            pygame.draw.line(screen, (r, g, b), (0, y), (1280, y))
        # 远山（紫色调，添加云雾感）
        for i, (col, y, h, points) in enumerate([
            ((120, 100, 160), 430, 120, 8),
            ((90, 80, 140), 510, 100, 10),
            ((70, 60, 120), 580, 80, 12),
            ((50, 50, 100), 640, 80, 14),
        ]):
            import random as _r
            rng = _r.Random(i + 100)
            pts = [(0, 720)]
            seg_w = 1280 // points
            for j in range(points + 1):
                x = j * seg_w
                h2 = int(h * (0.5 + rng.random() * 0.6))
                pts.append((x, y - h2))
            pts.append((1280, 720))
            pygame.draw.polygon(screen, col, pts)
        # 太阳光晕
        sun_x, sun_y = 950, 200
        for r in range(80, 0, -5):
            alpha = int(60 * (r / 80) ** 2)
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 230, 180, alpha), (r, r), r)
            screen.blit(s, (sun_x - r, sun_y - r), special_flags=pygame.BLEND_RGBA_ADD)
        pygame.draw.circle(screen, (255, 245, 220), (sun_x, sun_y), 35)
        pygame.draw.circle(screen, (255, 255, 240), (sun_x - 8, sun_y - 8), 12)
        # 云（带阴影）
        for c in self._clouds:
            self._draw_cloud(screen, int(c["x"]), c["y"], c["w"])
        # 星星点
        for sx, sy, br, ph in self._stars:
            a = int(80 + 80 * math.sin(self._t * 2 + ph))
            s = pygame.Surface((int(br * 2 + 4), int(br * 2 + 4)), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 220, a), (s.get_width() // 2, s.get_height() // 2), max(1, int(br)))
            # 十字光芒
            if br > 1.2:
                pygame.draw.line(s, (255, 255, 220, a // 2), (0, s.get_height() // 2), (s.get_width(), s.get_height() // 2), 1)
                pygame.draw.line(s, (255, 255, 220, a // 2), (s.get_width() // 2, 0), (s.get_width() // 2, s.get_height()), 1)
            screen.blit(s, (sx - s.get_width() // 2, sy - s.get_height() // 2))
        # 背景漂浮元素
        for f in self._bg_floaters:
            sway = math.sin(f["phase"] + self._t) * 3
            x, y = int(f["x"]), int(f["y"] + sway)
            sz = f["size"]
            if f["type"] == "leaf":
                pts = [(x, y), (x + int(12 * sz), y - int(3 * sz)), (x + int(10 * sz), y + int(3 * sz))]
                pygame.draw.polygon(screen, (110, 180, 70), pts)
                pygame.draw.line(screen, (60, 100, 40), (x, y), (x + int(10 * sz), y), 1)
            elif f["type"] == "balloon":
                pygame.draw.circle(screen, (255, 130, 130), (x, y), int(8 * sz))
                pygame.draw.circle(screen, (180, 50, 50), (x, y), int(8 * sz), 1)
                pygame.draw.line(screen, (60, 60, 60), (x - 3, y + 8), (x, y + 16), 1)
                pygame.draw.line(screen, (60, 60, 60), (x + 3, y + 8), (x, y + 16), 1)
            elif f["type"] == "star":
                pts = []
                for i in range(10):
                    ang = -math.pi / 2 + i * math.pi / 5
                    r = 4 * sz if i % 2 == 0 else 2 * sz
                    pts.append((x + math.cos(ang) * r, y + math.sin(ang) * r))
                pygame.draw.polygon(screen, (255, 220, 100), pts)
        # 标题（浮动 + 发光）
        title_y = 130 + int(math.sin(self._t * 1.5) * 6)
        title_font = get_font(72, bold=True)
        title_text = "Scribblenauts Mini"
        # 大字阴影
        shadow_font = get_font(72, bold=True)
        for dx in (-4, -3, -2, 0, 2, 3, 4):
            for dy in (-4, -3, -2, 0, 2, 3, 4):
                if dx * dx + dy * dy <= 16 and dx * dx + dy * dy > 4:
                    out = shadow_font.render(title_text, True, (40, 20, 60))
                    screen.blit(out, (640 - out.get_width() // 2 + dx, title_y + dy))
        # 主标题描边
        for dx in (-3, 0, 3):
            for dy in (-3, 0, 3):
                if dx * dx + dy * dy <= 9:
                    out = title_font.render(title_text, True, (60, 30, 80))
                    screen.blit(out, (640 - out.get_width() // 2 + dx, title_y + dy))
        # 渐变标题（金黄→橙红）
        grad = pygame.Surface((title_font.size(title_text)[0], title_font.size(title_text)[1]), pygame.SRCALPHA)
        for y in range(title_font.size(title_text)[1]):
            t = y / title_font.size(title_text)[1]
            r = int(255 * (1 - t * 0.3))
            g = int(180 + (220 - 180) * t)
            b = int(50 + (60 - 50) * t)
            pygame.draw.line(grad, (r, g, b), (0, y), (title_font.size(title_text)[0], y))
        grad.set_colorkey((0, 0, 0))
        title_color = title_font.render(title_text, True, (255, 255, 255))
        title_color.set_colorkey((0, 0, 0))
        grad_mask = pygame.mask.from_surface(title_color)
        title_final = grad_mask.to_surface(setcolor=(0, 0, 0, 0), unsetcolor=(0, 0, 0, 0))
        title_final.blit(grad, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        # 直接渲染（避免 mask 复杂性）
        title = title_font.render(title_text, True, COLOR_PRIMARY)
        screen.blit(title, (640 - title.get_width() // 2, title_y))
        # 高光（叠加）
        hl_title = title_font.render(title_text, True, (255, 240, 200))
        hl_title.set_alpha(80)
        screen.blit(hl_title, (640 - hl_title.get_width() // 2, title_y - 2))
        # 副标题（带光晕）
        sub = get_font(28).render("Write Anything. Solve Everything.", True, COLOR_TEXT_PRIMARY)
        # 副标题阴影
        sub_shadow = get_font(28).render("Write Anything. Solve Everything.", True, (0, 0, 0, 120))
        screen.blit(sub_shadow, (640 - sub_shadow.get_width() // 2 + 2, 232))
        screen.blit(sub, (640 - sub.get_width() // 2, 230))
        sub2 = get_font(18).render("Type English words to summon objects and help NPCs!", True, (220, 225, 240))
        screen.blit(sub2, (640 - sub2.get_width() // 2, 275))
        # 装饰条
        pygame.draw.line(screen, (255, 220, 100, 180), (440, 320), (840, 320), 2)
        pygame.draw.circle(screen, (255, 220, 100), (440, 320), 4)
        pygame.draw.circle(screen, (255, 220, 100), (840, 320), 4)
        # 按钮
        for btn in self.buttons:
            btn.render(screen)
        # 提示
        hint = get_font(14).render("A Children's Puzzle Adventure", True, (200, 210, 230))
        screen.blit(hint, (640 - hint.get_width() // 2, 690))
        # 底部装饰线
        pygame.draw.line(screen, (100, 120, 180, 100), (0, 705), (1280, 705), 1)
        # 淡入
        if self._alpha > 0:
            overlay = pygame.Surface((1280, 720))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(int(self._alpha))
            screen.blit(overlay, (0, 0))

    def _draw_cloud(self, screen, x, y, w):
        # 简单的云（多个圆 + 阴影）
        h = w // 3
        # 阴影
        pygame.draw.ellipse(screen, (180, 180, 210, 100), (x + 3, y + 3, w, h))
        # 主体（多圆叠加）
        pygame.draw.ellipse(screen, (255, 255, 255, 240), (x, y, w, h))
        pygame.draw.ellipse(screen, (255, 255, 255, 240), (x + w * 0.2, y - h * 0.3, w * 0.5, h * 0.8))
        pygame.draw.ellipse(screen, (255, 255, 255, 240), (x + w * 0.5, y - h * 0.2, w * 0.4, h * 0.7))
        pygame.draw.ellipse(screen, (220, 230, 250), (x, y, w, h), 1)
        # 高光
        pygame.draw.ellipse(screen, (255, 255, 255, 180), (x + w * 0.25, y - h * 0.2, w * 0.3, h * 0.4))
