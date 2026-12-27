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

from captions import ORIGINAL_METADATA_SHA, localize_metadata
from layouts import localize_layouts


PATCH_NAME = "Lyrica 简体中文补丁"
PATCH_VERSION = "1.3"
GAME_VERSION = "1.2.3"
GAME_BUILD = "1013"
ORIGINAL_SHA256 = "d56b53aa78d3ed13b08d885a37b0329d9275e79ff65b89665c425010f6565cc6"
PATCHED_METADATA_SHA = "bc623e0f693a7bbefb9cd07f828ac9812489011f2c9a9e9e7c37db338c201cae"
PATCHED_BUNDLE_SHA = "613129277edb3e866ac1f10baa9eedeac630c88db066b836a88bfd840035d1d3"
V121_BUNDLE_SHA = "b4ee1ce9f0983cf381f1d0a99381b76c58091d2e2ed83c55a3d43589b1e4058d"
PREVIOUS_BUNDLE_SHA = "0c09599250ed41133a7c0792aef11681261e3c88d690faea920a42b98cfaef71"
ORIGINAL_DLL_SHA = "20f272d66afa4151eef3e5800f151aa449b03209e39e742380c676ff03457b34"
HASHES = {
    "original": ORIGINAL_SHA256,
    "previous": PREVIOUS_BUNDLE_SHA,
    "v121": V121_BUNDLE_SHA,
    "patched": PATCHED_BUNDLE_SHA,
}
BUNDLE_RELATIVE = Path("Lyrica_Data") / "data.unity3d"
METADATA_RELATIVE = Path("Lyrica_Data/il2cpp_data/Metadata/global-metadata.dat")
ORIGINALS = {BUNDLE_RELATIVE: ORIGINAL_SHA256, METADATA_RELATIVE: ORIGINAL_METADATA_SHA}
PATCHED = {BUNDLE_RELATIVE: PATCHED_BUNDLE_SHA, METADATA_RELATIVE: PATCHED_METADATA_SHA}
BACKUP_SUFFIX = f".zhpatch.{GAME_BUILD}.backup"
MANIFEST_NAME = "Lyrica_zh-Hans_patch.json"
TARGETS = {
    "strings.zh-Hans": "strings.zh-Hans.csv",
    "tips.zh-Hans": "tips.zh-Hans.csv",
}


def set_utf8_console() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def resource_dir() -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / "translations"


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
        [str(Path(os.environ["SystemRoot"]) / "System32" / "tasklist.exe"), "/FI", "IMAGENAME eq Lyrica.exe", "/NH"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        check=True,
    )
    return "lyrica.exe" in result.stdout.lower()


def patch_bundle(source: Path, output: Path, expected: dict[str, str]) -> None:
    import UnityPy
    env = UnityPy.load(source.read_bytes())
    found: set[str] = set()
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = getattr(data, "m_Name", "")
        if name not in expected:
            continue
        if name in found:
            raise RuntimeError(f"发现重名的语言资源 {name}")
        data.m_Script = expected[name]
        data.save()
        found.add(name)
    missing = expected.keys() - found
    if missing:
        raise RuntimeError(f"未找到语言资源：{', '.join(sorted(missing))}")
    localize_layouts(env)
    output.write_bytes(env.file.save(packer="original"))


