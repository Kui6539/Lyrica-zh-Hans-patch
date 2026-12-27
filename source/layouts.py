"""Target only static label values in the build 1013 UI layouts."""
import struct

# Two serialized representations per label (attributes and UI Toolkit serialized data).
LABELS = {
    2812: ("StartupScreen", [
        ("YOUR", "让你的", (8676, 15076)),
        ("WORDS", "文字", (8968, 15380)),
        ("IN MOTION", "动起来", (9264, 15688)),
        ("Projects", "项目", (11588, 18632)),
    ]),
    2813: ("MainWorkspace", [
        ("Single", "单图", (6264, 12744)),
        ("Basic", "基础", (6556, 13072)),
        ("Pro", "专业", (13648, 23352)),
        ("Project", "项目", (14556, 23900)),
        ("Export", "导出", (20900, 30704)),
        ("WIP", "工作预览", (21224, 31008)),
        ("MV", "音乐视频", (22132, 32012)),
        ("Master FX", "全局特效", (28876, 35692)),
        ("Clip Editor", "片段编辑器", (34484, 40088)),
        ("Tracks", "轨道", (44412, 49724)),
        ("Library", "媒体库", (46572, 50252)),
    ]),
}

def record(label):
    data = label.encode("utf-8")
    return struct.pack("<I", len(data)) + data + bytes(-len(data) % 4)

def update_layout(data, ident):
    name, labels = LABELS[ident]
    if data[28:28+len(record(name))] != record(name):
        raise ValueError(f"布局名称不符 {ident}")
    changes = []
    for english, chinese, offsets in labels:
        old, new = record(english), record(chinese)
        if data.count(old) != 2:
            raise ValueError(f"标题出现次数不符 {english}")
        for offset in offsets:
            if data[offset:offset+len(old)] != old:
                raise ValueError(f"界面布局与预期不符 {english}")
            changes.append((offset,old,new))
    for offset,old,new in sorted(changes,reverse=True):
        data=data[:offset]+new+data[offset+len(old):]
    return data

def localize_layouts(env):
    found=set()
    for obj in env.objects:
        if (obj.assets_file.name=="resources.assets" and
                obj.type.name=="MonoBehaviour" and obj.path_id in LABELS):
            obj.set_raw_data(update_layout(obj.get_raw_data(),obj.path_id))
            found.add(obj.path_id)
    if found!=set(LABELS):
        raise ValueError("无法找到界面布局。")
