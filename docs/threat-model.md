# Security threat model and supply-chain controls

This is the threat model for the proposed four-node pod. It names assets, boundaries, and the controls the design already specifies. It is not a penetration test, not a scan of a live cluster, and not a certification. No exploit procedure is included. Healthcare zones and the inference manifest are in [security-and-compliance.md](security-and-compliance.md).

## Assets

| Asset | Why it matters |
| --- | --- |
| The 32 GPUs and their firmware | The thing the customer is buying. A tampered driver or a substituted chassis changes the acceptance result. |
| Model weights | Private inference is worthless if the weights are sent to a third-party API. |
| Clinical records | They stay in the site's record systems. This repository has none. |
| Training data the privacy office has released | A training job must not widen that release. |
| Audit and accounting logs | The acceptance security row is a denial plus a captured event. |
| Serials and the firmware manifest | The GO report refuses a pass that does not name them. |

## Boundaries

```text
site identity
    |
    +-- administration (named operators, Slurm, Kubernetes API audit)
    +-- training zone (Slurm, released or synthetic data)
    +-- private inference (default-deny namespace)
    +-- clinical data zone (not mounted into either pool by default)
    |
out of band: BMC on the SN2201 pair, credentials in the site secret store
external: chassis vendor, switch vendor, storage vendor, and the public internet
```

A node is in Slurm or in the inference pool, not both. NCCL rides NDR. Checkpoints ride Ethernet. Those are separate congestion and trust domains. The BMC is not a data path.

## Threats and the control this design uses

| Threat | Control | What remains |
| --- | --- | --- |
| A job or a pod sends prompts or weights to a public model API | Inference egress is denied. The example manifest has no cloud token and no pull secret. | A later allow rule for DNS or a registry must be written down. |
| A shared administrator password | Named accounts through site single sign-on. No password is stored in git. | The site has to enforce that account policy. |
| A training job mounts identified clinical storage | The training zone does not mount it by default. The synthetic phantom rejects non-`SYN-` study ids. | A released dataset is a privacy-office decision, stored outside this public repo. |
| One account sees another account's GPUs | Slurm cgroup v2 with device constraints, exclusive GPU allocation, MPS off. | The isolation check is an acceptance row and has not been run. |
| A support ticket contains a prompt or an accession number | Logs that can contain PHI stay on the pod. A bundle is reviewed before it leaves. | This is an operator rule, not a filter shipped here. |
| Someone reaches the BMC from the campus network | BMC ports land on the out-of-band switches. Credentials are unique per chassis and live in the site secret store. | The DGX user guide specifies one BMC port. A second path exists only if the site cabled one. |
| A container image is swapped or floats to a newer tag | The published manifest points at `registry.example.invalid`, which will not resolve. Before GO, the site pins an image by digest from its own registry. | The example tag `unreleased` is a placeholder, not a pin. |
| Firmware, an optic, or a power supply is not the part that was accepted | Receipt is checked against [hardware-bom.md](hardware-bom.md). The sign-off records serials. Rollback returns to the last accepted manifest, one component class at a time. | The ISL cable lane count and the storage nameplate are still open procurement items. |
| A DGX specification is pasted onto a different vendor's chassis | [tested-versus-proposed.md](tested-versus-proposed.md) forbids that. The GO report requires the vendor and chassis on every passing row. | A substitute server is allowed only after its own acceptance run. |
| The pod is called GO because a template box was checked | `acceptance/go_nogo.py` reads filed evidence and writes `acceptance/go-nogo-report.md`. The published decision is NO-GO. | An operator can still ignore the report. The handoff says that is a failed handoff. |

## Supply-chain controls

1. Buy the lines on the bill. Optics, switches, and cables keep their BasePOD part numbers until a written revision changes them.
2. On receipt, record vendor, model, and serial for every compute node, both QM9700 switches, both SN4600C switches, and the storage enclosure. Compare transceiver part numbers to the bill before they are installed.
3. Power supplies in one DGX chassis are the same manufacturer, and none are removed. That is a service-manual rule and a supply-chain check.
4. A Supermicro HGX H100-class server is a different purchase. Its power, airflow, NIC map, and warranty come from that vendor. They are not copied from the DGX datasheet.
5. Switch and storage warranties are the terms on the quote. The public DGX warranty sentence is not applied to them.
6. Firmware and driver changes use [../runbooks/production-rollback.md](../runbooks/production-rollback.md). The window records the manifest id before it starts.
7. The inference image is taken from the site registry and pinned by digest before the service is eligible for GO. Weights are in that image or on storage already inside the site.
8. This public repository does not contain patient records, passwords, tokens, BMC credentials, or internal hostnames.

## Filing evidence

Put measured logs under `benchmarks/workload-results/runs/<utc>/` and add records to `benchmarks/workload-results/evidence.json`. Until that file exists, the report generator treats every test as not run. The register in that directory stays empty for the same reason.