def get_state(game_dir: Path, *, verbose: bool = True) -> str:
    info = game_dir / "BUILD_INFO.txt"
    fields = {}
    if info.is_file():
        for line in info.read_text(encoding="utf-8-sig").splitlines():
            key, _, value = line.partition("=")
            fields[key.strip()] = value.strip()
    dll = game_dir / "GameAssembly.dll"
    bundle = game_dir / BUNDLE_RELATIVE
    dll_hash = sha256(dll) if dll.is_file() else "missing"
    digest = sha256(bundle) if bundle.is_file() else "missing"
    valid = (fields.get("product") == "Lyrica" and fields.get("version") == GAME_VERSION
             and fields.get("buildNumber") == GAME_BUILD and dll_hash == ORIGINAL_DLL_SHA)
    state = next((key for key, value in HASHES.items() if valid and value == digest), "unknown")
    metadata = game_dir / METADATA_RELATIVE
    md_hash = sha256(metadata) if metadata.is_file() else "missing"
    if md_hash != (PATCHED_METADATA_SHA if state == "patched" else ORIGINAL_METADATA_SHA):
        state = "unknown"
    if verbose:
        print(f"global-metadata.dat  SHA-256={md_hash}")
        print(f"检测到 Lyrica {fields.get('version', '?')} (build {fields.get('buildNumber', '?')})")
        print(f"GameAssembly.dll（仅核对） SHA-256={dll_hash}")
        print(f"data.unity3d  SHA-256={digest}")
        print({"original": "当前为原版，支持安装。",
               "previous": "已安装本地版 v1.2，可直接升级或还原。",
               "v121": "已安装 v1.2.1，可直接升级或还原。",
               "patched": f"已安装简体中文补丁 v{PATCH_VERSION}。",
               "unknown": "版本或文件不匹配。请勿用其他版本的备份覆盖当前文件。"}[state])
        if state != "unknown":
            try:
                check_backups(game_dir, state)
            except RuntimeError as exc:
                print(f"警告：{exc}")
    return state


def backup_for(path: Path) -> Path:
    return path.with_name(path.name + BACKUP_SUFFIX)


def check_backups(root: Path, state: str) -> None:
    for rel, digest in ORIGINALS.items():
        backup = backup_for(root / rel)
        required = state == "patched" or (rel == BUNDLE_RELATIVE and state != "original")
        if backup.exists():
            if not backup.is_file() or sha256(backup) != digest:
                raise RuntimeError(f"原版备份校验失败，请检查 {backup}")
        elif required:
            raise RuntimeError(f"原版备份缺失，请先通过 Steam 验证文件完整性。缺少 {backup}")


def archive_manifest(game_dir: Path, old: bytes | None) -> None:
    """Steam may have updated the product while leaving the prior patch receipt."""
    if old is None:
        return
    try:
        meta = json.loads(old)
    except (UnicodeError, ValueError):
        raise RuntimeError("原安装记录无法识别。请先另存该文件并移出安装目录。")
    if not isinstance(meta, dict) or meta.get("patch") != PATCH_NAME:
        raise RuntimeError("原安装记录不属于此补丁，已停止。")
    if meta.get("gameBuild") == GAME_BUILD and meta.get("patchVersion") == PATCH_VERSION:
        return
    suffix = hashlib.sha256(old).hexdigest()[:12]
    archive = game_dir / f"Lyrica_zh-Hans_patch.previous-{suffix}.json"
    if not archive.exists():
        with archive.open("xb") as stream:
            stream.write(old)
    if archive.read_bytes() != old:
        raise RuntimeError("旧安装记录备份校验失败。")


