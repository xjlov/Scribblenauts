"""涌现式交互引擎 — Item vs Item + Item vs SceneObject"""
import math, pygame, pymunk
from src.config import INTERACTION_CHECK_INTERVAL, INTERACTION_DEFAULT_DISTANCE

INTERACTION_RULES = [
    {"trigger":{"name":"key"},"with":{"name":"door"},"action":"unlock_door","cooldown":1.0},
    {"trigger":{"tag":"flammable"},"with":{"name":"fire"},"action":"burn","distance":90,"cooldown":2.0},
    {"trigger":{"name":"fire"},"with":{"name":"water"},"action":"extinguish","distance":100,"cooldown":1.5},
    {"trigger":{"name":"cat"},"with":{"name":"mouse"},"action":"chase","distance":220,"cooldown":0.2},
    {"trigger":{"name":"mouse"},"with":{"name":"cat"},"action":"flee","distance":260,"cooldown":0.2},
    {"trigger":{"name":"axe"},"with":{"name":"tree"},"action":"fell_tree","distance":110,"cooldown":1.5},
    {"trigger":{"name":"water"},"with":{"name":"ice"},"action":"freeze","distance":80,"cooldown":3.0},
    {"trigger":{"name":"ice"},"with":{"name":"fire"},"action":"melt","distance":80,"cooldown":2.0},
    {"trigger":{"name":"shovel"},"with":{"name":"sand"},"action":"dig_sand","distance":80,"cooldown":1.0},
    {"trigger":{"name":"shovel"},"with":{"name":"snow"},"action":"dig_snow","distance":80,"cooldown":1.0},
    {"trigger":{"name":"electricity"},"with":{"tag":"conductive"},"action":"shock","distance":100,"cooldown":1.5},
    {"trigger":{"name":"wind"},"with":{"tag":"lightweight"},"action":"blow","distance":150,"cooldown":0.3},
    {"trigger":{"name":"water"},"with":{"name":"vine"},"action":"grow_vine","distance":80,"cooldown":3.0},
]

