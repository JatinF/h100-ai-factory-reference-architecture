# Compute nodes and NVLink

## Node specification

Values in this table are `SPEC` unless the evidence column says otherwise. Sources are listed in [`sources.md`](sources.md).

| Item | Value | Evidence |
| --- | --- | --- |
| GPUs | 8 × NVIDIA H100 SXM, 80 GB HBM3 each, 640 GB per node | `SPEC` |
| GPU TDP | Up to 700 W, configurable | `SPEC` |
| HBM bandwidth | 3.35 TB/s per GPU; 26.8 TB/s per node | per GPU `SPEC`; node `DERIVED` |
| FP8 Tensor Core | 3,958 TFLOPS per GPU with sparsity; 1,979 TFLOPS dense | sparse `SPEC`; dense `DERIVED` as half |
| FP16 / BF16 Tensor Core | 1,979 TFLOPS per GPU with sparsity | `SPEC` |
| TF32 Tensor Core | 989 TFLOPS per GPU with sparsity | `SPEC` |
| FP32 | 67 TFLOPS per GPU | `SPEC` |
| FP64 | 34 TFLOPS per GPU; 67 TFLOPS FP64 Tensor | `SPEC` |
| Node FP8, datasheet wording | 32 petaFLOPS | `SPEC` marketing total. Unrounded sparse product is 31.664 PFLOPS (`DERIVED`) |
| Pod FP8 sparse | 126.656 PFLOPS | `DERIVED` |
| Pod FP8 dense | 63.328 PFLOPS | `DERIVED` |
| Pod FP64 | 1,088 TFLOPS | `DERIVED` |
| NVSwitch | 4 chips on the 8-GPU baseboard | `SPEC` (HGX description and BasePOD core components) |
| NVLink | 900 GB/s total per GPU, 18 links | `SPEC` |
| NVLink, one direction | 450 GB/s per GPU | `DERIVED`: 900 / 2. Per link, 25 GB/s each way (`DERIVED`: 450 / 18) |
| CPUs | 2 × Intel Xeon Platinum 8480C, 56 cores each, 2.0 / 2.9 / 3.8 GHz base / all-core turbo / max turbo | `SPEC` |
| System memory | 2 TB, 32 DIMMs | `SPEC` |
| OS disks | 2 × 1.92 TB NVMe M.2, RAID 1 | `SPEC` |
| Data cache | 8 × 3.84 TB NVMe U.2, RAID 0 | `SPEC` |
| Pod-wide RAID 0 cache | 122.88 TB | `DERIVED`. Ephemeral. Checkpoints are written to the parallel filesystem. |
| Compute NICs | 8 × ConnectX-7, up to 400 Gb/s InfiniBand, in 4 OSFP cages | `SPEC` |
| Storage NICs | 2 × ConnectX-7 dual-port, Ethernet up to 400GbE | `SPEC` capability. This design cables 100GbE (`ASSUMPTION`). |
| BMC | 1GbE, Redfish and IPMI | `SPEC` |
| PSUs | 6 × 3.3 kW, 4+2 | `SPEC` |
| Maximum system power | 10.2 kW | `SPEC` |
| Form factor | 8U, 356 × 482.3 × 897.1 mm, 130.45 kg | `SPEC` |
| Inlet air | 5–30 °C, 20–80% relative humidity non-condensing | `SPEC` |
| Airflow | 1,105 CFM front to back at 80% fan PWM | `SPEC` |
| Acoustics | 97 dB LWA,m at 25 °C, 98.7 dB at 30 °C | `SPEC` |

The user-guide component table phrases the switch row as "4 x 4th generation NVLinks that provide 900 GB/s GPU-to-GPU bandwidth." The HGX description calls the same baseboard four NVSwitch chips with fourth-generation NVLink. This reference uses the second wording: four NVSwitch chips, 900 GB/s NVLink per GPU.

An earlier SuperPOD component page describes the node as 640 GB of HBM3 with 24 TB/s of aggregate memory bandwidth. That sentence matches 8 × 3 TB/s, the pre-final bandwidth from the Hopper launch material. The current H100 product page lists 3.35 TB/s per GPU. Design math uses 3.35 TB/s (`SPEC`) and 26.8 TB/s per node (`DERIVED`).

## What stays inside the node

Training collectives for ranks on the same DGX system use NVLink. PCIe Gen5 is specified by NVIDIA at 128 GB/s on the H100 interconnect row (`SPEC`), which is several times smaller than the NVLink total. A topology that places a GPU-to-GPU collective on PCIe or on the NIC loopback fails acceptance even if the job completes.

The published OSFP-to-GPU map (`SPEC`, user guide) is:

| OSFP port | GPU |
| --- | --- |
| OSFP4P2 | 0 |
| OSFP3P2 | 1 |
| OSFP3P1 | 2 |
| OSFP4P1 | 3 |
| OSFP1P2 | 4 |
| OSFP2P2 | 5 |
| OSFP2P1 | 6 |
| OSFP1P1 | 7 |

Acceptance records `nvidia-smi topo -m` and checks that each compute NIC sits on the CPU socket expected for its GPU. The as-built cable map names which physical port lands on which QM9700. This reference does not invent that split beyond the BasePOD rule: four NDR ports to each switch.

## MIG

The H100 SXM supports up to seven MIG instances of 10 GB (`SPEC`). The acceptance training profile uses whole GPUs. MIG is available for a later inference partition and is out of the initial handoff.

## Local disk policy

RAID 0 on the eight cache drives has no drive redundancy (`SPEC` of the array layout). Node-local scratch can disappear with one drive. Slurm jobs treat that filesystem as scratch. The durable checkpoint path is the parallel filesystem sized in [`storage.md`](storage.md).

## Memory placement for the large model

A 405B mixed-precision Adam checkpoint is 14 bytes per parameter × 405 × 10^9 parameters = 5.67 TB (`DERIVED`). Divided across 32 GPUs that is about 177 GB of optimizer and weight state per 80 GB GPU, so the state does not fit in HBM3. Divided across four servers it is 1.42 TB per node, which fits in the 2 TB of host memory (`DERIVED`) with about 0.58 TB left for the operating system and offload buffers.

The design assumption is that a 405B training job on this pod uses optimizer offload, and that a 70B job does not need it. Acceptance includes one short offload smoke job. The smoke job's peak host-memory reading and checkpoint byte count are `MEASURED` when the run exists. Until then, the fit numbers above stay `DERIVED`.
