"""Three-year cash comparison for the proposed pod.

Every dollar figure is an ASSUMPTION dated in PRICE_AS_OF. Nothing here is a
vendor quote, an invoice, or a MEASURED result. Electrical load is imported
from calc/size_factory.py so the cost model cannot grow a second power number.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "calc"))

from size_factory import build_model  # noqa: E402

PRICE_AS_OF = "2026-10-19"
HOURS_PER_YEAR = 8760

# Public list-price trackers on PRICE_AS_OF showed on-demand H100 asks spread
# from roughly $1.68 to $12.29 per GPU-hour, with cited medians near
# $3.49–$3.56. The $3.50 anchor sits in that median band. It is not a market
# clearing price and not a contract. SXM 8-GPU NDR nodes list higher than
# single-GPU marketplace asks. The $2.40 reserved anchor is an assumption
# below that median, used only as a capacity-reservation sensitivity.
PRICE_CONTEXT = (
    "On 2026-10-19, public H100 on-demand trackers spanned roughly "
    "$1.68–$12.29 per GPU-hour, with medians cited near $3.49–$3.56. "
    "Hyperscaler on-demand examples the same day included higher list rates. "
    "This model anchors on-demand at $3.50 and reserved capacity at $2.40. "
    "Both anchors are ASSUMPTION values inside or below that public band, "
    "not quotes."
)

ASSUMPTIONS = {
    "system_usd": 350_000,
    "network_storage_rack_usd": 450_000,
    "pue": 1.30,
    "usd_per_kwh": 0.12,
    "utilization": 0.70,
    "support_fraction": 0.08,
    "staff_usd_per_year": 150_000,
    "cloud_ondemand_usd_per_gpu_h": 3.50,
    "cloud_reserved_usd_per_gpu_h": 2.40,
    "egress_usd_per_GB": 0.08,
    "initial_dataset_TB": 50,
    "annual_incremental_TB": 20,
    "years": 3,
    "hours_per_year": HOURS_PER_YEAR,
    "capex_multiplier": 1.0,
    "phi_residency_required": False,
}


def build_tco(**overrides: float | bool) -> dict:
    """Return the modeled comparison. Unknown keys raise KeyError."""
    unknown = set(overrides) - set(ASSUMPTIONS)
    if unknown:
        raise KeyError(f"Unknown TCO override: {sorted(unknown)}")
    choice = dict(ASSUMPTIONS)
    choice.update(overrides)

    sized = build_model()
    pod_epp_w = sized["power"]["pod_epp_W"]
    gpus = sized["cluster"]["gpus"]
    nodes = sized["cluster"]["nodes"]

    capex_base = nodes * choice["system_usd"] + choice["network_storage_rack_usd"]
    capex = capex_base * choice["capex_multiplier"]
    utilization = choice["utilization"]
    years = choice["years"]
    hours = choice["hours_per_year"]

    annual_energy_kwh = (pod_epp_w / 1000) * choice["pue"] * hours * utilization
    annual_power_usd = annual_energy_kwh * choice["usd_per_kwh"]
    annual_support_usd = choice["support_fraction"] * capex
    annual_staff_usd = choice["staff_usd_per_year"]
    annual_opex_usd = annual_power_usd + annual_support_usd + annual_staff_usd
    onprem_cash = capex + annual_opex_usd * years

    # Decimal terabytes to decimal gigabytes: 1 TB = 1,000 GB.
    initial_egress = choice["initial_dataset_TB"] * 1000 * choice["egress_usd_per_GB"]
    annual_egress = choice["annual_incremental_TB"] * 1000 * choice["egress_usd_per_GB"]
    egress_3yr = initial_egress + annual_egress * years

    gpu_hours_year = gpus * hours * utilization
    gpu_hours_3yr = gpu_hours_year * years

    def cloud_cash(rate: float) -> float:
        return gpu_hours_3yr * rate + egress_3yr

    ondemand = cloud_cash(choice["cloud_ondemand_usd_per_gpu_h"])
    reserved = cloud_cash(choice["cloud_reserved_usd_per_gpu_h"])
    # Rate at which cloud cash equals on-prem cash. Egress stays on the cloud side.
    crossover = (onprem_cash - egress_3yr) / gpu_hours_3yr

    phi = bool(choice["phi_residency_required"])
    if phi:
        cloud_eligible = False
        recommendation = (
            "NO-GO for the neocloud: this workload requires private inference "
            "and the clinical data stays on premises. The cash table is still "
            "shown so the cost of that requirement is visible."
        )
    elif onprem_cash < ondemand:
        cloud_eligible = True
        recommendation = (
            "On these assumptions the on-premises cash is lower than the "
            "on-demand neocloud cash. That is a modeled comparison, not a "
            "purchase decision."
        )
    else:
        cloud_eligible = True
        recommendation = (
            "On these assumptions the on-demand neocloud cash is lower than "
            "the on-premises cash. A higher list rate, a lower capital cost, "
            "or a requirement that data stay on premises can reverse that. "
            "This is a modeled comparison, not a purchase decision."
        )

    return {
        "label": "MODELED",
        "price_evidence_class": "ASSUMPTION",
        "power_evidence_class": "DERIVED",
        "measured_results": 0,
        "price_as_of": PRICE_AS_OF,
        "price_context": PRICE_CONTEXT,
        "pod_epp_W": pod_epp_w,
        "gpus": gpus,
        "nodes": nodes,
        "assumptions": choice,
        "capex_base_usd": capex_base,
        "capex_usd": capex,
        "annual_energy_kwh": annual_energy_kwh,
        "annual_power_usd": annual_power_usd,
        "annual_support_usd": annual_support_usd,
        "annual_staff_usd": annual_staff_usd,
        "annual_opex_usd": annual_opex_usd,
        "onprem_cash_3yr_usd": onprem_cash,
        "egress_3yr_usd": egress_3yr,
        "gpu_hours_3yr": gpu_hours_3yr,
        "cloud_ondemand_cash_3yr_usd": ondemand,
        "cloud_reserved_cash_3yr_usd": reserved,
        "crossover_usd_per_gpu_h": crossover,
        "depreciation_straight_line_annual_usd": capex / years,
        "depreciation_note": (
            "Straight-line depreciation over the comparison window equals "
            "the modeled capital cost. It is non-cash and is not added to "
            "onprem_cash_3yr_usd, which already includes that capital cost."
        ),
        "phi_residency_required": phi,
        "cloud_eligible": cloud_eligible,
        "recommendation": recommendation,
    }


def _money(value: float) -> str:
    return f"${value:,.2f}"


def render_markdown(model: dict) -> str:
    a = model["assumptions"]
    lines = [
        "# Three-year comparison (modeled)",
        "",
        "MODELED — not a quote, not a measurement. "
        f"Price anchors dated {model['price_as_of']}.",
        "",
        model["price_context"],
        "",
        f"Pod planning load imported from `calc/size_factory.py`: "
        f"{model['pod_epp_W']:,} W (`{model['power_evidence_class']}`). "
        "Prices are "
        f"`{model['price_evidence_class']}`. "
        f"Measured results in this file: {model['measured_results']}.",
        "",
        "## Base-case assumptions",
        "",
        f"- Capital cost: {model['nodes']} systems × {_money(a['system_usd'])} "
        f"+ {_money(a['network_storage_rack_usd'])} network, storage, and racks "
        f"= {_money(model['capex_base_usd'])} before the capex multiplier "
        f"({a['capex_multiplier']}).",
        f"- Electricity: ${a['usd_per_kwh']:.2f}/kWh, PUE {a['pue']:.2f}, "
        f"utilization {a['utilization']:.0%}. The pod is planned at nameplate. "
        "Utilization scales energy, it does not invent a diversity factor.",
        f"- Support: {a['support_fraction']:.0%} of capital cost per year. "
        f"Staff: {_money(a['staff_usd_per_year'])} per year.",
        f"- Neocloud on-demand anchor: ${a['cloud_ondemand_usd_per_gpu_h']:.2f} "
        "per GPU-hour. Reserved anchor: "
        f"${a['cloud_reserved_usd_per_gpu_h']:.2f} per GPU-hour.",
        f"- Data transfer: {a['initial_dataset_TB']:.0f} TB once and "
        f"{a['annual_incremental_TB']:.0f} TB each year, at "
        f"${a['egress_usd_per_GB']:.2f}/GB. The 250 TB corpus is not moved every year.",
        "",
        "## Three-year cash",
        "",
        "| Case | 3-year cash | Class |",
        "| --- | ---: | --- |",
        f"| On-premises pod | {_money(model['onprem_cash_3yr_usd'])} | ASSUMPTION |",
        f"| Neocloud, on-demand anchor | {_money(model['cloud_ondemand_cash_3yr_usd'])} | ASSUMPTION |",
        f"| Neocloud, reserved anchor | {_money(model['cloud_reserved_cash_3yr_usd'])} | ASSUMPTION |",
        "",
        f"Annual on-premises power: {_money(model['annual_power_usd'])}. "
        f"Annual support: {_money(model['annual_support_usd'])}. "
        f"Annual staff: {_money(model['annual_staff_usd'])}.",
        "",
        f"Straight-line depreciation: {_money(model['depreciation_straight_line_annual_usd'])} "
        "per year. " + model["depreciation_note"],
        "",
        f"On-demand crossover: ${model['crossover_usd_per_gpu_h']:.2f} per GPU-hour "
        "at this utilization and capital cost. Below that rate, three-year cash "
        "favors the neocloud anchor. Above it, three-year cash favors the pod. "
        "A private-inference requirement can override either result.",
        "",
        "## Private inference",
        "",
        model["recommendation"],
        "",
        "Open `calculators/tco/compare.html` to move utilization, the cloud rate, "
        "electricity, PUE, capital cost, and the private-inference switch.",
        "",
    ]
    return "\n".join(lines)


def render_compare_html(model: dict) -> str:
    payload = {
        "label": model["label"],
        "price_as_of": model["price_as_of"],
        "price_context": model["price_context"],
        "pod_epp_W": model["pod_epp_W"],
        "gpus": model["gpus"],
        "measured_results": model["measured_results"],
        "system_usd": model["assumptions"]["system_usd"],
        "network_storage_rack_usd": model["assumptions"]["network_storage_rack_usd"],
        "nodes": model["nodes"],
        "capex_base_usd": model["capex_base_usd"],
        "pue": model["assumptions"]["pue"],
        "usd_per_kwh": model["assumptions"]["usd_per_kwh"],
        "utilization": model["assumptions"]["utilization"],
        "support_fraction": model["assumptions"]["support_fraction"],
        "staff_usd_per_year": model["assumptions"]["staff_usd_per_year"],
        "cloud_ondemand_usd_per_gpu_h": model["assumptions"]["cloud_ondemand_usd_per_gpu_h"],
        "cloud_reserved_usd_per_gpu_h": model["assumptions"]["cloud_reserved_usd_per_gpu_h"],
        "egress_usd_per_GB": model["assumptions"]["egress_usd_per_GB"],
        "initial_dataset_TB": model["assumptions"]["initial_dataset_TB"],
        "annual_incremental_TB": model["assumptions"]["annual_incremental_TB"],
        "years": model["assumptions"]["years"],
        "hours_per_year": model["assumptions"]["hours_per_year"],
        "onprem_cash_3yr_usd": model["onprem_cash_3yr_usd"],
        "cloud_ondemand_cash_3yr_usd": model["cloud_ondemand_cash_3yr_usd"],
        "cloud_reserved_cash_3yr_usd": model["cloud_reserved_cash_3yr_usd"],
        "crossover_usd_per_gpu_h": model["crossover_usd_per_gpu_h"],
        "annual_power_usd": model["annual_power_usd"],
    }
    blob = json.dumps(payload, indent=2)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Modeled three-year comparison — 32-GPU H100 reference</title>
  <style>
    :root {{
      --ink: #1b3a4b;
      --muted: #5c6b73;
      --cream: #f6f1e7;
      --card: #fffdf8;
      --line: #d9d0c1;
      --accent: #0e6b6b;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--cream);
      color: var(--ink);
      font: 17px/1.45 Georgia, "Iowan Old Style", serif;
    }}
    header, main {{ max-width: 920px; margin: 0 auto; padding: 28px 20px; }}
    .banner {{
      background: var(--ink);
      color: #f6f1e7;
      margin: 0;
      padding: 14px 20px;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      font: 600 13px/1.4 "Segoe UI", sans-serif;
    }}
    h1 {{ font-size: 32px; font-weight: 500; margin: 0 0 8px; }}
    h2 {{ font-size: 20px; font-weight: 500; margin: 28px 0 8px; }}
    p {{ margin: 0 0 12px; }}
    .context {{ color: var(--muted); font-size: 15px; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
    .card {{
      background: var(--card);
      border: 1px solid var(--line);
      padding: 16px 18px;
    }}
    .card h3 {{ margin: 0 0 6px; font-size: 16px; font-weight: 500; }}
    .figure {{ font: 600 28px/1.2 "Segoe UI", sans-serif; margin: 0; }}
    label {{ display: block; margin: 12px 0; font: 14px/1.3 "Segoe UI", sans-serif; }}
    input[type="range"] {{ width: 100%; accent-color: var(--accent); }}
    .check {{ font-size: 16px; }}
    #verdict {{
      border-left: 4px solid var(--accent);
      padding: 12px 14px;
      background: var(--card);
    }}
    footer {{ max-width: 920px; margin: 0 auto 40px; padding: 0 20px; color: var(--muted); font-size: 14px; }}
    @media (max-width: 720px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <p class="banner">Modeled — not a quote, not a measurement. Anchors dated {model["price_as_of"]}.</p>
  <header>
    <h1>On-premises pod and a GPU neocloud</h1>
    <p>Three-year cash for the proposed 32-GPU H100 reference. Capital cost, power, and cloud rates are assumptions. The {model["pod_epp_W"]:,} W planning load is derived by the sizing model.</p>
    <p class="context">{model["price_context"]}</p>
  </header>
  <main>
    <div class="grid">
      <article class="card">
        <h3>On-premises cash</h3>
        <p class="figure" id="onprem">{_money(model["onprem_cash_3yr_usd"])}</p>
        <p id="power-line">Power, support, and staff sit on top of capital cost. Depreciation is not added again.</p>
      </article>
      <article class="card">
        <h3>Neocloud on-demand cash</h3>
        <p class="figure" id="cloud">{_money(model["cloud_ondemand_cash_3yr_usd"])}</p>
        <p id="reserved-line">Reserved anchor: {_money(model["cloud_reserved_cash_3yr_usd"])}.</p>
      </article>
    </div>
    <h2>What moves the result</h2>
    <label>Utilization <output id="u-out"></output>
      <input id="u" type="range" min="0.10" max="1" step="0.01" value="{model["assumptions"]["utilization"]}">
    </label>
    <label>On-demand rate, USD per GPU-hour <output id="r-out"></output>
      <input id="r" type="range" min="1" max="12" step="0.05" value="{model["assumptions"]["cloud_ondemand_usd_per_gpu_h"]}">
    </label>
    <label>Electricity, USD per kWh <output id="k-out"></output>
      <input id="k" type="range" min="0.05" max="0.30" step="0.01" value="{model["assumptions"]["usd_per_kwh"]}">
    </label>
    <label>Capital-cost multiplier <output id="c-out"></output>
      <input id="c" type="range" min="0.60" max="1.60" step="0.05" value="1">
    </label>
    <label>PUE <output id="p-out"></output>
      <input id="p" type="range" min="1.10" max="1.80" step="0.05" value="{model["assumptions"]["pue"]}">
    </label>
    <label class="check"><input id="phi" type="checkbox"> Clinical data must stay on premises</label>
    <p id="cross">Crossover at the base case: ${model["crossover_usd_per_gpu_h"]:.2f} per GPU-hour.</p>
    <p id="verdict"></p>
  </main>
  <footer>
    Measured results published with this page: {model["measured_results"]}.
    Support is {model["assumptions"]["support_fraction"]:.0%} of capital cost per year.
    Staff is {_money(model["assumptions"]["staff_usd_per_year"])} per year.
    Egress is {model["assumptions"]["initial_dataset_TB"]:.0f} TB once plus
    {model["assumptions"]["annual_incremental_TB"]:.0f} TB per year at
    ${model["assumptions"]["egress_usd_per_GB"]:.2f}/GB.
    Formula source: calculators/tco/tco_model.py.
  </footer>
  <script id="defaults" type="application/json">
{blob}
  </script>
  <script>
    const defaults = JSON.parse(document.getElementById("defaults").textContent);
    const money = (n) => n.toLocaleString("en-US", {{style: "currency", currency: "USD"}});
    function evaluate() {{
      const u = Number(document.getElementById("u").value);
      const rate = Number(document.getElementById("r").value);
      const kwh = Number(document.getElementById("k").value);
      const mult = Number(document.getElementById("c").value);
      const pue = Number(document.getElementById("p").value);
      const phi = document.getElementById("phi").checked;
      const capex = defaults.capex_base_usd * mult;
      const annualPower = (defaults.pod_epp_W / 1000) * pue * defaults.hours_per_year * u * kwh;
      const annualSupport = defaults.support_fraction * capex;
      const annualOpex = annualPower + annualSupport + defaults.staff_usd_per_year;
      const onprem = capex + annualOpex * defaults.years;
      const gpuHours = defaults.gpus * defaults.hours_per_year * u * defaults.years;
      const egress = defaults.initial_dataset_TB * 1000 * defaults.egress_usd_per_GB
        + defaults.annual_incremental_TB * 1000 * defaults.egress_usd_per_GB * defaults.years;
      const cloud = gpuHours * rate + egress;
      const reserved = gpuHours * defaults.cloud_reserved_usd_per_gpu_h + egress;
      const crossover = (onprem - egress) / gpuHours;
      document.getElementById("u-out").textContent = Math.round(u * 100) + "%";
      document.getElementById("r-out").textContent = "$" + rate.toFixed(2);
      document.getElementById("k-out").textContent = "$" + kwh.toFixed(2);
      document.getElementById("c-out").textContent = mult.toFixed(2) + "×";
      document.getElementById("p-out").textContent = pue.toFixed(2);
      document.getElementById("onprem").textContent = money(onprem);
      document.getElementById("cloud").textContent = money(cloud);
      document.getElementById("reserved-line").textContent = "Reserved anchor at $"
        + defaults.cloud_reserved_usd_per_gpu_h.toFixed(2) + "/GPU-h: " + money(reserved) + ".";
      document.getElementById("power-line").textContent = "Annual power at these settings: "
        + money(annualPower) + ". Capital cost in this case: " + money(capex) + ".";
      document.getElementById("cross").textContent = "Crossover at these settings: $"
        + crossover.toFixed(2) + " per GPU-hour.";
      const verdict = document.getElementById("verdict");
      if (phi) {{
        verdict.textContent = "Cloud is not eligible. Private clinical inference keeps data on premises. The cash figures remain visible so that requirement has a price.";
      }} else if (onprem < cloud) {{
        verdict.textContent = "At this rate, three-year cash favors the on-premises pod. Still a model, not a quote.";
      }} else {{
        verdict.textContent = "At this rate, three-year cash favors the neocloud anchor. A private-inference requirement overrides the cheaper cash result.";
      }}
    }}
    for (const id of ["u", "r", "k", "c", "p", "phi"]) {{
      document.getElementById(id).addEventListener("input", evaluate);
    }}
    evaluate();
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    model = build_tco()
    text = json.dumps(model, indent=2)
    report = render_markdown(model)
    html = render_compare_html(model)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8", newline="\n")
    if args.report:
        args.report.write_text(report, encoding="utf-8", newline="\n")
    if args.html:
        args.html.write_text(html, encoding="utf-8", newline="\n")
    if not (args.json or args.report or args.html):
        print(report)


if __name__ == "__main__":
    main()
