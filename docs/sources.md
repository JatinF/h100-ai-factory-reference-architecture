# Sources

Figures marked `SPEC` come from the documents below. Pages were read on 2026-10-19. Part numbers and power tables move between document revisions; the bill of materials tells the buyer which values to re-confirm at order time.

| Topic | Document | Used for |
| --- | --- | --- |
| H100 SXM peaks, 80 GB HBM3, 3.35 TB/s, 900 GB/s NVLink, 700 W TDP | [NVIDIA H100 product specifications](https://www.nvidia.com/en-us/data-center/h100/) | Per-GPU `SPEC` peaks. Tensor-core figures on that page are the with-sparsity numbers. |
| Hopper NVLink link count | [NVIDIA Hopper architecture in depth](https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/) | 18 fourth-generation NVLink links and 900 GB/s total bandwidth per GPU. |
| DGX H100 components, 10.2 kW, 4+2 PSU behavior, environment, port map | [DGX H100/H200 User Guide, Introduction](https://docs.nvidia.com/dgx/dgxh100-user-guide/introduction-to-dgxh100.html) | Node bill of materials, 38,557 BTU/h, 1,105 CFM, C19/C20 cords, OSFP-to-GPU map. |
| DGX datasheet summary | NVIDIA DGX H100 datasheet (public PDF, system power ~10.2 kW max, 32 petaFLOPS FP8, 640 GB) | Cross-check of the rounded FP8 marketing figure. |
| Rack density, EAP/EPP, heat, airflow rule, altitude, acoustics | [DGX SuperPOD data center design, Planning](https://docs.nvidia.com/dgx-superpod/design-guides/dgx-superpod-data-center-design-h100/latest/planning.html) | 10.2 / 20.4 / 40.8 kW rack patterns, 34,804 BTU/h, 157 ft³/min per kW, component EAP/EPP. |
| Three power paths, 4 PSUs energized | [DGX SuperPOD data center design, Electrical](https://docs.nvidia.com/dgx-superpod/design-guides/dgx-superpod-data-center-design-h100/latest/electrical.html) | N+1 with N = 2 sources, each source sized for 50% of peak. |
| Cooling aligned to full peak | [DGX SuperPOD data center design, Cooling](https://docs.nvidia.com/dgx-superpod/design-guides/dgx-superpod-data-center-design-h100/latest/cooling.html) | Cooling capacity follows the full IT heat load. |
| Practical rack density | [DGX SuperPOD FAQ](https://docs.nvidia.com/dgx-superpod/faq/latest/dgx-superpod.html) | Two DGX H100 systems per rack as the practical maximum in a typical air-cooled hall. |
| 4-node switch and cable counts | [DGX BasePOD reference architecture](https://docs.nvidia.com/dgx-basepod/reference-architecture-infrastructure-foundation-enterprise-ai/latest/reference-architectures.html) | 2 × QM9700, 2 × SN4600C, SN2201, 16 compute cables, 8 ISL cables, 5 control-plane servers in the BasePOD bill. |
| Port roles | [DGX BasePOD deployment guide, Networking](https://docs.nvidia.com/dgx-basepod/deployment-guide-dgx-basepod/latest/network-overview.html) | Four NDR ports to each QM9700; bonded Ethernet for storage and in-band. |
| QM9700 power and radix | [QM9700/QM9790 specifications](https://docs.nvidia.com/networking/display/QM97X0PUB/Specifications) | 64 × NDR, 51.2 Tb/s aggregate, 747 W typical passive, 1,720 W maximum with active cables. |
| SN4600C | NVIDIA Spectrum-3 SN4000 hardware user manual, SN4600/SN4600C specifications | 64 × 100GbE, 6.4 Tb/s, 466 W typical with passive cables, 2U. |
| HGX baseboard description | NVIDIA HGX H100 product carbon-footprint summary | 8 × 80 GB HBM3, four NVLink generation description, third-generation NVSwitch, 900 GB/s. |
| SuperPOD storage tiers, 40 GB/s per node as a design goal | [DGX SuperPOD storage architecture](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/storage-architecture.html) and [components](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/dgx-superpod-components.html) | The Best column is a larger fabric's target. This pod's gates are the workload arithmetic, not that column. |
| Multi-node collectives | [NVIDIA NCCL Tests](https://github.com/NVIDIA/nccl-tests) | The 32-GPU all-reduce. DCGM diagnostics do not replace this tool. |
| Neocloud price context for the TCO model | Public list-price trackers read on 2026-10-19 | Context only. The $3.50 and $2.40 anchors in `calculators/tco/` are `ASSUMPTION`, not a quote and not a median presented as a contract. The band that day was wide, roughly $1.68–$12.29 per GPU-hour depending on the tracker, and it mixed PCIe, SXM, and marketplace asks. |

## Figures deliberately not taken from a source

The following are `ASSUMPTION` or `GATE`, even where a vendor brochure might offer a similar number:

- Checkpoint bytes per parameter, experiment counts, and the 300 s checkpoint window.
- Corpus size, imaging sample size, batch, and the 1.5 GB/s-per-GPU planning factor.
- Erasure-coding layout, 15.36 TB drive capacity, and per-drive watts.
- The 0.70 storage goodput factor and the NCCL gate fractions.
- Any NCCL bus-bandwidth number, IOR number, or DCGM pass. Those become `MEASURED` only after a run on the pod.

The SuperPOD planning table lists storage at 2,880 W EAP / 3,600 W EPP and marks the model as "varies". This reference does not copy that pair onto its own filesystem. Storage power here is `DERIVED` from the drive-count assumption and is replaced by the chosen product's nameplate before construction.
