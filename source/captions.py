"""Build 1013 only. Change specific UTF-8 display strings, keeping their IDs stable."""
import hashlib
import struct
from itertools import accumulate

ORIGINAL_METADATA_SHA = "34cf3c08cd2d7845e12211b84df7779cc1089d78f7bb89ea697905e66fba6b51"
# Scale, Scatter and Twist are also functional identifiers. Do not rename them.
EFFECTS = {
    "Slide": "滑动", "Fade": "淡入淡出", "Blur": "模糊", "Spin": "旋转",
    "Flip": "翻转", "Skew": "倾斜", "Spread": "字距展开", "Stagger": "交错",
    "Blink": "闪烁", "Pop": "弹出", "Drop": "下落", "Slam": "砸落",
    "Stretch": "拉伸", "Roll": "滚动", "Drum": "滚筒", "Hang": "悬挂",
    "Unfold": "翻开", "Swirl": "螺旋", "Line Rise": "沿线升起",
    "Block Reveal": "色块揭示", "Slice": "切片", "Typewriter": "打字机",
    "Color Sweep": "色彩扫过", "Dissolve": "溶解", "Glow Burst": "辉光爆发",
    "Liquid Warp": "液态扭曲", "Color Split": "颜色分离", "Glitch": "故障",
    "Pixelate": "像素化", "Pixel Sort": "像素排序", "Scramble": "文字乱序",
    "Frame": "边框", "Shape Trace": "形状描摹", "Shatter": "破碎", "Wipe": "擦除",
    "Iris": "光圈划像", "Flash": "闪光", "Zoom Blur": "缩放模糊",
    "Color Cycle": "色彩循环", "Pulse": "脉冲", "Breathe": "呼吸", "Oscillate": "振荡",
    "Swing": "摆动", "Orbit": "环绕", "Wobble": "晃动", "Wave": "波浪", "Crest": "波峰",
    "Swell": "波涌", "Drift": "漂移", "Carousel": "旋转木马", "Mirror": "镜像",
    "Ripple": "涟漪", "Heat Haze": "热浪扭曲", "Lens": "放大镜",
    "Line Boil": "线条抖动", "Film": "胶片", "VHS": "VHS 录像带",
    "Screen": "屏幕模拟", "ASCII": "ASCII 字符画",
    "Halftone": "半调网点", "Duotone": "双色调",
}
PANELS = {
    "Clip Editor": "片段编辑器", "Track Settings": "轨道设置", "File Manager": "文件管理器",
    "Project Info": "项目信息", "Project Settings": "项目设置", "Credits": "制作信息",
    "Library": "媒体库",
}
CAPTIONS = {**EFFECTS, **PANELS, "New Text": "新建文本"}


def literals(data):
    magic, ver, start, size, n, body, length, count = struct.unpack_from("<8I", data)
    if (magic, ver, start, size, n, body, count) != (0xFAB11BAF, 39, 380, 82440, 20610, 82820, 20609):
        raise ValueError("文字资源格式与 build 1013 不符。")
    offsets = struct.unpack_from(f"<{n}I", data, start)
    if offsets[0] or offsets[-1] != length or tuple(sorted(offsets)) != offsets:
        raise ValueError("文字索引无效。")
    return [data[body+a:body+b] for a, b in zip(offsets, offsets[1:])]


def localize_metadata(data):
    if hashlib.sha256(data).hexdigest() != ORIGINAL_METADATA_SHA:
        raise ValueError("仅支持 build 1013 的原始文字资源。")
    strings = literals(data)
    expected = {a.encode(): b.encode() for a, b in CAPTIONS.items()}
    if any(strings.count(key) != 1 for key in expected):
        raise ValueError("待翻译的文字缺失或重复。")
    edited = [expected.get(s, s) for s in strings]
    offsets = list(accumulate(map(len, edited), initial=0))
    body = b"".join(edited)
    # Preserve the complete section order and four-byte alignment.
    header = bytearray(data[:380])
    original_tail = struct.unpack_from("<I", data, 32)[0]
    padded = body + bytes(-len(body) % 4)
    shift = 82820 + len(padded) - original_tail
    struct.pack_into("<I", header, 24, len(body))
    for field in range(32, 380, 12):
        start, size, _ = struct.unpack_from("<III", data, field)
        if start < original_tail or start + size > len(data):
            raise ValueError("文字资源分区无效。")
        struct.pack_into("<I", header, field, start + shift)
    result = bytes(header) + struct.pack("<20610I", *offsets) + padded + data[original_tail:]
    if literals(result) != edited:
        raise ValueError("写入的文字与译文不一致。")
    return result
