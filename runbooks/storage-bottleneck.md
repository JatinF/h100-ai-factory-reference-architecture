# Storage bottleneck

The cluster gate is IOR with `O_DIRECT`: at least 48.0 GB/s read and 37.8 GB/s write across four nodes. A single-node `fio` result is a clue. It is not that gate, and it is not the SuperPOD 40 GB/s per-node design goal.

## Confirm it is storage

1. Check that the job wrote to the parallel filesystem and not to the node-local RAID 0. The local cache is 30.72 TB, fast, and not redundant.
2. Check both 100GbE members of the bond. One member down is fault case F4: a 100 GB write should still finish on the remaining link, and then the member comes back.
3. Re-run IOR only with `CONFIRM_STORAGE_TEST=yes` and `SCRATCH` set to an acceptance directory. The script deletes its own files.

## Remediation order

The design's order is fixed so a recable is not the first guess.

1. Confirm `O_DIRECT` and that the stripe width matches the filesystem.
2. Add targets or data paths on the storage enclosure if the compute-side line rate (100 GB/s) is not visible at the disks.
3. Only then recable the storage NICs from 100GbE to 200GbE or 400GbE. The NICs are capable of the higher rate. The BasePOD bill this design follows is 100GbE. Recabling changes the power and the switch port plan, so it is a design change, not a midnight command.

## Integrity

Fault case F5 writes a large file, hashes it, reads it from another node, and checks that a one-byte flip of a copy is detected. Fault case F6 pulls one drive with the vendor procedure and confirms the checksum after rebuild onto a hot spare. Record the rebuild duration. There is no numeric rebuild SLO in this design.

Loss of the whole enclosure is not something this runbook repairs in place. Restore from the site's copy. That residual risk is accepted in the handoff.

## Capacity

If the filesystem crosses the free-space reserve, stop new experiment retention before you chase bandwidth. Usable installed capacity in the model is 614.40 TB. The amount that may be stored while keeping 20% empty is 491.52 TB. Those figures move if the drive size changes and `size_factory.py` is re-run.
