"""Pymunk 2D 物理世界封装"""
import pymunk
from src.config import (
    GRAVITY_DEFAULT, PHYSICS_DT,
    COLL_PLAYER, COLL_ENTITY, COLL_GROUND, COLL_SENSOR, COLL_NPC,
)


class PhysicsWorld:
    """2D 物理世界"""

    def __init__(self):
        self.space = pymunk.Space()
        self.space.gravity = GRAVITY_DEFAULT
        self.space.damping = 0.0
        self.space.iterations = 10
        self.static_shapes: list[pymunk.Shape] = []
        self.dynamic_bodies: list[pymunk.Body] = []

    def set_gravity(self, gravity):
        """gravity: (gx, gy) tuple or two args"""
        if isinstance(gravity, (tuple, list)):
            gx, gy = gravity
        else:
            gx, gy = 0, gravity
        self.space.gravity = (gx, gy)

    def add_static_box(self, x: float, y: float, w: float, h: float,
                       friction: float = 0.7, elasticity: float = 0.1) -> tuple:
        """添加静态矩形（地面/平台/墙）"""
        body = pymunk.Body(body_type=pymunk.Body.STATIC)
        body.position = (x, y)
        shape = pymunk.Poly.create_box(body, (w, h))
        shape.friction = friction
        shape.elasticity = elasticity
        shape.collision_type = COLL_GROUND
        self.space.add(body, shape)
        self.static_shapes.append(shape)
        return body, shape

    def add_dynamic_box(self, x: float, y: float, w: float, h: float,
                        mass: float = 1.0, friction: float = 0.4,
                        elasticity: float = 0.15) -> tuple:
        """添加动态矩形"""
        moment = pymunk.moment_for_box(mass, (w, h))
        body = pymunk.Body(mass, moment)
        body.position = (x, y)
        shape = pymunk.Poly.create_box(body, (w, h))
        shape.friction = friction
        shape.elasticity = elasticity
        shape.collision_type = COLL_ENTITY
        self.space.add(body, shape)
        self.dynamic_bodies.append(body)
        return body, shape

    def add_dynamic_circle(self, x: float, y: float, r: float, mass: float = 1.0,
                           friction: float = 0.4, elasticity: float = 0.15) -> tuple:
        """添加动态圆"""
        moment = pymunk.moment_for_circle(mass, 0, r)
        body = pymunk.Body(mass, moment)
        body.position = (x, y)
        shape = pymunk.Circle(body, r)
        shape.friction = friction
        shape.elasticity = elasticity
        shape.collision_type = COLL_ENTITY
        self.space.add(body, shape)
        self.dynamic_bodies.append(body)
        return body, shape

    def add_sensor_circle(self, x: float, y: float, r: float) -> tuple:
        """传感器（不参与物理碰撞，只检测重叠）"""
        body = pymunk.Body(body_type=pymunk.Body.STATIC)
        body.position = (x, y)
        shape = pymunk.Circle(body, r)
        shape.sensor = True
        shape.collision_type = COLL_SENSOR
        self.space.add(body, shape)
        return body, shape

    def remove_body(self, body: pymunk.Body, *shapes: pymunk.Shape):
        for s in shapes:
            try:
                self.space.remove(s)
            except Exception:
                pass
            if s in self.static_shapes:
                self.static_shapes.remove(s)
        try:
            self.space.remove(body)
        except Exception:
            pass
        if body in self.dynamic_bodies:
            self.dynamic_bodies.remove(body)

    def clear_dynamics(self):
        for body in list(self.dynamic_bodies):
            for shape in list(body.shapes):
                try:
                    self.space.remove(shape)
                except Exception:
                    pass
            try:
                self.space.remove(body)
            except Exception:
                pass
        self.dynamic_bodies.clear()

    def clear_statics(self):
        for shape in list(self.static_shapes):
            try:
                self.space.remove(shape)
            except Exception:
                pass
        self.static_shapes.clear()

    def step(self, dt: float):
        self.space.step(PHYSICS_DT)

    def query_point(self, x: float, y: float):
        """查询 (x,y) 处所有形状"""
        return self.space.point_query((x, y), 0, pymunk.ShapeFilter())
