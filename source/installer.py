from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import string
import subprocess
import sys
import time
import tempfile
from pathlib import Path

import UnityPy
from native_patch import patch_bytes


PATCH_NAME = "Lyrica 简体中文补丁"
PATCH_VERSION = "1.1"
GAME_VERSION = "1.1.0"
GAME_BUILD = "1006"
ORIGINAL_SHA256 = "063d4a1538d3a3ab6ed7a670f93edbfbf646008bb74ae1fa8ec07506499e1201"
PATCHED_BUNDLE_SHA = "b92d9fbd2e99b7d8414ede1459fec58da631ca051b6d006c15a75cede17bd7c8"
ORIGINAL_DLL_SHA = "4f7d645c1ed1e8e10b47c8a2c84deff436af2758f02cf95d3538d6b290105dc8"
PATCHED_DLL_SHA = "edfe3537a02b123ff2a7bff6bdbe5f9125fbe86447f44881c22a08677f3918d8"
BUNDLE_RELATIVE = Path("Lyrica_Data") / "data.unity3d"
BACKUP_SUFFIX = ".zhpatch.backup"
MANIFEST_NAME = "Lyrica_zh-Hans_patch.json"
TARGETS = {
    "strings.zh-Hans": "strings.zh-Hans.csv",
    "tips.zh-Hans": "tips.zh-Hans.csv",
}
FILES = {
    BUNDLE_RELATIVE: (ORIGINAL_SHA256, PATCHED_BUNDLE_SHA),
    Path("GameAssembly.dll"): (ORIGINAL_DLL_SHA, PATCHED_DLL_SHA),
}


def set_utf8_console() -> None:
    if os.name == "nt":
        os.system("chcp 65001 > nul")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def resource_dir() -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    bundled = base / "translations"
    return bundled if bundled.is_dir() else base / "translated"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def translation_texts() -> dict[str, str]:
    root = resource_dir()
    return {name: (root / filename).read_text(encoding="utf-8") for name, filename in TARGETS.items()}


def find_game_dirs() -> list[Path]:
    candidates: list[Path] = []
    exe_dir = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
    for path in (exe_dir, exe_dir.parent, Path.cwd()):
        if (path / BUNDLE_RELATIVE).is_file():
            candidates.append(path)
    if os.name == "nt":
        candidates.append(Path(r"C:\Program Files (x86)\Steam\steamapps\common\Lyrica"))
        for drive in string.ascii_uppercase:
            for stem in ("Steam", "SteamLibrary"):
                candidates.append(Path(f"{drive}:/{stem}/steamapps/common/Lyrica"))
    unique: list[Path] = []
    seen: set[str] = set()
    for path in candidates:
        key = str(path).casefold()
        if key not in seen and (path / BUNDLE_RELATIVE).is_file():
            seen.add(key)
            unique.append(path)
    return unique


def game_running() -> bool:
    if os.name != "nt":
        return False
    result = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq Lyrica.exe", "/NH"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        check=False,
    )
    return "Lyrica.exe" in result.stdout




def patch_bundle(source: Path, output: Path, expected: dict[str, str]) -> None:
    env = UnityPy.load(source.read_bytes())
    found: set[str] = set()
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = getattr(data, "m_Name", "")
        if name not in expected:
            continue
        data.m_Script = expected[name]
        data.save()
        found.add(name)
    missing = expected.keys() - found
    if missing:
        raise RuntimeError(f"未找到语言资源：{', '.join(sorted(missing))}")
    output.write_bytes(env.file.save(packer="original"))




def inspect_game(game_dir: Path) -> dict[Path, str]:
    result = {}
    for relative, (original, patched) in FILES.items():
        path = game_dir / relative
        digest = sha256(path) if path.is_file() else "missing"
        result[relative] = "original" if digest == original else "patched" if digest == patched else "unknown"
        print(f"{relative}: {result[relative]}  SHA-256={digest}")
    return result


