"""Starite —— 浮动宝石奖励"""
import math
import pygame
import pymunk
from src.config import COLL_SENSOR


class Starite:
    HIDDEN, APPEARING, VISIBLE, COLLECTED = 0, 1, 2, 3

    def __init__(self, x: float, y: float, physics):
        self.x = x
        self.y = y
        self.physics = physics
        self.state = Starite.HIDDEN
        self._appear_t = 0.0
        self._collect_t = 0.0
        self._angle = 0.0
        self._pulse = 1.0

        self._sensor_body = pymunk.Body(body_type=pymunk.Body.STATIC)
        self._sensor_body.position = (x, y)
        self._sensor_shape = pymunk.Circle(self._sensor_body, 38)
        self._sensor_shape.sensor = True
        self._sensor_shape.collision_type = COLL_SENSOR
        self._sensor_shape.data = self

    def show(self):
        if self.state == Starite.HIDDEN:
            self.state = Starite.APPEARING
            self._appear_t = 0
            try:
                self.physics.space.add(self._sensor_body, self._sensor_shape)
            except Exception:
                pass

    def collect(self):
        if self.state in (Starite.APPEARING, Starite.VISIBLE):
            self.state = Starite.COLLECTED
            self._collect_t = 0
            try:
                self.physics.space.remove(self._sensor_body, self._sensor_shape)
            except Exception:
                pass

    def is_collectible(self) -> bool:
        return self.state in (Starite.APPEARING, Starite.VISIBLE)

    def collected_done(self) -> bool:
        return self.state == Starite.COLLECTED and self._collect_t >= 0.8

    def update(self, dt: float):
        now = pygame.time.get_ticks() / 1000.0
        if self.state == Starite.APPEARING:
            self._appear_t += dt
            self._pulse = min(1.0, self._appear_t / 0.6)
            if self._appear_t >= 0.6:
                self.state = Starite.VISIBLE
        elif self.state == Starite.VISIBLE:
            self._angle += 60 * dt
            self._pulse = 1.0 + math.sin(now * 3.0) * 0.08
        elif self.state == Starite.COLLECTED:
            self._collect_t += dt
            self._pulse = 1.0 + self._collect_t * 3.0

    def render(self, screen: pygame.Surface, camera_offset: tuple = (0, 0)):
        if self.state == Starite.HIDDEN:
            return
        cx, cy = camera_offset
        now = pygame.time.get_ticks() / 1000.0
        bob = math.sin(now * 2.5) * 6
        size = int(48 * self._pulse)
        if size < 4:
            size = 4

        # 大光晕（外层柔光）
        if self.state in (Starite.VISIBLE, Starite.APPEARING):
            glow_r = int(size * 1.8)
            glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            for r in range(glow_r, 0, -2):
                a = int(40 * (r / glow_r) ** 2 * (0.7 + 0.3 * math.sin(now * 3)))
                pygame.draw.circle(glow, (255, 220, 80, a), (glow_r, glow_r), r)
            screen.blit(glow, (self.x - cx - glow_r, self.y - cy - glow_r + bob),
                       special_flags=pygame.BLEND_RGBA_ADD)
        # 内层金色光晕
        if self.state == Starite.VISIBLE:
            glow_r2 = int(size * 1.0)
            glow2 = pygame.Surface((glow_r2 * 2, glow_r2 * 2), pygame.SRCALPHA)
            alpha = int(80 + 40 * math.sin(now * 4))
            pygame.draw.circle(glow2, (255, 240, 150, alpha), (glow_r2, glow_r2), glow_r2)
            screen.blit(glow2, (self.x - cx - glow_r2, self.y - cy - glow_r2 + bob),
                       special_flags=pygame.BLEND_RGBA_ADD)
        # 旋转
        star_surf = self._draw_star(size)
        if self.state == Starite.VISIBLE:
            star_surf = pygame.transform.rotate(star_surf, self._angle % 360)
        rect = star_surf.get_rect(center=(int(self.x - cx), int(self.y - cy + bob)))
        screen.blit(star_surf, rect)
        # 浮动光点（粒子感）
        if self.state == Starite.VISIBLE:
            import random as _r
            for i in range(3):
                ang = now * 2 + i * (math.pi * 2 / 3)
                rad = size * 0.9
                px = int(self.x - cx + math.cos(ang) * rad)
                py = int(self.y - cy + math.sin(ang) * rad + bob)
                alpha = int(200 + 50 * math.sin(now * 6 + i))
                ss = pygame.Surface((6, 6), pygame.SRCALPHA)
                pygame.draw.circle(ss, (255, 250, 200, alpha), (3, 3), 2)
                screen.blit(ss, (px - 3, py - 3))

    def _draw_star(self, size: int) -> pygame.Surface:
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        cx = cy = size // 2
        outer = size // 2 - 2
        inner = outer // 2
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            r = outer if i % 2 == 0 else inner
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        # 描边暗
        pygame.draw.polygon(s, (180, 120, 20), pts)
        # 主色（金黄）
        pygame.draw.polygon(s, (255, 200, 50), pts)
        # 内部高光（更亮）
        pygame.draw.polygon(s, (255, 230, 130), [(p[0] * 0.85 + cx * 0.15, p[1] * 0.75 + cy * 0.25) for p in pts])
        # 中心高光
        pygame.draw.polygon(s, (255, 250, 220), [(p[0] * 0.65 + cx * 0.35, p[1] * 0.55 + cy * 0.45) for p in pts])
        # 大高光
        pygame.draw.circle(s, (255, 255, 250), (cx - outer // 3, cy - outer // 3), max(2, outer // 3))
        # 描边
        pygame.draw.polygon(s, (200, 150, 40), pts, 2)
        # 内部宝石纹路（4 道高光线）
        for i in range(4):
            ang = i * math.pi / 2
            ex = cx + math.cos(ang) * (outer - 1)
            ey = cy + math.sin(ang) * (outer - 1)
            pygame.draw.line(s, (255, 240, 150, 180), (cx, cy), (int(ex), int(ey)), 1)
        return s
