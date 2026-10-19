# Operational handoff

Handoff is the point where the acceptance ledger, the as-built documents, and an operations owner meet. The pod is handed over when every row below is signed. A row that is open stays open in writing, with an owner and a date. Silent exceptions are not accepted.

## Evidence the operations owner receives

| Artifact | Contents |
| --- | --- |
| As-built bill | Serial numbers against [`bom.md`](bom.md), including the cable part that resolved the ISL lane-count open item |
| Firmware manifest | Completed `acceptance/handoff/firmware_manifest.template.csv` |
| Cable map | OSFP port, GPU index, switch, switch port, cable serial |
| One-line power diagram | Path, breaker, PDU outlet, PSU, for all three compute paths and both support feeds |
| Cooling diagram | Inlet sensors, cooling units, N+1 capacity at 190,704 BTU/h |
| Sizing worksheet | Git revision of `calc/sizing_report.json` used for the gates |
| Results ledger | One `MEASURED` record per acceptance item, raw logs attached |
| Exception list | Any gate waived, who waived it, and the expiry |
| Credentials | Stored in the site vault. Not in the git repository. BMC, switch, Slurm accounting, PDU, and filesystem admin |

## Sign-off checklist

| # | Item | Owner | Done |
| --- | --- | --- | --- |
| 1 | Profile A or Profile B selected, and the other profile marked unused | Facilities | |
| 2 | Three compute paths demonstrated under F8, each leaving four PSUs up | Facilities | |
| 3 | Support rack carried on two independent feeds | Facilities | |
| 4 | Inlet temperature logged inside 5–30 °C for the whole burn-in, with altitude derating applied if the site is above 1,000 ft | Facilities | |
| 5 | Cooling proven at the planning heat load with one cooling unit off, or a written load-bank equivalent signed by facilities | Facilities | |
| 6 | Floor and route accepted for 130.45 kg per chassis | Facilities | |
| 7 | Hearing protection posted for the 97 dB acoustic zone | Facilities | |
| 8 | All 32 compute links at 400 Gb/s and the subnet-manager failover exercised | Network | |
| 9 | Storage bond survives F4, filesystem survives F6 | Storage | |
| 10 | IOR gates met with `O_DIRECT` | Storage | |
| 11 | 32 GPUs pass DCGM level 3, ECC and NVLink counters clean | Systems | |
| 12 | Intra-node NCCL gate met on every node | Systems | |
| 13 | Inter-node NCCL gate met, five samples, coefficient of variation ≤ 0.05 | Systems | |
| 14 | Slurm HA failover of `slurmctld` exercised once | Systems | |
| 15 | F1, F2, F3 pass | Systems | |
| 16 | 405B offload smoke job completes and the checkpoint size is recorded | Systems | |
| 17 | Burn-in duration recorded (8 h minimum, 72 h if the window allowed) | Systems | |
| 18 | Monitoring dashboards and alerts from the operations chapter are live | Operations | |
| 19 | Backup of Slurm state, accounting, and the firmware manifest tested with one restore | Operations | |
| 20 | Two operators besides the installer can drain a node, cancel a job, and open a vendor case | Operations | |
| 21 | Exception list empty, or each exception signed with an expiry | Operations owner | |

## Roles

| Role | Accountability |
| --- | --- |
| Facilities | Power paths, cooling, floor, dock, acoustic controls |
| Network | InfiniBand, Ethernet, cable map, subnet manager |
| Storage | Filesystem, multipath, rebuild, IOR |
| Systems | DGX OS, Slurm, NCCL, DCGM, manifests |
| Operations owner | Accepts the ledger, holds the exception list, runs the pod after handover |

One person can hold two roles on a small team. The operations owner is not the only signer of their own test evidence; another person witnesses the burn-in log.

## After handover

The first month uses the change rule in the Slurm chapter: one node, then the pod, with the NCCL gate repeated. Capacity growth (a fifth DGX system, a second storage enclosure, Profile B density) is a new worksheet run, not a field add. The 51.49 kW planning total and the 35.0 GB/s inter-node gate stop being the right numbers as soon as the node count changes.

## Close

The reference design is ready for procurement and installation when this document's open items are understood: storage product nameplate still replaces 2.70 kW, the ISL cable datasheet still confirms lane count, and `RealMemory` in Slurm is still filled from the installed nodes. The reference design is ready for production use only after the checklist is signed and the ledger contains `MEASURED` rows. Those rows are not part of the published repository until an operator adds them from a real pod.
