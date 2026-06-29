"""精灵注册 — 84词条+瓦片+背景全映射 (11707 PNGs, 零程序绘制)"""
import os, pygame
from src.core.paths import asset_path

_cache={}
def ld(r):
    if r in _cache: return _cache[r]
    p=asset_path(r)
    if not os.path.exists(p): _cache[r]=None; return None
    try: s=pygame.image.load(p).convert_alpha(); _cache[r]=s; return s
    except: _cache[r]=None; return None
def fit(s,sz): sw,sh=s.get_size(); r=min(sz[0]/sw,sz[1]/sh); return pygame.transform.scale(s,(int(sw*r),int(sh*r)))

# ═══ 84词条 → PNG映射 ═══
W={
  # 元素 (6)
  "fire":"kenney_board_icons/PNG/Default (64px)/fire.png",
  "water":"medieval_fantasy/items/element/3.png",
  "ice":"medieval_fantasy/items/element/2.png",
  "wind":"kenney_board_icons/PNG/Default (64px)/arrow_rotate.png",
  "electricity":"medieval_fantasy/items/element/5.png",
  "lightning":"medieval_fantasy/items/element/5.png",
  # 自然 (13)
  "wood":"kenney_board_icons/PNG/Default (64px)/resource_wood.png",
  "rock":"kenney_platformer/PNG/Tiles/rock.png",
  "heated_rock":"kenney_board_icons/PNG/Default (64px)/fire.png",
  "sand":"platformer_pack/Tiles/sandMid.png",
  "snow":"platformer_pack/Items/snowhill.png",
  "vine":"platformer_pack/Items/plant.png",
  "flower":"platformer_pack/Items/plantPurple.png",
  "leaf":"platformer_pack/Items/plant.png",
  "mushroom":"kenney_mushrooms/PNG/shroomRedMid.png",
  "stone":"kenney_platformer/PNG/Tiles/rock.png",
  "brick":"kenney_platformer/PNG/Tiles/brickBrown.png",
  "log":"kenney_board_icons/PNG/Default (64px)/resource_wood.png",
  "tree":"platformer_pack/Items/bush.png",
  # 工具 (14)
  "axe":"medieval_fantasy/items/weapon/1.png",
  "shovel":"medieval_fantasy/items/weapon/2.png",
  "hammer":"medieval_fantasy/items/weapon/3.png",
  "spear":"kenney_board_icons/PNG/Default (64px)/bow.png",
  "bow":"kenney_board_icons/PNG/Default (64px)/bow.png",
  "pickaxe":"medieval_fantasy/items/weapon/6.png",
  "whip":"medieval_fantasy/items/weapon/5.png",
  "net":"kenney_board_icons/PNG/Default (64px)/hexagon.png",
  "hook":"kenney_board_icons/PNG/Default (64px)/hand.png",
  "magnet":"kenney_board_icons/PNG/Default (64px)/hexagon_out.png",
  "saw":"kenney_board_icons/PNG/Default (64px)/card_tap.png",
  "key":"sprites/items_deluxe/keyRed.png",
  "ladder":"kenney_platformer/PNG/Tiles/ladderMid.png",
  "rope":"medieval_fantasy/items/weapon/5.png",
  "bucket":"medieval_fantasy/items/barrel.png",
  # 动物 (14)
  "dog":"kenney_animals/PNG/Round/dog.png",
  "horse":"kenney_animals/PNG/Round/horse.png",
  "cat":"kenney_animals/PNG/Round/gorilla.png",
  "mouse":"kenney_animals/PNG/Round/chick.png",
  "bird":"kenney_animals/PNG/Round/duck.png",
  "fish":"kenney_platformer/PNG/Enemies/fishPink.png",
  "sheep":"kenney_animals/PNG/Round/goat.png",
  "pig":"kenney_animals/PNG/Round/pig.png",
  "bear":"kenney_animals/PNG/Round/bear.png",
  "chicken":"kenney_animals/PNG/Round/chicken.png",
  "cow":"kenney_animals/PNG/Round/cow.png",
  "frog":"kenney_animals/PNG/Round/frog.png",
  "fox":"kenney_animals/PNG/Round/gorilla.png",
  "snake":"kenney_animals/PNG/Round/crocodile.png",
  "rabbit":"kenney_animals/PNG/Round/chick.png",
  # 食物 (12)
  "apple":"kenney_board_icons/PNG/Default (64px)/resource_apple.png",
  "cake":"kenney_board_icons/PNG/Default (64px)/resource_wheat.png",
  "bread":"kenney_board_icons/PNG/Default (64px)/resource_planks.png",
  "milk":"kenney_board_icons/PNG/Default (64px)/flask_full.png",
  "cheese":"kenney_board_icons/PNG/Default (64px)/resource_wheat.png",
  "meat":"kenney_board_icons/PNG/Default (64px)/flask_full.png",
  "pie":"kenney_board_icons/PNG/Default (64px)/resource_wheat.png",
  "pizza":"kenney_board_icons/PNG/Default (64px)/resource_wheat.png",
  "egg":"kenney_board_icons/PNG/Default (64px)/resource_apple.png",
  "sugar":"kenney_board_icons/PNG/Default (64px)/resource_planks.png",
  "chocolate":"kenney_board_icons/PNG/Default (64px)/resource_lumber.png",
  "candy":"kenney_board_icons/PNG/Default (64px)/resource_apple.png",
  # 载具 (9)
  "boat":"kenney_vehicles/PNG/Cars/tractor.png",
  "balloon":"kenney_scribble_platformer/PNG/Default/ui_balloon.png",
  "flying_carpet":"kenney_scribble_platformer/PNG/Default/ui_circle.png",
  "jetpack":"kenney_scribble_platformer/PNG/Default/ui_select.png",
  "car":"kenney_vehicles/PNG/Cars/sedan.png",
  "truck":"kenney_vehicles/PNG/Cars/truck.png",
  "helicopter":"kenney_board_icons/PNG/Default (64px)/arrow_rotate.png",
  "train":"kenney_vehicles/PNG/Cars/truck.png",
  "rocket":"kenney_board_icons/PNG/Default (64px)/arrow_right.png",
  # 建筑 (7)
  "door":"kenney_platformer/PNG/Tiles/doorClosed_mid.png",
  "fence":"kenney_platformer/PNG/Tiles/fence.png",
  "cage":"medieval_fantasy/objects/7.png",
  "bridge":"kenney_platformer/PNG/Tiles/bridgeA.png",
  "tower":"kenney_board_icons/PNG/Default (64px)/structure_tower.png",
  "tent":"kenney_board_icons/PNG/Default (64px)/structure_gate.png",
  "wall":"platformer_pack/Tiles/stoneMid.png",
  # 人物 (7)
  "doctor":"kenney_animals/PNG/Round/monkey.png",
  "chef":"kenney_animals/PNG/Round/panda.png",
  "knight":"kenney_animals/PNG/Round/bear.png",
  "soldier":"kenney_animals/PNG/Round/bear.png",
  "king":"kenney_animals/PNG/Round/bear.png",
  "queen":"kenney_animals/PNG/Round/panda.png",
  "pirate":"kenney_animals/PNG/Round/gorilla.png",
  # 收集品 (2)
  "chest":"medieval_fantasy/items/gold-chest-close.png",
  "book":"kenney_board_icons/PNG/Default (64px)/book_closed.png",
}
def get_word_sprite(n,sz=(56,56)):
    p=W.get(n); return fit(ld(p),sz) if p and ld(p) else None

