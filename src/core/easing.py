"""缓动函数"""
import math


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(t: float) -> float:
    """3t² - 2t³，经典缓动"""
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    if t < 0.5:
        return 4.0 * t * t * t
    p = 2.0 * t - 2.0
    return 0.5 * p * p * p + 1.0


def ease_out_back(t: float) -> float:
    """带回弹的出场"""
    t = clamp(t, 0.0, 1.0)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * (t - 1.0) ** 3 + c1 * (t - 1.0) ** 2


def ease_out_elastic(t: float) -> float:
    """弹性出场"""
    t = clamp(t, 0.0, 1.0)
    if t == 0 or t == 1:
        return t
    return math.pow(2, -10 * t) * math.sin((t - 0.1) * 5.0 * math.pi) + 1.0


def approach(current: float, target: float, speed: float, dt: float) -> float:
    """每帧以 speed 速率逼近 target，返回新值。speed 单位：1/秒"""
    if current < target:
        return min(target, current + speed * dt)
    elif current > target:
        return max(target, current - speed * dt)
    return current
