"""粒子系统 —— 纯程序绘制，无外部资源依赖"""
import random
import math
import pygame
from dataclasses import dataclass, field
from src.core.easing import clamp


# === 粒子预设 ===
PRESETS = {
    "spark": {
        "color": (255, 220, 120), "color_var": 30,
        "size": (3, 6), "size_var": 1,
        "vx": (-80, 80), "vy": (-180, -40), "gravity": 200,
        "life": (0.4, 0.9), "shape": "circle", "fade": True,
    },
    "fire": {
        "color": (255, 130, 30), "color_var": 50,
        "size": (4, 8), "vx": (-30, 30), "vy": (-150, -40), "gravity": -80,
        "life": (0.4, 0.9), "shape": "circle", "fade": True,
    },
    "water": {
        "color": (80, 160, 240), "color_var": 30,
        "size": (3, 6), "vx": (-100, 100), "vy": (-100, -20), "gravity": 400,
        "life": (0.3, 0.7), "shape": "circle", "fade": True,
    },
    "smoke": {
        "color": (180, 180, 180), "color_var": 30,
        "size": (6, 12), "vx": (-30, 30), "vy": (-50, -10), "gravity": -20,
        "life": (0.6, 1.2), "shape": "circle", "fade": True,
    },
    "leaf": {
        "color": (110, 180, 70), "color_var": 40,
        "size": (4, 7), "vx": (-40, 40), "vy": (10, 40), "gravity": 30,
        "life": (2.0, 3.5), "shape": "square", "fade": True, "rotate": True,
    },
    "snow": {
        "color": (240, 245, 255), "color_var": 10,
        "size": (2, 4), "vx": (-15, 15), "vy": (15, 30), "gravity": 5,
        "life": (2.5, 4.0), "shape": "circle", "fade": True,
    },
    "confetti": {
        "color": (255, 100, 200), "color_var": 255,
        "size": (4, 7), "vx": (-180, 180), "vy": (-220, -80), "gravity": 250,
        "life": (1.0, 2.0), "shape": "square", "fade": True, "rotate": True,
    },
    "star": {
        "color": (255, 230, 90), "color_var": 30,
        "size": (4, 7), "vx": (-60, 60), "vy": (-100, -30), "gravity": 60,
        "life": (0.5, 0.9), "shape": "star", "fade": True,
    },
    "heart": {
        "color": (230, 70, 90), "color_var": 20,
        "size": (5, 8), "vx": (-50, 50), "vy": (-90, -40), "gravity": 80,
        "life": (0.5, 0.9), "shape": "heart", "fade": True,
    },
    "magic": {
        "color": (200, 150, 255), "color_var": 50,
        "size": (3, 5), "vx": (-60, 60), "vy": (-120, -40), "gravity": 30,
        "life": (0.5, 1.0), "shape": "star", "fade": True, "rotate": True,
    },
    "trail": {
        "color": (255, 240, 180), "color_var": 30,
        "size": (2, 4), "vx": (-20, 20), "vy": (-30, -10), "gravity": 60,
        "life": (0.15, 0.35), "shape": "circle", "fade": True,
    },
    "dust": {
        "color": (200, 190, 160), "color_var": 20,
        "size": (3, 5), "vx": (-15, 15), "vy": (-20, -5), "gravity": 40,
        "life": (0.2, 0.5), "shape": "circle", "fade": True,
    },
}


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: tuple
    size: float
    shape: str
    gravity: float
    rotate: bool = False
    angle: float = 0.0
    angle_speed: float = 0.0
    fade: bool = True


