#!/usr/bin/env python3
"""
asset_downloader.py — Scribblenauts 素材下载 & 整理脚本
=======================================================
功能：
  1. 从 Kenney / OpenGameArt 下载素材 ZIP
  2. 自动解压到 assets/ 目录
  3. 整理本地已有的 素材/ 目录到项目结构
  4. 生成素材清单 JSON（供游戏加载时使用）

用法：
  python asset_downloader.py              # 下载全部远程素材
  python asset_downloader.py --offline    # 只整理本地 素材/ 目录
  python asset_downloader.py --list       # 列出所有已配置的下载源
"""

import os
import sys
import json
import zipfile
import shutil
import hashlib
from pathlib import Path
from urllib.request import urlretrieve, urlopen
from urllib.error import URLError, HTTPError

# ─── 项目路径 ───────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent
ASSET_DIR = PROJECT_ROOT / "assets"
MATERIAL_DIR = PROJECT_ROOT / "素材"          # 已有本地素材
DOWNLOAD_DIR = PROJECT_ROOT / "downloads"     # 下载缓存

# ─── 远程素材包配置 ─────────────────────────────────────────
# 格式：{ "name": "分类/包名", "url": "直链zip", "category": "用途" }
REMOTE_PACKS = {
    # ── Kenney 素材 ──
    "kenney_scribble_platformer": {
        "name": "scribble-platformer",
        "url": "https://kenney.nl/content/3-assets/2022/07/scribble-platformer.zip",
        "category": "platformer",
        "note": "手绘风格平台游戏素材（与 Scribblenauts 美术风格契合）",
    },
    "kenney_ui_pack": {
        "name": "kenney-ui-pack",
        "url": "https://kenney.nl/content/3-assets/2022/07/ui-pack-rpg.zip",
        "category": "ui",
        "note": "RPG 风格 UI 组件（按钮/面板/图标）",
    },
    "kenney_particle_pack": {
        "name": "kenney-particle-pack",
        "url": "https://kenney.nl/content/3-assets/2022/07/particle-pack.zip",
        "category": "fx",
        "note": "粒子特效精灵图（火/烟/星尘等）",
    },
    "kenney_1bit_platformer": {
        "name": "1-bit-platformer",
        "url": "https://kenney.nl/content/3-assets/2023/06/1-bit-platformer.zip",
        "category": "platformer",
        "note": "1-bit 平台游戏素材（简洁像素风）",
    },
    "kenney_fantasy_town": {
        "name": "fantasy-town",
        "url": "https://kenney.nl/content/3-assets/2024/01/fantasy-town-kit.zip",
        "category": "background",
        "note": "幻想小镇背景素材",
    },
    # ── 备用（如果上面链接失效，用 GitHub release）──
}

# ─── 本地素材映射（素材/ → pygame/assets/）────────────────
# 把已有的中文目录素材整理到项目结构
LOCAL_MAPPINGS = [
    # (源目录, 目标子目录, 过滤后缀)
    ("Platformer Art Complete Pack/Base pack/Player",   "sprites/player",     [".png"]),
    ("Platformer Art Complete Pack/Base pack/Enemies",   "sprites/enemies",    [".png"]),
    ("Platformer Art Complete Pack/Base pack/Items",     "sprites/items",      [".png"]),
    ("Platformer Art Complete Pack/Base pack/Tiles",     "tiles/ground",       [".png"]),
    ("Platformer Art Complete Pack/Base pack/HUD",       "ui/hud",             [".png"]),
    ("Platformer Art Complete Pack/Base pack/Vector",    "backgrounds/vector", [".png", ".svg"]),
    ("platformerGraphicsDeluxe_Updated/HUD",             "ui/hud_deluxe",      [".png"]),
    ("platformerGraphicsDeluxe_Updated/Tiles",           "tiles/deluxe",       [".png"]),
    ("platformerGraphicsDeluxe_Updated/Items",           "sprites/items_deluxe", [".png"]),
    ("platformerGraphicsDeluxe_Updated/Player",          "sprites/player_deluxe", [".png"]),
    ("platformerGraphicsDeluxe_Updated/Enemies",         "sprites/enemies_deluxe", [".png"]),
    ("Sunny-land-assets-files",                          "tiles/sunny_land",   [".png"]),
    ("parallax-layers",                                  "backgrounds/parallax", [".png"]),
    ("cute_cloud_game_ornament",                         "backgrounds/clouds",  [".png"]),
    ("background",                                       "backgrounds/misc",    [".png"]),
    ("character",                                        "sprites/characters",  [".png"]),
    ("animal",                                           "sprites/animals",     [".png"]),
    ("PNG",                                              "sprites/misc",        [".png"]),
    ("redhairBoy",                                       "sprites/characters",  [".png"]),
    ("CuteSistersGFX",                                   "sprites/characters",  [".png"]),
    ("detective_items",                                  "sprites/items_misc",  [".png"]),
    ("racing_bus_game_character",                        "sprites/vehicles",    [".png"]),
    # 2d misc 子目录（按主题归类）
    ("2d misc/medieval-fantasy",                         "sprites/medieval",    [".png"]),
    ("2d misc/ninja-adventure",                          "sprites/ninja",       [".png"]),
    ("2d misc/prehistoric-platformer",                   "sprites/prehistoric", [".png"]),
    ("2d misc/rpg-battle-system",                        "sprites/rpg",         [".png"]),
    ("2d misc/space-shooter",                            "sprites/space",       [".png"]),
    ("2d misc/top-down-shooter",                         "sprites/shooter",     [".png"]),
    ("2d misc/western-fps-2d",                           "sprites/western",     [".png"]),
    ("rpg-battle-system-part-2_2d_1-31-17",              "sprites/rpg_part2",   [".png"]),
]

