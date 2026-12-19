"""Numbers of the article and of the supplementary material, read from the result files, with the formats used in the text.

Nothing is typed by hand in the two documents: every value is formatted from
    results/analysis.json                 instruments of the identity (analysis.py)
    results/us_case.json                  what the tool reported
    data/case/us_case_dataset.json        dataset of the case (build_dataset.py)
    tool_runs/us_inputs.json              planned entries of the run
    tool_runs/records/us_case_entries.json  entries recorded in the session
A few quantities that the documents quote and analysis.json does not hold are derived here from the same records.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import nexus_model as M  # noqa: E402
from verify_run import recorded_inputs  # noqa: E402


def _load(*parts):
    return json.load(io.open(os.path.join(ROOT, *parts), encoding="utf-8"))


A = _load("results", "analysis.json")
RES = _load("results", "us_case.json")
CASE = _load("data", "case", "us_case_dataset.json")
PLAN = _load("tool_runs", "us_inputs.json")
STATE = _load("tool_runs", "records", "us_case_entries.json")
TRANS = _load("data", "case", "transcribed_inputs.json")
# further instruments (analysis_extra.py, which itself imports this module and therefore runs before the file exists)
_EXTRA = os.path.join(ROOT, "results", "analysis_extra.json")
X = _load("results", "analysis_extra.json") if os.path.exists(_EXTRA) else {}

IDS =["scenario1", "scenario2", "scenario3", "scenario4"]
LAB = ["BAU", "S1", "S2", "S3"]
SC = {lab: A["scenarios"][sid] for sid, lab in zip(IDS, LAB)}
AGGS = ["land", "water", "groundwater", "energy", "carbon"]
LEVERS = M.LEVERS
GROUPS = {"demand": ["Population", "Use per person", "Sourcing"],
          "efficiency": ["Land per ton", "Water per hectare", "Nitrogen rate"],
          "mix": ["Water source mix", "Generation mix"]}
CROPS = ["Corn", "Sorghum", "Wheat", "Rice", "Soybeans"]
MINUS = "\u2212"

# ------------------------------------------------------------------------------------------------ accounts of the four scenarios
INP = {lab: recorded_inputs(STATE, sid) for sid, lab in zip(IDS, LAB)}
ACC = {lab: M.account(i["crops"], i["water_mix"], i["e_kj_m3"], i["availability"], i["fuel_mix"], i["gen_mix"]) for lab, i in INP.items()}


def crop_class(name):
    return name.split(" ")[0]


def crop_records(lab):
    """Records of the five crops in a scenario, keyed by crop class."""
    return {crop_class(n): r for n, r in ACC[lab]["crops"].items()}


def crop_entries(lab):
    """Entries of the five crops in a scenario (region data of the selected variants), keyed by crop class."""
    return {crop_class(n): d for n, d in INP[lab]["crops"].items()}


def basket_rate(lab, nutrient="N"):
    """Nutrient rate of the basket in kg per harvested hectare (land-weighted mean of the crop rates)."""
    recs = crop_records(lab)
    land = sum(r["land_ha"] for r in recs.values())
    return sum(r["land_ha"] * r["rates_kg_ha"][nutrient] for r in recs.values()) / land


def change(agg_key, a, b):
    """Relative change of a scenario quantity between two scenarios, in percent."""
    return 100.0 * (SC[b][agg_key] / SC[a][agg_key] - 1.0)


TOTAL_KEY = {"land": "land_ha", "water": "water_m3", "groundwater": "groundwater_m3", "energy": "energy_gj", "carbon": "carbon_t"}


def group_sum(step, agg, group):
    blk = A["attribution"][step][agg]["lmdi_pct"]
    return sum(blk[k] for k in GROUPS[group])


# prediction of S2 from the flow shares of S1 with the factors as they were entered (coefficients rounded in the entry forms)
def entered_factor_check():
    e1, e2 = crop_entries("S1"), crop_entries("S2")
    r1 = crop_records("S1")
    w1 = sum(r["irrigation_m3"] for r in r1.values())
    pred = sum(r1[c]["irrigation_m3"] * e2[c]["water"]["waterRequirementIrrigated"] / e1[c]["water"]["waterRequirementIrrigated"]
               for c in r1) / w1 - 1.0
    tool = SC["S2"]["irrigation_m3"] / SC["S1"]["irrigation_m3"] - 1.0
    return {"predicted_pct_with_entered_factors": 100 * pred, "tool_pct": 100 * tool,
            "entered_factor": {c: e2[c]["water"]["waterRequirementIrrigated"] / e1[c]["water"]["waterRequirementIrrigated"] for c in CROPS},
            "entered_n_factor": {c: e2[c]["fertilizer"]["nitrogenRequirement"] / e1[c]["fertilizer"]["nitrogenRequirement"] for c in CROPS}}


# sensitivity of the pumping intensity to the electricity price series, expressed through the elasticity (no further run)
def price_sensitivity():
    c = A["context"]
    m = INP["BAU"]["water_mix"]
    base = (m[0] * c["e_gw_kj_m3"] + m[1] * c["e_sw_kj_m3"]) / 100.0
    alt = (m[0] * c["e_gw_kj_m3_commercial_price"] + m[1] * c["e_sw_kj_m3_commercial_price"]) / 100.0
    d = alt / base - 1.0
    eps = A["elasticity"]["BAU"]["energy"]["energy per cubic meter"]
    return {"intensity_change_pct": 100 * d, "elasticity_energy": eps, "energy_change_pct": 100 * d * eps,
            "national_pj": c["national_pumping_energy_pj"], "national_pj_commercial": c["national_pumping_energy_pj_commercial_price"]}


# ------------------------------------------------------------------------------------------------ numbering of the supplementary material
# Sections, tables and figures of the supplementary material in the order in which that document presents them. Both build
# scripts take the numbers from these lists, so that a cross-reference of the article always points to the intended item.
SI_SECTIONS = ["dataset", "identity", "session", "verification", "results"]
SI_TABLES = [
    # Section S1: dataset
    "sources", "balances", "irrigation", "pumping_carriers", "pumping_sources", "field", "fertilizer", "nutrition", "generation",
    # Section S2: identity
    "paths", "worked", "croplinks",
    # Section S3: session
    "entries_crops", "entries_scenarios", "coef_food", "coef_energy",
    # Section S4: verification
    "verification",
    # Section S5: additional results
    "totals", "attribution", "stepwise", "bycrop", "elasticities", "prediction", "exchange", "headroom", "mixshift",
    "intensity", "cropprofile",
]
SI_SCREENS = ["region_data", "food_tab", "water_tab_demand", "water_tab_supply", "energy_tab_demand", "energy_tab_factors",
              "energy_tab_footprint", "energy_tab_summary", "water_tab_s3", "energy_tab_s3", "report_water", "report_nexus"]
# drawn figures (si_plots.py) and screens of the session, by section
SI_FIGURE_SECTIONS = {
    "dataset": ["data_flow", "outlook_links", "irrigation_inputs", "state_maps", "pumping_energy", "crop_coefficients", "generation_mix"],
    "identity": ["path_tree", "worked_example"],
    "session": ["session_flow"] + SI_SCREENS,
    "verification": ["verification_plot"],
    "results": ["flows_bau", "totals_by_crop", "stepwise_attribution", "crop_lever", "path_spectrum", "exchange_rates", "headroom_options",
                "mix_shift_plot", "intensity_steps", "crop_intensity", "alternatives"],
}
SI_FIGURES = [k for sec in SI_SECTIONS for k in SI_FIGURE_SECTIONS[sec]]
SI_DRAWN = [k for k in SI_FIGURES if k not in SI_SCREENS]


def si_section(key):
    return "Section S%d" % (SI_SECTIONS.index(key) + 1)


def si_table(key):
    return "Table S%d" % (SI_TABLES.index(key) + 1)


def si_figure(key):
    return "Fig. S%d" % (SI_FIGURES.index(key) + 1)


def si_figures(keys, word="Figs."):
    """Several consecutive figures of the supplementary material as one reference: Figs. S8 and S9, Figs. S10 to S22."""
    n = [SI_FIGURES.index(k) + 1 for k in keys]
    assert n == list(range(n[0], n[0] + len(n))), "figures are not consecutive: %s" % keys
    single = "Fig." if word == "Figs." else "Figure"
    if len(n) == 1:
        return "%s S%d" % (single, n[0])
    return "%s S%d %s S%d" % (word, n[0], "and" if len(n) == 2 else "to", n[-1])


def si_tables(keys):
    n = [SI_TABLES.index(k) + 1 for k in keys]
    assert n == list(range(n[0], n[0] + len(n))), "tables are not consecutive: %s" % keys
    if len(n) == 1:
        return "Table S%d" % n[0]
    return "Tables S%d %s S%d" % (n[0], "and" if len(n) == 2 else "to", n[-1])


def si_refs():
    """Placeholders of the cross-references: si.sec.<key>, si.tab.<key>, si.fig.<key>, and si.figs.<section> for all figures of a section."""
    out = {"si.sec." + k: si_section(k) for k in SI_SECTIONS}
    out.update({"si.tab." + k: si_table(k) for k in SI_TABLES})
    out.update({"si.fig." + k: si_figure(k) for k in SI_FIGURES})
    out.update({"si.figs." + k: si_figures(v) for k, v in SI_FIGURE_SECTIONS.items()})
    return out


# ------------------------------------------------------------------------------------------------ formats
def num(x, d=1, sign=False):
    """Number with thousands separators and a true minus sign."""
    s = "{:,.{d}f}".format(abs(x), d=d)
    if float(s.replace(",", "")) == 0.0:
        neg = False
    else:
        neg = x < 0
    if neg:
        return MINUS + s
    return ("+" + s) if sign else s


def pct(x, d=1, sign=False):
    return num(x, d, sign) + "%"


def sci(x, d=1):
    """Number in scientific notation with a superscript exponent, in the markup of build_lib."""
    m, e = ("%.*e" % (d, x)).split("e")
    e = int(e)
    return "%s \u00d7 10^{%s}" % (m, (MINUS + str(-e)) if e < 0 else str(e))


def words(n):
    return {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
            11: "eleven", 12: "twelve"}[n]


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    for lab in LAB:
        print(lab, "basket N rate %.2f kg/ha" % basket_rate(lab), "P %.2f" % basket_rate(lab, "P"), "K %.2f" % basket_rate(lab, "K"))
    print(entered_factor_check())
    print(price_sensitivity())
    for agg in AGGS:
        print(agg, {g: round(group_sum("BAU_to_S3", agg, g), 3) for g in GROUPS}, round(A["attribution"]["BAU_to_S3"][agg]["change_pct"], 3))
    for step in ("BAU_to_S1", "S1_to_S2", "S2_to_S3"):
        for agg in AGGS:
            b = A["attribution"][step][agg]["lmdi_pct"]
            print(step, agg, {k: round(v, 3) for k, v in b.items() if abs(v) > 5e-4})
    print("largest LMDI-Shapley difference:", max(A["attribution"]["BAU_to_S3"][a]["largest_difference_pct_points"] for a in AGGS))
    print("largest residuals:", max(abs(A["attribution"][s][a][r]) for s in A["attribution"] for a in AGGS for r in ("lmdi_residual", "shapley_residual")))
    print("largest closure:", max(max(v.values()) for v in A["closure"].values()))
