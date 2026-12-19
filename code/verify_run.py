"""Independent recalculation of the recorded tool session.

The entries of the session (region data of the crops selected in each scenario, water source shares, energy intensities
and availability of the Water tab, demand, fuel shares and generation mix of the Energy tab) are read from
tool_runs/records/us_case_entries.json and passed to the reference implementation in nexus_model.py, and every
recalculated quantity is compared with the value the tool reported (results/us_case.json). The entries themselves are
compared with the planned entries in tool_runs/us_inputs.json.

Usage: python verify_run.py     -> results/verification.txt
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nexus_model as M  # noqa: E402

ROOT = os.path.dirname(HERE)
REC = os.path.join(ROOT, "tool_runs", "records")
OUT = os.path.join(ROOT, "results")
IDS = ["scenario1", "scenario2", "scenario3", "scenario4"]
CASE = "us_case"


def recorded_inputs(d, sid):
    """Entries of one scenario as they were recorded in the session."""
    return d[sid]


def compare(a, s):
    f, W, E = s["food"], s["water"], s["energy"]
    pairs = [("land_ha", a["land_ha"], f["land_ha"]), ("consumption_t", a["consumption_t"], f["consumption_t"]),
             ("production_t", a["production_t"], f["production_t"]), ("import_t", a["import_t"], f["import_t"]),
             ("export_t", a["export_t"], f["export_t"]), ("irrigation_m3", a["irrigation_m3"], f["irrigation_m3"]),
             ("farm_energy_GJ", a["farm_kj"] / 1e6, f["farm_energy_GJ"]), ("farm_carbon_t", a["farm_carbon_t"], f["farm_carbon_t"]),
             ("fertilizer_energy_GJ", a["fert_kj"] / 1e6, f["fertilizer_energy_GJ"]),
             ("fertilizer_carbon_t", a["fert_carbon_t"], f["fertilizer_carbon_t"]),
             ("net_food_cost_usd", a["net_food_cost_usd"], f["net_food_cost_usd"]),
             ("nutrition_energy", a["nutrition_energy"], f["nutrition"]["energy"]),
             ("water_total_m3", a["irrigation_m3"], W["demand_total_m3"]),
             ("energy_for_water_GJ", a["energy_for_water_gj"], W["energy_for_water_GJ"]),
             ("water_short_m3", sum(a["shortfall_m3"].values()), W["short_total_m3"]),
             ("energy_final_GJ", a["energy_tab"]["final_gj"], E["final_GJ"]),
             ("energy_electricity_GJ", a["energy_tab"]["electricity_gj"], E["electricity_GJ"]),
             ("energy_water_m3", a["energy_tab"]["water_m3"], E["totals"]["water"]),
             ("energy_land_ha", a["energy_tab"]["land_ha"], E["totals"]["land"]),
             ("energy_carbon_t", a["energy_tab"]["carbon_t"], E["totals"]["carbon"]),
             ("energy_cost_usd", a["energy_tab"]["cost_usd"], E["totals"]["cost"])]
    for src in M.SOURCES:
        pairs.append(("water_required_" + src, a["water_required_m3"][src], W["sources"][src]["required"]))
    for c, r in a["crops"].items():
        t = s["crops"][c]
        pairs += [("land_ha " + c, r["land_ha"], t["requiredLand"]), ("production_t " + c, r["production_t"], t["requiredProduction"]),
                  ("consumption_t " + c, r["consumption_t"], t["consumption"]), ("self_sufficiency " + c, r["self_sufficiency_pct"], t["selfSufficiency"])]
    nx = s["nexus"]
    pairs += [("nexus_water_m3", a["total_water_m3"], nx["water_m3"]["total"]),
              ("nexus_energy_GJ (water and farm)", a["total_energy_gj"], nx["energy_GJ"]["water_plus_farm"]),
              ("nexus_land_ha", a["total_land_ha"], nx["land_ha"]["total"]),
              ("nexus_carbon_t", a["total_carbon_t"], nx["carbon_t"]["total"])]
    return pairs


def main():
    d = json.load(io.open(os.path.join(REC, CASE + "_entries.json"), encoding="utf-8"))
    res = json.load(io.open(os.path.join(OUT, CASE + ".json"), encoding="utf-8"))
    plan = json.load(io.open(os.path.join(ROOT, "tool_runs", "us_inputs.json"), encoding="utf-8"))
    lines = ["Independent recalculation of the recorded tool session (%s)" % CASE,
             "Each line: scenario, quantities compared, largest relative difference between the recalculated and the reported value.", ""]
    worst_all, n_all = 0.0, 0
    entry_bad = []
    for sid in IDS:
        inp = recorded_inputs(d, sid)
        a = M.account(inp["crops"], inp["water_mix"], inp["e_kj_m3"], inp["availability"], inp["fuel_mix"], inp["gen_mix"])
        worst, wkey, n = 0.0, "", 0
        for key, mine, theirs in compare(a, res["scenarios"][sid]):
            theirs = 0.0 if theirs is None else theirs
            scale = max(abs(mine), abs(theirs))
            rel = 0.0 if scale < 1e-9 else abs(mine - theirs) / scale
            n += 1
            if rel > worst:
                worst, wkey = rel, key
        n_all += n
        worst_all = max(worst_all, worst)
        lines.append("%s  %3d quantities  largest relative difference %.2e%s" % (sid, n, worst, ("  (" + wkey + ")") if worst > 1e-12 else ""))
        # entries of the run against the planned entries
        p = plan["scenarios"][sid]
        if sorted(p["crops"]) != sorted(inp["crops"]):
            entry_bad.append((sid, "crops"))
        for c in inp["crops"]:
            for tab, fields in plan["region"][c].items():
                for k, v in fields.items():
                    if float(inp["crops"][c][tab][k]) != float(v):
                        entry_bad.append((sid, c, tab, k))
        if [float(x) for x in p["water"]] != inp["water_mix"]:
            entry_bad.append((sid, "water mix"))
        if any(float(inp["gen_mix"][k]) != float(v) for k, v in p["genMix"].items()):
            entry_bad.append((sid, "generation mix"))
        if any(float(inp["fuel_mix"][k]) != float(v) for k, v in plan["energy_tab"]["fuelMix"].items()):
            entry_bad.append((sid, "fuel mix"))
        if any(float(inp["e_kj_m3"][k]) != float(v) for k, v in plan["water_tab"]["energy_kj_m3"].items()):
            entry_bad.append((sid, "energy intensity"))
        if float(inp["availability"]["groundwater"]) != float(plan["water_tab"]["availability_m3"]["groundwater"]):
            entry_bad.append((sid, "availability"))
        if abs(inp["demand"]["industrial"] - res["scenarios"][sid]["water"]["energy_for_water_GJ"]) > 1e-6:
            entry_bad.append((sid, "energy demand is not the energy for water"))
        if [float(x) for x in inp["farm_fuel"]] != [100.0, 0.0]:
            entry_bad.append((sid, "farm fuel"))
    lines += ["", "Quantities compared: %d. Largest relative difference over the run: %.2e" % (n_all, worst_all),
              "Entries of the run that differ from the planned entries (tool_runs/us_inputs.json): %d %s" % (len(entry_bad), entry_bad[:5] if entry_bad else ""),
              "Nexus totals of the extracted results equal to the text of the report page: %s" % res["report_check_all_equal"]]
    io.open(os.path.join(OUT, "verification.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
