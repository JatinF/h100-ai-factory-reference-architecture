# Healthcare security architecture

This chapter is an architecture for private clinical inference and for training on data the site is allowed to use. It is not a HIPAA compliance determination, not a certification, and not a description of any hospital network. Examples use reserved names. They contain no patient records, passwords, tokens, or real addresses.

The workload profile is [healthcare-workload.md](healthcare-workload.md). The threat model and supply-chain controls are in [threat-model.md](threat-model.md). The Kubernetes shape is [../configurations/kubernetes/](../configurations/kubernetes/).

## Zones

| Zone | What it holds | What it must not do |
| --- | --- | --- |
| Clinical data | Identified imaging and notes, inside the site's record systems | Mount those systems into a training job by default. Export them to a public API. |
| Training | Data the site has already de-identified, or synthetic volumes from this repository | Share a Slurm account with the inference namespace. Write into the clinical record store. |
| Private inference | Model weights and requests that stay on the pod | Call a third-party inference endpoint. Pull weights from the public internet at request time. |
| Administration | Named operator accounts, Slurm accounting, Kubernetes audit, firmware manifest | Shared logins. Unnamed break-glass accounts without a recorded owner. |

A node is in the training zone or the inference zone for a given change window, not both. ADR-005 records that rule because the two schedulers must not allocate the same GPU.

## Identity and access

Operators and users authenticate through the site's existing single sign-on. This design does not add a local password file and does not document a shared `admin` credential. Slurm accounts map to named people. The Kubernetes `ServiceAccount` for inference does not mount a token into the workload unless the site has a reason to call the API server, which this manifest does not.

Authorization is least privilege: a training account submits to the `h100` partition, an inference deployer can change the `clinical-inference` namespace, and a facilities electrician is the only role that opens a breaker. The handoff names the people who hold those roles. This repository leaves the names blank.

## PHI isolation

Protected health information stays in the clinical-data zone. The inference path is private: the request terminates on the pod, the weights are on local storage or in the image, and the default Kubernetes network policy denies ingress and egress. A site that must reach a DNS server or an internal registry adds an explicit allow rule and records it. The published manifest does not add that allow, because a default allow would hide the decision.

Training jobs that need clinical images use a dataset the privacy office has already released, or they use the synthetic phantom in `benchmarks/synthetic-imaging/`. The phantom generator rejects study identifiers that do not start with `SYN-` and it has no fields for patient name, accession number, or institution.

Logs that can contain a prompt or an image identifier are treated as if they contain PHI. They stay on the pod's logging system. They are not pasted into a vendor ticket. A support bundle is reviewed before it leaves the site.

## Audit

The design expects four audit streams. None of them is configured with a real endpoint in this repository.

- Kubernetes API audit for the `clinical-inference` namespace: who changed a Deployment, who exec'd into a pod.
- Slurm accounting: who ran which job, on which GPUs, and how it ended.
- Storage access logs on the parallel filesystem: who read a training prefix.
- System authentication logs for SSH and the BMC. BMC credentials are unique per chassis and are stored in the site's secret store. They are not written into `slurm.conf`, into this git repository, or into the firmware manifest.

A failed login and a denied network flow are both events the acceptance security row must show how to capture. The acceptance matrix does not contain a sample of those events, because a sample would either be fake or would be real access data.

## Retention

Retention periods are a site policy, not a number this design invents for a regulator. The capacity model does assume a checkpoint retention count, and that assumption is about disk, not about the legal hold on a medical record. Clinical records follow the site's retention schedule in the clinical-data zone. Inference prompts, if they are stored at all, need an explicit retention decision before the service is called GO. The published sign-off leaves that decision blank.

## What this design does not claim

- It does not claim a HIPAA, HITRUST, or SOC attestation.
- It does not claim that the DGX system is certified for a clinical use.
- It does not include a business associate agreement, a key-management appliance, or a tested backup of the clinical record store.
- It does not store an example password, an API token, a pull secret, or an internal hostname.

Those omissions are intentional. A reviewer can add them in the site's private operations repository without this public design having to invent them.
