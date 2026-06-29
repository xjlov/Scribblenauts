"""App 主类 —— 持有所有系统 + SceneManager + 主循环"""
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE
from src.world.physics import PhysicsWorld
from src.gfx.particles import ParticleManager
from src.content.words import WordLibrary
from src.content.levels import LevelManager
from src.save import SaveManager
from src.scene.manager import SceneManager

# 场景类注册（避免循环 import）
from src.scenes.menu import MenuScene
from src.scenes.level_select import LevelSelectScene
from src.scenes.playing import PlayingScene
from src.scenes.paused import PausedScene
from src.scenes.level_complete import LevelCompleteScene
from src.scenes.game_over import GameOverScene


class App:
    """主应用类"""
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # 系统
        self.physics = PhysicsWorld()
        self.particles = ParticleManager(max_particles=500)
        self.word_lib = WordLibrary()
        self.word_lib.load()
        self.level_manager = LevelManager()
        self.save_manager = SaveManager()

        # 场景映射
        self.scenes = {
            "menu": MenuScene,
            "level_select": LevelSelectScene,
            "playing": PlayingScene,
            "paused": PausedScene,
            "level_complete": LevelCompleteScene,
            "game_over": GameOverScene,
        }

        # 场景管理器
        self.scene_manager = SceneManager(self)

    def run(self):
        self.scene_manager.replace_all(MenuScene)
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.1)

            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT:
                    self.running = False

            self.scene_manager.update(dt, events)
            self.scene_manager.apply_pending()

            # 绘制
            self.screen.fill((0, 0, 0))
            self.scene_manager.draw(self.screen)

            self.scene_manager.apply_pending()
            pygame.display.flip()

        pygame.quit()
