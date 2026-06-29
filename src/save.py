"""存档管理 —— 3 槽位 JSON"""
import json
import os
from datetime import datetime
from dataclasses import dataclass, field
from src.core.paths import save_path, save_dir


@dataclass
class SaveSlot:
    slot_id: int = 0
    unlocked: int = 1
    stars: dict = field(default_factory=dict)
    created_at: str = ""
    updated_at: str = ""


class SaveManager:
    def __init__(self):
        self.current_slot = 0
        self.slots: dict[int, SaveSlot] = {}
        self._load()

    def _load(self):
        path = save_path()
        if not os.path.exists(path):
            self.slots = {i: SaveSlot(slot_id=i) for i in range(3)}
            self._save_all()
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            self.slots = {i: SaveSlot(slot_id=i) for i in range(3)}
            self._save_all()
            return
        self.current_slot = data.get("last_slot", 0)
        for sd in data.get("slots", []):
            slot = SaveSlot(
                slot_id=sd.get("slot_id", 0),
                unlocked=sd.get("unlocked", 1),
                stars=sd.get("stars", {}),
                created_at=sd.get("created_at", ""),
                updated_at=sd.get("updated_at", ""),
            )
            self.slots[slot.slot_id] = slot

    def _save_all(self):
        data = {
            "last_slot": self.current_slot,
            "slots": [
                {
                    "slot_id": s.slot_id,
                    "unlocked": s.unlocked,
                    "stars": s.stars,
                    "created_at": s.created_at or datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat(),
                }
                for s in self.slots.values()
            ],
        }
        os.makedirs(save_dir(), exist_ok=True)
        try:
            with open(save_path(), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except IOError:
            pass

    @property
    def unlocked(self) -> int:
        return self.slots.get(self.current_slot, SaveSlot()).unlocked

    def get_stars(self, level_id: str) -> int:
        return self.slots.get(self.current_slot, SaveSlot()).stars.get(level_id, 0)

    def total_stars(self) -> int:
        return sum(self.slots.get(self.current_slot, SaveSlot()).stars.values())

    def complete(self, level_id: str, stars: int):
        slot = self.slots.get(self.current_slot, SaveSlot())
        prev = slot.stars.get(level_id, 0)
        slot.stars[level_id] = max(prev, stars)
        # 解锁下一关
        idx = int(level_id.split("_")[-1]) if "_" in level_id else 0
        if idx + 1 > slot.unlocked:
            slot.unlocked = min(8, idx + 1)
        self._save_all()

    def reset(self, slot_id: int):
        self.slots[slot_id] = SaveSlot(slot_id=slot_id, created_at=datetime.now().isoformat())
        self.current_slot = slot_id
        self._save_all()
