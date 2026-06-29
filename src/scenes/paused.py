"""暂停场景（推入式）—— 模糊背景 + 弹出面板"""
import pygame
from src.scene.scene import Scene
from src.ui.button import Button
from src.core.text import get_font, draw_text
from src.theme import COLOR_TEXT_PRIMARY, COLOR_PRIMARY


class PausedScene(Scene):
    def on_enter(self, **kw):
        bw = 320
        cx = 640
        self.buttons = [
            Button(pygame.Rect(cx - bw // 2, 240, bw, 52), "继续", self._resume,
                   normal_color=(50, 140, 70), hover_color=(80, 190, 110)),
            Button(pygame.Rect(cx - bw // 2, 305, bw, 52), "重玩本关",
                   lambda: self.replace_all(self.app.scenes["playing"], level_index=self._level_index()),
                   normal_color=(70, 130, 200), hover_color=(100, 170, 240)),
            Button(pygame.Rect(cx - bw // 2, 370, bw, 52), "关卡选择",
                   lambda: self.replace_all(self.app.scenes["level_select"]),
                   normal_color=(100, 100, 130), hover_color=(130, 130, 160)),
            Button(pygame.Rect(cx - bw // 2, 435, bw, 52), "主菜单",
                   lambda: self.replace_all(self.app.scenes["menu"]),
                   normal_color=(180, 60, 60), hover_color=(220, 90, 90)),
        ]
        self._alpha = 0
        self._panel_anim = 0.0

    def _level_index(self):
        # 找到栈底的 playing scene
        for s in self.manager.stack()[:-1]:
            if hasattr(s, "level_index"):
                return s.level_index
        return 0

    def _resume(self):
        self.pop()

    def on_exit(self):
        pass

    def update(self, dt, events):
        for e in events:
            if e.type == pygame.QUIT:
                self.app.running = False
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_p):
                    self._resume()
                    return
            for btn in self.buttons:
                btn.handle_event(e)
        self._alpha = min(140, self._alpha + 350 * dt)
        self._panel_anim = min(1.0, self._panel_anim + dt * 4)
        mouse = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(dt, mouse)

    def draw(self, screen):
        # 已在 PlayingScene 的画面作为底（在 manager.draw 顺序里先画）
        # 先把屏幕快照，做模糊处理
        snap = screen.copy()
        # 模糊：缩小 → 放大（多次下采样实现模糊）
        small = pygame.transform.scale(snap, (320, 180))
        blurred = pygame.transform.scale(small, (1280, 720))
        screen.blit(blurred, (0, 0))
        # 半透明黑色覆盖
        ov = pygame.Surface((1280, 720))
        ov.fill((0, 0, 0))
        ov.set_alpha(self._alpha)
        screen.blit(ov, (0, 0))

        # 标题（先画，在面板外）
        from src.core.easing import ease_out_back
        title_alpha = int(255 * self._panel_anim)
        title_surf = get_font(48, bold=True).render("PAUSED", True, COLOR_PRIMARY)
        title_surf.set_alpha(title_alpha)
        # 描边
        for dx in (-2, 0, 2):
            for dy in (-2, 0, 2):
                if dx * dx + dy * dy <= 4:
                    out = get_font(48, bold=True).render("PAUSED", True, (30, 20, 50))
                    out.set_alpha(title_alpha)
                    screen.blit(out, (640 - out.get_width() // 2 + dx, 120 + dy))
        screen.blit(title_surf, (640 - title_surf.get_width() // 2, 120))

        # 面板（带弹出动画）
        scale = 0.7 + 0.3 * ease_out_back(self._panel_anim)
        pw, ph = 440, 360
        px, py = 640 - pw // 2, 200
        pan = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pygame.draw.rect(pan, (20, 22, 40, 235), pan.get_rect(), border_radius=16)
        pygame.draw.rect(pan, (90, 110, 160), pan.get_rect(), 2, border_radius=16)
        # 缩放（以中心为锚点）
        scaled = pygame.transform.rotozoom(pan, 0, scale)
        screen.blit(scaled, (px + (pw - scaled.get_width()) // 2,
                              py + (ph - scaled.get_height()) // 2))

        # 按钮
        for btn in self.buttons:
            btn.render(screen)
        # 提示
        hint = get_font(14).render("按 ESC 或点击继续 | 进度自动保存",
                                   True, (160, 170, 190))
        hint.set_alpha(title_alpha)
        screen.blit(hint, (640 - hint.get_width() // 2, 660))
