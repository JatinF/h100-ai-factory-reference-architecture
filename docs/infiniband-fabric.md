# Inter-node fabric

## Choice

GPU-to-GPU traffic between nodes uses NDR InfiniBand. NVLink is the intra-node fabric. This pod does not use an NVLink Switch System to join the four servers into one 32-GPU NVLink domain. That product can scale much further (`SPEC`: NVIDIA describes clusters up to 256 H100 GPUs). It is a different design, with different switches, cables, and power. The acceptance gates in this repository apply to the InfiniBand design only.

## Per-node injection

Each DGX H100 presents eight ConnectX-7 ports at up to 400 Gb/s InfiniBand (`SPEC`). Line rate of one port is 50 GB/s (`DERIVED`: 400 / 8). Eight ports is 400 GB/s of unidirectional line rate per node (`DERIVED`). Across four nodes the compute-fabric injection line rate is 1,600 GB/s (`DERIVED`). Application goodput is lower. The inter-node acceptance gate is 35 GB/s of NCCL all-reduce bus bandwidth per GPU, which is 0.70 × 50 GB/s (`GATE` from an `ASSUMPTION` fraction).

## Switch

The BasePOD bill for four DGX systems lists two NVIDIA Quantum-2 QM9700 switches, part 920-9B210-00FN-0M0 (`SPEC` bill).

| QM9700 item | Value | Evidence |
| --- | --- | --- |
| NDR ports | 64 × 400 Gb/s, 32 OSFP cages | `SPEC` |
| Aggregate throughput | 51.2 Tb/s bidirectional | `SPEC` |
| Typical power, passive cables | 747 W | `SPEC` |
| Maximum power, active cables | 1,720 W | `SPEC` |
| SuperPOD planning EAP / EPP | 1,376 W / 1,720 W | `SPEC` planning table |
| PSUs | 1+1 | `SPEC` |
| Management | Onboard subnet manager on the managed QM9700 | `SPEC` capability. This pod uses it (`ASSUMPTION`). |

The BasePOD cable list uses optical transceivers on the DGX-to-switch links, so the facility plan uses the 1,720 W active-cable maximum for each switch (`SPEC` applied as the planning number).

## Cabling pattern

From the BasePOD 4-node bill (`SPEC` counts):

| Item | Count | Part cited by BasePOD |
| --- | --- | --- |
| QM9700 | 2 | 920-9B210-00FN-0M0 |
| DGX-to-switch NDR fiber cables | 16 | 980-9I570-00N030 |
| OSFP transceivers on the DGX systems | 16 | 980-9I51A-00NS00 |
| OSFP transceivers on the switches | 16 | 980-9I510-00NS00 |
| ISL DAC cables between the switches | 8 | 980-9IA0J-00N002 |

Sixteen twin-port OSFP cables provide the 32 NDR endpoints (4 nodes × 8 ports) (`DERIVED` from the port count and the cable count). The deployment guide places four of each node's NDR ports on QM9700-A and four on QM9700-B.

The lane count inside part 980-9IA0J-00N002 is not asserted here. At order time the cable datasheet for that part is attached to the as-built bill, and the ISL width is written down as `SPEC` for the cable that was bought. Until that datasheet is in the file, bisection bandwidth between the two switches is an open item, not a derived claim.

## Why two switches, not eight rails

A full rail-optimized leaf layer gives each GPU index its own switch, which for eight GPUs means eight leaf switches. That is the SuperPOD pattern, and it pays off when many nodes share each rail. With four nodes, eight leaves would leave most ports empty. The BasePOD pattern of two switches is the published small-pod design, and this reference follows it.

Consequence, stated as a design property: the fabric has two planes of four links, not eight independent rails. NCCL still has a NIC per GPU. Plane failure costs half of the inter-node links. The fault-injection chapter tests one administratively disabled link and one drained node. It does not claim SHARP speedup; SHARP can be enabled for a paired with/without measurement later, and that pair would be `MEASURED`.

## Cable length

The SuperPOD planning guide limits InfiniBand cable path length to 50 m (`SPEC` for that architecture). This pod uses the BasePOD 30 m fiber part for the compute attachments. The support rack sits in the same row as the two compute racks so the ordered cable length stays inside the part's reach. A room layout that pushes a path past the cable's specified length is a redesign, not a field splice.

## Acceptance implications

- Every compute port reports NDR link-up at 400 Gb/s before any collective test.
- The subnet manager is running on one QM9700, with the second switch able to take the role. The handover is exercised once and the result recorded.
- `nvidia-smi topo -m` and `ibstat` (or the successor NVIDIA command on the installed MOFED) agree with the as-built cable map.
- The four-node all-reduce gate uses bus bandwidth, five repetitions, and a coefficient of variation of at most 0.05 (`GATE`). Procedure: [`acceptance-plan.md`](acceptance-plan.md).
