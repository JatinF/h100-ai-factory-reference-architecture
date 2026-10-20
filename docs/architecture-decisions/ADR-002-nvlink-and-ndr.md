# ADR-002 — NVLink inside the node, NDR InfiniBand between nodes

- Status: accepted for this reference
- Evidence: `SPEC` for both fabrics, `ASSUMPTION` for the choice

## Context

H100 SXM GPUs on an 8-GPU HGX baseboard talk over fourth-generation NVLink and four NVSwitch chips at 900 GB/s total per GPU. NVIDIA also sells an NVLink Switch System that extends that domain across servers, up to 256 GPUs. The brief asks for NVLink intra-node and NDR InfiniBand inter-node.

## Decision

Keep each server as its own NVLink domain. Connect the four servers with eight NDR 400 Gb/s ConnectX-7 ports per node, RDMA, and GPUDirect RDMA for collectives. Do not deploy NVLink Switch appliances.

## Alternatives considered

| Alternative | Why it was not selected |
| --- | --- |
| NVLink Switch System across all 32 GPUs | One memory-semantic domain and higher all-to-all bandwidth. Different switches, cables, power, and failure domain. It answers a scale-up question this pod does not have a workload for. The acceptance gates in this repository would not apply. |
| Ethernet RoCE for the compute fabric | Viable, and NVIDIA publishes a Spectrum-X pattern for HGX. The brief specifies NDR InfiniBand. RoCE remains a documented alternative if the site cannot operate InfiniBand. |
| HDR InfiniBand | Half the port rate. The DGX H100 compute NICs and the BasePOD bill are NDR. |

## Consequences

- Intra-node all-reduce is gated against NVLink (350 GB/s bus bandwidth). That gate is not an InfiniBand number.
- Inter-node all-reduce is gated against one NDR port (35 GB/s bus bandwidth, 0.70 × 50 GB/s). That gate is not an NVLink number.
- GPUDirect RDMA is required on the compute NICs. The NCCL topology must prefer NVLink for ranks on the same node.
- A buyer who later wants a single 32-GPU NVLink domain is buying a different architecture.
