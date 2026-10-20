# Kubernetes — private inference only

Apply `clinical-inference.yaml` only on nodes that have been removed from the Slurm partition for that change window. Slurm and this namespace do not share GPU devices. ADR-005 is the decision.

The manifest is an isolation example:

- Namespace `clinical-inference` with the restricted pod-security label.
- Default-deny ingress and egress. One allow rule admits traffic from pods in the same namespace to port 8080. Egress stays denied, including DNS and any public inference API. Add a DNS or registry allow only as a recorded site change.
- Service account tokens are not mounted.
- The container runs as uid 65534, with a read-only root filesystem and every capability dropped.
- The image is `registry.example.invalid/inference:unreleased`. That name is reserved and will not resolve. There is no image pull secret in this file.
- The GPU request is 1. A 405B FP8 model is a different resource request, chosen from the model card when the site deploys. This example does not claim that fit.

Weights are expected in the image or on storage already inside the site. The pod does not call a cloud API token. Moving the node back to Slurm repeats the intra-node NCCL gate before users land on it.
