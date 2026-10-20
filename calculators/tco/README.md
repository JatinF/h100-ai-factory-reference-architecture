# Three-year comparison

`tco_model.py` prices the proposed pod against a GPU neocloud. Every dollar is an `ASSUMPTION` dated 2026-10-19. The pod watts are imported from the sizing model so this file cannot grow its own power number.

```bash
python calculators/tco/tco_model.py
python calculators/tco/tco_model.py --html calculators/tco/compare.html --report calculators/tco/tco_report.md
```

Open `compare.html` in a browser. Sliders move utilization, the on-demand rate, electricity, PUE, and a capital-cost multiplier. The private-inference checkbox marks the neocloud ineligible without hiding the cash, so the cost of keeping data on premises stays visible.

The base anchors are $3.50 per GPU-hour on demand and $2.40 reserved. Public trackers that day were wider than either anchor. Neither number is a quote. Depreciation is shown as non-cash and is not added on top of capital cost.

A 32-GPU pod at the placeholder capital cost does not win on cash against the $3.50 anchor. The report says so. Raising the cloud rate, lowering capital cost, or requiring data to stay on premises are the levers. The model is not tuned to force an on-premises win.
