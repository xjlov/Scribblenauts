"""场景物体 — 平台三段瓦片 + 房子 + 蘑菇 + 装饰"""
import math, random, pygame, pymunk
from src.config import COLL_GROUND
from src.gfx.draw import gradient_vertical
from src.gfx.procedural import draw_fire
from src.content.sprite_registry import get_tile_sprite, get_house, get_roof, get_deco, get_shroom, ld
from src.content.sunny_land import get_env_tile, get_platform_pillar_for_tile
from src.content.sprites_atlas import get_tile, get_theme_tile
from src.core.text import get_font

class SceneObject:
    obj_type="platform"
    def __init__(self,x,y,w,h,tile="grass",theme_color=(120,180,100)):
        self.x=x; self.y=y; self.width=w; self.height=h
        self.tile=tile; self.theme_color=theme_color
        self.active=True; self.solid=True; self.alpha=255; self._alpha_v=0
    def get_rect(self):
        return pygame.Rect(int(self.x-self.width//2),int(self.y-self.height//2),self.width,self.height)
    def add_physics(self,physics_world):
        self.body,self.shape=physics_world.add_static_box(self.x,self.y,self.width,self.height)
    def update(self,dt):
        if self._alpha_v!=0:
            self.alpha=max(0,min(255,self.alpha+self._alpha_v*dt))
            if self.alpha==0: self.active=False; self.solid=False
    def render(self,screen,camera_offset=(0,0)):
        if not self.active or self.alpha<=0: return
        cx,cy=camera_offset; rect=self.get_rect(); sx,sy=rect.x-cx,rect.y-cy
        if self.alpha<255:
            surf=pygame.Surface(rect.size,pygame.SRCALPHA)
            self._draw(surf,0,0,rect.w,rect.h); surf.set_alpha(int(self.alpha)); screen.blit(surf,(sx,sy))
        else: self._draw(screen,sx,sy,rect.w,rect.h)
    def _draw(self,surf,x,y,w,h):
        pygame.draw.rect(surf,self.theme_color,(x,y,w,h))

# ═══ Platform — 三段瓦片 ═══
class Platform(SceneObject):
    obj_type="platform"
    def __init__(self,x,y,w,h,tile="grass",theme_color=(120,180,100)):
        _m={"g":"grass","d":"dirt","s":"stone","a":"sand","n":"snow","b":"brick","c":"crate"}
        tn=_m.get(tile,tile)
        super().__init__(x,y,w,h,tn,theme_color)
        # Sunny-land tileset 瓦片：top（顶部装饰） + body1/body2（柱身段）
        self._pillar = get_platform_pillar_for_tile(tn)
        # 原三段瓦片作为后备
        self._tl=get_tile_sprite(tn,"Left"); self._tm=get_tile_sprite(tn,"Mid")
        self._tr=get_tile_sprite(tn,"Right"); self._bd=get_tile_sprite("dirt","Mid")
    def _t(self,surf,img,x,y,w,h):
        if not img: return
        iw,ih=img.get_size()
        if iw<=0 or ih<=0: return
        for tx in range(0,w,iw):
            for ty in range(0,h,ih):
                surf.blit(img,(x+tx,y+ty),(0,0,min(iw,w-tx),min(ih,h-ty)))
    def _draw_pillar(self, surf, x, y, w, h):
        """用 sunny-land 瓦片拼接平台：
        - 顶部 16px：top 瓦片（草/石/雪顶）横向平铺
        - 其余高度：body1/body2 瓦片交替纵向平铺
        - 装饰：左/右/底边做美化
        """
        top = self._pillar.get("top") if self._pillar else None
        body1 = self._pillar.get("body1") if self._pillar else None
        body2 = self._pillar.get("body2") if self._pillar else None
        body = body1 or body2
        if top is None and body is None:
            return False
        top_h = 16 if top is not None else 0
        # 顶（草顶）—— 横向平铺
        if top is not None and h >= top_h:
            tw = top.get_width()
            th = top.get_height()
            for tx in range(0, w, tw):
                surf.blit(top, (x + tx, y), (0, 0, min(tw, w - tx), min(th, top_h)))
        # 柱身 —— 纵向平铺
        body_y = y + top_h
        body_h = h - top_h
        if body is not None and body_h > 0:
            bw = body.get_width()
            bh = body.get_height()
            for ty in range(0, body_h, bh):
                row_tile = body1 if (ty // bh) % 2 == 0 and body2 else body
                for tx in range(0, w, bw):
                    clip_w = min(bw, w - tx)
                    clip_h = min(bh, body_h - ty)
                    if clip_w <= 0 or clip_h <= 0:
                        break
                    surf.blit(row_tile, (x + tx, body_y + ty), (0, 0, clip_w, clip_h))
        # === 美化装饰 ===
        # 1. 顶面高光线（增强立体感）
        if top is not None:
            hl_surf = pygame.Surface((w, 2), pygame.SRCALPHA)
            pygame.draw.line(hl_surf, (255, 255, 255, 140), (0, 0), (w, 0), 1)
            surf.blit(hl_surf, (x, y))
        # 2. 底部暗线（增加底部深度）
        if h > 4:
            bot_surf = pygame.Surface((w, 2), pygame.SRCALPHA)
            pygame.draw.line(bot_surf, (0, 0, 0, 120), (0, 0), (w, 0), 1)
            surf.blit(bot_surf, (x, y + h - 2))
        # 3. 左侧边阴影（左侧暗、右侧亮，模拟光源从右上）
        if h > 8 and w > 12:
            # 左阴影
            left_sh = pygame.Surface((2, h), pygame.SRCALPHA)
            pygame.draw.line(left_sh, (0, 0, 0, 50), (0, 0), (0, h - 1), 2)
            surf.blit(left_sh, (x, y))
            # 右亮线
            right_lh = pygame.Surface((2, h), pygame.SRCALPHA)
            pygame.draw.line(right_lh, (255, 255, 255, 60), (1, 0), (1, h - 1), 1)
            surf.blit(right_lh, (x + w - 2, y))
        return True
    def _draw(self,surf,x,y,w,h):
        # 优先用 sunny-land 瓦片拼接
        if self._pillar and self._draw_pillar(surf, x, y, w, h):
            return
        # 后备：三段瓦片（原 platformer_pack 方案）
        tl,tm,tr,bd=self._tl,self._tm,self._tr,self._bd
        th=min(36,h//3) if h>30 else h; bh=h-th
        if tm:
            if tl and tr and w>200:
                lw=tl.get_width(); rw=tr.get_width()
                self._t(surf,tl,x,y,lw,th); self._t(surf,bd or tm,x,y+th,lw,bh)
                self._t(surf,tm,x+lw,y,w-lw-rw,th); self._t(surf,bd or tm,x+lw,y+th,w-lw-rw,bh)
                self._t(surf,tr,x+w-rw,y,rw,th); self._t(surf,bd or tm,x+w-rw,y+th,rw,bh)
            else:
                self._t(surf,tm,x,y,w,th); self._t(surf,bd or tm,x,y+th,w,bh)
        else:
            pygame.draw.rect(surf,self.theme_color,(x,y,w,h))

# ═══ 山丘/悬崖地形 ═══
class Hill(SceneObject):
    """自然山丘 — 用 grassHillLeft/grassHillRight 拼接"""
    obj_type="hill"
    def __init__(self,x,y,w,h,tile="grass",theme_color=(80,150,50)):
        super().__init__(x,y,w,h,tile,theme_color); self.solid=False
        self._hl=get_tile_sprite(tile,"HillLeft"); self._hr=get_tile_sprite(tile,"HillRight")
    def _draw(self,surf,x,y,w,h):
        hl,hr=self._hl,self._hr
        hw=hl.get_width() if hl else w//2; gap=w-hw*2 if hr else 0
        if hl: surf.blit(hl,(x,y),(0,0,min(hw,w),h))
        if hl and hr:
            if gap>0:
                tm=get_tile_sprite(self.tile,"Mid")
                if tm:
                    for tx in range(hw,w-hw,tm.get_width()): surf.blit(tm,(x+tx,y))
            surf.blit(hr,(x+w-hw,y),(0,0,min(hw,w),h))
        elif hl: surf.blit(pygame.transform.scale(hl,(w,h)),(x,y))
        else: pygame.draw.rect(surf,self.theme_color,(x,y,w,h))

# ═══ 房子 — 三段组合 ═══
class Building(SceneObject):
    obj_type="building"
    def __init__(self,x,y,w,h,color="beige",roof_color="red"):
        super().__init__(x,y,w,h,"house",(200,180,150))
        self.solid=False; self._color=color; self._roof_color=roof_color
        # 预加载各段
        self._tl=get_house(color,"TopLeft"); self._tm=get_house(color,"TopMid"); self._tr=get_house(color,"TopRight")
        self._ml=get_house(color,"MidLeft"); self._mr=get_house(color,"MidRight")
        self._bl=get_house(color,"BottomLeft"); self._bm=get_house(color,"BottomMid"); self._br=get_house(color,"BottomRight")
        self._rl=get_roof(roof_color,"Left"); self._rm=get_roof(roof_color,"Mid"); self._rr=get_roof(roof_color,"Right")
        self._rtl=get_roof(roof_color,"TopLeft"); self._rtm=get_roof(roof_color,"TopMid"); self._rtr=get_roof(roof_color,"TopRight")
        self._chimney=get_deco("chimney")
    def _tile(self,surf,img,x,y,w,h):
        if not img: return
        iw,ih=img.get_size()
        for tx in range(0,w,iw): surf.blit(img,(x+tx,y),(0,0,min(iw,w-tx),min(ih,h)))
    def _draw(self,surf,x,y,w,h):
        # 屋顶层
        rh=50; mh=(h-rh)//2
        rl,rm,rr=self._rl,self._rm,self._rr
        rtl,rtm,rtr=self._rtl,self._rtm,self._rtr
        if rm:
            lw=rl.get_width() if rl else w//3; rw=rr.get_width() if rr else w//3
            self._tile(surf,rtl,x,y,lw,rh//2) if rtl else None
            self._tile(surf,rtm,x+lw,y,w-lw-rw,rh//2) if rtm else None
            self._tile(surf,rtr,x+w-rw,y,rw,rh//2) if rtr else None
            self._tile(surf,rl,x,y+rh//2,lw,rh//2) if rl else None
            self._tile(surf,rm,x+lw,y+rh//2,w-lw-rw,rh//2)
            self._tile(surf,rr,x+w-rw,y+rh//2,rw,rh//2) if rr else None
        # 烟囱
        if self._chimney and rl:
            cw=30; ch=60
            ch_s=pygame.transform.scale(self._chimney,(cw,ch))
            surf.blit(ch_s,(x+w//3+cw,y-ch+rh))
        # 中间层
        ml,mr=self._ml,self._mr
        if ml and mr:
            self._tile(surf,ml,x,y+rh,mh,mh)
            self._tile(surf,mr,x+mh,y+rh,w-mh,mh)
        # 底层
        bl,bm,br=self._bl,self._bm,self._br
        if bm:
            lw=bl.get_width() if bl else w//3; rw=br.get_width() if br else w//3
            self._tile(surf,bl,x,y+rh+mh,lw,mh) if bl else None
            self._tile(surf,bm,x+lw,y+rh+mh,w-lw-rw,mh)
            self._tile(surf,br,x+w-rw,y+rh+mh,rw,mh) if br else None

# ═══ 蘑菇平台 ═══
class Mushroom(SceneObject):
    obj_type="shroom"
    def __init__(self,x,y,w,h,color="brown"):
        super().__init__(x,y,w,h,"shroom",(100,70,50))
        self.solid=False; self._color=color
    def _draw(self,surf,x,y,w,h):
        sl=get_shroom(self._color,"L"); sm=get_shroom(self._color,"M"); sr=get_shroom(self._color,"R")
        if sm:
            lw=sl.get_width() if sl else w//3; rw=sr.get_width() if sr else w//3
            if sl: self._tile(surf,sl,x,y,lw,h)
            self._tile(surf,sm,x+lw,y,w-lw-rw,h)
            if sr: self._tile(surf,sr,x+w-rw,y,rw,h)
    def _tile(self,surf,img,x,y,w,h):
        if not img: return
        for tx in range(0,w,img.get_width()):
            surf.blit(img,(x+tx,y),(0,0,min(img.get_width(),w-tx),min(img.get_height(),h)))

# ═══ 其他 ═══
class Wall(SceneObject):
    obj_type="wall"
    def _draw(self,surf,x,y,w,h):
        s=get_tile_sprite("stone","Mid")
        if s:
            for tx in range(0,w,s.get_width()):
                for ty in range(0,h,s.get_height()):
                    surf.blit(s,(x+tx,y+ty),(0,0,min(s.get_width(),w-tx),min(s.get_height(),h-ty)))
        else: pygame.draw.rect(surf,(130,130,160),(x,y,w,h))

class Tree(SceneObject):
    obj_type="tree"
    def __init__(self,x,y,w=80,h=140,theme_color=(80,160,60)):
        super().__init__(x,y,w,h,"tree",theme_color)
        self.solid=False  # 纯装饰，不挡路
        self.felled=False
        # 优先用 sunny-land 真实树精灵（绿色树冠 + 棕色树干）
        # 后备：用程序绘制的小树
        self._sprite = get_env_tile("tree") or get_tile_sprite("crate","Mid") or get_tile_sprite("grass","Mid")
    def _draw(self,surf,x,y,w,h):
        if self.felled: return
        s=self._sprite
        if s:
            # 适配：保持比例缩放到目标高（让树干对齐底部）
            target_h = min(h, w * 3)  # 树比宽高
            scale = target_h / s.get_height()
            target_w = max(1, int(s.get_width() * scale))
            scaled = pygame.transform.scale(s, (target_w, target_h))
            # 居中放在 rect 内
            surf.blit(scaled, (x + (w - target_w) // 2, y + h - target_h))
        else: pygame.draw.rect(surf,self.theme_color,(x,y,w,h))

class River(SceneObject):
    obj_type="river"
    def __init__(self,x,y,w=200,h=50):
        super().__init__(x,y,w,h,"river",(50,100,200))
        self.solid=False; self._sprite=get_tile_sprite("water","Mid")
    def _draw(self,surf,x,y,w,h):
        s=self._sprite
        if s:
            for tx in range(0,w,s.get_width()):
                for ty in range(0,h,s.get_height()):
                    surf.blit(s,(x+tx,y+ty))

class Pit(SceneObject):
    obj_type="pit"
    def __init__(self,x,y,w=120,h=60):
        super().__init__(x,y,w,h,"pit",(30,30,30))
        self.solid=False; self.filled=False
    def _draw(self,surf,x,y,w,h):
        pygame.draw.rect(surf,(30,30,30),(x,y,w,h))
        pygame.draw.rect(surf,(10,10,10),(x,y,w-2,h-2),1)

class Door(SceneObject):
    obj_type="door"
    def __init__(self,x,y,w=60,h=120):
        super().__init__(x,y,w,h,"door",(140,100,60))
        self.locked=True; self._sprite=get_tile_sprite("door","Mid")
    def _draw(self,surf,x,y,w,h):
        if self._sprite: surf.blit(pygame.transform.scale(self._sprite,(w,h)),(x,y))
        else: pygame.draw.rect(surf,(90,60,30),(x,y,w,h))
        if self.locked:
            pygame.draw.circle(surf,(240,200,60),(x+w*3//4,y+h//2),5)

class Fence(SceneObject):
    obj_type="fence"
    def __init__(self,x,y,w,h,theme_color=(170,130,70)):
        super().__init__(x,y,w,h,"fence",theme_color)
        self._sprite=get_tile_sprite("fence","Mid")
    def _draw(self,surf,x,y,w,h):
        if self._sprite: surf.blit(pygame.transform.scale(self._sprite,(w,h)),(x,y))
        else: pygame.draw.rect(surf,self.theme_color,(x,y,w,h))

class Cage(SceneObject):
    obj_type="cage"
    def __init__(self,x,y,w=80,h=100):
        super().__init__(x,y,w,h,"cage",(100,100,110))
        self.locked=True; self._sprite=ld("medieval_fantasy/objects/7.png")
    def _draw(self,surf,x,y,w,h):
        if self._sprite: surf.blit(pygame.transform.scale(self._sprite,(w,h)),(x,y))
        else: pygame.draw.rect(surf,(60,60,70),(x,y,w,h))

class FireRing(SceneObject):
    obj_type="fire_ring"
    def __init__(self,x,y,w=80,h=50,damage=1):
        super().__init__(x,y,w,h,"fire_ring",(255,100,30))
        self.solid=False; self.damage=damage; self._phase=0; self.extinguished=False
    def _draw(self,surf,x,y,w,h):
        cx,cy=x+w//2,y+h//2; r=max(8,w//4)
        if self.extinguished:
            pygame.draw.circle(surf,(50,50,50),(cx,cy),r); return
        for i in range(7):
            a=i*(2*math.pi/7)+self._phase*0.4
            fx=cx+math.cos(a)*r*0.7; fy=cy+math.sin(a)*r*0.4
            sz=max(6,int(10+5*math.sin(self._phase*6+i)))
            pygame.draw.circle(surf,(200,60,10),(int(fx),int(fy)),sz)
            pygame.draw.circle(surf,(250,130,20),(int(fx),int(fy-1)),max(3,sz-2))
            pygame.draw.circle(surf,(255,220,80),(int(fx),int(fy-2)),max(2,(sz-4)//2))
    def update(self,dt): super().update(dt); self._phase+=dt

class IceBlock(SceneObject):
    obj_type="ice_block"
    def __init__(self,x,y,w=80,h=80):
        super().__init__(x,y,w,h,"ice_block",(180,220,240))
        self.melted=False; self._s=ld("medieval_fantasy/items/element/2.png")
    def _draw(self,surf,x,y,w,h):
        if self.melted: return
        if self._s: surf.blit(pygame.transform.scale(self._s,(w,h)),(x,y))
        else: pygame.draw.rect(surf,self.theme_color,(x,y,w,h))

class SandPile(SceneObject):
    obj_type="sand_pile"
    def __init__(self,x,y,w=60,h=40):
        super().__init__(x,y,w,h,"sand_pile",(220,200,140))
        self._s=get_tile_sprite("sand","Mid")
    def _draw(self,surf,x,y,w,h):
        if self._s: surf.blit(pygame.transform.scale(self._s,(w,h)),(x,y))
        else: pygame.draw.ellipse(surf,self.theme_color,(x,y,w,h))

# ═══ TaskObject ═══
class TaskObject(SceneObject):
    obj_type="task"
    def __init__(self,x,y,kind:str,w=40,h=40,label:str=""):
        super().__init__(x,y,w,h,"task",(200,200,100))
        self.solid=False; self.task_kind=kind; self.label=label; self.completed=False
        self.bob_t=random.Random(hash((x,y,kind))&0xFFFF).uniform(0,6.28); self.anim_phase=0.0
    def update(self,dt):
        super().update(dt); self.anim_phase+=dt
        self._alpha_v=-300 if self.completed else 0
    def _draw(self,surf,x,y,w,h):
        if not self.active: return
        cx,cy=x+w//2,y+h//2
        bob=int(math.sin(self.bob_t+self.anim_phase*2)*3) if not self.completed else 0
        if self.label and not self.completed:
            font=get_font(12); lbl=font.render(self.label,True,(255,255,200))
            for dx,dy in[(-1,0),(1,0),(0,-1),(0,1)]:
                out=font.render(self.label,True,(0,0,0)); surf.blit(out,(cx-lbl.get_width()//2+dx,cy-h+dy))
            surf.blit(lbl,(cx-lbl.get_width()//2,cy-h))
        tk=self.task_kind
        if tk=="chest": self._dr(surf,cx,cy,bob,ld("medieval_fantasy/items/gold-chest-close.png"),36,28,False)
        elif tk=="book": self._dr(surf,cx,cy,bob,ld("kenney_board_icons/PNG/Default (64px)/book_closed.png"),22,22,False)
        elif tk=="sheep" or tk=="pig":
            # goat/pig from kenney_animals
            s=ld("kenney_animals/PNG/Round/pig.png")
            if not s: s=ld("kenney_animals/PNG/Round/goat.png")
            if s: surf.blit(pygame.transform.scale(s,(44,44)),(cx-22+bob,cy-22))
            else:
                from src.gfx.procedural import draw_sheep
                surf.blit(draw_sheep(44,44,self.anim_phase),(cx-22+bob,cy-22))
        elif tk=="lion":
            r=18
            for i in range(8): pygame.draw.circle(surf,(200,140,40),(cx+bob+int(math.cos(i*math.pi/4)*r*.7),cy+int(math.sin(i*math.pi/4)*r*.5)),14)
            pygame.draw.circle(surf,(240,200,100),(cx+bob,cy),14)
            pygame.draw.circle(surf,(40,30,20),(cx+bob-5,cy-3),2); pygame.draw.circle(surf,(40,30,20),(cx+bob+5,cy-3),2)
        elif tk=="hay": self._draw_hay(surf,cx,cy,bob)
        elif tk=="fire_pile": self._draw_fire_pile(surf,cx,cy,bob)
        elif tk=="antenna":
            pygame.draw.rect(surf,(180,180,200),(cx-1+bob,cy-24,2,32))
            pulse=(math.sin(self.anim_phase*4)+1)/2
            s2=pygame.Surface((44,44),pygame.SRCALPHA)
            pygame.draw.circle(s2,(120,200,255,int(200*pulse)),(22,22),20,2)
            surf.blit(s2,(cx+bob-22,cy-24-22))
        elif tk=="balloon": self._dr(surf,cx,cy,bob,ld("kenney_scribble_platformer/PNG/Default/ui_balloon.png"),20,28,True)
        elif tk=="cake": self._dr(surf,cx,cy,bob,ld("kenney_board_icons/PNG/Default (64px)/resource_wheat.png"),28,16,False)
        elif tk=="target":
            if self.label and "庄稼" in self.label: self._draw_crop(surf,cx,cy,bob)
            else: self._draw_gem(surf,cx,cy,bob)
        if self.completed:
            chk=pygame.Surface((40,40),pygame.SRCALPHA)
            pygame.draw.circle(chk,(100,220,100,220),(20,20),16)
            pygame.draw.line(chk,(255,255,255),(12,20),(18,26),3)
            pygame.draw.line(chk,(255,255,255),(18,26),(28,14),3)
            chk.set_alpha(int(self.alpha)); surf.blit(chk,(cx-20,cy-20))
    def _dr(self,surf,cx,cy,bob,sprite,tw,th,sway):
        if sprite:
            s=pygame.transform.scale(sprite,(tw,th))
            x=cx-tw//2+bob+(int(math.sin(self.anim_phase*2)*3) if sway else 0)
            surf.blit(s,(x,cy-th//2))
    def _draw_gem(self,surf,cx,cy,bob):
        g=ld("medieval_fantasy/items/gold-&-gem/gem-3.png")
        if g: surf.blit(pygame.transform.scale(g,(24,24)),(cx-12+bob,cy-12))
        else: pygame.draw.circle(surf,(255,220,50),(cx+bob,cy),8)
    def _draw_crop(self,surf,cx,cy,bob):
        ww,hh=36,18; bx,by=cx-ww//2+bob,cy-hh//2
        pygame.draw.rect(surf,(120,80,40),(bx,by,ww,hh),border_radius=3)
        for i in range(4):
            sx=bx+4+i*9; sy=by-2
            pygame.draw.line(surf,(60,140,40),(sx,sy+4),(sx,sy),1)
    def _draw_hay(self,surf,cx,cy,bob):
        pygame.draw.ellipse(surf,(220,180,90),(cx-16+bob,cy-4,32,14))
        for i in range(6):
            x=cx-12+i*5+bob; pygame.draw.line(surf,(140,100,40),(x,cy-2),(x+1,cy+8),1)
    def _draw_fire_pile(self,surf,cx,cy,bob):
        pygame.draw.rect(surf,(100,65,35),(cx-16+bob,cy,32,14),border_radius=3)
        pygame.draw.rect(surf,(130,85,45),(cx-14+bob,cy+2,28,10),border_radius=2)
        for ox in(-5,5): pygame.draw.rect(surf,(110,70,35),(cx+ox-2+bob,cy-3,4,14))
        fire_s=draw_fire(26,30,self.anim_phase); surf.blit(fire_s,(cx-13+bob,cy-26))
