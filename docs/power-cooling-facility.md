# Rack power, cooling, and facility constraints

The pod is air-cooled DGX H100 equipment. Heat leaves the chassis in the exhaust stream. Liquid cooling, if a site wants it, is a rear-door heat exchanger or room-level water, not a cold plate inside the DGX chassis. The user guide lists the DGX H100 cooling method as air (`SPEC`).

## Two published heat numbers

| Source | Heat per DGX | Four DGX systems | Evidence |
| --- | --- | --- | --- |
| SuperPOD planning guide | 34,804 BTU/h | 139,216 BTU/h | `SPEC` × count. 34,804 / 10,200 W = 3.412 BTU/h per watt, so this figure matches the 10.2 kW nameplate. |
| DGX user guide | 38,557 BTU/h | 154,228 BTU/h | `SPEC` × count. This is higher than 10.2 kW × 3.412. |

The cooling plan uses the higher published DGX figure, then adds support-rack heat. Support-rack heat is the support-rack wattage × 3.412141633 BTU/h per watt (`DERIVED`).

```text
cooling plan = 154,228 + 36,476 = 190,704 BTU/h = 15.89 refrigeration tons
```

A facilities engineer confirms which datasheet revision governs the purchased serial numbers before the cooling unit is ordered. If the vendor confirms 34,804 BTU/h, the plan can be revised downward in the sizing model. Until that confirmation, the room is designed for 190,704 BTU/h.

## Electrical planning load

| Load | Watts | Evidence |
| --- | --- | --- |
| 4 × DGX H100 at 10.2 kW nameplate | 40,800 | `DERIVED` from `SPEC` |
| 2 × QM9700 at 1,720 W active-cable maximum | 3,440 | `DERIVED` from `SPEC` |
| 2 × SN4600C at 820 W SuperPOD EPP | 1,640 | `DERIVED` from `SPEC` planning table. Passive-cable typical is 466 W (`SPEC`), which is not the planning number. |
| 2 × SN2201 at 135 W EPP | 270 | `DERIVED` from `SPEC` planning table |
| 3 × management servers at 880 W | 2,640 | `DERIVED`. 880 W is the SuperPOD example EPP for a PowerEdge R750-class server (`SPEC` example), not a mandated SKU. |
| Storage enclosure | 2,700 | `DERIVED` from drive-power assumptions. Replace with the product nameplate. |
| Pod planning total | 51,490 | `DERIVED` |

NVIDIA's planning note says DGX H100 systems run at or near peak continuously on AI workloads (`SPEC`). This reference applies no diversity factor below nameplate (`ASSUMPTION` to follow that note).

## Compute-rack power paths

The DGX H100 has six power supplies. Four must be energized for full performance (`SPEC`, user guide and service manual). The SuperPOD electrical guide requires three facility paths into a DGX rack. Each path feeds two of the six supplies, and each path is sized for 50% of rack peak. Loss of any one path leaves four supplies up.

Profile A is the default (`ASSUMPTION`): two DGX systems in a rack, rack peak 20.4 kW (`SPEC` density table for two systems). Each of the three paths is at least 10.2 kW (`DERIVED`).

| Profile | DGX systems in the rack | Rack peak | Each of 3 paths | When it is allowed |
| --- | --- | --- | --- | --- |
| A, default | 2 | 20.4 kW | ≥ 10.2 kW | Baseline of this reference |
| B, dense | 4 | 40.8 kW | ≥ 20.4 kW | Only after cooling and the busway are signed for 40.8 kW in one footprint |

The SuperPOD planning guide calls four systems per rack the density optimum when the room can support it (`SPEC`). The SuperPOD FAQ calls two systems the practical maximum in a typical air-cooled hall, with three or four possible when the hall is built for the density and active rear doors are engineered (`SPEC` FAQ). Profile A follows the FAQ. Profile B follows the planning-guide optimum and is a conditional option, not the default.

Path capacity is redundant capacity. Two Profile A racks contain 2 × 3 × 10.2 kW = 61.2 kW of path capacity (`DERIVED`) serving 40.8 kW of compute nameplate. Adding path capacities together and calling the sum the IT load double-counts the redundancy.

Support rack (`ASSUMPTION`, matching the SuperPOD statement that management racks may use traditional 2N): two feeds, each sized for the full 10.69 kW support planning load. Installed support feed capacity is 21.38 kW (`DERIVED`).

