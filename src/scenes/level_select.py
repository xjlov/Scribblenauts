"""关卡选择场景"""
import math
import pygame
from src.scene.scene import Scene
from src.ui.button import Button
from src.ui.card import Card
from src.core.text import render_text, get_font
from src.theme import COLOR_BG_DARK, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY


class LevelSelectScene(Scene):
    def on_enter(self, **kw):
        self._alpha = 255
        self._cards: list[Card] = []
        self._back_btn = Button(
            pygame.Rect(40, 640, 120, 44), "返回",
            callback=lambda: self.replace_all(self.app.scenes["menu"]),
            normal_color=(70, 70, 100), hover_color=(100, 100, 140),
        )
        self._build_cards()

    def _build_cards(self):
        self._cards.clear()
        save = self.app.save_manager
        lm = self.app.level_manager
        cols = 4
        card_w, card_h = 240, 150
        gap = 20
        start_x = (1280 - cols * (card_w + gap) + gap) // 2
        start_y = 200
        for i in range(lm.count()):
            lv = lm.get(i)
            col, row = i % cols, i // cols
            rx = start_x + col * (card_w + gap)
            ry = start_y + row * (card_h + 30)
            rect = pygame.Rect(rx, ry, card_w, card_h)
            unlocked = i < save.unlocked
            stars = save.get_stars(lv["id"]) if unlocked else 0
            card = Card(rect, lv, i, stars=stars, locked=not unlocked,
                        on_click=self._on_level_click)
            self._cards.append(card)

    def _on_level_click(self, idx: int):
        self.replace_all(self.app.scenes["playing"], level_index=idx)

    def on_exit(self):
        pass

    def update(self, dt, events):
        for e in events:
            if e.type == pygame.QUIT:
                self.app.running = False
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    self.replace_all(self.app.scenes["menu"])
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if self.app.save_manager.unlocked >= 1:
                        self.replace_all(self.app.scenes["playing"], level_index=0)
            self._back_btn.handle_event(e)
            for card in self._cards:
                card.handle_event(e)
        self._alpha = max(0, self._alpha - 400 * dt)
        mouse = pygame.mouse.get_pos()
        self._back_btn.update(dt, mouse)
        for card in self._cards:
            card.update(dt, mouse)

    def draw(self, screen: pygame.Surface):
    # 渐变背景（更丰富的夜空风格）
        for y in range(720):
            t = y / 720
            r = int(15 + 30 * t)
            g = int(20 + 25 * t)
            b = int(45 + 50 * t)
            pygame.draw.line(screen, (r, g, b), (0, y), (1280, y))
        # 背景装饰星（随机闪烁）
        import random as _r
        rng = _r.Random(42)
        for _ in range(40):
            sx = rng.randint(0, 1280)
            sy = rng.randint(0, 200)
            phase = rng.uniform(0, 6.28)
            alpha = int(60 + 60 * math.sin(pygame.time.get_ticks() * 0.002 + phase))
            s = pygame.Surface((4, 4), pygame.SRCALPHA)
            pygame.draw.circle(s, (200, 220, 255, alpha), (2, 2), 1)
            screen.blit(s, (sx, sy))
        # 装饰顶条
        pygame.draw.rect(screen, (30, 35, 70, 200), (0, 0, 1280, 180))
        pygame.draw.line(screen, (100, 120, 180), (0, 180), (1280, 180), 2)
        # 装饰底光
        pygame.draw.rect(screen, (30, 35, 70, 200), (0, 690, 1280, 30))
        # 标题 - 带发光
        title_font = get_font(46, bold=True)
        title_text = "关卡选择"
        # 描边
        for dx in (-2, 0, 2):
            for dy in (-2, 0, 2):
                if dx * dx + dy * dy <= 4:
                    out = title_font.render(title_text, True, (20, 30, 60))
                    screen.blit(out, (640 - out.get_width() // 2 + dx, 40 + dy))
        title = title_font.render(title_text, True, (255, 240, 220))
        screen.blit(title, (640 - title.get_width() // 2, 40))
        # 副标题
        sub = get_font(17).render("完成关卡解锁更多！输入英文单词召唤物体解决问题",
                                  True, (200, 210, 230))
        screen.blit(sub, (640 - sub.get_width() // 2, 110))
        # 进度条（金色边框 + 内填充）
        save = self.app.save_manager
        total = self.app.level_manager.count()
        bar_w = 600
        bar_h = 16
        bar_x = (1280 - bar_w) // 2
        bar_y = 145
        pygame.draw.rect(screen, (40, 50, 80), (bar_x, bar_y, bar_w, bar_h), border_radius=8)
        # 进度填充
        ratio = save.unlocked / max(1, total)
        fill_w = int(bar_w * ratio)
        if fill_w > 0:
            # 渐变填充
            for x in range(fill_w):
                t = x / bar_w
                r = int(255 - t * 30)
                g = int(180 + t * 30)
                b = int(60 + t * 30)
                pygame.draw.line(screen, (r, g, b), (bar_x + x, bar_y),
                                (bar_x + x, bar_y + bar_h))
        pygame.draw.rect(screen, (255, 220, 100), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=8)
        # 进度文字（带阴影）
        prog_text = f"进度: {save.unlocked}/{total}  ★ 累计: {save.total_stars()}/{total * 3}"
        prog_shadow = get_font(14, bold=True).render(prog_text, True, (0, 0, 0))
        prog = get_font(14, bold=True).render(prog_text, True, (255, 240, 200))
        screen.blit(prog_shadow, (641 - prog.get_width() // 2, 166))
        screen.blit(prog, (640 - prog.get_width() // 2, 165))
        # 卡片
        for card in self._cards:
            card.render(screen)
        # 返回按钮（带阴影）
        self._back_btn.render(screen)
        # 提示
        hint_font = get_font(12)
        hint = hint_font.render("←  返回主菜单", True, (180, 190, 210))
        screen.blit(hint, (52, 690))
        # 淡入
        if self._alpha > 0:
            overlay = pygame.Surface((1280, 720))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(int(self._alpha))
            screen.blit(overlay, (0, 0))
