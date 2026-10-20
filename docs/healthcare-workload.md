# Healthcare AI workload profile

The pod has two clinical-shaped uses. Both are design targets. Neither has been executed on hardware owned by this project, and neither uses a real patient record.

## Private clinical inference

A request arrives from inside the site, runs against weights that already sit on the pod, and returns to the caller. The weights and the request do not leave for a vendor-hosted model API. FP8 weights for a 405B-parameter model are 405 GB (`DERIVED` from one byte per parameter) and fit in one node's 640 GB of HBM3, with room left for a modest KV cache. BF16 weights are 810 GB and do not fit on one node. The scheduler places that larger case across nodes that have been moved into the inference pool, or the site picks a smaller model. ADR-001 records the memory arithmetic. ADR-005 records the pool boundary.

Identity, audit, and retention are in [security-and-compliance.md](security-and-compliance.md). The manifest in `configurations/kubernetes/` shows the isolation shape. It requests one GPU so the example stays obviously small. The GPU count for a real model is set at deploy time from that model's card, not from this file.

## Medical imaging training

The storage read gate uses a large-sample training step: 64 samples of 256 MB inside a 0.4 s I/O budget, and a second model of 1.5 GB/s per GPU. The higher number, 48.0 GB/s aggregate, is the gate. That sample size is an assumption about volumetric imaging, not a measurement of a PACS export.

The repository ships a generator for a geometric phantom, `benchmarks/synthetic-imaging/generate_phantom.py`. It writes a uint8 sphere on a gradient and a sidecar whose study id looks like `SYN-0001`. The sidecar's evidence class is `EXAMPLE`. The generator refuses identifiers that do not start with `SYN-`, and the unit test fails if a patient, accession, or institution field appears. Running the generator does not produce a storage-bandwidth result. Bandwidth remains the IOR gate.

A site dataset is in scope only after the privacy office releases it. This public repository is not the place that release is stored.

## Boundaries that stay visible

| Boundary | Rule in this design |
| --- | --- |
| PHI | Stays in the clinical-data zone. Not in git, not in a fixture, not in a support bundle by default. |
| Identity | Named accounts through site single sign-on. No shared training login. |
| Retention | Checkpoint counts in the capacity model are a disk assumption. Legal retention of a record is a separate, blank decision on the sign-off. |
| Access | Default-deny network policy on the inference namespace. Slurm cgroups on the training partition. |
| Evidence | Synthetic phantom is `EXAMPLE`. A future timing run on the pod would be `MEASURED` and would still use synthetic or released data. |
