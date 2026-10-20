# Three-year comparison (modeled)

MODELED — not a quote, not a measurement. Price anchors dated 2026-10-19.

On 2026-10-19, public H100 on-demand trackers spanned roughly $1.68–$12.29 per GPU-hour, with medians cited near $3.49–$3.56. Hyperscaler on-demand examples the same day included higher list rates. This model anchors on-demand at $3.50 and reserved capacity at $2.40. Both anchors are ASSUMPTION values inside or below that public band, not quotes.

Pod planning load imported from `calc/size_factory.py`: 51,490 W (`DERIVED`). Prices are `ASSUMPTION`. Measured results in this file: 0.

## Base-case assumptions

- Capital cost: 4 systems × $350,000.00 + $450,000.00 network, storage, and racks = $1,850,000.00 before the capex multiplier (1.0).
- Electricity: $0.12/kWh, PUE 1.30, utilization 70%. The pod is planned at nameplate. Utilization scales energy, it does not invent a diversity factor.
- Support: 8% of capital cost per year. Staff: $150,000.00 per year.
- Neocloud on-demand anchor: $3.50 per GPU-hour. Reserved anchor: $2.40 per GPU-hour.
- Data transfer: 50 TB once and 20 TB each year, at $0.08/GB. The 250 TB corpus is not moved every year.

## Three-year cash

| Case | 3-year cash | Class |
| --- | ---: | --- |
| On-premises pod | $2,891,764.77 | ASSUMPTION |
| Neocloud, on-demand anchor | $2,069,152.00 | ASSUMPTION |
| Neocloud, reserved anchor | $1,421,612.80 | ASSUMPTION |

Annual on-premises power: $49,254.92. Annual support: $148,000.00. Annual staff: $150,000.00.

Straight-line depreciation: $616,666.67 per year. Straight-line depreciation over the comparison window equals the modeled capital cost. It is non-cash and is not added to onprem_cash_3yr_usd, which already includes that capital cost.

On-demand crossover: $4.90 per GPU-hour at this utilization and capital cost. Below that rate, three-year cash favors the neocloud anchor. Above it, three-year cash favors the pod. A private-inference requirement can override either result.

## Private inference

On these assumptions the on-demand neocloud cash is lower than the on-premises cash. A higher list rate, a lower capital cost, or a requirement that data stay on premises can reverse that. This is a modeled comparison, not a purchase decision.

Open `calculators/tco/compare.html` to move utilization, the cloud rate, electricity, PUE, capital cost, and the private-inference switch.
