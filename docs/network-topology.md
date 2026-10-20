# GPU networking design

Two fabrics, on purpose. NVLink and NVSwitch stay inside each server. NDR InfiniBand connects the four servers for NCCL. Ethernet connects the servers to storage and to Slurm. This page is the design summary. Port-level detail is in [compute-and-nvlink.md](compute-and-nvlink.md) and [infiniband-fabric.md](infiniband-fabric.md). The decision records are [ADR-002](architecture-decisions/ADR-002-nvlink-and-ndr.md) and [ADR-003](architecture-decisions/ADR-003-two-switch-fabric.md).

## NVLink inside the node

Each H100 SXM presents 18 fourth-generation NVLink links and 900 GB/s total NVLink bandwidth (`SPEC`). One direction is 450 GB/s (`DERIVED`). The eight GPUs and four third-generation NVSwitch chips on the HGX baseboard are one NVLink domain. A job that stays on one node is expected to use that domain, and the NCCL topology must prefer NVLink for ranks on the same node.

The intra-node acceptance gate is all-reduce bus bandwidth of at least 350 GB/s on the large message, on every node. Bus bandwidth is the number that is gated. For eight ranks, bus bandwidth is algorithm bandwidth × 1.75, so 350 GB/s bus bandwidth is about 200 GB/s algorithm bandwidth. The 350 GB/s figure is a `GATE`. It is not an InfiniBand number and it has not been measured in this repository.

`nvbandwidth` is the one-node tool for NVLink and PCIe copy bandwidth. It does not test the fabric between nodes.

## NDR between nodes

Each DGX H100 has eight ConnectX-7 ports at up to 400 Gb/s NDR, brought out as four OSFP cages (`SPEC`). GPUDirect RDMA is required on those compute NICs so a GPU can register memory for the InfiniBand adapter. The design follows the DGX BasePOD 4-node pattern:

- Two QM9700 switches, 64 NDR ports each, 51.2 Tb/s bidirectional aggregate (`SPEC`).
- Four NDR ports from every node to each switch.
- Sixteen twin-port OSFP fiber cables, which present 32 endpoints.
- Eight inter-switch DAC cables, part 980-9IA0J-00N002.

There is no spine. A leaf-to-spine oversubscription ratio is therefore not a property of this pod. Each switch sees 16 of the 32 endpoints. Traffic that stays on one switch is inside a non-blocking 64-port chassis. Traffic that has to cross to the other switch uses the eight DAC cables. The lane count of part 980-9IA0J-00N002 is not stated in this repository. Until the datasheet is filed, the cross-plane bisection is `UNKNOWN`, not zero and not a calculated ratio.

One NDR port is 400 Gb/s, which is 50 GB/s of line rate (`DERIVED`). The inter-node all-reduce gate is 35.0 GB/s bus bandwidth, 0.70 of that line rate (`GATE`). For 32 ranks the bus-bandwidth factor is 2 × 31/32 = 1.9375, so 35 GB/s bus bandwidth is about 18.06 GB/s algorithm bandwidth. Five repetitions are required. The worst sample must pass, and the coefficient of variation must be at most 0.05. `all_gather`, `reduce_scatter`, and `alltoall` run once without a numeric gate. A non-zero `#wrong` count fails the test.

Standalone [NCCL Tests](https://github.com/NVIDIA/nccl-tests) are the multi-node evidence. DCGM diagnostics, including DCGM's NCCL diagnostic plugin, run on one node. DCGM does not replace the 32-GPU all-reduce.

SHARP is supported by the Quantum-2 switches and is left off in the baseline. This design claims no SHARP speedup.

## What fails closed

Loss of one QM9700 removes four of the eight NDR links on every node. Running jobs fail or hit the Slurm kill wait. Later jobs may run on the remaining plane at a lower bus bandwidth, and that lower number is recorded rather than ignored. The 35 GB/s gate applies to the intact fabric. A reduced-plane run is a degradation record, not a silent pass.

An eight-rail SuperPOD leaf, one switch per rail, is the growth path once the pod is no longer four nodes. At four nodes it would leave most of each switch empty. A single QM9700 would make one switch failure take every compute link. Both alternatives are rejected in ADR-003. NVLink Switch System, which can join many nodes into one NVLink domain, is a different product, a different power budget, and a different failure domain. It is not this design.

If a site cannot operate InfiniBand, an Ethernet RoCE design is a documented alternative and a different acceptance plan. The brief for this repository specifies NDR.

## Storage network, and why it is not "the fabric"

Each node has two 100GbE ports into the SN4600C pair (`ASSUMPTION` aligned with the BasePOD cable bill). The NICs can run at up to 400GbE (`SPEC` capability). The baseline does not use that rate.

```text
compute-side line rate = 4 × 2 × 100 Gb/s / 8 = 100 GB/s
goodput assumption     = 100 × 0.70 = 70 GB/s
```

Four nodes inject 800 Gb/s into a pair of 6.4 Tb/s Ethernet switches. That downlink side is not what limits the pod. The storage target must present at least the same 100 GB/s, or the path is not 1:1 from compute NIC to disk. NDR injection is a different and much larger number, 4 × 8 × 50 GB/s = 1,600 GB/s, and it is not the storage budget.

RoCE on the storage NICs is allowed when the filesystem supports it. GPUDirect Storage is optional and is not assumed. A missed storage gate is remediated in this order: `O_DIRECT` and stripe alignment, more targets, then recable the storage NICs at 200GbE or 400GbE.

## Oversubscription, stated plainly

| Path | Ratio in this design | Class |
| --- | --- | --- |
| GPU to NVSwitch, inside one node | Full HGX domain, 900 GB/s per GPU | `SPEC` |
| Node to its QM9700 pair | 8 × 400 Gb/s attached, no spine | `SPEC` cabling pattern |
| Leaf to spine | Not present | — |
| Cross-plane, QM9700 to QM9700 | Unknown until the ISL datasheet is filed | Open item |
| Compute NIC to storage NIC | 100 GB/s line rate, 70 GB/s goodput assumption | `DERIVED` and `ASSUMPTION` |
| Storage NIC to disk | Must be at least the compute-side line rate, or say so | Procurement check |

Diagram: [../diagrams/network-fabric.svg](../diagrams/network-fabric.svg).
