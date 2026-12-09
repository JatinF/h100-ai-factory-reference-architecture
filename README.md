# NVIDIA H100 GPU Factory — 32-GPU Reference Architecture and Production Acceptance Plan

Proposed reference design for a four-node NVIDIA DGX H100 pod: 32 H100 SXM GPUs, 640 GB of HBM3 on each node, NVLink inside the node, and NDR InfiniBand between nodes. The repository also specifies the parallel filesystem, the rack power and cooling plan, and the tests that have to pass before the pod is handed to operations.

This is a design and an acceptance plan. It is not a record of an installed system. Manufacturer specifications, design assumptions, derived arithmetic, acceptance gates, and measured results are different kinds of evidence. The results ledger ships empty of production measurements.

No benchmark in this repository was measured on a Supermicro server, on a DGX H100, or on any other chassis. DGX figures are cited specifications. They are not Supermicro results. The distinction is written out in [`docs/tested-versus-proposed.md`](docs/tested-versus-proposed.md). The customer sign-off template is **NO-GO** until measured evidence from the chassis that will be operated is attached.

| | |
| --- | --- |
| Nodes | 4 × DGX H100 |
| GPUs | 32 × H100 SXM 80 GB |
| HBM3 | 640 GB per node, 2,560 GB in the pod |
| Inside the node | NVLink, 900 GB/s per GPU, through 4 NVSwitch chips |
| Between nodes | 8 × NDR 400 Gb/s per node, 2 × Quantum-2 QM9700 |
| Storage gates | 48.0 GB/s read, 37.8 GB/s write, 614 TB usable |
| Facility plan | 51.49 kW planning load, 2 compute racks at 20.4 kW |
| Scheduler | Slurm |

Numeric worksheet: [`calc/sizing_report.md`](calc/sizing_report.md).

## How to read a number

| Tag | Meaning |
| --- | --- |
| `SPEC` | Figure published by NVIDIA or a standards body cited in [`docs/sources.md`](docs/sources.md) |
| `ASSUMPTION` | Choice made by this reference |
| `DERIVED` | Arithmetic from the sources above, with the formula in the sizing model |
| `GATE` | Pass/fail threshold for a test that has not been run here |
| `MEASURED` | Observation from identified hardware, with raw logs |
| `EXAMPLE` | Synthetic row used to show a file format |

Details and the rules for recording a future measurement are in [`docs/evidence-policy.md`](docs/evidence-policy.md).

## Architecture

```mermaid
flowchart TB
  subgraph computeRack [Two compute racks, two DGX H100 each]
    N1[Node 1<br/>8x H100 + NVSwitch]
    N2[Node 2]
    N3[Node 3]
    N4[Node 4]
  end
  QM1[QM9700 A<br/>NDR 400 Gb/s]
  QM2[QM9700 B<br/>NDR 400 Gb/s]
  ETH[SN4600C pair<br/>100 GbE storage and in-band]
  OOB[SN2201 pair<br/>1 GbE BMC]
  FS[HA NVMe filesystem<br/>8+2 erasure coding]
  SLURM[Slurm controllers]

  N1 --> QM1
  N1 --> QM2
  N2 --> QM1
  N2 --> QM2
  N3 --> QM1
  N3 --> QM2
  N4 --> QM1
  N4 --> QM2
  QM1 --- QM2
  N1 --> ETH
  N2 --> ETH
  N3 --> ETH
  N4 --> ETH
  ETH --> FS
  N1 --> OOB
  SLURM --> ETH
  SLURM --> OOB
```

Each node keeps its eight GPUs on the HGX NVLink domain. The eight ConnectX-7 compute ports on a node split across the two InfiniBand switches, following the DGX BasePOD cabling pattern. Storage and in-band management use a separate Ethernet pair so a checkpoint write does not share a congestion domain with NCCL.

## What the pod is sized for

Three design workloads drive the storage and memory story. They are targets, not a claim that any of them has been trained on this hardware.

- A 70B-parameter mixed-precision Adam run. The checkpoint is 0.98 TB (`DERIVED`) and the full training state fits in the pod's 2,560 GB of HBM3 when sharded.
- A 405B-parameter checkpoint and offload case. The checkpoint is 5.67 TB (`DERIVED`). That state is larger than the 2,560 GB of HBM3, including after it is sharded. The design places a quarter of the optimizer state in each node's 2 TB of host memory and still writes the full checkpoint to the filesystem.
- A large-sample training read of 256 MB × a global batch of 64, delivered inside a 0.4 s I/O budget, plus a planning factor of 1.5 GB/s per GPU. The higher of those two read models sets the read gate.

The full arithmetic is in [`docs/storage.md`](docs/storage.md) and [`calc/size_factory.py`](calc/size_factory.py).

## Repository map

