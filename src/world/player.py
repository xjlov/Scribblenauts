"""Player — 永远 DYNAMIC，无 body_type 切换"""
import math, pygame, pymunk
from src.config import (
    PLAYER_SPEED, PLAYER_HP_MAX, PLAYER_INVINCIBLE_TIME,
    PLAYER_START_POS, PLAYER_THROW_VX, PLAYER_THROW_VY,
    PLAYER_WIDTH, PLAYER_HEIGHT, GROUND_Y, COLL_PLAYER,
)
from src.content.sunny_land import (
    get_player_idle, get_player_run_frames, get_player_jump_frames,
    get_player_hurt, get_player_climb_frames,
)

class Player:
    JUMP_VEL = -540
    JUMP_HOLD_BONUS = -120
    JUMP_HOLD_TIME = 0.15
    COYOTE_TIME = 0.12
    JUMP_BUFFER_TIME = 0.14
    MAX_FALL_SPEED = 900
    ACCEL_GROUND = 1800
    ACCEL_AIR = 1200
    FRICTION_GROUND = 0.78
    AIR_DRAG = 0.96
    SPRITE_SCALE = 2.0

    def __init__(self, physics, pos=None):
        self.physics = physics
        x, y = pos or PLAYER_START_POS
        self.hp = PLAYER_HP_MAX
        self.max_hp = PLAYER_HP_MAX
        self.facing_right = True
        self.facing = 1
        self.vel_x = 0.0
        self.invincible_until = 0.0
        self.dead = False

        # 携带/攀爬/骑乘（不切换 body_type！）
        self.carried_entity = None
        self.climbing_entity = None
        self.riding_entity = None

        # 物理体 — 永远 DYNAMIC
        mass = 3.0
        moment = pymunk.moment_for_box(mass, (PLAYER_WIDTH, PLAYER_HEIGHT))
        self.body = pymunk.Body(mass, moment, pymunk.Body.DYNAMIC)
        self.body.position = (x, y)
        self.shape = pymunk.Poly.create_box(self.body, (PLAYER_WIDTH, PLAYER_HEIGHT))
        self.shape.friction = 0.5
        self.shape.elasticity = 0.05
        self.shape.collision_type = COLL_PLAYER
        self.shape.data = self
        self.body.data = self

        # 重力函数
        self._gy = physics.space.gravity.y
        def _vf(b, g, d, dt):
            if b.body_type != pymunk.Body.DYNAMIC:
                return
            b.velocity = (b.velocity.x, b.velocity.y + self._gy * dt)
        self.body.velocity_func = _vf

        # 状态
        self._on_ground = False
        self._last_ground_time = 0.0
        self._jump_buffer_t = 0.0
        self._jumping = False
        self._jump_hold_t = 0.0
        self._jump_start_y = 0.0
        self._was_in_air = False
        self._air_jumps_used = 0
        self.max_air_jumps = 1

        # 攀爬状态（body_type 不变，用 sensor+手动控位）
        self._climb_start_y = 0.0
        self._climb_ladder_x = 0.0
        self._climb_side = 1

        # 动画
        self.anim_state = "idle"
        self.walk_frame = 0
        self.walk_timer = 0.0
        self.squash_x = 1.0
        self.squash_y = 1.0
        self.hurt_flash = 0.0
        self.pickup_anim = 0.0
        self.throw_anim = 0.0
        self.anim_time = 0.0
        self._step_dust_t = 0.0
        self._trail_t = 0.0

        # 精灵
        self._spr_idle = get_player_idle(self.SPRITE_SCALE)
        self._spr_run = get_player_run_frames(self.SPRITE_SCALE)
        self._spr_jump = get_player_jump_frames(self.SPRITE_SCALE)
        self._spr_hurt = get_player_hurt(self.SPRITE_SCALE)
        self._spr_climb = get_player_climb_frames(self.SPRITE_SCALE)
        self.spr_w = self._spr_idle.get_width() if self._spr_idle else 66
        self.spr_h = self._spr_idle.get_height() if self._spr_idle else 64

    @property
    def pos(self): return (self.body.position.x, self.body.position.y)

    @property
    def rect(self):
        x, y = self.pos
        x = x if x == x else 0  # NaN guard
        y = y if y == y else 0
        return pygame.Rect(int(x - PLAYER_WIDTH//2), int(y - PLAYER_HEIGHT//2),
                           PLAYER_WIDTH, PLAYER_HEIGHT)

    def on_ground(self):
        try:
            fy = self.body.position.y + PLAYER_HEIGHT // 2
            # Check multiple depths for ground
            for depth in (6, 14, 22):
                r = self.physics.space.point_query((self.body.position.x, fy + depth), 0, pymunk.ShapeFilter())
                if len(r) > 0:
                    return True
            return False
        except:
            return self._on_ground

    def add_to_space(self):
        self.physics.space.add(self.body, self.shape)
        if self.body not in self.physics.dynamic_bodies:
            self.physics.dynamic_bodies.append(self.body)

    def remove_from_space(self):
        try: self.physics.space.remove(self.body, self.shape)
        except: pass
        if self.body in self.physics.dynamic_bodies:
            self.physics.dynamic_bodies.remove(self.body)

    def set_animation(self, st):
        if self.anim_state != st:
            self.anim_state = st
            self.anim_time = 0.0

    def take_damage(self, n=1):
        now = pygame.time.get_ticks() / 1000.0
        if now < self.invincible_until: return False
        self.hp -= n
        self.invincible_until = now + PLAYER_INVINCIBLE_TIME
        self.hurt_flash = 0.35
        self.set_animation("hurt")
        self.body.velocity = (self.body.velocity.x * 0.5, -200)
        if self.hp <= 0:
            self.dead = True
            return True
        return False

    def heal(self, n=1):
        self.hp = min(self.max_hp, self.hp + n)

    # ── 拾取 / 放下（物品切换 body_type）──
    def pickup(self, entity):
        if self.carried_entity: return False
        entity._saved_mass = entity.body.mass
        entity._saved_moment = entity.body.moment
        self.carried_entity = entity
        entity.being_carried = True
        entity.body.body_type = pymunk.Body.KINEMATIC
        entity.body.velocity = (0, 0)
        self.carried_entity.body.position = (self.body.position.x, self.body.position.y - 70)
        self.pickup_anim = 0.3
        self.set_animation("pickup")
        return True

    def drop(self, place=False):
        if not self.carried_entity: return
        e = self.carried_entity
        e.being_carried = False
        d = 1 if self.facing_right else -1
        e.body.position = (self.body.position.x + d * 80, self.body.position.y)
        # 安全恢复：remove → DYNAMIC → mass → moment → add
        try: self.physics.space.remove(e.body, e.shape)
        except: pass
        e.body.body_type = pymunk.Body.DYNAMIC
        e.body.mass = getattr(e, '_saved_mass', 1.0)
        e.body.moment = getattr(e, '_saved_moment', 100.0)
        e.body.velocity = (0, 0)
        e.body.angular_velocity = 0
        try: self.physics.space.add(e.body, e.shape)
        except: pass
        if e.body not in self.physics.dynamic_bodies:
            self.physics.dynamic_bodies.append(e.body)
        self.carried_entity = None

    def throw(self, up_mod=1.0):
        if not self.carried_entity: return
        e = self.carried_entity
        e.being_carried = False
        d = 1 if self.facing_right else -1
        e.body.position = (self.body.position.x + d * 80, self.body.position.y)
        try: self.physics.space.remove(e.body, e.shape)
        except: pass
        e.body.body_type = pymunk.Body.DYNAMIC
        e.body.mass = getattr(e, '_saved_mass', 1.0)
        e.body.moment = getattr(e, '_saved_moment', 100.0)
        e.body.velocity = (d * PLAYER_THROW_VX, PLAYER_THROW_VY * up_mod)
        try: self.physics.space.add(e.body, e.shape)
        except: pass
        if e.body not in self.physics.dynamic_bodies:
            self.physics.dynamic_bodies.append(e.body)
        self.carried_entity = None
        self.throw_anim = 0.2
        self.set_animation("throw")

    # ── 攀爬（player 保持 DYNAMIC，用 sensor+手动位置）──
    def start_climb(self, entity):
        if self.carried_entity: self.drop(place=True)
        if self.riding_entity: self.dismount()
        self.climbing_entity = entity
        self.shape.sensor = True  # 不碰撞
        d = 1 if self.facing_right else -1
        lx = entity.body.position.x
        self.body.position = (lx + d * 60, self.body.position.y)
        self._climb_start_y = self.body.position.y
        self._climb_ladder_x = lx
        self._climb_side = d
        self.set_animation("climb")

    def stop_climb(self):
        self.climbing_entity = None
        self.shape.sensor = False
        self.body.velocity = (self.vel_x, 50)

    # ── 骑乘 ──
    def mount(self, entity):
        self.riding_entity = entity
        entity._saved_mass = entity.body.mass
        entity._saved_moment = entity.body.moment
        entity.body.body_type = pymunk.Body.KINEMATIC
        self._ride_provides = dict(entity.provides) if hasattr(entity, 'provides') else {}
        self.set_animation("ride")

    def dismount(self):
        if not self.riding_entity: return
        e = self.riding_entity
        try: self.physics.space.remove(e.body, e.shape)
        except: pass
        e.body.body_type = pymunk.Body.DYNAMIC
        e.body.mass = getattr(e, '_saved_mass', 1.0)
        e.body.moment = getattr(e, '_saved_moment', 100.0)
        e.body.velocity = (0, 0)
        try: self.physics.space.add(e.body, e.shape)
        except: pass
        if e.body not in self.physics.dynamic_bodies:
            self.physics.dynamic_bodies.append(e.body)
        self.riding_entity = None
        self._ride_provides = {}
        self.set_animation("jump")

    # ── 跳跃 ──
    def _try_jump(self, now):
        og = self.on_ground()
        coyote = (now - self._last_ground_time) < self.COYOTE_TIME
        if og or coyote:
            self.body.position = (self.body.position.x, self.body.position.y - 2)
            self.body.velocity = (self.body.velocity.x, self.JUMP_VEL)
            self._jumping = True
            self._jump_hold_t = 0.0
            self._air_jumps_used = 0
            self._on_ground = False
            self._jump_start_y = self.body.position.y
            self.squash_x, self.squash_y = 0.7, 1.3
            self.set_animation("jump")
            return True
        if self._air_jumps_used < self.max_air_jumps and not og and self.body.velocity.y > -50:
            self.body.velocity = (self.body.velocity.x, self.JUMP_VEL * 0.85)
            self._air_jumps_used += 1
            self._jumping = True
            self._jump_hold_t = 0.0
            self._jump_start_y = self.body.position.y
            self.squash_x, self.squash_y = 0.8, 1.2
            self.set_animation("jump")
            return True
        return False

    # ── 主更新 ──
    def update(self, dt, keys, items_nearby=None, particles=None):
        if self.dead: return
        now = pygame.time.get_ticks() / 1000.0
        self.anim_time += dt

        if self.hurt_flash > 0: self.hurt_flash = max(0, self.hurt_flash - dt)
        if self.pickup_anim > 0: self.pickup_anim = max(0, self.pickup_anim - dt)
        if self.throw_anim > 0: self.throw_anim = max(0, self.throw_anim - dt)

        # ── 攀爬分支 ──
        if self.climbing_entity:
            climb_speed = 160
            e = self.climbing_entity
            ny = self.body.position.y
            if keys.get("up", False): ny -= climb_speed * dt
            elif keys.get("down", False): ny += climb_speed * dt

            item_h = getattr(e, '_size', (76, 76))[1]
            climb_reach = max(200, int(item_h * 5))
            max_y = e.body.position.y - climb_reach
            min_y = self._climb_start_y
            ny = max(max_y, min(min_y, ny))
            if not (ny == ny): ny = self.body.position.y  # NaN guard

            # 零速度 + 手动位置
            self.body.velocity = (0, 0)
            self.body.angular_velocity = 0
            self.body.position = (self._climb_ladder_x + self._climb_side * 60, ny)

            # A/D 脱离攀爬
            want_l = keys.get("left", False)
            want_r = keys.get("right", False)
            if want_l or want_r:
                d = -1 if want_l else 1
                self.stop_climb()
                self.body.position = (self._climb_ladder_x + d * 130, ny - 15)
                self.body.velocity = (d * 160, -120)
                self.vel_x = d * 160
                self.facing_right = (d == 1)
                self.facing = d
                self._jumping = True
                self._jump_start_y = self.body.position.y
                self.set_animation("jump")
                # 不 return，下面正常移动逻辑接管
            else:
                return

        # ── 跳跃缓冲 ──
        if keys.get("jump_pressed"):
            self._jump_buffer_t = self.JUMP_BUFFER_TIME
        if self._jump_buffer_t > 0:
            self._jump_buffer_t = max(0, self._jump_buffer_t - dt)
            if self._try_jump(now):
                self._jump_buffer_t = 0

        if self._jumping and keys.get("jump_held"):
            self._jump_hold_t += dt
            if self._jump_hold_t < self.JUMP_HOLD_TIME and self.body.velocity.y < 0:
                bonus = self.JUMP_HOLD_BONUS * (1 - self._jump_hold_t / self.JUMP_HOLD_TIME) * dt
                self.body.velocity = (self.body.velocity.x, self.body.velocity.y + bonus)
        elif self._jumping and not keys.get("jump_held"):
            self._jumping = False

        # ── 水平移动 ──
        moving = False
        if keys.get("left", False):
            self.vel_x -= (self.ACCEL_GROUND if self._on_ground else self.ACCEL_AIR) * dt
            self.facing_right = False; self.facing = -1; moving = True
        elif keys.get("right", False):
            self.vel_x += (self.ACCEL_GROUND if self._on_ground else self.ACCEL_AIR) * dt
            self.facing_right = True; self.facing = 1; moving = True
        else:
            if self._on_ground: self.vel_x *= self.FRICTION_GROUND
            else: self.vel_x *= self.AIR_DRAG
            if abs(self.vel_x) < 8: self.vel_x = 0

        self.vel_x = max(-PLAYER_SPEED, min(PLAYER_SPEED, self.vel_x))
        self.body.velocity = (self.vel_x, self.body.velocity.y)

        # ── 地面检测 ──
        prev_og = self._on_ground
        self._on_ground = self.on_ground()
        if self._on_ground:
            self._last_ground_time = now
            self._air_jumps_used = 0

        was_air = self._was_in_air
        self._was_in_air = not self._on_ground
        if was_air and self._on_ground and self.body.velocity.y >= 0:
            self.squash_x, self.squash_y = 1.3, 0.7
            if particles:
                for off in (-12, 0, 12):
                    particles.emit(self.body.position.x + off,
                                   self.body.position.y + PLAYER_HEIGHT//2, 2, "dust")

        if self.body.velocity.y > self.MAX_FALL_SPEED:
            self.body.velocity = (self.body.velocity.x, self.MAX_FALL_SPEED)

        # ── 限制最大跳跃高度 ──
        if self._jumping and self.body.velocity.y < 0:
            if self.body.position.y < self._jump_start_y - 200:
                self.body.velocity = (self.body.velocity.x, 0)
                self._jumping = False

        # ── 携带 ──
        if self.carried_entity:
            self.carried_entity.body.position = (self.body.position.x, self.body.position.y - 70)

        # ── 骑乘 ──
        if self.riding_entity:
            e = self.riding_entity
            prov = getattr(self, '_ride_provides', {})
            flight = prov.get("flight", 0)
            transport = prov.get("transport", 0)

            if flight > 0:
                h = 0
                if keys.get("left"): h = -1; self.facing_right = False; self.facing = -1
                elif keys.get("right"): h = 1; self.facing_right = True; self.facing = 1
                vx = h * 220
                vy = -180 if (keys.get("up") or keys.get("jump_held")) else 40
                nx = self.body.position.x + vx * dt
                ny = max(-280, min(GROUND_Y + 50, self.body.position.y + vy * dt))
                self.body.position = (nx, ny)
                self.body.velocity = (vx, vy)
                self.vel_x = vx
                e.body.position = (nx, ny + PLAYER_HEIGHT//2 + 20)
                self.set_animation("jump")
            elif transport > 0:
                h = 0
                if keys.get("left"): h = -1; self.facing_right = False; self.facing = -1
                elif keys.get("right"): h = 1; self.facing_right = True; self.facing = 1
                e.body.position = (e.body.position.x + h * 220 * dt, e.body.position.y)
                e.body.position = (max(40, min(1240, e.body.position.x)), e.body.position.y)
                self.body.position = (e.body.position.x, e.body.position.y - PLAYER_HEIGHT//2 - 20)
                self.body.velocity = (h * 220, self.body.velocity.y)
                self.vel_x = h * 220
                self.set_animation("ride")
            else:
                self.body.position = (e.body.position.x, e.body.position.y - PLAYER_HEIGHT//2 - 20)
                self.body.velocity = (0, self.body.velocity.y)

        # ── 位置限制 ──
        if self.riding_entity and getattr(self, '_ride_provides', {}).get("flight", 0) > 0:
            x = max(-60, min(1340, self.body.position.x))
            y = max(-300, min(GROUND_Y, self.body.position.y))
        else:
            x = max(15, min(1265, self.body.position.x))
            y = max(-200, min(900, self.body.position.y))
        self.body.position = (x, y)

        # ── squash 恢复 ──
        if self._on_ground:
            self.squash_x = min(1.0, self.squash_x + dt * 7)
            self.squash_y = min(1.0, self.squash_y + dt * 7)
        else:
            self.squash_x = min(1.05, self.squash_x + dt * 3)
            self.squash_y = min(1.15, self.squash_y + dt * 3)

        # ── 动画状态 ──
        if self.anim_state not in ("hurt", "pickup", "throw", "climb", "ride"):
            if not self._on_ground and self.body.velocity.y < -50:
                self.set_animation("jump")
            elif not self._on_ground and self.body.velocity.y > 50:
                self.set_animation("fall")
            elif moving:
                self.set_animation("run")
            else:
                self.set_animation("idle")

        # ── 走帧 ──
        if self.anim_state == "run":
            self.walk_timer += dt
            if self.walk_timer > 0.09 and self._spr_run:
                self.walk_timer = 0
                self.walk_frame = (self.walk_frame + 1) % len(self._spr_run)
            self._step_dust_t += dt
            if self._step_dust_t > 0.25 and particles and self._on_ground:
                self._step_dust_t = 0
                particles.emit(self.body.position.x + (8 if self.facing_right else -8),
                               self.body.position.y + PLAYER_HEIGHT//2 - 2, 1, "dust")
        else:
            self.walk_frame = 0; self.walk_timer = 0

        if not self._on_ground and self.body.velocity.y < -100 and particles:
            self._trail_t += dt
            if self._trail_t > 0.08:
                self._trail_t = 0
                particles.emit(self.body.position.x, self.body.position.y + PLAYER_HEIGHT//2, 1, "trail")

    def render(self, screen, camera_offset=(0, 0), particles=None):
        cx, cy = camera_offset
        x, y = self.pos
        sx, sy = x - cx, y - cy
        if self.hurt_flash > 0 and int(self.hurt_flash * 20) % 2 == 0: return

        spr = None
        if self.anim_state == "run" and self._spr_run:
            spr = self._spr_run[self.walk_frame % len(self._spr_run)]
        elif self.anim_state in ("jump", "fall") and self._spr_jump:
            spr = self._spr_jump[0] if self.body.velocity.y < 0 else (self._spr_jump[1] if len(self._spr_jump) > 1 else self._spr_jump[0])
        elif self.anim_state == "hurt" and self._spr_hurt:
            spr = self._spr_hurt
        elif self.anim_state == "climb" and self._spr_climb:
            spr = self._spr_climb[int(self.anim_time * 6) % len(self._spr_climb)]
        elif self._spr_idle:
            spr = self._spr_idle
        if spr is None: return

        sw, sh = spr.get_size()
        if self.squash_x != 1.0 or self.squash_y != 1.0:
            sw, sh = int(sw * self.squash_x), int(sh * self.squash_y)
            s2 = pygame.transform.scale(spr, (sw, sh))
        else:
            s2 = spr

        # shadow
        sd = pygame.Surface((sw//2, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(sd, (0, 0, 0, 100), sd.get_rect())
        screen.blit(sd, (sx - sw//4, sy + sh//2 - 2))

        if self.facing_right:
            screen.blit(s2, (sx - sw//2, sy - sh//2))
        else:
            screen.blit(pygame.transform.flip(s2, True, False), (sx - sw//2, sy - sh//2))

    @property
    def state(self): return self.anim_state
