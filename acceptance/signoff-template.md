# Production acceptance report

| Field | Entry |
| --- | --- |
| System | Proposed four-node H100 pod |
| Chassis vendor under test | |
| Chassis model under test | |
| Serial numbers | |
| Firmware manifest | Link to a completed copy of `acceptance/handoff/firmware_manifest.template.csv` |
| Software manifest id | |
| Window (UTC) | |
| Operator | |
| Customer approver | |

Evidence classes: `SPEC` and `DERIVED` figures in `docs/` do not fill the result column. `EXAMPLE` fixtures do not fill it either. A DGX document is not a result from a Supermicro server. If those columns differ, say so here.

## Decision

- [ ] GO
- [x] NO-GO

Reason for the published template: no `MEASURED` evidence is in this repository. The boxes below are empty on purpose. Checking GO without linking logs from the chassis named above is a failed handoff.

A later team copies this file, attaches logs, and changes the decision. They do not edit this template into a fictional pass.

## Results

| Test | Result (pass / fail / not run) | Evidence link | Evidence class |
| --- | --- | --- | --- |
| GPU health | not run | | |
| NVLink and PCIe | not run | | |
| Multi-node NCCL | not run | | |
| GPU stress | not run | | |
| Storage IOR | not run | | |
| Storage fio (informational) | not run | | |
| Slurm scheduling | not run | | |
| Fault injection | not run | | |
| Security access test | not run | | |

## Unresolved defects

| Id | Severity | Description | Accepted for GO? | Owner |
| --- | --- | --- | --- | --- |
| | | | | |

A GO with open defects names each defect and the customer initials in the last column. A blank table plus a checked GO is not allowed. A blank table plus NO-GO is the current state.

## Operational ownership

| Role | Name | Accepts |
| --- | --- | --- |
| Named operator | | Day-2 response for GPU, fabric, and Slurm |
| Storage owner | | Filesystem, rebuilds, capacity |
| Facilities | | Power paths and cooling. F8 stays with an electrician. |
| Security | | Inference namespace, audit retention, PHI boundary |
| Customer | | GO or NO-GO |

## Approval criteria

All of the following are required before GO can be checked.

- [ ] Every matrix row is pass, or each failure is listed above and initialed.
- [ ] Logs are `MEASURED` and name this chassis.
- [ ] Intra-node NCCL bus bandwidth ≥ 350 GB/s on every node.
- [ ] Inter-node NCCL bus bandwidth ≥ 35.0 GB/s on the intact fabric, five repetitions, coefficient of variation ≤ 0.05.
- [ ] IOR read ≥ 48.0 GB/s and write ≥ 37.8 GB/s.
- [ ] Firmware manifest matches what is installed.
- [ ] Rollback plan is the one in `runbooks/production-rollback.md`, with the last accepted manifest identified.
- [ ] Private-inference requirement is recorded: data stays on premises, or the customer has written a different decision.
- [ ] No patient record, password, or token appears in the attached logs.

## Rollback

Last accepted manifest id:

Trigger to roll back:

Who is allowed to start it:

The procedure is [../runbooks/production-rollback.md](../runbooks/production-rollback.md).
