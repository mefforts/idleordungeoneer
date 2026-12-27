"""Review the actual post-reduction head GLB, including both ear cavities."""

import json, struct, sys
from pathlib import Path
import numpy as np

data = Path(sys.argv[1]).read_bytes()
assert data[:4] == b"glTF"
size = struct.unpack_from("<I", data, 12)[0]
doc = json.loads(data[20 : 20 + size])
head = next(
    n["mesh"]
    for n in doc["nodes"]
    if n.get("extras", {}).get("equip_slot") == "head" and n["extras"].get("asset_set") == "base"
)
target = [
    p
    for p in doc["meshes"][head]["primitives"]
    if "hand-placed complexion" in doc["materials"][p["material"]].get("name", "")
]
assert len(target) == 1
prim = target[0]


def array(key):
    a = doc["accessors"][key]
    stream = doc["bufferViews"][a["bufferView"]]
    scalar = {5121: "<u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
    dim = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
    stride = stream.get("byteStride", dim * np.dtype(scalar).itemsize)
    x = np.ndarray(
        (a["count"], dim),
        dtype=scalar,
        buffer=data,
        offset=28 + size + stream.get("byteOffset", 0) + a.get("byteOffset", 0),
        strides=(stride, np.dtype(scalar).itemsize),
    )
    if a.get("normalized"):
        x = x / np.iinfo(scalar).max
    assert np.isfinite(x).all()
    return x


p, n, c, weights = [
    array(prim["attributes"][k]).astype("float64")
    for k in ("POSITION", "NORMAL", "COLOR_0", "WEIGHTS_0")
]
p *= 1000
tri = array(prim["indices"]).reshape(-1, 3)
assert np.max(np.abs(weights.sum(axis=1) - 1)) < 0.002
assert np.max(np.abs(np.linalg.norm(n, axis=1) - 1)) < 0.005
low = len(p) < 5000
bounds = [2400, 3600] if low else [25800, 28100]
assert bounds[0] <= len(tri) <= bounds[1]
a = n[tri]
jump = (1 - (a * np.roll(a, 1, axis=1)).sum(axis=2)).max(axis=1)
x, h, z = p[tri].mean(axis=1).T
x = np.abs(x)
stats = {}
for key, mask in [
    ("lip", (h > 1607) & (h < 1618) & (x < 18) & (z > 60)),
    ("orbital", (h > 1658) & (h < 1675) & (x > 18) & (x < 57) & (z > 45)),
    ("temple", (h > 1660) & (h < 1685) & (x > 57) & (x < 68) & (z > 36)),
]:
    assert mask.any(), key
    stats[key] = round(float(np.quantile(jump[mask], 0.95)), 5)


def sample_ear(side):
    # Project the actual triangle surface from the wardrobe's three-quarter
    # angle. The nearest central concha must face the observer and carry
    # darker pigment than the rim. A flat back cap fails both checks.
    u = 0.66 * side
    look = np.array([np.sin(u), 0.02, np.cos(u)])
    right = np.array([np.cos(u), 0, -np.sin(u)])
    north = np.cross(look, right)
    anchor = np.array([side * 84, 1654, -1.0])
    coords = np.stack([p @ right, p @ north, p @ look], axis=1)
    local = coords[tri]
    base = local[:, 0, :2]
    b = local[:, 1, :2] - base
    d = local[:, 2, :2] - base
    det = b[:, 0] * d[:, 1] - b[:, 1] * d[:, 0]
    safe = np.where(abs(det) < 1e-7, 1, det)
    probes = []
    for x in (-2, 0, 3):
        aim = anchor + right * side * x
        q = np.array([aim @ right, aim @ north]) - base
        a1 = (q[:, 0] * d[:, 1] - q[:, 1] * d[:, 0]) / safe
        a2 = (b[:, 0] * q[:, 1] - b[:, 1] * q[:, 0]) / safe
        w = np.stack([1 - a1 - a2, a1, a2], axis=1)
        exposed = (abs(det) > 1e-7) & (w.min(axis=1) >= -0.00001)
        assert exposed.any()
        depth = (local[:, :, 2] * w).sum(axis=1)
        i = np.argmax(np.where(exposed, depth, -np.inf))
        g = w[i] @ c[tri[i], 1]
        probes.append(dict(facing=bool(det[i] > 0), green=round(float(g), 4)))
    return probes


for key, side in [("left", -1), ("right", 1)]:
    stats[key] = sample_ear(side)
print("VIGIL PROFILE", json.dumps(stats, sort_keys=True), flush=True)
for side in ("left", "right"):
    assert all(ray["facing"] and 0.03 < ray["green"] < 0.19 for ray in stats[side]), (
        side,
        stats[side],
    )
for key, budget in zip(
    ("lip", "orbital", "temple"), (0.15, 0.09, 0.06) if low else (0.08, 0.025, 0.014)
):
    assert stats[key] < budget, (key, stats[key])
