"""游戏失败场景"""
import pygame
from src.scene.scene import Scene
from src.ui.button import Button
from src.core.text import get_font, draw_text
from src.theme import COLOR_DANGER, COLOR_TEXT_PRIMARY


class GameOverScene(Scene):
    def on_enter(self, level_index: int = 0, **kw):
        self.level_index = level_index
        cx = 640
        self.buttons = [
            Button(pygame.Rect(cx - 280, 400, 260, 54), "↻ 再试一次",
                   callback=lambda: self.replace_all(self.app.scenes["playing"], level_index=level_index),
                   normal_color=(70, 130, 200), hover_color=(100, 170, 240)),
            Button(pygame.Rect(cx + 20, 400, 260, 54), "☰ 关卡选择",
                   callback=lambda: self.replace_all(self.app.scenes["level_select"]),
                   normal_color=(100, 100, 130), hover_color=(130, 130, 160)),
        ]
        self._alpha = 255

    def on_exit(self):
        pass

    def update(self, dt, events):
        for e in events:
            if e.type == pygame.QUIT:
                self.app.running = False
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.replace_all(self.app.scenes["playing"], level_index=self.level_index)
                elif e.key == pygame.K_ESCAPE:
                    self.replace_all(self.app.scenes["level_select"])
            for btn in self.buttons:
                btn.handle_event(e)
        self._alpha = max(0, self._alpha - 300 * dt)
        mouse = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(dt, mouse)

    def draw(self, screen):
        # 背景：深红灰（更压抑感）
        for y in range(720):
            t = y / 720
            if t < 0.5:
                t2 = t / 0.5
                r = int(30 + 25 * t2)
                g = int(15 + 15 * t2)
                b = int(25 + 20 * t2)
            else:
                t2 = (t - 0.5) / 0.5
                r = int(55 - 20 * t2)
                g = int(30 - 10 * t2)
                b = int(45 - 15 * t2)
            pygame.draw.line(screen, (r, g, b), (0, y), (1280, y))
        # 灰色覆盖
        ov = pygame.Surface((1280, 720))
        ov.fill((10, 5, 10))
        ov.set_alpha(80)
        screen.blit(ov, (0, 0))
        # 红色光晕（中心）
        for r in range(300, 0, -10):
            t = 1 - r / 300
            alpha = int(30 * t * t)
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (180, 50, 50, alpha), (r, r), r)
            screen.blit(s, (640 - r, 200 - r), special_flags=pygame.BLEND_RGBA_ADD)
        # 破碎心
        cx, cy = 640, 200
        # 心形阴影
        for ox in [-3, 3]:
            for oy in [-3, 3]:
                pygame.draw.circle(screen, (80, 20, 30), (cx - 8 + ox, cy - 4 + oy), 16)
                pygame.draw.circle(screen, (80, 20, 30), (cx + 8 + ox, cy - 4 + oy), 16)
                pts = [(cx - 16 + ox, cy + oy), (cx + ox, cy + 18 + oy), (cx + 16 + ox, cy + oy)]
                pygame.draw.polygon(screen, (80, 20, 30), pts)
        # 心形主体
        pygame.draw.circle(screen, (200, 60, 70), (cx - 8, cy - 4), 16)
        pygame.draw.circle(screen, (200, 60, 70), (cx + 8, cy - 4), 16)
        pts = [(cx - 16, cy), (cx, cy + 18), (cx + 16, cy)]
        pygame.draw.polygon(screen, (200, 60, 70), pts)
        # 心形高光
        pygame.draw.circle(screen, (255, 180, 180), (cx - 10, cy - 7), 4)
        pygame.draw.circle(screen, (255, 200, 200), (cx - 12, cy - 8), 2)
        # 破碎裂纹
        pygame.draw.line(screen, (80, 10, 20), (cx, cy - 8), (cx - 6, cy + 6), 2)
        pygame.draw.line(screen, (80, 10, 20), (cx, cy - 8), (cx + 7, cy + 8), 2)
        pygame.draw.line(screen, (80, 10, 20), (cx, cy - 8), (cx + 2, cy + 16), 2)
        # 标题 - 多层描边
        title = "失败了"
        title_font = get_font(64, bold=True)
        # 阴影
        for dx in (-3, 0, 3):
            for dy in (-3, 0, 3):
                if dx * dx + dy * dy <= 9:
                    out = title_font.render(title, True, (30, 10, 10))
                    screen.blit(out, (640 - out.get_width() // 2 + dx, 260 + dy))
        ts = title_font.render(title, True, COLOR_DANGER)
        screen.blit(ts, (640 - ts.get_width() // 2, 260))
        # 装饰条
        pygame.draw.line(screen, (200, 60, 70, 180), (440, 340), (840, 340), 2)
        pygame.draw.circle(screen, (200, 60, 70), (440, 340), 4)
        pygame.draw.circle(screen, (200, 60, 70), (840, 340), 4)
        # 鼓励 - 带阴影
        msg1 = get_font(22).render("别灰心！每一次失败都是学习的机会。", True, COLOR_TEXT_PRIMARY)
        msg1_shadow = get_font(22).render("别灰心！每一次失败都是学习的机会。", True, (0, 0, 0))
        screen.blit(msg1_shadow, (640 - msg1.get_width() // 2 + 2, 372))
        screen.blit(msg1, (640 - msg1.get_width() // 2, 370))
        msg2 = get_font(22, bold=True).render("再试一次，你可以的！", True, (255, 200, 100))
        msg2_shadow = get_font(22, bold=True).render("再试一次，你可以的！", True, (0, 0, 0))
        screen.blit(msg2_shadow, (640 - msg2.get_width() // 2 + 2, 412))
        screen.blit(msg2, (640 - msg2.get_width() // 2, 410))
        # 按钮
        for btn in self.buttons:
            btn.render(screen)
        if self._alpha > 0:
            ov = pygame.Surface((1280, 720))
            ov.fill((0, 0, 0))
            ov.set_alpha(int(self._alpha))
            screen.blit(ov, (0, 0))
