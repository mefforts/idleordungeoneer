"""Lossless cross-catalog image sharing for the standalone Blackglass renderer.

A BGL3 wrapper references byte-identical, embedded image spans in a single
raw dictionary. Inner BGL2 streams (or ordinary GLBs) are otherwise unchanged.
All catalogs are restored and compared byte by byte before files are written.
Run after pack-sculpture-streams.py; rerunning with new catalogs is supported.
"""
import gzip
import hashlib
import json
import runpy
import struct
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/sculpture"
DICT = OUT / "shared-images.bin"
STREAMS = runpy.run_path(str(Path(__file__).with_name("pack-sculpture-streams.py")))
unpack_streams = STREAMS["unpack"]
MAX_ROWS = 100000

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def restore_inner(packed, dictionary):
    if packed[:4] != b"BGL3":
        return packed
    assert len(packed) >= 12
    size, count = struct.unpack_from("<II", packed, 4)
    header = 12 + count * 12
    assert 0 < count <= MAX_ROWS and header + size == len(packed)
    inner = bytearray(packed[header:])
    previous = 0
    for i in range(count):
        off, length, source = struct.unpack_from("<III", packed, 12 + i * 12)
        assert length and previous <= off and off + length <= size
        assert source + length <= len(dictionary)
        assert not any(inner[off:off + length])
        inner[off:off + length] = dictionary[source:source + length]
        previous = off + length
    assert inner[:4] in (b"BGL2", b"glTF")
    return bytes(inner)

def image_spans(inner):
    raw = unpack_streams(inner)
    assert raw[:4] == b"glTF" and struct.unpack_from("<I", raw, 8)[0] == len(raw)
    json_size = struct.unpack_from("<I", raw, 12)[0]
    meta = json.loads(raw[20:20 + json_size])
    binary = 28 + json_size
    assert raw[binary - 4:binary] == b"BIN\x00"
    data_offset = 12 + 16 * struct.unpack_from("<I", inner, 8)[0] if inner[:4] == b"BGL2" else 0
    # Images must own exclusive, non-overlapping buffer views. Reject ambiguous
    # spans rather than zeroing bytes used by geometry, skinning or animation.
    views = meta.get("bufferViews", [])
    used = {a["bufferView"] for a in meta.get("accessors", []) if "bufferView" in a}
    for a in meta.get("accessors", []):
        if "sparse" in a:
            used.update(v["bufferView"] for v in a["sparse"].values() if isinstance(v, dict) and "bufferView" in v)
    found = {}
    for image in meta.get("images", []):
        if "bufferView" not in image:
            continue
        vid = image["bufferView"]
        view = views[vid]
        if vid in used or view.get("buffer", 0) != 0:
            continue
        off, length = binary + view.get("byteOffset", 0), view["byteLength"]
        if length < 256 or off + length > len(raw):
            continue
        if any(i != vid and v.get("buffer", 0) == 0 and
               off < binary + v.get("byteOffset", 0) + v["byteLength"] and
               binary + v.get("byteOffset", 0) < off + length
               for i, v in enumerate(views)):
            continue
        pos = data_offset + off
        payload = inner[pos:pos + length]
        assert payload == raw[off:off + length]
        found[pos] = payload
    return raw, sorted(found.items())

def gz(raw):
    return gzip.compress(raw, compresslevel=9, mtime=0)

def main():
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    prior_dict = DICT.read_bytes() if DICT.exists() else b""
    catalogs, count, payloads = {}, Counter(), {}
    for name in sorted(manifest):
        path = OUT / (name + ".glb.gz")
        current = path.read_bytes()
        assert digest(current) == manifest[name]["sha256"], name
        inner = restore_inner(gzip.decompress(current), prior_dict)
        raw, spans = image_spans(inner)
        if manifest[name].get("restoredSha256"):
            assert digest(raw) == manifest[name]["restoredSha256"], name
        records = []
        for off, value in spans:
            key = digest(value)
            if key in payloads:
                assert value == payloads[key]
            else:
                payloads[key] = value
            count[key] += 1
            records.append((off, key))
        catalogs[name] = (inner, raw, records, current)
    # Sorted hashes keep the dictionary deterministic across reruns.
    entries, dictionary = {}, bytearray()
    for key in sorted(count):
        if count[key] > 1:
            entries[key] = len(dictionary)
            dictionary.extend(payloads[key])
    outputs = {}
    for name, (inner, raw, records, current) in catalogs.items():
        table = [(off, len(payloads[key]), entries[key]) for off, key in records if key in entries]
        if table:
            data = bytearray(inner)
            end = 0
            for off, length, source in table:
                assert end <= off and off + length <= len(inner)
                data[off:off + length] = bytes(length)
                end = off + length
            packed = b"BGL3" + struct.pack("<II", len(inner), len(table)) + b"".join(
                struct.pack("<III", *row) for row in table) + data
        else:
            packed = inner
        compressed = gz(packed)
        if not table and current[:2] == b"\x1f\x8b" and gzip.decompress(current) == inner:
            compressed = current
        recovered = restore_inner(gzip.decompress(compressed), dictionary)
        assert recovered == inner
        assert unpack_streams(recovered) == raw, name
        outputs[name] = (compressed, len(table), digest(raw), len(raw), recovered[:4])
    old_total = len(prior_dict) + sum(len(v[3]) for v in catalogs.values())
    new_total = len(dictionary) + sum(len(v[0]) for v in outputs.values())
    print(f"Shared {len(entries)} distinct images, {len(dictionary):,} dictionary bytes")
    print(f"Total embedded binary: {old_total:,} -> {new_total:,} bytes (saved {old_total-new_total:,})")
    if new_total >= old_total:
        print("Existing encoding retained; no net improvement")
        return
    assert dictionary and len(dictionary) < 2**32
    for name, (compressed, refs, sha, size, kind) in outputs.items():
        (OUT / (name + ".glb.gz")).write_bytes(compressed)
        record = manifest[name]
        record.update(bytes=len(compressed), sha256=digest(compressed), glbBytes=size, restoredSha256=sha)
        if refs:
            record.update(streamPacking="BGL3", sharedImageCount=refs)
        else:
            record.pop("sharedImageCount", None)
            if kind == b"BGL2":
                record["streamPacking"] = "BGL2"
            else:
                record.pop("streamPacking", None)
        print(name, refs, f"{len(compressed):,} bytes")
    DICT.write_bytes(dictionary)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

if __name__ == "__main__":
    main()
