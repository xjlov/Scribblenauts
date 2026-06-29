"""通关场景"""
import math
import random
import pygame
from src.scene.scene import Scene
from src.ui.button import Button
from src.core.text import get_font, draw_text
from src.theme import COLOR_PRIMARY, COLOR_SUCCESS, COLOR_TEXT_PRIMARY, COLOR_BG_DARK, COLOR_STAR_GOLD, COLOR_STAR_GRAY


class LevelCompleteScene(Scene):
    def on_enter(self, level_index: int = 0, stars: int = 1, **kw):
        self.level_index = level_index
        self.stars = stars
        self._star_t = 0.0
        self._shown_stars = 0
        self._fw_t = 0.0
        self._fw_pos = [(random.randint(150, 1130), random.randint(100, 400)) for _ in range(6)]
        lv = self.app.level_manager.get(level_index)
        self.level_name = lv["name"] if lv else f"Level {level_index + 1}"
        is_last = level_index >= self.app.level_manager.count() - 1
        cx = 640
        self.buttons = [
            Button(pygame.Rect(cx - 280, 480, 260, 54),
                   "下一关" if not is_last else "通关！",
                   callback=lambda: self._next_or_menu(is_last),
                   normal_color=(50, 140, 70), hover_color=(80, 190, 110)),
            Button(pygame.Rect(cx + 20, 480, 260, 54),
                   "关卡选择",
                   callback=lambda: self.replace_all(self.app.scenes["level_select"]),
                   normal_color=(70, 70, 100), hover_color=(100, 100, 140)),
        ]
        self._alpha = 255

    def _next_or_menu(self, is_last):
        if is_last:
            self.replace_all(self.app.scenes["menu"])
        else:
            self.replace_all(self.app.scenes["playing"], level_index=self.level_index + 1)

    def on_exit(self):
        self.app.particles.clear()

    def update(self, dt, events):
        for e in events:
            if e.type == pygame.QUIT:
                self.app.running = False
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._next_or_menu(self.level_index >= self.app.level_manager.count() - 1)
            for btn in self.buttons:
                btn.handle_event(e)
        self._alpha = max(0, self._alpha - 300 * dt)
        self._star_t += dt
        self._fw_t += dt
        self._shown_stars = min(self.stars, int(self._star_t / 0.4) + 1)
        if self._fw_t > 0.5 and self._fw_pos:
            px, py = random.choice(self._fw_pos)
            self.app.particles.emit(px, py, 12, "confetti")
            self.app.particles.emit(px, py, 6, "spark")
            self._fw_t = 0
        mouse = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(dt, mouse)
        self.app.particles.update(dt)

    def draw(self, screen):
        # 背景：深色（更丰富的渐变）
        for y in range(720):
            t = y / 720
            if t < 0.5:
                t2 = t / 0.5
                r = int(20 + 30 * t2)
                g = int(25 + 25 * t2)
                b = int(55 + 35 * t2)
            else:
                t2 = (t - 0.5) / 0.5
                r = int(50 + 50 * t2)
                g = int(50 + 30 * t2)
                b = int(90 + 30 * t2)
            pygame.draw.line(screen, (r, g, b), (0, y), (1280, y))
        # 光晕背景（中心放射）
        cx_screen = 640
        cy_screen = 300
        for r in range(400, 0, -10):
            t = 1 - r / 400
            alpha = int(40 * t * t)
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 200, 80, alpha), (r, r), r)
            screen.blit(s, (cx_screen - r, cy_screen - r), special_flags=pygame.BLEND_RGBA_ADD)
        # 闪亮星星背景
        for i in range(60):
            sx = (i * 137 + 50) % 1280
            sy = (i * 89 + 30) % 720
            br = int(80 + 80 * math.sin(pygame.time.get_ticks() * 0.002 + i))
            s = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 220, br), (4, 4), 2)
            # 十字光芒
            if i % 3 == 0:
                pygame.draw.line(s, (255, 255, 220, br // 2), (0, 4), (8, 4), 1)
                pygame.draw.line(s, (255, 255, 220, br // 2), (4, 0), (4, 8), 1)
            screen.blit(s, (sx, sy))
        # 标题 - 喜庆
        title = "通关！"
        title_font = get_font(80, bold=True)
        # 多层描边
        for dx in (-4, -2, 0, 2, 4):
            for dy in (-4, -2, 0, 2, 4):
                if dx * dx + dy * dy <= 16 and dx * dx + dy * dy > 2:
                    out = title_font.render(title, True, (60, 30, 80))
                    screen.blit(out, (640 - out.get_width() // 2 + dx, 80 + dy))
        ts = title_font.render(title, True, (255, 220, 100))
        screen.blit(ts, (640 - ts.get_width() // 2, 80))
        # 标题发光
        glow_t = title_font.render(title, True, (255, 240, 200))
        glow_t.set_alpha(120)
        screen.blit(glow_t, (640 - glow_t.get_width() // 2, 78))
        # 装饰线条
        pygame.draw.line(screen, (255, 220, 100, 200), (380, 170), (900, 170), 2)
        pygame.draw.circle(screen, (255, 220, 100), (380, 170), 5)
        pygame.draw.circle(screen, (255, 220, 100), (900, 170), 5)
        # 关卡名
        name_surf = get_font(30, bold=True).render(self.level_name, True, (240, 240, 250))
        # 阴影
        name_shadow = get_font(30, bold=True).render(self.level_name, True, (0, 0, 0))
        screen.blit(name_shadow, (640 - name_surf.get_width() // 2 + 2, 192))
        screen.blit(name_surf, (640 - name_surf.get_width() // 2, 190))
        # 星级 - 大而醒目
        star_y = 310
        for i in range(3):
            sx = 640 - 110 + i * 110
            col = COLOR_STAR_GOLD if i < self._shown_stars else COLOR_STAR_GRAY
            # 星星背景光圈
            if i < self._shown_stars:
                glow = pygame.Surface((80, 80), pygame.SRCALPHA)
                for r in range(40, 0, -3):
                    a = int(50 * (r / 40) ** 2 * (0.6 + 0.4 * math.sin(pygame.time.get_ticks() * 0.005 + i)))
                    pygame.draw.circle(glow, (255, 220, 80, a), (40, 40), r)
                screen.blit(glow, (sx - 40, star_y - 40), special_flags=pygame.BLEND_RGBA_ADD)
            self._draw_star(screen, sx, star_y, 30, col, animated=i < self._shown_stars)
        # 鼓励
        msgs = {3: "完美！全三星！", 2: "很棒！", 1: "完成！"}
        msg = msgs.get(self.stars, "完成！")
        msg_col = (255, 220, 100) if self.stars == 3 else ((180, 230, 130) if self.stars == 2 else COLOR_PRIMARY)
        # 文字发光
        msg_surf = get_font(28, bold=True).render(msg, True, msg_col)
        msg_shadow = get_font(28, bold=True).render(msg, True, (0, 0, 0))
        screen.blit(msg_shadow, (640 - msg_surf.get_width() // 2 + 2, 412))
        screen.blit(msg_surf, (640 - msg_surf.get_width() // 2, 410))
        # 粒子
        self.app.particles.render(screen)
        # 按钮
        for btn in self.buttons:
            btn.render(screen)
        # 底部装饰
        pygame.draw.line(screen, (255, 220, 100, 120), (400, 560), (880, 560), 1)
        # 淡入
        if self._alpha > 0:
            ov = pygame.Surface((1280, 720))
            ov.fill((0, 0, 0))
            ov.set_alpha(int(self._alpha))
            screen.blit(ov, (0, 0))

    def _draw_star(self, screen, cx, cy, r, color, animated=False):
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r // 2
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        scale = 1.0
        rot = 0.0
        if animated:
            scale = 1.0 + math.sin(pygame.time.get_ticks() * 0.005 + cx) * 0.08
            rot = math.sin(pygame.time.get_ticks() * 0.003 + cx) * 5
        # 描边暗
        s = pygame.Surface((int(r * 2.8), int(r * 2.8)), pygame.SRCALPHA)
        sc_pts = []
        for p in pts:
            sc_pts.append((p[0] - cx + s.get_width() // 2, p[1] - cy + s.get_height() // 2))
        pygame.draw.polygon(s, (180, 120, 20), sc_pts)
        pygame.draw.polygon(s, color, [(p[0] - 1, p[1] - 1) for p in sc_pts])
        if rot != 0:
            s = pygame.transform.rotate(s, rot)
        if scale != 1.0:
            s = pygame.transform.rotozoom(s, 0, scale)
        screen.blit(s, (cx - s.get_width() // 2, cy - s.get_height() // 2))
        # 高光
        if animated:
            hi = pygame.Surface((int(r * 1.5), int(r * 1.5)), pygame.SRCALPHA)
            pygame.draw.circle(hi, (255, 250, 220), (hi.get_width() // 2, hi.get_height() // 2), r // 2)
            hi.set_alpha(120)
            screen.blit(hi, (cx - hi.get_width() // 2 - r // 4, cy - hi.get_height() // 2 - r // 4))
