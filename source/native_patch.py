"""Apply a narrowly scoped display patch to an exact, verified PE64 binary."""
import hashlib
import json
import struct
from pathlib import Path


def align(n, size):
    return (n + size - 1) // size * size


def patch_bytes(original: bytes, payload: dict) -> bytes:
    if hashlib.sha256(original).hexdigest() != payload['original_sha256']:
        raise ValueError('GameAssembly.dll 版本不匹配，未进行修改。')
    b = bytearray(original)
    pe = struct.unpack_from('<I', b, 0x3c)[0]
    assert b[pe:pe+4] == b'PE\0\0'
    coff = pe + 4
    machine, count = struct.unpack_from('<HH', b, coff)
    assert machine == 0x8664
    optional_size = struct.unpack_from('<H', b, coff+16)[0]
    opt = coff + 20
    assert struct.unpack_from('<H', b, opt)[0] == 0x20b
    assert struct.unpack_from('<Q', b, opt+24)[0] == payload['image_base']
    section_align, file_align = struct.unpack_from('<II', b, opt+32)
    image_size, header_size = struct.unpack_from('<II', b, opt+56)
    assert image_size == payload['section_rva']
    table = opt + optional_size
    new_header = table + count*40
    assert new_header+40 <= header_size
    assert not any(b[new_header:new_header+40])
    sections = [struct.unpack_from('<8sIIIIIIHHI', b, table+i*40) for i in range(count)]

    def offset(rva):
        for s in sections:
            if s[2] <= rva < s[2]+s[3]:
                return s[4]+rva-s[2]
        raise ValueError(f'RVA 不在有效文件区间：{rva:x}')

    # Preserve all original unwind entries; add unwind metadata for the new wrappers.
    exception_dir = opt + 112 + 3*8
    old_rva, old_size = struct.unpack_from('<II', b, exception_dir)
    runtime = bytearray(b[offset(old_rva):offset(old_rva)+old_size])
    assert old_size % 12 == 0
    last_begin = struct.unpack_from('<I', runtime, len(runtime)-12)[0]
    for entry in sorted(payload['runtime_functions']):
        assert entry[0] > last_begin
        runtime.extend(struct.pack('<III', *entry))
        last_begin = entry[0]
    section = bytearray.fromhex(payload['section_hex'])
    section.extend(b'\0' * (align(len(section),4)-len(section)))
    runtime_rva = image_size + len(section)
    section.extend(runtime)

    for h in payload['hooks']:
        o = offset(h['rva'])
        before, after = bytes.fromhex(h['before']), bytes.fromhex(h['after'])
        assert len(before)==len(after) and b[o:o+len(before)]==before
        b[o:o+len(before)] = after
    start = align(len(b), file_align)
    raw_size = align(len(section), file_align)
    b.extend(b'\0' * (start-len(b)))
    b.extend(section)
    b.extend(b'\0' * (raw_size-len(section)))
    struct.pack_into('<8sIIIIIIHHI', b, new_header,
                     b'.zhfx\0\0\0',len(section),image_size,raw_size,start,0,0,0,0,0x60000020)
    struct.pack_into('<H', b, coff+2, count+1)
    struct.pack_into('<I', b, opt+4, struct.unpack_from('<I',b,opt+4)[0]+raw_size)
    struct.pack_into('<I', b, opt+56, align(image_size+len(section),section_align))
    struct.pack_into('<I', b, opt+64, 0)  # checksum; user-mode DLL permits zero
    struct.pack_into('<II', b, exception_dir, runtime_rva, len(runtime))
    # This supported build has no Authenticode certificate to preserve or invalidate.
    assert struct.unpack_from('<II', b, opt+112+4*8)==(0,0)
    return bytes(b)


if __name__ == '__main__':
    import sys
    source, target = map(Path, sys.argv[1:3])
    payload = json.loads((Path(__file__).parent/'native_payload.json').read_text(encoding='utf-8'))
    result = patch_bytes(source.read_bytes(), payload)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(result)
    print(f'Patched {len(result)} bytes; SHA256={hashlib.sha256(result).hexdigest()}')
