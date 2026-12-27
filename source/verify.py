"""Read-only audit for a patched Lyrica installation and its build 1013 backup."""
import argparse
import csv
import gc
import hashlib
import io
import json
import re
import struct
from collections import Counter
from pathlib import Path

import UnityPy

from captions import CAPTIONS, EFFECTS, PANELS, literals
from layouts import LABELS, record, update_layout
from installer import (
    METADATA_RELATIVE, ORIGINAL_METADATA_SHA, PATCHED_METADATA_SHA, backup_for,
    BACKUP_SUFFIX, BUNDLE_RELATIVE, GAME_BUILD, GAME_VERSION, ORIGINAL_DLL_SHA,
    ORIGINAL_SHA256, PATCHED_BUNDLE_SHA, TARGETS, sha256, translation_texts,
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inspect(path):
    env = UnityPy.load(path.read_bytes())
    objects, strings, payloads = {}, {}, {}
    layouts = {}
    for obj in env.objects:
        key = (obj.assets_file.name, obj.path_id, obj.type.name)
        require(key not in objects, f"重复的对象 {key}")
        objects[key] = hashlib.sha256(obj.get_raw_data()).hexdigest()
        if key[0] == "resources.assets" and key[1] in LABELS and key[2] == "MonoBehaviour":
            layouts[key[1]] = obj.get_raw_data()
        if obj.type.name == "TextAsset":
            text = obj.read()
            strings[text.m_Name] = (key, text.m_Script)
    for name, item in env.file.files.items():
        if hasattr(item, "bytes"):
            payloads[name] = hashlib.sha256(item.bytes).hexdigest()
    return objects, strings, payloads, layouts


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


def audit_metadata(root):
    file = root / METADATA_RELATIVE
    backup = backup_for(file)
    require(sha256(file) == PATCHED_METADATA_SHA, "特效名称资源校验失败")
    require(sha256(backup) == ORIGINAL_METADATA_SHA, "特效名称原始备份校验失败")
    old, new = backup.read_bytes(), file.read_bytes()
    a, b = literals(old), literals(new)
    edits = [(x.decode(), y.decode()) for x, y in zip(a, b) if x != y]
    require(len(a) == len(b) and len(edits) == len(CAPTIONS) and dict(edits) == CAPTIONS,
            "特效或标题修改范围不符")
    require(old[:24] == new[:24] and old[28:32] == new[28:32], "元数据头变化超出预期")
    tail_old = struct.unpack_from("<I", old, 32)[0]
    tail_new = struct.unpack_from("<I", new, 32)[0]
    require(old[tail_old:] == new[tail_new:], "字符串区之后的内容有变化")
    for offset in range(32, 380, 12):
        x, n, k = struct.unpack_from("<3I", old, offset)
        y, m, j = struct.unpack_from("<3I", new, offset)
        require((x-tail_old, n, k) == (y-tail_new, m, j), "元数据分区信息错误")
    return {"strings": len(a), "changed": len(edits), "effectsAndLooks": len(EFFECTS),
            "panels": len(PANELS), "untouched": len(a)-len(edits)}


def audit(root):
    path = root / BUNDLE_RELATIVE
    backup = path.with_name(path.name + BACKUP_SUFFIX)
    require(sha256(path) == PATCHED_BUNDLE_SHA, "汉化资源的 SHA-256 不匹配")
    require(sha256(backup) == ORIGINAL_SHA256, "原版资源备份的 SHA-256 不匹配")
    require(sha256(root / "GameAssembly.dll") == ORIGINAL_DLL_SHA, "原厂 DLL 校验失败")
    before, reference, original_payloads, old_layouts = inspect(backup)
    gc.collect()
    after, patched, patched_payloads, new_layouts = inspect(path)
    require(original_payloads == patched_payloads, "其他二进制资源发生了变化")
    require(before.keys() == after.keys(), "Unity 对象列表发生了变化")
    changed = {key for key in before if before[key] != after[key]}
    allowed = {reference[name][0] for name in TARGETS}
    allowed.update(("resources.assets", idx, "MonoBehaviour") for idx in LABELS)
    require(changed == allowed, "Unity 对象变更范围与翻译清单不一致")
    titles = {}
    for idx, (name, labels) in LABELS.items():
        raw = new_layouts[idx]
        require(raw == update_layout(old_layouts[idx], idx), f"布局内容异常 {name}")
        for en, zh, positions in labels:
            require(record(en) not in raw and raw.count(record(zh)) == len(positions), f"标题异常 {en}")
        titles[name] = {en: zh for en, zh, _ in labels}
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
    report["layouts"] = titles
    report["metadata"] = audit_metadata(root)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.game_dir), ensure_ascii=False, indent=2))