def change_files(game_dir: Path, restore: bool) -> None:
    if game_running():
        raise RuntimeError("请先退出所有 Lyrica 窗口再操作补丁。")
    states = inspect_game(game_dir)
    if "unknown" in states.values():
        raise RuntimeError("文件版本不受支持；未进行修改。仅支持 1.1.0 build 1006 的原版或本补丁。Steam 更新后请勿强行恢复旧备份。")
    desired = "original" if restore else "patched"
    changing = [p for p, state in states.items() if state != desired]
    if not changing:
        print("已经是目标状态，无需重复操作。")
        return
    # Preflight every backup before changing any game file.
    for relative, state in states.items():
        path = game_dir / relative
        backup = path.with_name(path.name + BACKUP_SUFFIX)
        if backup.exists() and sha256(backup) != FILES[relative][0]:
            raise RuntimeError(f"备份校验失败，未进行修改：{backup}")
        if state == "patched" and not backup.is_file():
            raise RuntimeError(f"缺少原版备份，未进行修改：{backup}\n请通过 Steam 验证文件后再安装。")
    payload_root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    payload = json.loads((payload_root / "native_payload.json").read_text(encoding="utf-8"))
    # Stage and rollback files live on the same volume, so os.replace is atomic per file.
    stage = Path(tempfile.mkdtemp(prefix=".lyrica-zhpatch-", dir=game_dir))
    committed = []
    preserve_stage = False
    manifest_path = game_dir / MANIFEST_NAME
    old_manifest = manifest_path.read_bytes() if manifest_path.exists() else None
    try:
        for index, relative in enumerate(changing):
            path = game_dir / relative
            backup = path.with_name(path.name + BACKUP_SUFFIX)
            if not backup.exists():
                shutil.copy2(path, stage / "backup.tmp")
                if sha256(stage / "backup.tmp") != FILES[relative][0]:
                    raise RuntimeError("备份校验失败。")
                # Exclusive creation avoids replacing a backup from another process.
                with backup.open("xb") as dest, (stage / "backup.tmp").open("rb") as src:
                    shutil.copyfileobj(src, dest)
            shutil.copy2(path, stage / f"old-{index}")
            output = stage / f"new-{index}"
            print(f"正在{'还原' if restore else '生成补丁'}：{relative}…", flush=True)
            if restore:
                shutil.copy2(backup, output)
            elif relative == BUNDLE_RELATIVE:
                patch_bundle(path, output, translation_texts())
            else:
                output.write_bytes(patch_bytes(path.read_bytes(), payload))
            if sha256(output) != FILES[relative][0 if restore else 1]:
                raise RuntimeError(f"生成文件校验失败，原文件未替换：{relative}")
        if game_running():
            raise RuntimeError("生成期间 Lyrica 被启动，已停止安装。")
        for index, relative in enumerate(changing):
            path = game_dir / relative
            if sha256(path) != sha256(stage / f"old-{index}"):
                raise RuntimeError("原文件在操作期间被其他程序修改，已停止。")
            os.replace(stage / f"new-{index}", path)
            committed.append((index, relative))
        if restore:
            manifest_path.unlink(missing_ok=True)
        else:
            manifest = {"patch": PATCH_NAME, "patchVersion": PATCH_VERSION,
                        "gameVersion": GAME_VERSION, "gameBuild": GAME_BUILD,
                        "installedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "files": {str(p): {"originalSha256": h[0], "patchedSha256": h[1]} for p, h in FILES.items()}}
            (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(stage / "manifest.json", manifest_path)
    except Exception:
        try:
            for index, relative in reversed(committed):
                os.replace(stage / f"old-{index}", game_dir / relative)
            if committed:
                if old_manifest is None:
                    manifest_path.unlink(missing_ok=True)
                else:
                    (stage / "manifest.restore").write_bytes(old_manifest)
                    os.replace(stage / "manifest.restore", manifest_path)
        except Exception as rollback_error:
            preserve_stage = True
            raise RuntimeError(f"自动回滚失败，请保留恢复目录：{stage}；原因：{rollback_error}")
        raise
    finally:
        if not preserve_stage:
            shutil.rmtree(stage)
    print("已恢复官方原版（原版备份保留，可再次安装）。" if restore else "v1.1 安装完成。启动后选择简体中文；原版文件已备份。")


def install(game_dir: Path) -> None:
    change_files(game_dir, restore=False)


def uninstall(game_dir: Path) -> None:
    change_files(game_dir, restore=True)


def resolve_game_dir(argument: str | None, interactive: bool) -> Path:
    if argument:
        path = Path(argument.strip('"')).expanduser().resolve()
        if not (path / BUNDLE_RELATIVE).is_file():
            raise RuntimeError(f"所选目录不是有效的 Lyrica 安装目录：{path}")
        return path
    found = find_game_dirs()
    if found:
        return found[0]
    if not interactive:
        raise RuntimeError("未找到 Lyrica。请使用 --game-dir 指定游戏安装目录。")
    value = input("未自动找到 Lyrica，请粘贴游戏安装目录：\n> ").strip().strip('"')
    path = Path(value).expanduser().resolve()
    if not (path / BUNDLE_RELATIVE).is_file():
        raise RuntimeError(f"所选目录不是有效的 Lyrica 安装目录：{path}")
    return path


def interactive_menu(game_dir: Path) -> None:
    print(f"游戏目录：{game_dir}")
    inspect_game(game_dir)
    print()
    print("1. 安装或更新汉化补丁")
    print("2. 卸载补丁并恢复原版")
    print("3. 仅检查状态")
    print("0. 退出")
    choice = input("> ").strip()
    if choice == "1":
        install(game_dir)
    elif choice == "2":
        uninstall(game_dir)
    elif choice == "3":
        return
    elif choice != "0":
        raise RuntimeError("无效选项。")


def main() -> int:
    set_utf8_console()
    parser = argparse.ArgumentParser(description=f"{PATCH_NAME} v{PATCH_VERSION}")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--install", action="store_true", help="安装补丁")
    action.add_argument("--uninstall", action="store_true", help="恢复官方原版")
    action.add_argument("--check", action="store_true", help="检查补丁状态")
    parser.add_argument("--game-dir", help="Lyrica 安装目录")
    args = parser.parse_args()
    interactive = not (args.install or args.uninstall or args.check)
    print(f"{PATCH_NAME} v{PATCH_VERSION}  |  适用于 {GAME_VERSION} (build {GAME_BUILD})")
    print("=" * 66)
    try:
        game_dir = resolve_game_dir(args.game_dir, interactive)
        if args.install:
            install(game_dir)
        elif args.uninstall:
            uninstall(game_dir)
        elif args.check:
            states = inspect_game(game_dir)
            if "unknown" in states.values():
                return 1
        else:
            interactive_menu(game_dir)
        return 0
    except Exception as exc:
        print(f"\n操作失败：{exc}", file=sys.stderr)
        return 1
    finally:
        if interactive:
            input("\n按 Enter 键退出…")


if __name__ == "__main__":
    raise SystemExit(main())
