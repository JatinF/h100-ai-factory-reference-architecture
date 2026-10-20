# Synthetic imaging phantom

Generates a uint8 sphere on a gradient and a sidecar JSON. Study ids must start with `SYN-`. The sidecar has no patient, accession, or institution fields. Evidence class is `EXAMPLE`.

```bash
python benchmarks/synthetic-imaging/generate_phantom.py --out-dir /tmp/phantom
python -m unittest discover -s benchmarks/synthetic-imaging -t benchmarks/synthetic-imaging
```

On Windows, run `python -m unittest test_phantom.py` from this directory.

The phantom does not time the filesystem. Imaging bandwidth remains the IOR gate in the sizing model. Do not point this generator at a directory of real studies.