# ─── 工具函数 ────────────────────────────────────────────────

def ensure_dir(path: Path):
    """确保目录存在。"""
    path.mkdir(parents=True, exist_ok=True)
    return path


def file_md5(path: Path) -> str:
    """计算文件 MD5（用于去重）。"""
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path, retries: int = 2) -> bool:
    """下载文件，带重试 + 进度条。"""
    ensure_dir(dest.parent)

    for attempt in range(retries + 1):
        try:
            print(f"  [v] 下载中... {url}")
            # 先获取文件大小
            try:
                with urlopen(url, timeout=30) as resp:
                    total = int(resp.headers.get("Content-Length", 0))
            except Exception:
                total = 0

            def _report(block_num, block_size, total_size):
                if total_size > 0:
                    pct = min(100, block_num * block_size * 100 // total_size)
                    print(f"\r  [{pct:3d}%] {block_num * block_size // 1024:,} KB", end="", flush=True)

            urlretrieve(url, dest, reporthook=_report if total > 0 else None)
            print()  # 换行
            if dest.stat().st_size > 0:
                return True
        except (URLError, HTTPError, ConnectionError) as e:
            print(f"\n  [!] 第 {attempt+1}/{retries+1} 次尝试失败: {e}")
            if attempt < retries:
                print(f"  [R] 3 秒后重试...")
                import time; time.sleep(3)
    return False


def extract_zip(zip_path: Path, dest_dir: Path, flatten: bool = False) -> int:
    """解压 ZIP，返回解压文件数。flatten=True 则忽略子目录。"""
    ensure_dir(dest_dir)
    count = 0
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            for member in z.namelist():
                # 跳过目录条目和隐藏文件
                if member.endswith("/") or os.path.basename(member).startswith("."):
                    continue
                target = dest_dir / (os.path.basename(member) if flatten else member)
                ensure_dir(target.parent)
                with z.open(member) as src, open(target, "wb") as dst:
                    dst.write(src.read())
                count += 1
        return count
    except zipfile.BadZipFile:
        print(f"  [!] 损坏的 ZIP 文件: {zip_path}")
        return 0


# ─── 下载模式 ────────────────────────────────────────────────

def cmd_download(packs: list[str] | None = None):
    """下载远程素材包。"""
    packs_to_get = packs or list(REMOTE_PACKS.keys())
    ensure_dir(DOWNLOAD_DIR)

    results = []
    for key in packs_to_get:
        if key not in REMOTE_PACKS:
            print(f"[!] 未知素材包: {key}")
            continue

        info = REMOTE_PACKS[key]
        print(f"\n{'='*60}")
        print(f"[*] {info['name']}  ({info['category']})")
        print(f"     {info['note']}")

        # 下载
        zip_name = f"{key}.zip"
        zip_path = DOWNLOAD_DIR / zip_name

        if zip_path.exists():
            print(f"  [OK] 已有缓存: {zip_path}")
        else:
            if not download_file(info["url"], zip_path):
                print(f"  [X] 下载失败，跳过")
                results.append({"pack": key, "status": "download_failed"})
                continue

        # 解压
        dest = ASSET_DIR / info["category"] / info["name"]
        if dest.exists():
            print(f"  [i] 目标目录已存在，跳过解压 (删除后重试: {dest})")
            results.append({"pack": key, "status": "already_exists", "dest": str(dest)})
            continue

        count = extract_zip(zip_path, dest)
        print(f"  [OK] 解压完成: {count} 个文件 -> {dest}")
        results.append({"pack": key, "status": "ok", "files": count, "dest": str(dest)})

    # 汇总
    print(f"\n{'='*60}")
    ok = sum(1 for r in results if r["status"] == "ok")
    skip = sum(1 for r in results if r["status"] == "already_exists")
    fail = sum(1 for r in results if r["status"] == "download_failed")
    print(f"完成: {ok} 成功, {skip} 跳过, {fail} 失败")
    return results


# ─── 离线模式 ────────────────────────────────────────────────

def cmd_offline():
    """整理本地 素材/ 目录到 pygame/assets/。"""
    if not MATERIAL_DIR.exists():
        print(f"[!] 素材目录不存在: {MATERIAL_DIR}")
        return []

    results = []
    total_files = 0

    for src_rel, dest_rel, exts in LOCAL_MAPPINGS:
        src = MATERIAL_DIR / src_rel
        if not src.exists():
            results.append({"src": src_rel, "status": "src_missing"})
            continue

        dest = ensure_dir(ASSET_DIR / dest_rel)
        files = []

        for ext in exts:
            for f in sorted(src.rglob(f"*{ext}")):
                # 跳过隐藏文件
                if f.name.startswith("."):
                    continue
                files.append(f)

        if not files:
            results.append({"src": src_rel, "status": "no_files"})
            continue

        copied = 0
        for f in files:
            # 保持相对子目录结构
            try:
                rel = f.relative_to(src)
            except ValueError:
                rel = f.name
            target = dest / rel
            ensure_dir(target.parent)
            if not target.exists():
                shutil.copy2(f, target)
                copied += 1

        total_files += copied
        status = "ok" if copied > 0 else "all_exist"
        print(f"  [{status:10s}] {src_rel} → {dest_rel} ({copied} 个新文件)")
        results.append({"src": src_rel, "dest": dest_rel, "status": status, "files": copied})

    print(f"\n离线整理完成: {total_files} 个新文件复制到 {ASSET_DIR}")
    return results


# ─── 生成清单 ────────────────────────────────────────────────

def cmd_generate_manifest():
    """扫描 pygame/assets/ 生成资产清单 JSON。"""
    if not ASSET_DIR.exists():
        print(f"[!] assets 目录不存在: {ASSET_DIR}")
        return

    manifest = {"generated_at": "", "categories": {}}

    from datetime import datetime
    manifest["generated_at"] = datetime.now().isoformat()

    for category_dir in sorted(ASSET_DIR.iterdir()):
        if not category_dir.is_dir():
            continue
        cat_name = category_dir.name
        cat_files = {}
        for f in sorted(category_dir.rglob("*")):
            if f.is_file() and not f.name.startswith("."):
                rel = str(f.relative_to(ASSET_DIR)).replace("\\", "/")
                cat_files[rel] = {
                    "size": f.stat().st_size,
                    "ext": f.suffix.lower(),
                }
        if cat_files:
            manifest["categories"][cat_name] = {
                "count": len(cat_files),
                "files": cat_files,
            }

    manifest_path = ASSET_DIR / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    total = sum(c["count"] for c in manifest["categories"].values())
    print(f"[OK] 清单已生成: {manifest_path}")
    print(f"    {len(manifest['categories'])} 个分类, {total} 个文件")
    return manifest


# ─── 列出可用源 ──────────────────────────────────────────────

def cmd_list():
    """列出所有已配置的下载源和本地映射。"""
    print(f"\n{'='*60}")
    print("[R] 远程素材包（可下载）")
    print(f"{'='*60}")
    for key, info in REMOTE_PACKS.items():
        print(f"  [{key}]")
        print(f"    名称: {info['name']}")
        print(f"    分类: {info['category']}")
        print(f"    说明: {info['note']}")
        print(f"    URL : {info['url'][:80]}...")
        print()

    print(f"\n{'='*60}")
    print("[F] 本地素材映射（离线模式）")
    print(f"{'='*60}")
    for src, dest, exts in LOCAL_MAPPINGS:
        exists = "Y" if (MATERIAL_DIR / src).exists() else "N"
        print(f"  [{exists}] {src}")
        print(f"        → {dest}  ({', '.join(exts)})")


# ─── 主入口 ──────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Scribblenauts 素材下载 & 整理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python asset_downloader.py                    # 下载所有远程素材 + 整理本地
  python asset_downloader.py --offline          # 只整理本地 素材/ 目录
  python asset_downloader.py --download-only    # 只下载远程素材
  python asset_downloader.py --list             # 列出可用素材源
  python asset_downloader.py --manifest         # 生成素材清单 JSON
  python asset_downloader.py --pack kenney_ui_pack  # 只下载指定包
        """,
    )
    parser.add_argument("--offline", action="store_true",
                        help="仅整理本地 素材/ 目录，不下载")
    parser.add_argument("--download-only", action="store_true",
                        help="仅下载远程素材，不整理本地")
    parser.add_argument("--list", action="store_true",
                        help="列出所有已配置的下载源")
    parser.add_argument("--manifest", action="store_true",
                        help="扫描 assets/ 生成 manifest.json")
    parser.add_argument("--pack", type=str, nargs="*",
                        help="只下载指定的素材包（可多个）")
    parser.add_argument("--all", action="store_true",
                        help="下载 + 整理 + 生成清单（全流程）")

    args = parser.parse_args()

    if args.list:
        cmd_list()
        sys.exit(0)

    if args.manifest:
        cmd_generate_manifest()
        sys.exit(0)

    # 默认行为：下载 + 整理
    do_download = not args.offline
    do_organize = not args.download_only

    print("[=== Scribblenauts 素材下载 & 整理工具 ===]")

    if do_download and REMOTE_PACKS:
        print("\n>> Phase 1: 下载远程素材")
        packs = args.pack if args.pack else None
        cmd_download(packs)

    if do_organize:
        print("\n>> Phase 2: 整理本地素材")
        cmd_offline()

    # 最后生成清单
    if ASSET_DIR.exists():
        print("\n>> Phase 3: 生成素材清单")
        cmd_generate_manifest()

    print(f"\n[OK] 全部完成! 素材目录: {ASSET_DIR}")
