# ADR-005 — Two DGX systems per rack, Slurm for training, Kubernetes for inference

- Status: accepted for this reference
- Evidence: `SPEC` for rack-density guidance, `ASSUMPTION` for the scheduler split

## Rack decision

NVIDIA's SuperPOD planning guide calls four DGX H100 systems per rack the density optimum when the room can remove 40.8 kW. The SuperPOD FAQ calls two systems the practical maximum in a typical air-cooled hall. This reference defaults to two systems per compute rack (Profile A, 20.4 kW). Profile B, four systems and 40.8 kW, is allowed only after facilities signs the power-path and cooling gates.

## Scheduler decision

Slurm schedules exclusive GPU training jobs, the NCCL acceptance suite, and the burn-in. Kubernetes schedules private inference only, in a dedicated namespace, with a default-deny network policy. The two control planes do not share GPU devices. A node is either in the Slurm partition or in the inference pool for the duration of a change window, not both.

## Alternatives considered

| Alternative | Why it was not selected |
| --- | --- |
| Kubernetes for training as well | Possible with a device plugin and MPI operator. The acceptance plan, health prologue, and accounting requirement are written for Slurm. Adding a second training stack doubles the operational surface. |
| Slurm for inference | Works for batch scoring. It is a poor fit for a long-running private inference service with network policy and a stable Service address. |
| Four DGX systems in one rack as the default | Depends on a room most enterprise halls do not have. Profile B remains documented. |

## Consequences

- Training tenants and inference tenants are isolated by node allocation, namespace, and network policy.
- The inference image is pulled from the site registry. No cloud API token is part of this design.
- Moving a node between pools is a change-control action with the intra-node NCCL gate repeated before it returns to Slurm.
