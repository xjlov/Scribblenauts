"""Expand words.json with 27 new words"""
import json

with open("assets/words/words.json", encoding="utf-8") as f:
    d = json.load(f)

new_words = [
    # food (6)
    dict(name="pie",display="Pie",category="food",tags={"flammable":False,"edible":True,"rideable":False,"scared_of":None,"provides":{"food":0.6}},physics={"weight":0.4,"size":"medium","shape":"circle"},color=[220,160,80]),
    dict(name="pizza",display="Pizza",category="food",tags={"flammable":False,"edible":True,"rideable":False,"scared_of":None,"provides":{"food":0.8}},physics={"weight":0.6,"size":"medium","shape":"circle"},color=[240,180,100]),
    dict(name="egg",display="Egg",category="food",tags={"flammable":False,"edible":True,"rideable":False,"scared_of":None,"provides":{"food":0.2}},physics={"weight":0.1,"size":"small","shape":"circle"},color=[250,240,200]),
    dict(name="sugar",display="Sugar",category="food",tags={"flammable":False,"edible":True,"rideable":False,"scared_of":None,"provides":{"food":0.1}},physics={"weight":0.3,"size":"small","shape":"rect"},color=[250,250,250]),
    dict(name="chocolate",display="Chocolate",category="food",tags={"flammable":False,"edible":True,"rideable":False,"scared_of":None,"provides":{"food":0.5}},physics={"weight":0.2,"size":"small","shape":"rect"},color=[120,60,30]),
    dict(name="candy",display="Candy",category="food",tags={"flammable":False,"edible":True,"rideable":False,"scared_of":None,"provides":{"food":0.3}},physics={"weight":0.1,"size":"small","shape":"circle"},color=[255,100,200]),
    # weapon/tool (5)
    dict(name="whip",display="Whip",category="tool",tags={"flammable":True,"edible":False,"rideable":False,"scared_of":None,"provides":{"herds":1.0}},physics={"weight":0.3,"size":"medium","shape":"rect"},color=[180,140,100]),
    dict(name="net",display="Net",category="tool",tags={"flammable":True,"edible":False,"rideable":False,"scared_of":None,"provides":{"traps":1.0}},physics={"weight":0.8,"size":"medium","shape":"rect"},color=[160,180,200]),
    dict(name="hook",display="Hook",category="tool",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{"grabs":1.0}},physics={"weight":0.5,"size":"small","shape":"rect"},color=[120,120,130]),
    dict(name="magnet",display="Magnet",category="tool",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{"attracts":1.0}},physics={"weight":0.8,"size":"medium","shape":"rect"},color=[180,40,40]),
    dict(name="saw",display="Saw",category="tool",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{"cuts":1.0}},physics={"weight":0.8,"size":"medium","shape":"rect"},color=[150,150,160]),
    # animal (5)
    dict(name="fox",display="Fox",category="animal",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{}},physics={"weight":2.0,"size":"medium","shape":"rect"},color=[220,120,40]),
    dict(name="bear",display="Bear",category="animal",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{"protection":0.8}},physics={"weight":12.0,"size":"large","shape":"rect"},color=[140,100,60]),
    dict(name="snake",display="Snake",category="animal",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{}},physics={"weight":0.5,"size":"small","shape":"rect"},color=[80,180,80]),
    dict(name="frog",display="Frog",category="animal",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{}},physics={"weight":0.2,"size":"small","shape":"circle"},color=[60,200,60]),
    dict(name="rabbit",display="Rabbit",category="animal",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{}},physics={"weight":1.0,"size":"small","shape":"circle"},color=[240,230,220]),
    # vehicle (2)
    dict(name="train",display="Train",category="vehicle",tags={"flammable":True,"edible":False,"rideable":True,"scared_of":None,"provides":{"transport":2.0}},physics={"weight":30.0,"size":"large","shape":"rect"},color=[60,60,60]),
    dict(name="rocket",display="Rocket",category="vehicle",tags={"flammable":False,"edible":False,"rideable":True,"scared_of":None,"provides":{"flight":1.5}},physics={"weight":3.0,"size":"medium","shape":"rect"},color=[200,200,220]),
    # building (3)
    dict(name="bridge",display="Bridge",category="building",tags={"flammable":True,"edible":False,"rideable":False,"scared_of":None,"provides":{"crosses":1.0}},physics={"weight":10.0,"size":"large","shape":"rect"},color=[160,120,80]),
    dict(name="tower",display="Tower",category="building",tags={"flammable":True,"edible":False,"rideable":False,"scared_of":None,"provides":{"height":1.0}},physics={"weight":15.0,"size":"large","shape":"rect"},color=[180,170,150]),
    dict(name="tent",display="Tent",category="building",tags={"flammable":True,"edible":False,"rideable":False,"scared_of":None,"provides":{"shelter":0.5}},physics={"weight":2.0,"size":"medium","shape":"rect"},color=[200,180,100]),
    # nature (3)
    dict(name="stone",display="Stone",category="nature",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{}},physics={"weight":5.0,"size":"medium","shape":"circle"},color=[140,140,150]),
    dict(name="brick",display="Brick",category="nature",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{}},physics={"weight":2.0,"size":"medium","shape":"rect"},color=[180,120,80]),
    dict(name="log",display="Log",category="nature",tags={"flammable":True,"edible":False,"rideable":False,"scared_of":None,"provides":{"fuel":0.5}},physics={"weight":3.0,"size":"medium","shape":"rect"},color=[120,80,40]),
    # person (3)
    dict(name="king",display="King",category="person",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{"leadership":1.0}},physics={"weight":4.0,"size":"medium","shape":"rect"},color=[180,130,50]),
    dict(name="queen",display="Queen",category="person",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{"leadership":1.0}},physics={"weight":4.0,"size":"medium","shape":"rect"},color=[200,100,200]),
    dict(name="pirate",display="Pirate",category="person",tags={"flammable":False,"edible":False,"rideable":False,"scared_of":None,"provides":{"protection":0.5}},physics={"weight":4.0,"size":"medium","shape":"rect"},color=[100,50,50]),
]

existing = {w["name"] for w in d["words"]}
added = 0
for w in new_words:
    if w["name"] not in existing:
        d["words"].append(w)
        added += 1

with open("assets/words/words.json", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)

print(f"Added {added} words. Total: {len(d['words'])}")