class InteractionEngine:
    def __init__(self, on_event=None):
        self._cooldowns = {}
        self._last_check = 0.0
        self.on_event = on_event
        self.scene_objects = []
        self.scene_flags = {}
        self.hazards = []
        self._physics = None

    def set_scene(self, scene_objects, scene_flags, hazards=None):
        self.scene_objects = scene_objects
        self.scene_flags = scene_flags
        self.hazards = hazards or []

    def check_interactions(self, items, dt):
        now = pygame.time.get_ticks() / 1000.0
        if now - self._last_check < INTERACTION_CHECK_INTERVAL:
            return
        self._last_check = now

        # Item vs Item
        for i, a in enumerate(items):
            if not a.alive: continue
            for b in items[i+1:]:
                if not b.alive: continue
                d = math.hypot(a.pos[0]-b.pos[0], a.pos[1]-b.pos[1])
                for ri, r in enumerate(INTERACTION_RULES):
                    ck = (min(a.eid,b.eid), max(a.eid,b.eid), ri)
                    if now < self._cooldowns.get(ck, 0): continue
                    if self._match(a, r["trigger"]) and self._match(b, r["with"]):
                        if d <= r.get("distance", INTERACTION_DEFAULT_DISTANCE):
                            self._execute(a, b, r); self._cooldowns[ck] = now + r.get("cooldown", 0.3)
                            break
                    if self._match(b, r["trigger"]) and self._match(a, r["with"]):
                        if d <= r.get("distance", INTERACTION_DEFAULT_DISTANCE):
                            self._execute(b, a, r); self._cooldowns[ck] = now + r.get("cooldown", 0.3)
                            break

        # Item vs SceneObject
        for it in items:
            if not it.alive: continue
            ax, ay = it.pos
            for so in self.scene_objects:
                if not so.active: continue
                for ri, r in enumerate(INTERACTION_RULES):
                    wit = r.get("with", {})
                    trig = r.get("trigger", {})
                    if "name" not in wit: continue
                    if so.obj_type not in (wit["name"],): continue
                    if not self._match(it, trig): continue
                    # unlock_door 用距离+矩形混合（钥匙靠近门下即可丢上去）
                    if r.get("action") == "unlock_door":
                        door_rect = so.get_rect()
                        it_rect = it.rect if hasattr(it, 'rect') else pygame.Rect(ax-16, ay-16, 32, 32)
                        if not it_rect.colliderect(door_rect.inflate(20, 20)): continue
                    else:
                        if "distance" not in r: continue
                        dist = math.hypot(ax-so.x, ay-so.y)
                        if dist > r["distance"]: continue
                    ck = (it.eid, id(so), ri)
                    if now < self._cooldowns.get(ck, 0): continue
                    self._execute(it, so, r)
                    self._cooldowns[ck] = now + r.get("cooldown", 0.3)

    def _match(self, obj, cond):
        if not getattr(obj, 'alive', getattr(obj, 'active', True)): return False
        if "name" in cond:
            n = getattr(obj, 'name', getattr(obj, 'obj_type', ''))
            return n == cond["name"]
        if "tag" in cond:
            tags = getattr(obj, 'tags', {})
            return bool(tags.get(cond["tag"], False))
        return False

    def _execute(self, a, b, rule):
        action = rule["action"]
        if self.on_event: self.on_event(action, a, b)

        if action == "burn":
            if not getattr(a, 'burning', False) and not a.tags.get("scared_of") == "water":
                a.start_burning(3.0)
        elif action == "extinguish":
            if a.name == "fire": a.kill()
            if b.name == "fire": b.kill()
        elif action in ("chase", "flee"):
            speed = 240 if action == "chase" else 300
            if action == "chase": dx, dy = b.pos[0]-a.pos[0], b.pos[1]-a.pos[1]
            else: dx, dy = a.pos[0]-b.pos[0], a.pos[1]-b.pos[1]
            d = max(0.1, math.hypot(dx, dy))
            a.body.velocity = (dx/d*speed, dy/d*speed)
            if abs(dx) > 1: a.body.angle = math.atan2(dy, dx)
        elif action == "fell_tree":
            for so in self.scene_objects:
                if so.obj_type == "tree" and so.active and not getattr(so, "felled", False):
                    if math.hypot(a.pos[0]-so.x, a.pos[1]-so.y) < 120:
                        so.felled = True; so._alpha_v = -300; so.solid = False; break
        elif action == "freeze":
            self._transform(a, "ice", b)
        elif action == "melt":
            self._transform(a, "water", b)
        elif action in ("dig_sand", "dig_snow"):
            if getattr(b, 'alive', True) and b.name in ("sand", "snow"):
                filled = False
                for so in self.scene_objects:
                    if so.obj_type == "pit" and so.active and not so.filled:
                        if math.hypot(b.pos[0]-so.x, b.pos[1]-so.y) < 150:
                            so.filled = True; so.solid = True; filled = True; break
                if not filled:
                    for haz in self.hazards:
                        if haz.kind == "pit" and haz.rect.colliderect(b.rect):
                            haz.filled = True; filled = True; break
                if filled: b.kill()
                else: b.kill()
        elif action == "shock":
            if getattr(b, 'alive', True): b.kill()
        elif action == "blow":
            b.body.velocity = (b.body.velocity.x + 400, b.body.velocity.y - 200)
        elif action == "unlock_door":
            for so in self.scene_objects:
                if so.obj_type == "door" and so.active and so.locked:
                    door_rect = so.get_rect().inflate(20, 20)
                    key_rect = a.rect if hasattr(a, 'rect') else pygame.Rect(a.pos[0]-16, a.pos[1]-16, 32, 32)
                    if key_rect.colliderect(door_rect):
                        so.locked = False; so.solid = False
                        so.active = False; so._alpha_v = -600
                        try:
                            if hasattr(so, 'body') and so.body and self._physics:
                                self._physics.space.remove(so.body, so.shape)
                        except: pass
                        if "door_locked" in self.scene_flags:
                            self.scene_flags["door_locked"] = False
                        break
        elif action == "grow_vine":
            b.tags["climbable"] = True

    def _transform(self, a, into_name, b):
        a.name = into_name
        a.display = into_name.capitalize()
        from src.content.words import WordLibrary
        a.tags = dict(a.tags)