class ParticleManager:
    """集中管理所有粒子，无 sprite 依赖"""
    def __init__(self, max_particles: int = 500):
        self.particles: list[Particle] = []
        self.max = max_particles

    def emit(self, x: float, y: float, count: int, preset: str = "spark"):
        cfg = PRESETS.get(preset, PRESETS["spark"])
        for _ in range(count):
            if len(self.particles) >= self.max:
                break
            color = list(cfg["color"])
            if cfg.get("color_var", 0) > 0:
                for i in range(3):
                    color[i] = clamp(color[i] + random.randint(-cfg["color_var"], cfg["color_var"]), 0, 255)
            color = tuple(color)
            size_lo, size_hi = cfg["size"]
            life_lo, life_hi = cfg["life"]
            vx_lo, vx_hi = cfg["vx"]
            vy_lo, vy_hi = cfg["vy"]
            rotate = cfg.get("rotate", False)
            self.particles.append(Particle(
                x=x + random.uniform(-4, 4),
                y=y + random.uniform(-4, 4),
                vx=random.uniform(vx_lo, vx_hi),
                vy=random.uniform(vy_lo, vy_hi),
                life=random.uniform(life_lo, life_hi),
                max_life=random.uniform(life_lo, life_hi),
                color=color,
                size=random.uniform(size_lo, size_hi),
                shape=cfg["shape"],
                gravity=cfg["gravity"],
                rotate=rotate,
                angle=random.uniform(0, 360),
                angle_speed=random.uniform(-300, 300) if rotate else 0.0,
                fade=cfg.get("fade", True),
            ))

    def emit_summon(self, from_pos, to_pos):
        """召唤特效：金色星尘从书飞到物体"""
        fx, fy = from_pos
        tx, ty = to_pos
        for _ in range(8):
            t = random.random()
            x = fx + (tx - fx) * t
            y = fy + (ty - fy) * t
            self.emit(x, y, 2, "magic")

    def emit_collect(self, x, y):
        self.emit(x, y, 20, "spark")
        self.emit(x, y, 14, "confetti")
        self.emit(x, y, 8, "star")

    def emit_burn(self, x, y):
        self.emit(x, y, 4, "fire")

    def emit_extinguish(self, x, y):
        self.emit(x, y, 6, "water")
        self.emit(x, y, 3, "smoke")

    def emit_damage(self, x, y):
        self.emit(x, y, 6, "heart")

    def emit_level_complete(self, sw, sh):
        for _ in range(6):
            self.emit(random.uniform(100, sw - 100), random.uniform(100, sh - 200), 8, "confetti")
            self.emit(random.uniform(100, sw - 100), random.uniform(100, sh - 200), 4, "star")

    def update(self, dt: float):
        i = 0
        while i < len(self.particles):
            p = self.particles[i]
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy += p.gravity * dt
            p.life -= dt
            if p.rotate:
                p.angle += p.angle_speed * dt
            if p.life <= 0:
                self.particles[i] = self.particles[-1]
                self.particles.pop()
            else:
                i += 1

    def clear(self):
        self.particles.clear()

    @property
    def count(self) -> int:
        return len(self.particles)

    def render(self, screen: pygame.Surface, camera_offset: tuple[float, float] = (0, 0)):
        cx, cy = camera_offset
        for p in self.particles:
            x = int(p.x - cx)
            y = int(p.y - cy)
            r = max(1, int(p.size))
            alpha = int(255 * (p.life / p.max_life)) if p.fade else 255
            alpha = max(0, min(255, alpha))
            # 补全 color 到 3 元素
            base_col = p.color[:3] if len(p.color) >= 3 else (200, 200, 200)
            col = (base_col[0], base_col[1], base_col[2], alpha)
            if p.shape == "circle":
                s = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(s, col, (s.get_width() // 2, s.get_height() // 2), r)
                screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))
            elif p.shape == "square":
                s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.rect(s, col, s.get_rect())
                if p.rotate:
                    s = pygame.transform.rotate(s, p.angle)
                screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))
            elif p.shape == "star":
                s = self._draw_star_shape(r, col)
                if p.rotate:
                    s = pygame.transform.rotate(s, p.angle)
                screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))
            elif p.shape == "heart":
                s = self._draw_heart_shape(r, col)
                if p.rotate:
                    s = pygame.transform.rotate(s, p.angle)
                screen.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))

    def _draw_star_shape(self, r: int, color: tuple) -> pygame.Surface:
        size = r * 4
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2, size // 2
        pts = []
        for i in range(10):
            angle = -math.pi / 2 + i * math.pi / 5
            rad = r * 1.5 if i % 2 == 0 else r * 0.7
            pts.append((cx + math.cos(angle) * rad, cy + math.sin(angle) * rad))
        pygame.draw.polygon(s, color, pts)
        return s

    def _draw_heart_shape(self, r: int, color: tuple) -> pygame.Surface:
        size = r * 4
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2, size // 2
        pygame.draw.circle(s, color, (cx - r, cy - r // 2), r)
        pygame.draw.circle(s, color, (cx + r, cy - r // 2), r)
        pts = [(cx - r * 2, cy), (cx, cy + r * 2), (cx + r * 2, cy)]
        pygame.draw.polygon(s, color, pts)
        return s
