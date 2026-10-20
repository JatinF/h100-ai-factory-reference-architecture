# Commissioning

Bring the pod up in this order. Stop when a step fails and record the defect on the sign-off. Do not skip ahead to a benchmark to "see if it works."

1. Facilities confirms Profile A power: each compute rack has three paths, each sized for at least 10.2 kW, and cooling is sized for 190,704 BTU/h with one cooling unit failed. This confirmation is a signature, not a script.
2. Electrician seats all six power supplies in each DGX system, same manufacturer, none removed. Cords are the C19/C20 leads for that chassis.
3. Confirm inlet air is inside the DGX user-guide range for the site's altitude before the systems stay under load.
4. Cable NDR exactly as the as-built map: four ports from each node to each QM9700, using the BasePOD part numbers unless the bill was formally revised. Record the ISL part and its lane count. That lane count is an open item until the datasheet is in the folder.
5. Cable two 100GbE ports per node into the SN4600C pair, and the BMC ports into the SN2201 pair.
6. Install the management servers and the storage enclosure. Replace the 2.70 kW storage assumption in `calc/size_factory.py` with the enclosure's expected peak power before calling the facility number final.
7. Inventory GPUs: `acceptance/health/gpu_health_check.sh` must see eight GPUs on each node. Then run it again with `RUN_DCGM_DIAG=yes`.
8. Record `nvidia-smi topo -m` and correct `gres.conf` if the CPU affinity assumption is wrong.
9. Run `nvbandwidth` on each node and file the log. This is the NVLink and PCIe row.
10. Install Slurm from the examples under `acceptance/slurm/`. Set `RealMemory` from `MemTotal`. Keep secrets out of git.
11. Run the NCCL suite: intra-node on every node, then the 32-GPU all-reduce, five times. File logs as `MEASURED` only with serials and a UTC start.
12. Run IOR with `CONFIRM_STORAGE_TEST=yes` against the parallel filesystem. Optional `fio` is informational and is not the gate.
13. Run the fault cases in the maintenance window.
14. Complete the security row with a denied call and an audit event. Use a synthetic identity, not a patient record.
15. Fill `acceptance/signoff-template.md` as a new report. The template in git stays NO-GO.

The pod is not in production at step 15 unless that new report checks GO.
