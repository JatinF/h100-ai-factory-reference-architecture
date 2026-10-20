# Hardware bill of materials

Profile A: two compute racks with two DGX H100 systems each, plus one support rack. Profile B moves the four systems into one rack and does not change the component counts. Counts below are the proposed design. No serial number in this file has been received, and no row is a measurement.

A Supermicro HGX H100-class server is not a line on this bill. It can be proposed as a substitute only after its own power, airflow, NIC map, and acceptance run. Copying a DGX wattage or a DGX cable part onto that chassis does not make it a DGX result. See [tested-versus-proposed.md](tested-versus-proposed.md).

| Qty | Component | Class | Open confirmation |
| --- | --- | --- | --- |
| 4 | NVIDIA DGX H100, 8 × H100 SXM 80 GB, 640 GB HBM3, 2 TB system memory | Node count is `ASSUMPTION`. The node contents are `SPEC`. | Serials and DGX OS build at delivery |
| 2 | NVIDIA Quantum-2 QM9700, 920-9B210-00FN-0M0 | `SPEC` BasePOD 4-node bill | Airflow direction matches the support rack |
| 16 | NDR fiber, DGX to switch, 980-9I570-00N030 | `SPEC` BasePOD bill | Length still reaches after the floor layout. BasePOD uses a 30 m part. The SuperPOD guide discusses paths up to 50 m. |
| 16 | DGX-side 2×400G OSFP, 980-9I51A-00NS00 | `SPEC` BasePOD bill | |
| 16 | Switch-side 2×400G OSFP, 980-9I510-00NS00 | `SPEC` BasePOD bill | |
| 8 | NDR inter-switch DAC, 980-9IA0J-00N002 | `SPEC` BasePOD bill | Lane count is not derived here. Confirm from the cable datasheet before claiming a cross-plane ratio. |
| 2 | NVIDIA SN4600C, 64 × 100GbE | `SPEC` BasePOD bill | Planning power uses the SuperPOD EPP of 820 W |
| 8 | 100GbE cable, DGX in-band to SN4600C | `DERIVED` 4 × 2. BasePOD lists 8 of 980-9I13N-00C030 for 4 nodes. | |
| 2 | 100GbE inter-switch link between the SN4600C pair | `SPEC` BasePOD bill | |
| 2 | NVIDIA SN2201 out-of-band switches | `ASSUMPTION`. BasePOD lists 1. | Second switch uplink |
| 3 | x86 management servers for Slurm | `ASSUMPTION`. Planning power is the SuperPOD PowerEdge R750 example, 880 W. | Replace 880 W with the purchased nameplate. BasePOD lists 5 control-plane servers if Base Command Manager is chosen. |
| 1 | Dual-controller NVMe enclosure, 55 × 15.36 TB | `DERIVED` from the workload model: five 8+2 stripes and five hot spares | Vendor expected peak power replaces 2,700 W. A different drive size re-runs `calc/size_factory.py`. |
| 4 sets | Metered rack PDUs with C19 outlets, three facility paths in each compute rack | `DERIVED` from six C19/C20 cords per DGX and the three-path rule | Breaker directory |
| 2 | Deep compute cabinets, plus 1 support cabinet | `ASSUMPTION` of Profile A | Internal depth clears 897.1 mm plus bend radius. Do not treat 1,200 mm as a cited specification. Weight rating clears 130.45 kg per system before the cabinet and PDUs. |
| 1 | Cooling for 20.4 kW per compute rack and 190,704 BTU/h for the pod, N+1 | Load is `DERIVED`. The product is `ASSUMPTION`. | Facilities signature |

## Optics and copper

Sixteen twin-port OSFP links present 32 NDR endpoints. Four NDR ports on each node land on each QM9700. The DGX user guide maps OSFP cages to GPUs: OSFP4P2 to GPU 0, OSFP3P2 to GPU 1, OSFP3P1 to GPU 2, OSFP4P1 to GPU 3, OSFP1P2 to GPU 4, OSFP2P2 to GPU 5, OSFP2P1 to GPU 6, OSFP1P1 to GPU 7. Network-module column 0 serves GPUs 0–3 and column 1 serves GPUs 4–7. That map is `SPEC`. The Slurm CPU affinity in `acceptance/slurm/gres.conf.example` is an `ASSUMPTION` until `nvidia-smi topo -m` is recorded on the delivered chassis.

Storage stays on the 100GbE pair. Compute traffic stays on NDR. The two networks do not share a congestion domain in this design.

## Rack equipment

Each compute rack holds two 8U DGX systems and the PDUs for three paths. Each path feeds two of the six power supplies and is sized for at least half of the rack nameplate, 10.2 kW on Profile A. Losing one path leaves four supplies, which is the count NVIDIA requires for full performance. Three remaining supplies mean reduced performance. Fewer than three leave the BMC only. Do not depopulate supplies, and keep every supply in a chassis from the same manufacturer.

The support rack holds two QM9700 switches, two SN4600C switches, two SN2201 switches, three management servers, and the storage enclosure. Its electrical design is traditional 2N. Each feed is sized for the full support nameplate, 10.69 kW in the current model, because the storage watts are still an assumption.

DGX combined server weight is 521.80 kg (`DERIVED` from 130.45 kg). Profile A puts 260.90 kg of servers in each compute rack before the cabinet, PDUs, and cables. The pallet weight on the SuperPOD planning page is a shipping figure, not the installed rack weight.

## Warranties

Warranty term is a procurement line, recorded from the quote into the handoff. NVIDIA's public DGX H100 datasheet has described a 3-year business-standard limited warranty. Re-read the datasheet revision on the order. That term is a DGX system warranty. It does not transfer to a Supermicro chassis, to the QM9700 or Spectrum switches, to the optics, or to the storage enclosure. Those warranties are whatever the purchase order says. This repository does not invent them.

Spares to stock at handoff (`ASSUMPTION`): one DGX power supply of the same manufacturer as the installed set, one switch field-replaceable unit named by the support contract, and one 15.36 TB SSD of the enclosure's qualified part. The five hot spares inside the enclosure are not this shelf spare.

## Explicitly not in the bill

- NVLink Switch System trays and NVLink Switch cables. Intra-node NVLink is on the HGX baseboard.
- A UFM appliance. Optional. The SuperPOD example uses 750 W if the site adds one.
- A second storage enclosure. Optional replication target.
- Loose H100 or CPU parts. The DGX H100 is a system.
- Any Supermicro power supply, fan, or NIC counted as if it were the DGX part.

The shorter table that earlier drafts kept at [bom.md](bom.md) points here so the two files cannot diverge.
