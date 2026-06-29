"""召唤物品 —— 用程序化精灵 + pymunk 物理"""
import math
import pygame
import pymunk
from src.gfx.procedural import get_animated_frames, SIZE_MAP
from src.config import COLL_ENTITY


class Item:
    """玩家召唤的物体"""
    _counter = 0

    def __init__(self, name: str, display: str, tags: dict, color: tuple,
                 physics_data: dict, body: pymunk.Body, shape: pymunk.Shape,
                 sprite: pygame.Surface, pos: tuple):
        Item._counter += 1
        self.eid = Item._counter
        self.name = name
        self.display = display
        self.tags = dict(tags)
        self.provides = dict(tags.get("provides", {}))
        self.color = tuple(color) if color else (200, 200, 200)
        self.body = body
        self.shape = shape
        self.sprite = sprite
        self._base_sprite = sprite
        self.alive = True
        self.being_carried = False
        self.burning = False
        self._burn_until = 0.0
        self._freeze = False
        self._blowable = False
        self._was_kinematic = False
        self.phase = 0.0  # 动画相位
        self.appear_t = 0.4  # 出现动画
        self._size = SIZE_MAP.get(physics_data.get("size", "medium"), (56, 56))

        self.shape.collision_type = COLL_ENTITY
        self.shape.data = self
        self.body.data = self

    def get_pos(self) -> tuple[float, float]:
        return (self.body.position.x, self.body.position.y)

    @property
    def pos(self) -> tuple[float, float]:
        return (self.body.position.x, self.body.position.y)

    @property
    def rect(self) -> pygame.Rect:
        x, y = self.pos
        w, h = self.sprite.get_size()
        return pygame.Rect(int(x - w // 2), int(y - h // 2), w, h)

    def start_burning(self, duration: float = 3.0):
        if not self.burning and not self.tags.get("scared_of", "") == "water":
            self.burning = True
            self._burn_until = pygame.time.get_ticks() / 1000.0 + duration

    def freeze(self):
        self._freeze = True
        self.body.body_type = pymunk.Body.KINEMATIC

    def unfreeze(self):
        self._freeze = False
        self.body.body_type = pymunk.Body.DYNAMIC

    def kill(self):
        self.alive = False

    def update(self, dt: float):
        self.phase += dt
        if self.appear_t > 0:
            self.appear_t = max(0, self.appear_t - dt)
        if self.burning:
            if pygame.time.get_ticks() / 1000.0 >= self._burn_until:
                self.alive = False
        if self._freeze:
            self.body.velocity = (0, 0)

    def render(self, screen: pygame.Surface, camera_offset: tuple = (0, 0)):
        if not self.alive:
            return
        cx, cy = camera_offset
        x, y = self.pos
        # 呼吸动画：浮动物品轻微缩放
        breathe = 1.0 + math.sin(self.phase * 2) * 0.03
        scale = (1.0 - self.appear_t / 0.4 * 0.3) * breathe
        if self.burning:
            scale *= 1.0 + math.sin(self.phase * 10) * 0.05
        w, h = self._size
        sw, sh = int(w * scale), int(h * scale)
        sprite = self.sprite
        if sw != sprite.get_width() or sh != sprite.get_height():
            sprite = pygame.transform.scale(self.sprite, (sw, sh))
        # 动物走路效果：水平移动时左右挤压
        if abs(self.body.velocity.x) > 10 and not self.being_carried:
            squash = 1.0 + math.sin(self.phase * 15) * 0.08
            sprite = pygame.transform.scale(sprite, (int(sw * squash), int(sh / max(0.5, squash))))
        if self.being_carried:
            tint = pygame.Surface(sprite.get_size(), pygame.SRCALPHA)
            tint.fill((180, 220, 255, 60))
            sprite = sprite.copy()
            sprite.blit(tint, (0, 0))
        sx = int(x - sw // 2 - cx)
        sy = int(y - sh // 2 - cy)
        screen.blit(sprite, (sx, sy))
        # 交互粒子效果已在playing.py通过particle系统处理
        if self.burning:
            for i in range(3):
                off = math.sin(self.phase * 8 + i) * 3
                size_fire = max(6, int(sw * 0.3))
                fire = pygame.Surface((size_fire * 2, size_fire * 2), pygame.SRCALPHA)
                pygame.draw.circle(fire, (255, 130 + i * 30, 30, 180 - i * 50), (size_fire, size_fire), size_fire)
                screen.blit(fire, (sx + sw // 2 - size_fire + int(off), sy - size_fire // 2), special_flags=pygame.BLEND_RGBA_ADD)
        # 燃烧效果
        if self.burning:
            for i in range(3):
                off = math.sin(self.phase * 8 + i) * 3
                size_fire = max(8, int(sw * 0.4))
                fire = pygame.Surface((size_fire * 2, size_fire * 2), pygame.SRCALPHA)
                pygame.draw.circle(fire, (255, 130 + i * 30, 30, 180 - i * 50), (size_fire, size_fire), size_fire)
                screen.blit(fire, (sx + sw // 2 - size_fire + int(off), sy - size_fire // 2),
                           special_flags=pygame.BLEND_RGBA_ADD)
        # 冰冻效果
        if self._freeze:
            tint = pygame.Surface(sprite.get_size(), pygame.SRCALPHA)
            tint.fill((150, 200, 255, 100))
            sprite = sprite.copy()
            sprite.blit(tint, (0, 0))
            # 重新画
            screen.blit(sprite, (sx, sy))


def make_item_from_word(word_data: dict, pos: tuple, physics_world) -> Item:
    """根据词条数据创建 Item"""
    name = word_data["name"]
    phys = word_data.get("physics", {})
    size_key = phys.get("size", "medium")
    size = SIZE_MAP.get(size_key, (56, 56))
    weight = phys.get("weight", 1.0)
    shape_type = phys.get("shape", "rect")
    color = tuple(word_data.get("color", [180, 180, 180]))

    w, h = size
    # 物理
    mass = max(0.1, weight)
    if shape_type == "circle":
        r = max(8, w // 2)
        moment = pymunk.moment_for_circle(mass, 0, r)
        body = pymunk.Body(mass, moment)
        body.position = pos
        shape = pymunk.Circle(body, r)
    else:
        moment = pymunk.moment_for_box(mass, (w, h))
        body = pymunk.Body(mass, moment)
        body.position = pos
        shape = pymunk.Poly.create_box(body, (w, h))
    shape.friction = 0.5
    shape.elasticity = 0.15

    physics_world.space.add(body, shape)
    physics_world.dynamic_bodies.append(body)
    shape.collision_type = COLL_ENTITY
    shape.data = None  # will be set by Item

    # 精灵：4 帧动画用于活动物品，单帧用于静态
    frames = get_animated_frames(name, size, n_frames=4)
    sprite = frames[0]

    tags = word_data.get("tags", {})
    item = Item(
        name=name, display=word_data.get("display", name),
        tags=tags, color=color,
        physics_data=phys, body=body, shape=shape, sprite=sprite, pos=pos,
    )
    shape.data = item
    body.data = item
    return item
