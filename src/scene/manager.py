"""推模型场景管理器：push/pop/swap/replace_all"""
from __future__ import annotations
from typing import Type
import pygame


class SceneManager:
    """推模型场景栈"""
    def __init__(self, app):
        self.app = app
        self._stack: list = []
        self._pending: tuple | None = None

    def push(self, scene_cls: Type, **kwargs):
        self._pending = ("push", scene_cls, kwargs)

    def pop(self):
        self._pending = ("pop", None, None)

    def replace(self, scene_cls: Type, **kwargs):
        self._pending = ("replace", scene_cls, kwargs)

    def replace_all(self, scene_cls: Type, **kwargs):
        self._pending = ("replace_all", scene_cls, kwargs)

    def apply_pending(self):
        if self._pending is None:
            return
        op, cls, kw = self._pending
        self._pending = None
        if op == "push":
            new = cls(self)
            new.on_enter(**kw)
            self._stack.append(new)
        elif op == "pop":
            if self._stack:
                self._stack[-1].on_exit()
                self._stack.pop()
                if self._stack:
                    self._stack[-1].on_enter(resume=True)
        elif op == "replace":
            if self._stack:
                self._stack[-1].on_exit()
                self._stack.pop()
            new = cls(self)
            new.on_enter(**kw)
            self._stack.append(new)
        elif op == "replace_all":
            while self._stack:
                self._stack[-1].on_exit()
                self._stack.pop()
            new = cls(self)
            new.on_enter(**kw)
            self._stack.append(new)

    def top(self):
        return self._stack[-1] if self._stack else None

    def stack(self) -> list:
        return self._stack

    def update(self, dt: float, events: list):
        if self._stack:
            self._stack[-1].update(dt, events)

    def draw(self, screen: pygame.Surface):
        # 栈底到栈顶都画（暂停时下方关卡也显示）
        for scene in self._stack:
            scene.draw(screen)

    def quit(self):
        self.app.running = False