| Path | Contents |
| --- | --- |
| [`docs/architecture-overview.md`](docs/architecture-overview.md) | One-page scope and where each decision lives |
| [`docs/architecture-decisions/`](docs/architecture-decisions/) | Why 32 GPUs, why this fabric, why this storage gate |
| [`docs/tested-versus-proposed.md`](docs/tested-versus-proposed.md) | Measured versus modeled, DGX specifications versus a substitute chassis |
| [`docs/customer-requirements.md`](docs/customer-requirements.md) | Requirements and the evidence class of each answer |
| [`docs/hardware-bom.md`](docs/hardware-bom.md) | Nodes, optics, switches, racks, warranties |
| [`docs/network-topology.md`](docs/network-topology.md) | NVLink, NDR, RDMA, NCCL, oversubscription |
| [`docs/storage-design.md`](docs/storage-design.md) | Gates, and why 40 GB/s per node is a different design |
| [`docs/power-and-cooling.md`](docs/power-and-cooling.md) | Rack kW, redundant paths, heat, airflow |
| [`docs/security-and-compliance.md`](docs/security-and-compliance.md) | PHI boundaries, private inference, audit, access |
| [`docs/threat-model.md`](docs/threat-model.md) | Threat model and supply-chain controls |
| [`acceptance/go-nogo-report.md`](acceptance/go-nogo-report.md) | Automated decision based on filed evidence. |
| [`docs/healthcare-workload.md`](docs/healthcare-workload.md) | Clinical inference and synthetic imaging |
| [`docs/production-handoff.md`](docs/production-handoff.md) | Pointer to the operator checklist and the NO-GO template |
| [`diagrams/`](diagrams/) | Logical, rack, and fabric drawings |
| [`configurations/`](configurations/) | Slurm pointers, Kubernetes inference, Grafana template |
| [`benchmarks/`](benchmarks/) | Procedures and an empty measurement register |
| [`acceptance/acceptance-matrix.md`](acceptance/acceptance-matrix.md) | Pass/fail matrix, all rows not yet executed |
| [`acceptance/signoff-template.md`](acceptance/signoff-template.md) | Customer GO / NO-GO page. Published state is NO-GO |
| [`calculators/`](calculators/) | Sizing pointers, rack power, three-year cost model |
| [`runbooks/`](runbooks/) | Commissioning, failures, rollback, escalation |
| [`presentation/executive-briefing.pptx`](presentation/executive-briefing.pptx) | Customer briefing. Modeled dollars match `calculators/tco/` |
| [`references/vendor-documentation.md`](references/vendor-documentation.md) | Cited NVIDIA documents |
| [`docs/architecture.md`](docs/architecture.md) | Longer pod narrative |
| [`docs/sources.md`](docs/sources.md) | Source table and figures this design refuses to copy |
| [`acceptance/`](acceptance/) | Scripts that refuse to invent a result |
| [`results/`](results/) | Ledger schema. No production measurements are stored here |

## Reproduce the worksheet

```bash
python calc/size_factory.py
python -m unittest discover -s calc -t calc
python -m unittest discover -s acceptance/nccl -t acceptance/nccl
```

On Windows PowerShell, run the unittest modules from their own directories:

```powershell
python calc\size_factory.py
Set-Location calc; python -m unittest test_sizing.py
Set-Location ..\acceptance\nccl; python -m unittest test_parse_nccl.py
Set-Location ..\..\calculators\tco; python -m unittest test_tco.py
Set-Location ..\..\benchmarks\synthetic-imaging; python -m unittest test_phantom.py
```

The acceptance shell scripts are for the Linux cluster under test. They refuse to invent a result when the cluster tools are absent.

## Acceptance, in one pass

1. GPU inventory and DCGM level-3 diagnostics on all 32 GPUs.
2. Intra-node NCCL all-reduce, large message, bus bandwidth at least 350 GB/s on every node.
3. Four-node NCCL all-reduce, bus bandwidth at least 35 GB/s, five repetitions, coefficient of variation at most 0.05.
4. Slurm exclusive job across 32 GPUs, plus a cgroup isolation check.
5. IOR with `O_DIRECT`: at least 48.0 GB/s read and 37.8 GB/s write.
6. The fault cases in [`docs/fault-injection.md`](docs/fault-injection.md).
7. Signed handoff against [`docs/handoff.md`](docs/handoff.md), with raw logs stored as `MEASURED` records.

## Cost model

[`calculators/tco/compare.html`](calculators/tco/compare.html) compares three-year cash for this pod with a neocloud. Prices are modeled assumptions dated 2026-10-19, not quotes. With the placeholder capital cost and a $3.50 per GPU-hour on-demand anchor, the neocloud's cash is lower. The page says that. A private-inference requirement can make the cloud ineligible even when its cash is lower. Regenerate the page with `python calculators/tco/tco_model.py --html calculators/tco/compare.html --report calculators/tco/tco_report.md` after changing an assumption.

## Publication checklist

- [x] Reference architecture and assumptions documented
- [x] Physical and logical network diagrams completed
- [x] Hardware BOM and power/cooling calculations reviewed
- [x] NCCL, DCGM and storage acceptance tests defined
- [x] Security threat model and supply-chain controls included
- [x] Automated GO / NO-GO report implemented
- [x] Failure-injection and recovery runbooks documented
- [x] Slurm/Kubernetes integration and monitoring examples included
- [x] Three-year TCO model and design alternatives documented
- [x] README, license, example results and technical references finalized

The automated report's decision is **NO-GO**. Example results under `acceptance/nccl/fixtures/`, `acceptance/storage/fixtures/`, and `results/ledger.example.json` are parser fixtures. They are not measured runs. DGX specifications remain specifications, including where a Supermicro chassis is under discussion.

## License

[MIT](LICENSE). Manufacturer names and specifications remain the property of their owners. This repository quotes them for design traceability.
