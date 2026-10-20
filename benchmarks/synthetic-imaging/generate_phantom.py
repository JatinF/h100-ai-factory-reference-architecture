"""Write a synthetic geometric imaging volume.

The volume is a sphere on a gradient. The sidecar names a study id such as
SYN-0001. It does not accept patient, accession, or institution fields.
The bytes are an EXAMPLE fixture for pipeline tests, not a clinical study
and not a MEASURED benchmark.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

FORBIDDEN_METADATA_KEYS = frozenset(
    {
        "PatientName",
        "PatientID",
        "PatientBirthDate",
        "PatientSex",
        "PatientAddress",
        "OtherPatientIDs",
        "AccessionNumber",
        "InstitutionName",
        "InstitutionAddress",
        "ReferringPhysicianName",
        "MedicalRecordNumber",
        "SSN",
        "StudyInstanceUID",
        "SeriesInstanceUID",
    }
)


def phantom_voxels(nx: int = 64, ny: int = 64, nz: int = 32, seed: int = 1) -> bytes:
    if min(nx, ny, nz) < 2:
        raise ValueError("Volume axes must be at least 2")
    cx = (nx - 1) / 2
    cy = (ny - 1) / 2
    cz = (nz - 1) / 2
    radius = min(nx, ny, nz) * 0.28
    radius_sq = radius * radius
    out = bytearray(nx * ny * nz)
    index = 0
    for z in range(nz):
        for y in range(ny):
            for x in range(nx):
                dx = x - cx
                dy = y - cy
                dz = z - cz
                inside = dx * dx + dy * dy + dz * dz <= radius_sq
                background = (x * 3 + y * 5 + z * 7 + seed) % 40
                out[index] = 180 if inside else background
                index += 1
    return bytes(out)


def phantom_metadata(
    *,
    study_id: str = "SYN-0001",
    nx: int = 64,
    ny: int = 64,
    nz: int = 32,
    seed: int = 1,
) -> dict:
    if not study_id.startswith("SYN-"):
        raise ValueError("Study ids in this generator start with SYN-")
    voxels = phantom_voxels(nx, ny, nz, seed)
    meta = {
        "evidence_class": "EXAMPLE",
        "generator": "benchmarks/synthetic-imaging/generate_phantom.py",
        "study_id": study_id,
        "description": "Synthetic geometric phantom. Not a patient study.",
        "voxel_spacing_mm": [1.0, 1.0, 1.0],
        "shape_xyz": [nx, ny, nz],
        "dtype": "uint8",
        "sha256": hashlib.sha256(voxels).hexdigest(),
        "bytes": len(voxels),
        "patient_records": 0,
        "seed": seed,
    }
    overlap = FORBIDDEN_METADATA_KEYS.intersection(meta)
    if overlap:
        raise RuntimeError(f"Generator emitted forbidden keys: {sorted(overlap)}")
    return meta


def write_phantom(out_dir: Path, **kwargs: int | str) -> dict:
    meta = phantom_metadata(**kwargs)  # type: ignore[arg-type]
    nx, ny, nz = meta["shape_xyz"]
    voxels = phantom_voxels(nx, ny, nz, int(meta["seed"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "phantom.bin").write_bytes(voxels)
    (out_dir / "phantom.json").write_text(
        json.dumps(meta, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--study-id", default="SYN-0001")
    args = parser.parse_args()
    meta = write_phantom(args.out_dir, study_id=args.study_id)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