def change_files(game_dir: Path, restore: bool) -> None:
    if game_running():
        raise RuntimeError("请先退出所有 Lyrica 窗口。")
    state = get_state(game_dir)
    if state == "unknown":
        raise RuntimeError(f"仅支持 {GAME_VERSION} build {GAME_BUILD} 的原版或本补丁。")
    check_backups(game_dir, state)
    if state == ("original" if restore else "patched"):
        print("已经是目标状态，无需重复操作。")
        return
    current = {BUNDLE_RELATIVE: HASHES[state],
               METADATA_RELATIVE: PATCHED_METADATA_SHA if state == "patched" else ORIGINAL_METADATA_SHA}
    targets = ORIGINALS if restore else PATCHED
    manifest = game_dir / MANIFEST_NAME
    old = manifest.read_bytes() if manifest.exists() else None
    stage = Path(tempfile.mkdtemp(prefix=".lyrica-zhpatch-", dir=game_dir))
    changes = []
    replaced = []
    preserve = False
    try:
        print("正在还原原版资源…" if restore else "正在生成汉化资源，请稍候…", flush=True)
        for rel, digest in targets.items():
            if current[rel] == digest:
                continue
            dest = game_dir / rel
            backup = backup_for(dest)
            source = dest if current[rel] == ORIGINALS[rel] else backup
            output = stage / ("new-" + rel.name)
            rollback = stage / ("previous-" + rel.name)
            if sha256(source) != ORIGINALS[rel]:
                raise RuntimeError(f"原始文件校验失败：{source}")
            if restore:
                shutil.copy2(source, output)
            elif rel == BUNDLE_RELATIVE:
                patch_bundle(source, output, translation_texts())
            else:
                output.write_bytes(localize_metadata(source.read_bytes()))
            if sha256(output) != digest:
                raise RuntimeError(f"生成文件校验失败：{rel}")
            shutil.copy2(dest, rollback)
            if sha256(rollback) != current[rel]:
                raise RuntimeError(f"回滚副本校验失败：{rel}")
            if not backup.exists():
                if current[rel] != ORIGINALS[rel]:
                    raise RuntimeError(f"备份已移除：{backup}")
                fresh = stage / ("backup-" + rel.name)
                shutil.copy2(rollback, fresh)
                if sha256(fresh) != ORIGINALS[rel]:
                    raise RuntimeError(f"原版副本校验失败：{rel}")
                # Atomic creation without overwriting any concurrent backup.
                if os.name == "nt":
                    fresh.rename(backup)
                else:
                    os.link(fresh, backup)
            changes.append((dest, output, rollback))
        if not restore:
            receipt = {
                "patch": PATCH_NAME, "patchVersion": PATCH_VERSION, "gameVersion": GAME_VERSION,
                "gameBuild": GAME_BUILD, "installedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
                "files": {str(rel): {"originalSha256": ORIGINALS[rel], "patchedSha256": sha,
                                    "backup": str(backup_for(rel))} for rel, sha in PATCHED.items()},
            }
            (stage / "manifest").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
        if (manifest.read_bytes() if manifest.exists() else None) != old:
            raise RuntimeError("安装记录已变化，停止操作。")
        archive_manifest(game_dir, old)
        check_backups(game_dir, state if restore else "patched")
        if get_state(game_dir, verbose=False) != state or game_running():
            raise RuntimeError("程序已启动或文件有变化，已停止。")
        try:
            for dest, output, rollback in changes:
                os.replace(output, dest)
                replaced.append((dest, rollback))
            if get_state(game_dir, verbose=False) != ("original" if restore else "patched"):
                raise RuntimeError("替换后文件校验失败。")
            if restore:
                manifest.unlink(missing_ok=True)
            else:
                os.replace(stage / "manifest", manifest)
        except BaseException as exc:
            errors = []
            for dest, rollback in reversed(replaced):
                try:
                    os.replace(rollback, dest)
                except OSError as error:
                    errors.append(str(error))
            if errors:
                preserve = True
                raise RuntimeError(f"回滚失败，请保留恢复目录 {stage}。原因：{errors}") from exc
            raise
    finally:
        if not preserve:
            shutil.rmtree(stage)
    print("已恢复原版，原始备份已保留。" if restore else
          "安装完成。启动后请选择简体中文。两份原版备份均保留在对应文件旁。")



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
    if len(found) == 1:
        return found[0]
    if found:
        if not interactive:
            raise RuntimeError("找到多个安装目录。请用 --game-dir 指定目标。")
        for i, path in enumerate(found, 1):
            print(f"{i}. {path}")
        index = input("请选择安装目录编号：").strip()
        if not index.isdecimal() or not 1 <= int(index) <= len(found):
            raise RuntimeError("已取消选择。")
        return found[int(index) - 1]
    if not interactive:
        raise RuntimeError("未找到 Lyrica。请使用 --game-dir 指定软件安装目录。")
    value = input("未自动找到 Lyrica，请粘贴软件安装目录：\n> ").strip().strip('"')
    path = Path(value).expanduser().resolve()
    if not (path / BUNDLE_RELATIVE).is_file():
        raise RuntimeError(f"所选目录不是有效的 Lyrica 安装目录：{path}")
    return path


def interactive_menu(game_dir: Path) -> None:
    print(f"安装目录：{game_dir}")
    get_state(game_dir)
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
    print("补丁会修改两份数据文件，保留原厂 DLL。共用的标题和特效名称在其他语言下也会显示中文。")
    print("=" * 66)
    try:
        game_dir = resolve_game_dir(args.game_dir, interactive)
        if args.install:
            install(game_dir)
        elif args.uninstall:
            uninstall(game_dir)
        elif args.check:
            state = get_state(game_dir)
            if state == "unknown":
                return 1
            check_backups(game_dir, state)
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
