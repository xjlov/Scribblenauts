"""场景抽象基类"""
from abc import ABC, abstractmethod
import pygame


class Scene(ABC):
    """场景：所有游戏画面（菜单/关卡/暂停）"""

    def __init__(self, manager):
        self.manager = manager  # SceneManager 引用
        self.app = manager.app
        self.alive = True

    @abstractmethod
    def on_enter(self, **kwargs):
        pass

    @abstractmethod
    def on_exit(self):
        pass

    @abstractmethod
    def update(self, dt: float, events: list):
        pass

    @abstractmethod
    def draw(self, screen: pygame.Surface):
        pass

    def push(self, scene_cls, **kwargs):
        self.manager.push(scene_cls, **kwargs)

    def pop(self):
        self.manager.pop()

    def replace(self, scene_cls, **kwargs):
        self.manager.replace(scene_cls, **kwargs)

    def replace_all(self, scene_cls, **kwargs):
        self.manager.replace_all(scene_cls, **kwargs)
