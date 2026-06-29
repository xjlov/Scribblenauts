"""词库数据加载"""
import json
import os
from src.core.paths import word_path


def load_words() -> dict[str, dict]:
    """加载词库 JSON"""
    path = word_path()
    if not os.path.exists(path):
        print(f"[ERROR] Words file not found: {path}")
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"[ERROR] Failed to load words: {e}")
        return {}

    words = data.get("words", [])
    result = {}
    for w in words:
        name = w.get("name", "")
        if not name:
            continue
        tags = w.get("tags", {})
        # 确保 tags 完整
        w["tags"] = {
            "flammable": tags.get("flammable", False),
            "edible": tags.get("edible", False),
            "rideable": tags.get("rideable", False),
            "climbable": tags.get("climbable", False),
            "diggable": tags.get("diggable", False),
            "lightweight": tags.get("lightweight", False),
            "conductive": tags.get("conductive", False),
            "scared_of": tags.get("scared_of", None),
            "provides": tags.get("provides", {}),
        }
        result[name] = w
    print(f"[OK] Loaded {len(result)} words from {path}")
    return result


class WordLibrary:
    """词库管理"""
    def __init__(self):
        self.words: dict[str, dict] = {}
        self._categories: set[str] = set()

    def load(self):
        self.words = load_words()
        self._categories = {w.get("category", "") for w in self.words.values()}

    def get(self, name: str) -> dict | None:
        return self.words.get(name.lower().strip())

    def is_known(self, word: str) -> bool:
        return word.lower().strip() in self.words

    def suggestions(self, prefix: str, max_count: int = 8) -> list[str]:
        prefix = prefix.lower().strip()
        if not prefix:
            return []
        names = sorted(self.words.keys())
        return [n for n in names if n.startswith(prefix)][:max_count]

    def categories(self) -> list[str]:
        return sorted(self._categories)

    @property
    def count(self) -> int:
        return len(self.words)
