# Proposed design versus physically tested equipment

This repository publishes a proposed four-node H100 reference architecture. It does not publish measurements from a Supermicro server, a DGX H100, or any other chassis.

| Platform | Role in this repository | What is published | What is not published |
| --- | --- | --- | --- |
| Proposed four-node H100 pod | The design under review | Topology, sizing, gates, runbooks, a NO-GO sign-off template | Any benchmark, thermals, or job log |
| NVIDIA DGX H100 | Specification source for the proposed node | Figures quoted from NVIDIA documents and tagged `SPEC` | A measurement taken on a DGX system by this project |
| Supermicro HGX H100 class server | An allowed substitute chassis only after its own acceptance run | The statement that it is a different machine from a DGX H100 | Power, airflow, NIC map, bandwidth, or thermals presented as if they were DGX specifications or as if this project measured them |
| Neocloud H100 instances | Comparison case in the TCO model | Public list-price bands used as a modeled anchor, dated 2026-10-19 | A contract, an invoice, or a job run on a cloud GPU |

## How to read a DGX number

A sentence such as "the DGX H100 maximum system power is 10.2 kW" is a manufacturer specification. It becomes a measurement only when a named serial number, a meter, and a log are attached and the evidence class is set to `MEASURED`. Copying 10.2 kW into a Supermicro bill of materials does not make it a Supermicro result. An HGX baseboard can carry the same eight H100 SXM GPUs and still have a different chassis power, fan curve, PCIe retimer layout, and warranty.

## How a future measurement is filed

Put the raw log under `benchmarks/workload-results/runs/<utc>/` and add one row to the register in that directory. The row names the vendor, the chassis model, the serial, the test, and the evidence class. Until that row exists, the register stays empty on purpose.

The customer sign-off in `acceptance/signoff-template.md` is **NO-GO** for the same reason. A GO decision requires the acceptance matrix to be filled with `MEASURED` evidence from the chassis that will actually be operated.

## Tools and what they can prove

| Tool | Scope | What it cannot prove alone |
| --- | --- | --- |
| NVIDIA DCGM diagnostics | GPU health on the host where `dcgmi` runs | A 32-GPU collective. DCGM diagnostics are single-node. |
| `nvbandwidth` | Copy bandwidth across NVLink and PCIe on one node | InfiniBand performance |
| Standalone [NCCL Tests](https://github.com/NVIDIA/nccl-tests) | Multi-node collectives, including a 32-GPU all-reduce, when launched with Slurm or MPI | That the storage tier meets the checkpoint gate |
| IOR and fio | Filesystem throughput and a checkpoint-shaped write | GPU health |

NCCL Tests are the multi-node evidence. DCGM does not replace them.
