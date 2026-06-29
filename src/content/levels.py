"""关卡加载器 — 从 assets/levels/*.json 读取"""
import json, os
from src.config import GROUND_Y, GRAVITY_DEFAULT, GRAVITY_SPACE
from src.core.paths import asset_path

class LevelManager:
    def __init__(self):
        self.levels: list[dict] = []
        self._load_all()

    def _load_all(self):
        d = asset_path("levels")
        if not os.path.exists(d):
            self.levels = []
            return
        files = sorted([f for f in os.listdir(d) if f.endswith(".json")])
        for f in files:
            path = os.path.join(d, f)
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                data["gravity"] = GRAVITY_SPACE if data.get("gravity") == "space" else GRAVITY_DEFAULT
                self.levels.append(data)
            except Exception as e:
                print(f"[WARN] Failed to load {f}: {e}")

    def count(self) -> int:
        return len(self.levels)

    def get(self, i: int) -> dict | None:
        if 0 <= i < len(self.levels):
            return self.levels[i]
        return None
