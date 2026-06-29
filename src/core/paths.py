"""路径工具：兼容源码 + PyInstaller 打包"""
import os
import sys


def project_root() -> str:
    """返回项目根目录（无论源码还是 PyInstaller）"""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def asset_path(rel: str) -> str:
    """assets/ 下的相对路径 → 绝对路径"""
    return os.path.join(project_root(), "assets", rel)


def word_path() -> str:
    return asset_path("words/words.json")


def save_dir() -> str:
    """Windows: %APPDATA%/ScribblenautsMini/"""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
        return os.path.join(base, "ScribblenautsMini")
    return os.path.join(os.path.expanduser("~"), ".scribblenauts_mini")


def save_path() -> str:
    return os.path.join(save_dir(), "save.json")
