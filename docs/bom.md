# Bill of materials

Counts are for Profile A (two DGX systems in each compute rack, plus one support rack). Profile B moves the four DGX systems into one rack and does not change the component counts.

| Qty | Component | Source of the count | Open confirmation |
| --- | --- | --- | --- |
| 4 | NVIDIA DGX H100, 8 × H100 SXM 80 GB, 640 GB HBM3, 2 TB system memory | `ASSUMPTION` of node count, `SPEC` of the node | Serials and the DGX OS build at delivery |
| 2 | NVIDIA Quantum-2 QM9700, 920-9B210-00FN-0M0 | `SPEC` BasePOD 4-node bill | Airflow direction matches the support rack |
| 16 | NDR fiber cable DGX to switch, 980-9I570-00N030 | `SPEC` BasePOD bill | Length still reaches after the floor layout |
| 16 | DGX-side 2×400G OSFP transceiver, 980-9I51A-00NS00 | `SPEC` BasePOD bill | |
| 16 | Switch-side 2×400G OSFP transceiver, 980-9I510-00NS00 | `SPEC` BasePOD bill | |
| 8 | NDR ISL DAC, 980-9IA0J-00N002 | `SPEC` BasePOD bill | Lane count from this part's datasheet. Not derived in this repository. |
| 2 | NVIDIA SN4600C, 64 × 100GbE, Cumulus | `SPEC` BasePOD bill | 820 W EPP used for planning (`SPEC` planning table) |
| 8 | 100GbE cable, DGX storage/in-band to SN4600C | `DERIVED`: 4 nodes × 2 ports. BasePOD lists 8 of 980-9I13N-00C030 for 4 nodes | |
| 2 | 100GbE ISL between the SN4600C pair | `SPEC` BasePOD bill lists 2 | |
| 2 | NVIDIA SN2201 | `ASSUMPTION`. BasePOD lists 1 for 4 nodes. See deviations. | Second switch's uplink |
| 3 | x86 management servers, 2-socket, sized to run Slurm | `ASSUMPTION`. Planning power 880 W each from the SuperPOD R750 example | Replace 880 W with the purchased nameplate |
| 1 | Dual-controller NVMe enclosure, 55 × 15.36 TB, five 8+2 stripes and five hot spares | `DERIVED` procurement from the workload model | Vendor EPP replaces 2,700 W. Drive capacity is an assumption, so a different drive size re-runs `size_factory.py`. |
| 4 sets | Rack PDUs, metered, C19 outlets, three paths in each compute rack | `DERIVED` from the 6 cords per DGX (`SPEC`) and the three-path rule | Breaker directory |
| 2 | Deep EIA-310 cabinets for compute, plus one support cabinet | `ASSUMPTION` of Profile A | Internal depth clears 897 mm plus bend radius. Weight rating clears 130.45 kg per system plus the cabinet. |
| 1 | Rear-door or in-row cooling sized for 20.4 kW per compute rack and for pod heat of 190,704 BTU/h with N+1 | `DERIVED` load, `ASSUMPTION` of the cooling product | Facilities signature |

Spares to stock at handoff (`ASSUMPTION`): one DGX power supply of the same manufacturer as the installed set (the service manual requires matching manufacturers), one QM9700 fan or PSU as the support contract specifies, and one 15.36 TB SSD of the storage model's qualified part. The storage design already includes five hot spares in the enclosure; the shelf spare is for the next failure during a rebuild.

## Explicitly not in the bill

- NVLink Switch System and NVLink Switch cables. Intra-node NVLink is on the HGX baseboard.
- A separate UFM appliance. Optional, 750 W EPP in the SuperPOD example if the site adds it.
- A second storage enclosure. Optional replication target.
- Customer GPU or CPU parts. The DGX H100 is a system, not a kit of eight loose H100 cards.
