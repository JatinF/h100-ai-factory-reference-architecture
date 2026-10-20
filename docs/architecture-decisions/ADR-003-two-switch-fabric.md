# ADR-003 — Two QM9700 planes, not eight rails

- Status: accepted for this reference
- Evidence: `SPEC` BasePOD bill of materials, `ASSUMPTION` to follow it

## Context

A full rail-optimized leaf layer maps each GPU index to its own switch. Eight GPUs means eight leaves. That pattern is how a DGX SuperPOD scalable unit is built, where many nodes share each rail.

## Decision

Use the published DGX BasePOD four-node bill: two QM9700 switches, four NDR ports from each node to each switch, 16 twin-port DGX-to-switch cables, and the eight ISL cables named in that bill.

## Oversubscription

There is no spine, so there is no leaf-to-spine oversubscription ratio to quote. Each switch sees 16 of the 32 NDR endpoints. Traffic that stays on one plane is non-blocking inside a 64-port switch. Traffic that crosses planes depends on the ISL width.

The BasePOD bill lists eight ISL DAC cables, part 980-9IA0J-00N002. This reference does not derive a bisection bandwidth from that part number. The cable datasheet is an open procurement item. Until it is filed, cross-plane oversubscription is **unknown**, not zero.

Storage is a different network. Compute-to-storage attachment is 2 × 100GbE per node, 100 GB/s of line rate for the pod (`DERIVED`). That attachment is intentionally far below the 1,600 GB/s NDR injection line rate. Storage traffic is not carried on the compute fabric.

## Alternatives considered

| Alternative | Why it was not selected |
| --- | --- |
| Eight QM9700 leaves, one per rail | Correct at SuperPOD scale. At four nodes each leaf would have four downlinks. Cost and power buy an empty radix. |
| One QM9700 | Enough ports for 32 endpoints, and a single switch failure takes every compute link. The BasePOD pattern already buys the second switch. |
| Fat tree with a spine at day one | Justified when a fifth to thirty-second node is funded. It is a redesign, not a cable add. |

## Consequences

- Plane loss leaves four NDR links per node. Jobs at the time of the loss fail or hit the Slurm kill wait. Later jobs run at reduced bandwidth.
- NCCL's rail order should follow the as-built cable map. A random port-to-switch mapping wastes the two-plane layout.
- SHARP can be enabled later for a paired with/without measurement. No speedup is claimed.
