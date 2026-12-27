"""Read-only audit for a patched Lyrica installation and its build 1013 backup."""
import argparse
import csv
import gc
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

import UnityPy

from installer import (
    BACKUP_SUFFIX, BUNDLE_RELATIVE, GAME_BUILD, GAME_VERSION, ORIGINAL_DLL_SHA,
    ORIGINAL_SHA256, PATCHED_BUNDLE_SHA, TARGETS, sha256, translation_texts,
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inspect(path):
    env = UnityPy.load(path.read_bytes())
    objects, strings, payloads = {}, {}, {}
    for obj in env.objects:
        key = (obj.assets_file.name, obj.path_id, obj.type.name)
        require(key not in objects, f"重复的对象 {key}")
        objects[key] = hashlib.sha256(obj.get_raw_data()).hexdigest()
        if obj.type.name == "TextAsset":
            text = obj.read()
            strings[text.m_Name] = (key, text.m_Script)
    for name, item in env.file.files.items():
        if hasattr(item, "bytes"):
            payloads[name] = hashlib.sha256(item.bytes).hexdigest()
    return objects, strings, payloads


def rows(text, *, english=False):
    parsed = csv.reader(io.StringIO(text.lstrip("\ufeff"), newline=""), strict=True)
    header = next((r for r in parsed if r and not r[0].startswith("#")), [])
    require(header[:2] == ["key", "value"] and (english or len(header) == 2), "语言表表头无效")
    out = {}
    for row in parsed:
        if not row or row[0].startswith("#"):
            continue
        require(len(row) == 2 or (english and len(row) == 3), f"列数无效 {row[0]}")
        require(row[0] and row[1].strip() and row[0] not in out, f"空白或重复的键值 {row[0]}")
        out[row[0]] = row[1]
    return out


def placeholders(value):
    return Counter(re.findall(r"\{[^{}]*\}", value))


def audit(root):
    path = root / BUNDLE_RELATIVE
    backup = path.with_name(path.name + BACKUP_SUFFIX)
    require(sha256(path) == PATCHED_BUNDLE_SHA, "汉化资源的 SHA-256 不匹配")
    require(sha256(backup) == ORIGINAL_SHA256, "原版资源备份的 SHA-256 不匹配")
    require(sha256(root / "GameAssembly.dll") == ORIGINAL_DLL_SHA, "原厂 DLL 校验失败")
    before, reference, original_payloads = inspect(backup)
    gc.collect()
    after, patched, patched_payloads = inspect(path)
    require(original_payloads == patched_payloads, "其他二进制资源发生了变化")
    require(before.keys() == after.keys(), "Unity 对象列表发生了变化")
    changed = {key for key in before if before[key] != after[key]}
    require(changed == {reference[name][0] for name in TARGETS}, "变更范围超出简体中文表")
    report = {"version": GAME_VERSION, "build": GAME_BUILD, "objects": len(after),
              "unchangedBinaryStreams": sorted(original_payloads), "changes": {}}
    for name, expected in translation_texts().items():
        key, text = patched[name]
        require(expected == text, f"{name} 与发行版翻译表不一致")
        prev = rows(reference[name][1])
        current = rows(text)
        english = rows(reference[name.replace(".zh-Hans", ".en")][1], english=True)
        require(list(prev) == list(current) and current.keys() == english.keys(), f"{name} 键不匹配")
        for k, v in current.items():
            require(placeholders(prev[k]) == placeholders(v) == placeholders(english[k]), f"{k} 占位符变化")
            require(not re.search(r"Command\+|Option\b|\ufffd|\x00", v), f"{k} 快捷键或编码异常")
            require(prev[k].count("\n") == v.count("\n"), f"{k} 换行数变化")
        report["changes"][name] = {"object": key, "entries": len(current),
                                   "edited": sum(v != prev[k] for k, v in current.items())}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.game_dir), ensure_ascii=False, indent=2))
