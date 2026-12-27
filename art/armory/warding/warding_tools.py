"""The swallow shuttle and star graver. +Y points along the right-hand tool."""

import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "labor"))
from labor_tools import Tool, color, BRONZE, GOLD, LEATHER, IRON, OXIDE, WRAP
from warding_motion import EYE, CHISEL

INK = "#192133"
HONEY = "#b27139"
MAPLE = "#cb8850"
AMBER = "#7b3b2a"
BONE = "#f1e0b9"
AZURE = "#98f8ff"
JADE = "#3ebfb0"
TEAL = "#1a645f"
PALE = "#dafbff"
VIOLET = "#705aa1"
BLUE = "#475376"


def silk(tool):
    # A wound bobbin occupies the opening between two swept maple rails.
    tool.shaft(
        [(0.051, 0.008, INK), (0.066, 0.012, HONEY), (0.170, 0.012, HONEY), (0.189, 0.008, INK)], 10
    )
    for y in (0.077, 0.153):
        tool.shaft(
            [
                (y - 0.008, 0.014, TEAL),
                (y - 0.004, 0.0235, BRONZE),
                (y, 0.024, GOLD),
                (y + 0.004, 0.0235, BRONZE),
                (y + 0.008, 0.014, TEAL),
            ],
            12,
            1,
        )
    rows = []
    for i in range(9):
        y = 0.083 + i * 0.00785
        peak = 0.017 + 0.003 * math.sin(math.pi * i / 8)
        rows.extend(
            [(y, peak - 0.0009, TEAL), (y + 0.002, peak, "#89e6d1"), (y + 0.005, peak, JADE)]
        )
    tool.shaft(rows, 12)


def shuttle():
    tool = Tool("ward")
    # Gentle upturn and a split-gold point. The narrow tail leaves room for
    # the fleshy part of the thumb as the grip slides through the shed.
    tool.shaft(
        [
            (-0.102, 0.003, INK),
            (-0.092, 0.011, HONEY),
            (-0.078, 0.019, MAPLE),
            (-0.061, 0.017, AMBER),
            (-0.045, 0.0145, LEATHER),
            (0.040, 0.0145, AMBER),
            (0.051, 0.017, HONEY),
            (0.069, 0.016, AMBER),
        ],
        12,
    )
    tool.shaft(
        [
            (-0.082, 0.017, INK),
            (-0.079, 0.020, BRONZE),
            (-0.076, 0.021, GOLD),
            (-0.073, 0.020, BRONZE),
            (-0.070, 0.018, INK),
        ],
        12,
        1,
    )
    tool.shaft(
        [
            (0.040, 0.015, AMBER),
            (0.046, 0.018, BRONZE),
            (0.05, 0.019, GOLD),
            (0.056, 0.019, BRONZE),
            (0.060, 0.016, LEATHER),
        ],
        10,
        1,
    )
    tool.wrap(-0.043, 4, 0.020, 0.0149)
    for sign in (-1, 1):
        rails = []
        for y, dist, w, h, z in [
            (0.043, 0.009, 0.005, 0.009, 0),
            (0.057, 0.011, 0.010, 0.015, 0),
            (0.072, 0.021, 0.012, 0.017, -0.004),
            (0.096, 0.033, 0.008, 0.021, -0.005),
            (0.129, 0.034, 0.008, 0.019, -0.002),
            (0.151, 0.029, 0.009, 0.016, 0),
            (0.171, 0.017, 0.010, 0.015, 0.003),
            (0.186, 0.006, 0.008, 0.009, 0.005),
            (0.191, 0.003, 0.006, 0.006, 0.004),
        ]:
            ring = []
            for j in range(10):
                a = j * math.pi / 5
                tone = [HONEY, MAPLE, BONE, MAPLE, AMBER, LEATHER, HONEY, AMBER, HONEY, HONEY][j]
                # The interior lip gets a darker glaze.
                ring.append(
                    (
                        (dist * sign + w * math.cos(a), y, z - h * math.sin(a)),
                        color(tone, 0.85 + 0.15 * sign * math.cos(a)),
                    )
                )
            rails.append(ring)
        tool.rings(rails, 0)
    silk(tool)
    tool.shaft(
        [
            (0.168, 0.011, LEATHER),
            (0.176, 0.017, BRONZE),
            (0.185, 0.016, GOLD),
            (0.190, 0.013, AMBER),
            (0.199, 0.008, HONEY),
            (0.207, 0.001, BONE),
        ],
        10,
        1,
    )
    tool.inlay(0.014, 0.181, 0.001, 0.013, 0.01, tip="#befae2")
    tool.tip = tuple(EYE)
    return tool


def graver():
    tool = Tool("rune")
    # Struck bronze heel, indigo leather grip, flattened ferrule, star core.
    tool.shaft(
        [
            (-0.124, 0.006, TEAL),
            (-0.110, 0.020, BLUE),
            (-0.101, 0.022, INK),
            (-0.082, 0.018, VIOLET),
            (-0.061, 0.0145, LEATHER),
            (0.044, 0.0144, INK),
            (0.055, 0.019, BLUE),
            (0.073, 0.020, VIOLET),
            (0.092, 0.016, IRON),
            (0.121, 0.009, TEAL),
        ],
        10,
    )
    tool.shaft(
        [
            (-0.127, 0.005, PALE),
            (-0.119, 0.018, JADE),
            (-0.110, 0.025, TEAL),
            (-0.106, 0.026, GOLD),
            (-0.100, 0.025, BRONZE),
            (-0.093, 0.021, INK),
            (-0.090, 0.019, GOLD),
        ],
        10,
        1,
    )
    tool.crown(-0.071, 0.018)
    for j in range(5):
        y = -0.049 + 0.0182 * j
        tool.shaft(
            [
                (y - 0.001, 0.0148, INK),
                (y + 0.002, 0.0157, "#684376"),
                (y + 0.015, 0.0153, "#3d2e51"),
                (y + 0.016, 0.0148, INK),
            ],
            10,
        )
    tool.shaft(
        [
            (0.041, 0.0147, INK),
            (0.047, 0.020, BRONZE),
            (0.052, 0.023, GOLD),
            (0.057, 0.022, BRONZE),
            (0.064, 0.021, INK),
            (0.078, 0.022, BLUE),
            (0.092, 0.017, IRON),
            (0.100, 0.016, BRONZE),
            (0.104, 0.017, GOLD),
            (0.110, 0.014, TEAL),
        ],
        10,
        1,
    )
    tool.inlay(0.020, 0.078, 0, 0.022, 0.015, tip=PALE)
    # The four facets meet at one exposed working point. A warm brass seat
    # makes the translucent-looking blue vertex pigments easy to pick out.
    rows = []
    for y, r, k in [
        (0.105, 0.009, 0.42),
        (0.112, 0.014, 0.67),
        (0.121, 0.015, 0.88),
        (0.133, 0.011, 0.94),
        (0.149, 0.006, 1),
        (0.164, 0.0015, 1),
        (0.166, 0.0001, 1),
    ]:
        ring = []
        for i, tone in enumerate((PALE, AZURE, "#27acda", TEAL, AZURE, "#3cc4cf", TEAL, "#97e8f1")):
            a = i * math.pi / 4 + 0.14
            ring.append(((r * math.cos(a), y, -r * math.sin(a)), color(tone, k)))
        rows.append(ring)
    tool.rings(rows, 1, True)
    tool.tip = tuple(CHISEL)
    return tool


def sculpt(kind):
    return {"ward": shuttle, "rune": graver}[kind]()
