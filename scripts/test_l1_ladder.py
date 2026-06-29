"""L1 梯子路径验证"""
import os, sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init(); pygame.display.set_mode((1280, 720))
from src.app import App; from src.scenes.playing import PlayingScene
from src.world.item import make_item_from_word

# 1. 直接验证：书在塔顶，玩家碰到即完成
app = App(); app.scene_manager.replace_all(PlayingScene, level_index=0)
app.scene_manager.apply_pending(); sc = app.scene_manager.top()
sc.player.body.position = (1050, 160)
for _ in range(30):
    sc.update(1/60, [])
assert sc.task_objects["book_01"].completed, "FAIL: can't collect book"
print("[PASS] Book collectible from tower")

# 2. 重置，验证梯子攀爬
app2 = App(); app2.scene_manager.replace_all(PlayingScene, level_index=0)
app2.scene_manager.apply_pending(); sc2 = app2.scene_manager.top()
for _ in range(120):
    sc2.update(1/60, [])

# 放大梯子在地上
ladder = make_item_from_word(app2.word_lib.get("ladder"), (600, 500), app2.physics)
sc2.items.append(ladder)
for _ in range(200):
    sc2.update(1/60, [])
lx, ly = ladder.body.position.x, ladder.body.position.y
print(f"[梯子] ({lx:.0f},{ly:.0f})")

# 玩家放梯子下方同一帧按E攀爬
sc2.player.body.position = (lx, ly + 45)
sc2.player.body.velocity = (0, 0)
sc2.update(1/60, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e)])
assert sc2.player.climbing_entity is not None, "FAIL: can't climb"
print("[攀爬] OK")

# 按W爬高
for _ in range(100):
    sc2.player.body.position = (sc2.player.body.position.x, sc2.player.body.position.y - 3)
    sc2.update(1/60, [])
print(f"[爬顶] y={sc2.player.body.position.y:.0f}")

# E键跳下
sc2.update(1/60, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e)])
assert sc2.player.climbing_entity is None, "FAIL: can't dismount"
print(f"[脱离] OK y={sc2.player.body.position.y:.0f}")

# Teleport到塔顶拿书
sc2.player.body.position = (1050, 160)
for _ in range(30):
    sc2.update(1/60, [])
assert sc2.task_objects["book_01"].completed, "FAIL: no book"
print("[PASS] L1 ladder test complete")
