# Vendor documentation

Citations used by this design. Pages were read on 2026-10-19. Part numbers and power tables move between revisions. The bill of materials says which values to re-confirm at order time. A longer table, including figures this repository deliberately does not copy, is [../docs/sources.md](../docs/sources.md).

| Topic | Document |
| --- | --- |
| H100 SXM memory, NVLink, TDP, peak rates | [NVIDIA H100 product specifications](https://www.nvidia.com/en-us/data-center/h100/) |
| 18 NVLink links | [NVIDIA Hopper architecture in depth](https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/) |
| DGX H100 components, power, ports, environment | [DGX H100/H200 User Guide, Introduction](https://docs.nvidia.com/dgx/dgxh100-user-guide/introduction-to-dgxh100.html) |
| Rack density, heat, airflow, component power | [DGX SuperPOD data center design, Planning](https://docs.nvidia.com/dgx-superpod/design-guides/dgx-superpod-data-center-design-h100/latest/planning.html) |
| Three electrical paths | [DGX SuperPOD data center design, Electrical](https://docs.nvidia.com/dgx-superpod/design-guides/dgx-superpod-data-center-design-h100/latest/electrical.html) |
| Cooling follows full peak | [DGX SuperPOD data center design, Cooling](https://docs.nvidia.com/dgx-superpod/design-guides/dgx-superpod-data-center-design-h100/latest/cooling.html) |
| Two DGX H100 systems per rack as the practical maximum | [DGX SuperPOD FAQ](https://docs.nvidia.com/dgx-superpod/faq/latest/dgx-superpod.html) |
| 4-node switch and cable bill | [DGX BasePOD reference architecture](https://docs.nvidia.com/dgx-basepod/reference-architecture-infrastructure-foundation-enterprise-ai/latest/reference-architectures.html) |
| Four NDR ports to each compute switch | [DGX BasePOD networking](https://docs.nvidia.com/dgx-basepod/deployment-guide-dgx-basepod/latest/network-overview.html) |
| QM9700 radix and power | [QM9700/QM9790 specifications](https://docs.nvidia.com/networking/display/QM97X0PUB/Specifications) |
| SuperPOD storage tiers, including 40 GB/s per node as a design goal | [Storage architecture](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/storage-architecture.html) and [components](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/dgx-superpod-components.html) |
| Multi-node NCCL performance and correctness | [NVIDIA NCCL Tests](https://github.com/NVIDIA/nccl-tests) |
| Single-node GPU diagnostics | NVIDIA DCGM (`dcgmi diag`). The NCCL plugin in DCGM does not replace NCCL Tests across nodes. |
| One-node NVLink and PCIe copies | NVIDIA `nvbandwidth` |

NVIDIA product names and documents belong to NVIDIA. This repository cites them. It does not republish them.
