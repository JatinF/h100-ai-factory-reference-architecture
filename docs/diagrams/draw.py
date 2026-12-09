"""Architecture diagram definitions.

Writes docs/diagrams/sketch-*.svg. Edit the specs here, never the SVGs.
Output is deterministic (seeded jitter).
"""

from pathlib import Path

from sketch import write_all

OUT = Path(__file__).resolve().parent

DIAGRAMS = {
    "sketch-architecture": {
        "title": "Proposed 32-GPU H100 pod: four nodes, three networks",
        "subtitle": "A design and an acceptance plan, not an installed system. Figures are "
        "SPEC, ASSUMPTION or DERIVED; none are MEASURED.",
        "rows": [
            {
                "label": "Compute fabric: NDR InfiniBand, 8 × 400 Gb/s per node",
                "color": "purple",
                "boxes": [
                    ("qa", "Quantum-2 QM9700 A", "NDR 400 Gb/s", "purple"),
                    ("qb", "Quantum-2 QM9700 B", "NDR 400 Gb/s", "purple"),
                ],
            },
            {
                "label": "Two compute racks, 20.4 kW each",
                "color": "green",
                "boxes": [
                    ("n1", "DGX H100 node 1", "8 × H100 SXM 80 GB\nNVLink via 4 NVSwitch",
                     "green"),
                    ("n2", "Node 2", "same", "green"),
                    ("n3", "Node 3", "same", "green"),
                    ("n4", "Node 4", "same", "green"),
                ],
            },
            {
                "label": "Storage and management",
                "color": "blue",
                "boxes": [
                    ("eth", "SN4600C pair", "100 GbE storage + in-band", "blue"),
                    ("oob", "SN2201 pair", "1 GbE BMC", "gray"),
                ],
            },
            {
                "label": None,
                "boxes": [
                    ("fs", "HA NVMe filesystem", "8+2 erasure coding · 614 TB\ngates 48.0 GB/s "
                     "read", "yellow"),
                    ("sl", "Slurm controllers", None, "orange"),
                ],
            },
        ],
        "edges": [
            ("n1", "qa", None),
            ("n2", "qa", None),
            ("n3", "qb", None),
            ("n4", "qb", None),
            ("n1", "eth", None),
            ("n2", "eth", None),
            ("n3", "eth", None),
            ("n4", "oob", "BMC"),
            ("eth", "fs", None),
            ("sl", "eth", None),
            ("sl", "oob", None),
        ],
        "notes": [
            "Each node links to both QM9700 switches; the arrows show one per node. "
            "Planning load 51.49 kW.",
        ],
    },
}

if __name__ == "__main__":
    write_all(DIAGRAMS, OUT)
