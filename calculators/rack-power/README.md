# Rack power

`rack_power.py` prints the facility block from `calc/size_factory.py`.

```bash
python calculators/rack-power/rack_power.py
```

Profile A: two compute racks at 20.4 kW, three paths, each path at least 10.2 kW. Support feeds are traditional 2N sized for the full support nameplate. The pod total is 51.49 kW until the storage enclosure's real expected peak power replaces the 2.70 kW assumption.

The view's evidence class for these sums is `DERIVED`. `measured_results` is 0. Do not add the redundant path capacity (61.2 kW of compute-path capacity) to the IT load.

Narrative: [../../docs/power-and-cooling.md](../../docs/power-and-cooling.md).