# ═══ 瓦片 ═══
_T={"grass":"platformer_pack/Tiles/grass","dirt":"platformer_pack/Tiles/dirt",
    "stone":"platformer_pack/Tiles/stone","sand":"platformer_pack/Tiles/sand",
    "snow":"platformer_pack/Tiles/snow",
    "brick":"kenney_platformer/PNG/Tiles/brickBrown",
    "crate":"kenney_platformer/PNG/Tiles/boxCrate"}
def get_tile_sprite(tn, piece="Mid"):
    base=_T.get(tn,"platformer_pack/Tiles/grass")
    if tn in ("crate","brick"): r=ld(f"{base}.png"); return r if piece=="Mid" else None
    return ld(f"{base}{piece}.png")

# ═══ HUD ═══
def get_hud(n):
    return ld({"heart_full":"platformer_pack/HUD/hud_heartFull.png",
               "heart_empty":"platformer_pack/HUD/hud_heartEmpty.png"}.get(n,""))

# ═══ NPC ═══
def get_npc_sprite(n): return ld("platformer_pack/Player/p2_stand.png")

# ═══ 背景 ═══
_BG={"school":"backgrounds/misc/school.png","farm":"kenney_platformer/PNG/Backgrounds/colored_grass.png",
     "kitchen":"kenney_platformer/PNG/Backgrounds/colored_desert.png","jungle":"backgrounds/misc/sunsetintheswamp.png",
     "space":"backgrounds/misc/space bg.png","pirate":"backgrounds/misc/cloudsinthedesert.png",
     "snow":"backgrounds/misc/coldmountain.png","circus":"backgrounds/misc/wizardtower.png"}
def get_theme_bg(t):
    s=ld(_BG.get(t,"backgrounds/misc/school.png"))
    return pygame.transform.scale(s,(1280,720)) if s else None

# ═══ 建筑 ═══
_HOUSE={"beige":"kenney_buildings/Tiles/houseBeige","dark":"kenney_buildings/Tiles/houseDark","gray":"kenney_buildings/Tiles/houseGray"}
_ROOF={"red":"kenney_buildings/Tiles/roofRed","grey":"kenney_buildings/Tiles/roofGrey","yellow":"kenney_buildings/Tiles/roofYellow"}
def get_house(c,p): return ld(f"{_HOUSE.get(c,'kenney_buildings/Tiles/houseBeige')}{p}.png")
def get_roof(c,p): return ld(f"{_ROOF.get(c,'kenney_buildings/Tiles/roofRed')}{p}.png")
def get_deco(n): return ld(f"kenney_buildings/Tiles/{n}.png")
def get_shroom(c,p): return ld(f"kenney_mushrooms/PNG/shroom{c.capitalize()}{p}.png")
