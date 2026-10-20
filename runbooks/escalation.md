# Escalation and handoff

Roles are filled on the sign-off. This page does not invent phone numbers or contract identifiers. The operator copies those from the purchase order into the site's private contact sheet.

| Situation | First owner | Next |
| --- | --- | --- |
| GPU health, Xid, ECC, a missing GPU | Named operator | Chassis vendor, against the serial. NVIDIA for a DGX system. The substitute vendor for any other chassis. |
| NCCL below the gate on an intact cable map | Named operator | Fabric vendor for the QM9700 pair, with the port state and the raw NCCL log. No dataset attached. |
| IOR below the gate after the remediation order | Storage owner | Enclosure vendor, with the IOR summary and the bond state. |
| A power path, a breaker, or cooling | Facilities | Electrician for F8. Do not escalate power by scripting a PDU. |
| Denied-access test fails, or an audit stream is dark | Security | Stop inference expansion until the audit path is restored. |
| Customer asks for GO, or withdraws it | Customer approver | Operator updates the report. The git template stays NO-GO. |

## What a ticket contains

- Chassis vendor, model, and serial.
- Manifest id and the UTC start of the failing run.
- The gate name and the raw log.
- What was changed in the last window.

## What a ticket does not contain

- Patient names, accession numbers, or study identifiers from a real archive.
- Passwords, BMC credentials, munge keys, or cloud tokens.
- A DGX specification presented as a measurement of a different chassis.

## Handoff

Commissioning ends when a copy of the sign-off is filled, the register has the `MEASURED` rows it claims, and the named operator accepts day-2 response. Until that copy exists, the pod stays with the commissioning team and the decision is NO-GO.
