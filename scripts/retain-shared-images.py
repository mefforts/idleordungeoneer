"""Use the existing image dictionary for one newly packed catalog.

Run after pack-sculpture-streams.py CATALOG. No other catalogs or image
entries are recompressed. If new images need to be shared, use the full
share-sculpture-images.py rebuild instead.
"""
import gzip
import json
import runpy
import struct
import sys
from pathlib import Path


def retain(name):
    tools = runpy.run_path(str(Path(__file__).with_name("share-sculpture-images.py")))
    out = tools["OUT"]
    manifest = out / "manifest.json"
    records = json.loads(manifest.read_text())
    assert name in records and name.isalnum()
    entry = records[name]
    path = out / (name + ".glb.gz")
    current = path.read_bytes()
    assert tools["digest"](current) == entry["sha256"]
    dictionary = tools["DICT"].read_bytes()
    inner = tools["restore_inner"](gzip.decompress(current), dictionary)
    raw, images = tools["image_spans"](inner)
    digest = tools["digest"](raw)
    assert len(raw) == entry["glbBytes"] and digest == entry.get("restoredSha256", digest)

    data = bytearray(inner)
    entries = []
    end = 0
    for pos, image in images:
        ref = dictionary.find(image)
        if ref < 0:
            continue
        assert pos >= end
        end = pos + len(image)
        assert end <= len(inner) and data[pos:end] == image
        entries.append(struct.pack("<III", pos, len(image), ref))
        data[pos:end] = bytes(len(image))
    if not entries:
        print(name, "has no existing shared images")
        return
    packed = b"BGL3" + struct.pack("<II", len(inner), len(entries)) + b"".join(entries) + bytes(data)
    compressed = tools["gz"](packed)
    restored = tools["restore_inner"](gzip.decompress(compressed), dictionary)
    assert restored == inner and tools["unpack_streams"](restored) == raw
    entry.update(bytes=len(compressed), sha256=tools["digest"](compressed), glbBytes=len(raw),
                 restoredSha256=digest, streamPacking="BGL3", sharedImageCount=len(entries))
    path.write_bytes(compressed)
    manifest.write_text(json.dumps(records, indent=2) + "\n")
    print(name, len(entries), "retained images,", len(current), "->", len(compressed), "bytes")


if __name__ == "__main__":
    retain(sys.argv[1])
