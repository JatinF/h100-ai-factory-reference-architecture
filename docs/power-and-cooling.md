# Power and cooling

The calculator is [../calculators/rack-power/rack_power.py](../calculators/rack-power/rack_power.py). It prints the power block from `calc/size_factory.py` and does not keep a second set of watts. Facility narrative, altitude derating, and acoustics are in [power-cooling-facility.md](power-cooling-facility.md). Rack choice is [ADR-005](architecture-decisions/ADR-005-rack-and-scheduler.md).

## Planning load

| Load | Value | Class |
| --- | --- | --- |
| Four DGX systems at 10.2 kW | 40.80 kW | `DERIVED` from `SPEC` |
| Two QM9700 at the 1,720 W active-cable maximum | 3.44 kW | `DERIVED`. Optical BasePOD links are why the maximum is used instead of the 747 W passive typical. |
| Two SN4600C at 820 W EPP | 1.64 kW | `DERIVED` |
| Two SN2201 at 135 W EPP | 0.27 kW | `DERIVED` |
| Three management servers at 880 W | 2.64 kW | `DERIVED` from an example nameplate |
| Storage, 55 × 20 W plus 1,600 W chassis | 2.70 kW | `DERIVED` from `ASSUMPTION`. Replace before construction. |
| Pod | 51.49 kW | `DERIVED` |

DGX systems in this class run near peak for long jobs. The plan uses no diversity factor below nameplate. Support gear uses the higher published planning watts, not the typical passive watts, where NVIDIA publishes both.

## Circuits

Profile A is the default: two DGX systems per rack, 20.4 kW per compute rack. Three facility paths enter each compute rack. Each path feeds two of the six power supplies and is sized for at least 10.2 kW, half of the rack peak. Path capacity is redundant capacity. Two racks × three paths × 10.2 kW is 61.2 kW of installed path capacity serving 40.8 kW of compute nameplate. Do not add 61.2 kW to the IT load.

The support rack may use traditional 2N. Each feed is sized for the full support nameplate, 10.69 kW with the current storage assumption. Installed feed capacity on that rack is 21.38 kW and is also not additive IT load.

Profile B, four DGX systems in one rack at 40.8 kW, is conditional. Each of its three paths would need at least 20.4 kW, and the hall needs a cooling design for that density. NVIDIA's FAQ describes two DGX H100 systems per rack as the practical maximum in a typical air-cooled hall. Three or four belong in a hall built for the density, often with active rear doors. Profile B waits for a facilities signature.

Opening a breaker to prove a path is an electrician's test (fault case F8). This repository does not ship a script for it.

## Heat and air

NVIDIA publishes two DGX heat figures. The planning guide uses 34,804 BTU/h, which matches 10.2 kW × 3.412. The user guide lists 38,557 BTU/h. Cooling is sized to the higher user-guide figure for the four systems, 154,228 BTU/h, plus support heat. The planning total is 190,704 BTU/h, about 15.89 refrigeration tons (`DERIVED`). N+1 cooling means the remaining units still cover 190,704 BTU/h after one unit fails (`ASSUMPTION` of the cooling product, `DERIVED` load).

The facility airflow rule cited from the SuperPOD planning guide is 157 ft³/min per kW. Applied to 51.49 kW that is 8,084 CFM. The sum of the DGX user-guide airflow, 1,105 CFM at 80% PWM on each system, is 4,420 CFM. Provision the room to the 157 CFM/kW rule. The chassis airflow number does not size the room by itself.

Both heat figures and both airflow figures stay in the worksheet. Neither is a measurement from a Supermicro chassis. A substitute server brings its own nameplate.

## Inlet conditions

The DGX user guide lists inlet air of 5–30°C and 20–80% relative humidity at sea level, with altitude derating in the SuperPOD planning guide: 5–30°C to 1,000 ft, 5–25°C to 5,000 ft, and 5–20°C to 10,000 ft. Acoustics on that planning page are 97 dB LWA,m at 25°C and 98.7 dB at 30°C. Those are `SPEC` for the DGX system. They are part of why F8 requires a qualified electrician and hearing protection, and they are not field measurements from this project.
