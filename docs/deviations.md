# Deviations from the NVIDIA DGX BasePOD bill

The compute node and the InfiniBand pattern follow the published DGX BasePOD H100 reference for four nodes. The items below are intentional differences. Each one is an `ASSUMPTION`.

| Topic | BasePOD 4-node publication | This reference | Why |
| --- | --- | --- | --- |
| Out-of-band switches | 1 × SN2201 | 2 × SN2201 | A single out-of-band switch is a single maintenance domain for every BMC. The second switch is small compared with a lost management path during a GPU job. |
| Control plane | 5 management servers for Base Command Manager | 3 servers: two Slurm controllers and one login node | The scheduler in this reference is Slurm. A site that deploys Base Command Manager uses NVIDIA's five-server control plane instead, and adds those servers' nameplate power to the support rack. |
| Fabric manager | UFM appliance in larger SuperPOD designs | Subnet manager on the QM9700 pair | Four nodes and two switches do not need a separate UFM appliance. UFM remains an add-on: the SuperPOD example lists 750 W EPP for a UFM appliance (`SPEC` example). |
| Storage | Selected by the deployment; cable plant is 100GbE | Capacity and bandwidth calculated in `calc/size_factory.py`, attached at 2 × 100GbE per node | The workload model is the point of the storage chapter. The NIC speed matches the BasePOD in-band cable plant. |
| Rack density | SuperPOD planning optimum is 4 DGX per rack when the room can cool 40.8 kW | Default is 2 DGX per rack, 20.4 kW | The SuperPOD FAQ calls two systems the practical maximum in a typical air-cooled hall. Profile B in the facility chapter keeps the 4-per-rack option available when power and cooling are signed off. |
| Scheduler examples | Base Command and Kubernetes appear in NVIDIA's software stack | Slurm configuration examples | The acceptance plan is written around Slurm job, GRES, and accounting behavior. |

None of these deviations change the GPU, the NVLink domain, or the per-node NDR port count.