Cord and outlet `SPEC` from the user guide: six locking cords per chassis, IEC C19/C20, 250 VAC, 20 A, 1.2 m. Each PSU is specified at 3,300 W, 200–240 V, 16 A. PDUs are metered per outlet. The as-built breaker directory maps outlet → PSU → path → upstream switchboard, and a qualified electrician performs the path-failure demonstration described by NVIDIA (open one upstream breaker, confirm four PSUs remain energized, close the breaker, repeat for each path). That demonstration is a facilities procedure. This repository does not script it.

## Cooling design

| Constraint | Value | Evidence |
| --- | --- | --- |
| DGX inlet, recommended band cited by NVIDIA from ASHRAE | 18–27 °C | `SPEC` via the planning guide |
| DGX allowable inlet | 5–30 °C at low altitude, tighter as altitude rises | `SPEC` |
| Altitude | 5–30 °C up to 1,000 ft; 5–25 °C to 5,000 ft; 5–20 °C to 10,000 ft | `SPEC` |
| Humidity | Recommended and allowable ranges in the planning-guide ASHRAE table, including dew point | `SPEC` as quoted there |
| Node airflow | 1,105 CFM front-to-back at 80% PWM | `SPEC`. Four nodes: 4,420 CFM (`DERIVED`). |
| Room airflow rule | 157 ft³/min per kW | `SPEC`. Applied to the 51.49 kW planning load: 8,084 CFM (`DERIVED`). |

The room-level 8,084 CFM figure is larger than the sum of the chassis airflow ratings. The design provisions the room to the SuperPOD per-kilowatt rule and records chassis airflow telemetry during acceptance. It does not average the two numbers.

Cooling equipment stays at or above 190,704 BTU/h with one cooling unit failed (`ASSUMPTION` of N+1, consistent with the SuperPOD instruction to align cooling to full peak rather than to a single power path).

For Profile A, 20.4 kW in one footprint is the heat the row has to remove. Acceptable methods are in-row cooling, hot-aisle containment with enough CRAH capacity, or a rear-door heat exchanger rated above 20.4 kW. For Profile B the door or the row cooler is rated above 40.8 kW. Chilled-water temperature, where a rear door is used, is selected so the door meets that load without condensation at the site's dew point (`ASSUMPTION` for the facilities engineer; the planning guide's recommended maximum dew point is part of the ASHRAE table they already have to meet).

Blanking panels fill unused rack units. The DGX airflow is front to back. Hardware with the opposite airflow does not share the compute rack.

## Weight, delivery, and noise

| Item | Value | Evidence |
| --- | --- | --- |
| One DGX system | 130.45 kg | `SPEC` |
| Four systems | 521.80 kg | `DERIVED` |
| Two systems on one Profile A rack | 260.90 kg of servers, before the cabinet, PDUs, and cable | `DERIVED` |
| Shipping | One system per pallet; pallet weight listed as 191 kg; chargeable product weight 170.45 kg | `SPEC` planning guide |

The floor tile, the route from the dock, and the cabinet's static rating are confirmed by the site's structural engineer against these masses and against the 897 mm chassis depth. The planning guide also requires a dock or liftgate, a staging room outside the data hall, and a way to move the crate. Those are `SPEC` delivery constraints for this class of equipment.

Acoustic power is 97 to 98.7 dB LWA,m (`SPEC`). The row is a hearing-protection area. The pod is not placed next to an occupied office without an acoustic design.

## Redundancy summary

| Domain | Arrangement | Survives | Residual risk |
| --- | --- | --- | --- |
| DGX PSU | 4+2, three facility paths | One path, or one or two PSUs, at full performance (`SPEC`) | Two paths lost, or three PSUs lost, takes the node down. A multi-node job then stops. |
| QM9700 | 1+1 PSU, two switches | One switch PSU; one switch with reduced GPU bandwidth | ISL or plane loss cuts inter-node bandwidth. Width of the ISL is confirmed from the cable datasheet. |
| Ethernet | Two SN4600C, bonded NICs | One in-band switch | Both switches down isolates storage. |
| Out of band | Two SN2201 | One management switch | Both down blocks BMC access and leaves the compute job otherwise running. |
| Slurm | Two controllers | One controller | See the software chapter. |
| Storage | Dual controllers, 8+2, multipath | A drive in a stripe, one controller, one Ethernet switch | Enclosure chassis loss. |
| Cooling | N+1 at 190,704 BTU/h | One cooling unit | A second cooling failure during the first repair is outside the plan. |
| Power, support rack | 2N | One feed | Both feeds share an upstream board if the site builds it that way. The one-line diagram has to show the independence explicitly. |
