# Monitoring template

`h100-pod-dashboard.json` is a Grafana dashboard body. It queries DCGM metrics (`DCGM_FI_DEV_GPU_UTIL`, `DCGM_FI_DEV_FB_USED`, `DCGM_FI_DEV_GPU_TEMP`, `DCGM_FI_DEV_POWER_USAGE`, `DCGM_FI_DEV_XID_ERRORS`) and a node-exporter InfiniBand transmit rate. Those queries are the standard names. This file does not contain a sample series.

Import it only after a Prometheus on the acceptance network scrapes DCGM Exporter and the fabric counters. Until then the panels are empty, which is the honest state of this repository.

NCCL bus bandwidth and storage throughput remain acceptance logs. A placeholder metric name is in the dashboard so a site can export the parser's result later. Do not type a number from `acceptance/nccl/fixtures/` into the dashboard. That fixture is an `EXAMPLE`.

The panels cover utilization, memory, temperature, power, Xid errors, and fabric transmit. Job latency is the NCCL time column in the raw log, not a chart in this JSON.
