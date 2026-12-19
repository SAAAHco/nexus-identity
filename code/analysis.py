"""Instruments of the nexus identity, computed from the recorded tool session.

Reads   results/us_case.json                 what the tool reported
        tool_runs/records/us_case_entries.json  the entries of the session
        tool_runs/us_inputs.json             population of the two years
Writes  results/analysis.json                every number quoted in the article and the supporting information
        results/table_*.csv                  the same numbers as tables

Usage: python -I analysis.py
"""
import csv
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nexus_model as M  # noqa: E402
from verify_run import recorded_inputs  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results")
IDS = ["scenario1", "scenario2", "scenario3", "scenario4"]
LABEL = {"scenario1": "BAU", "scenario2": "S1", "scenario3": "S2", "scenario4": "S3"}
AGGS = ["land", "water", "groundwater", "energy", "carbon"]
GCAL = 1e6            # kcal per gigacalorie
YEAR = {"scenario1": 2023, "scenario2": 2035, "scenario3": 2035, "scenario4": 2035}    # marketing years 2023/24 and 2035/36
TARGET_YEAR = 2050    # marketing year 2050/51, for which the nexus inequality is evaluated
GROUP = {"demand": ["Population", "Use per person", "Sourcing"], "efficiency": ["Land per ton", "Water per hectare", "Nitrogen rate"],
         "mix": ["Water source mix", "Generation mix"]}


def crop_class(name):
    return name.split(" ")[0]


def main():
    d = json.load(io.open(os.path.join(ROOT, "tool_runs", "records", "us_case_entries.json"), encoding="utf-8"))
    res = json.load(io.open(os.path.join(OUT, "us_case.json"), encoding="utf-8"))
    plan = json.load(io.open(os.path.join(ROOT, "tool_runs", "us_inputs.json"), encoding="utf-8"))
    pop = {"scenario1": plan["population_million"]["2023"] * 1e6}
    for sid in IDS[1:]:
        pop[sid] = plan["population_million"]["2035"] * 1e6

    acc, lk, tm, inp = {}, {}, {}, {}
    for sid in IDS:
        i = recorded_inputs(d, sid)
        inp[sid] = i
        acc[sid] = M.account(i["crops"], i["water_mix"], i["e_kj_m3"], i["availability"], i["fuel_mix"], i["gen_mix"])
        lk[sid] = M.links(i["crops"], i["water_mix"], i["e_kj_m3"], i["fuel_mix"], i["gen_mix"], pop[sid], {c: crop_class(c) for c in i["crops"]})
        tm[sid] = M.terms(lk[sid])

    A = {"scenarios": {}, "closure": {}, "attribution": {}, "elasticity": {}, "crops_bau": {}, "notes": {}}

    # ---- scenario records: values reported by the tool, with the totals of the demonstration
    for sid in IDS:
        s, a = res["scenarios"][sid], acc[sid]
        f, W, E = s["food"], s["water"], s["energy"]
        kcal = a["dietary_energy_kcal"]           # dietary energy contained in the harvest (from tool entries and tool output)
        rec = {
            "label": LABEL[sid], "population": pop[sid],
            "use_t": f["consumption_t"], "production_t": f["production_t"], "import_t": f["import_t"], "export_t": f["export_t"],
            "land_food_ha": f["land_ha"], "land_energy_ha": E["totals"]["land"],
            "irrigation_m3": f["irrigation_m3"], "groundwater_m3": W["sources"]["groundwater"]["required"],
            "surface_water_m3": W["sources"]["surface"]["required"], "water_for_energy_m3": E["totals"]["water"],
            "groundwater_available_m3": W["sources"]["groundwater"]["available"],
            "groundwater_utilization_pct": W["sources"]["groundwater"]["utilization"],
            "groundwater_flag": W["sources"]["groundwater"]["flagText"], "verdict": W["verdict"],
            "shortfall_m3": W["short_total_m3"],
            "energy_for_water_gj": W["energy_for_water_GJ"], "energy_by_source_gj": W["energy_by_source_GJ"],
            "field_energy_gj": f["farm_energy_GJ"], "fertilizer_energy_gj": f["fertilizer_energy_GJ"],
            "carbon_pumping_t": E["totals"]["carbon"], "carbon_field_t": f["farm_carbon_t"], "carbon_fertilizer_t": f["fertilizer_carbon_t"],
            "energy_tab_cost_usd": E["totals"]["cost"], "net_food_cost_usd": f["net_food_cost_usd"],
            "electricity_gj": E["electricity_GJ"], "elec_factor_per_mwh": E["elec_factor_per_MWh"],
            "nutrition_energy_tool": f["nutrition"]["energy"], "dietary_energy_kcal": kcal,
            "report_page_energy_total_gj": s["nexus"]["energy_GJ"]["total"]}
        rec["land_ha"] = rec["land_food_ha"] + rec["land_energy_ha"]
        rec["water_m3"] = rec["irrigation_m3"] + rec["water_for_energy_m3"]
        rec["energy_gj"] = rec["energy_for_water_gj"] + rec["field_energy_gj"]
        rec["carbon_t"] = rec["carbon_pumping_t"] + rec["carbon_field_t"] + rec["carbon_fertilizer_t"]
        rec["headroom_groundwater"] = rec["groundwater_available_m3"] / rec["groundwater_m3"]
        g = kcal / GCAL
        rec["per_gcal"] = {"land_m2": rec["land_ha"] * 1e4 / g, "water_m3": rec["water_m3"] / g, "groundwater_m3": rec["groundwater_m3"] / g,
                           "energy_mj": rec["energy_gj"] * 1e3 / g, "carbon_kg": rec["carbon_t"] * 1e3 / g}
        rec["per_person"] = {"use_t": rec["use_t"] / pop[sid], "dietary_energy_gcal": g / pop[sid]}
        # basket-level links of the main chain (ratios of the totals of successive stages)
        rec["chain"] = {"population_million": pop[sid] / 1e6, "use_per_person_t": rec["use_t"] / pop[sid],
                        "sourcing": rec["production_t"] / rec["use_t"], "land_per_ton_ha": rec["land_food_ha"] / rec["production_t"],
                        "water_per_hectare_m3": rec["irrigation_m3"] / rec["land_food_ha"],
                        "groundwater_share": rec["groundwater_m3"] / rec["irrigation_m3"],
                        "energy_per_m3_mj": rec["energy_for_water_gj"] * 1e3 / rec["irrigation_m3"],
                        "carbon_per_gj_kg": rec["carbon_pumping_t"] * 1e3 / rec["energy_for_water_gj"],
                        "field_energy_per_ha_gj": rec["field_energy_gj"] / rec["land_food_ha"],
                        "fertilizer_carbon_per_ha_kg": rec["carbon_fertilizer_t"] * 1e3 / rec["land_food_ha"],
                        "dietary_energy_per_ton_gcal": g / rec["production_t"]}
        A["scenarios"][sid] = rec
        # closure of the identity: the product of the links against the totals reported by the tool
        chk = {"land": rec["land_ha"], "water": rec["water_m3"], "groundwater": rec["groundwater_m3"], "energy": rec["energy_gj"],
               "carbon": rec["carbon_t"]}
        A["closure"][sid] = {k: abs(M.total(tm[sid][k]) / v - 1.0) for k, v in chk.items()}

    # ---- attribution of the change between scenarios to the levers
    def attribute(s0, s1):
        out = {}
        for agg in AGGS:
            v0, v1 = M.total(tm[s0][agg]), M.total(tm[s1][agg])
            eff = M.by_lever(M.lmdi(tm[s0][agg], tm[s1][agg]))
            sh, n = M.shapley(lk[s0], lk[s1], agg)
            out[agg] = {"value_0": v0, "value_1": v1, "change": v1 - v0, "change_pct": 100 * (v1 - v0) / v0,
                        "lmdi": eff, "lmdi_pct": {k: 100 * v / v0 for k, v in eff.items()},
                        "shapley": sh, "shapley_pct": {k: 100 * v / v0 for k, v in sh.items()},
                        "lmdi_residual": sum(eff.values()) - (v1 - v0), "shapley_residual": sum(sh.values()) - (v1 - v0),
                        "largest_difference_pct_points": max(abs(100 * (eff[k] - sh[k]) / v0) for k in M.LEVERS),
                        "chain_evaluations": n}
        return out

    A["attribution"]["BAU_to_S3"] = attribute("scenario1", "scenario4")
    for s0, s1 in (("scenario1", "scenario2"), ("scenario2", "scenario3"), ("scenario3", "scenario4")):
        A["attribution"]["%s_to_%s" % (LABEL[s0], LABEL[s1])] = attribute(s0, s1)
    # attribution by crop (LMDI), business as usual to S3
    A["attribution_by_crop"] = {}
    for agg in ("groundwater", "carbon"):
        t0, t1 = tm["scenario1"][agg], tm["scenario4"][agg]
        v0 = M.total(t0)
        per = {}
        for crop in sorted(lk["scenario1"]["crops"]):
            sub0 = {k: v for k, v in t0.items() if k[0] == crop}
            sub1 = {k: v for k, v in t1.items() if k[0] == crop}
            per[crop] = {k: 100 * v / v0 for k, v in M.by_lever(M.lmdi(sub0, sub1)).items()}
        A["attribution_by_crop"][agg] = per

    # ---- elasticities (shares of the flow that pass through each link), with a numerical check
    for sid in IDS:
        A["elasticity"][LABEL[sid]] = {agg: M.elasticities(tm[sid][agg]) for agg in AGGS}
    # numerical check on business as usual: one percent more water per hectare, nitrogen rate, land per ton
    base = lk["scenario1"]
    check = {}
    for field, link in (("water_per_ha", "water per hectare"), ("land_per_ton", "land per ton")):
        up = json.loads(json.dumps(base))
        for c in up["crops"]:
            up["crops"][c][field] *= 1.01
        t_up = M.terms(up)
        check[link] = {agg: (M.total(t_up[agg]) / M.total(tm["scenario1"][agg]) - 1) / 0.01 for agg in AGGS}
    up = json.loads(json.dumps(base))
    for c in up["crops"]:
        up["crops"][c]["rate_N"] *= 1.01
    check["nitrogen rate"] = {agg: (M.total(M.terms(up)[agg]) / M.total(tm["scenario1"][agg]) - 1) / 0.01 for agg in AGGS}
    A["elasticity"]["numerical_check_BAU"] = check
    # share of nitrogen in the fertilizer branch and in total carbon (business as usual and S3)
    for sid in IDS:
        t = tm[sid]["carbon"]
        tot = M.total(t)
        br = {"pumping": 0.0, "field operations": 0.0, "fertilizer N": 0.0, "fertilizer P": 0.0, "fertilizer K": 0.0}
        for k, v in t.items():
            key = k[1] if k[1] != "fertilizer" else "fertilizer " + k[2]
            br[key] += M.value(v) / tot
        A["elasticity"][LABEL[sid]]["carbon_branch_share"] = br

    # ---- responses predicted from the flow shares of the starting scenario, against the result of the tool
    case = json.load(io.open(os.path.join(ROOT, "data", "case", "us_case_dataset.json"), encoding="utf-8"))
    f_w, f_n = case["levers"]["applied_depth_factor"], case["levers"]["nitrogen_rate_factor"]
    pred = {}
    for agg in AGGS:        # S1 to S2: water per hectare and nitrogen rate; no flow passes through both links
        e_w = A["elasticity"]["S1"][agg].get("water per hectare", 0.0)
        e_n = A["elasticity"]["S1"]["carbon_branch_share"]["fertilizer N"] if agg == "carbon" else 0.0
        pred[agg] = {"share_through_water_per_hectare": e_w, "share_through_nitrogen_rate": e_n,
                     "predicted_pct": 100 * (e_w * (f_w - 1) + e_n * (f_n - 1)),
                     "tool_pct": A["attribution"]["S1_to_S2"][agg]["change_pct"]}
    A["prediction"] = {"S1_to_S2": pred, "factors": {"water_per_hectare": f_w, "nitrogen_rate": f_n}}
    # S2 to S3, water source mix: the marginal effect of a mix link is the difference between the intensities of its branches
    s2r, s3r = A["scenarios"]["scenario3"], A["scenarios"]["scenario4"]
    dm = (inp["scenario4"]["water_mix"][0] - inp["scenario3"]["water_mix"][0]) / 100.0          # change of the groundwater share
    e_gw, e_sw = inp["scenario3"]["e_kj_m3"]["groundwater"] / 1e6, inp["scenario3"]["e_kj_m3"]["surface"] / 1e6     # GJ per m3
    d_e = dm * (e_gw - e_sw) * s2r["irrigation_m3"]                                               # GJ
    A["prediction"]["S2_to_S3_source_mix"] = {
        "groundwater_share_change": dm, "branch_difference_mj_m3": (e_gw - e_sw) * 1e3,
        "energy_for_water_predicted_pct": 100 * d_e / s2r["energy_for_water_gj"],
        "energy_for_water_tool_pct": 100 * (s3r["energy_for_water_gj"] / s2r["energy_for_water_gj"] - 1),
        "energy_predicted_pct": 100 * d_e / s2r["energy_gj"], "energy_tool_pct": 100 * (s3r["energy_gj"] / s2r["energy_gj"] - 1),
        "groundwater_predicted_pct": 100 * dm / (inp["scenario3"]["water_mix"][0] / 100.0),
        "groundwater_tool_pct": 100 * (s3r["groundwater_m3"] / s2r["groundwater_m3"] - 1)}
    A["prediction"]["generation_mix"] = {
        "carbon_t_per_mwh_2023": A["scenarios"]["scenario1"]["elec_factor_per_mwh"]["carbon"],
        "carbon_t_per_mwh_2035": A["scenarios"]["scenario4"]["elec_factor_per_mwh"]["carbon"],
        "water_m3_per_mwh_2023": A["scenarios"]["scenario1"]["elec_factor_per_mwh"]["water"],
        "water_m3_per_mwh_2035": A["scenarios"]["scenario4"]["elec_factor_per_mwh"]["water"],
        "land_m2_per_mwh_2023": A["scenarios"]["scenario1"]["elec_factor_per_mwh"]["land"],
        "land_m2_per_mwh_2035": A["scenarios"]["scenario4"]["elec_factor_per_mwh"]["land"]}

    # ---- context of the case: coverage of the basket and the national reference values behind the entries
    irr = case["irrigation"]
    AF = 1233.48183754752                      # cubic meters per acre-foot
    A["context"] = {
        "basket_share_of_irrigated_acres_pct": 100 * irr["basket_survey_acres"] / irr["survey_total_irrigated_acres"],
        "basket_share_of_applied_water_pct": 100 * irr["basket_survey_applied_af"] / irr["survey_total_applied_af"],
        "basket_survey_acres_million": irr["basket_survey_acres"] / 1e6, "survey_total_acres_million": irr["survey_total_irrigated_acres"] / 1e6,
        "basket_survey_af_million": irr["basket_survey_applied_af"] / 1e6, "survey_total_af_million": irr["survey_total_applied_af"] / 1e6,
        "basket_survey_volume_km3": irr["basket_survey_applied_af"] * AF / 1e9,
        "basket_account_volume_km3": A["scenarios"]["scenario1"]["irrigation_m3"] / 1e9,
        "national_irrigation_groundwater_km3": irr["national"]["gw_km3"], "national_irrigation_surface_km3": irr["national"]["sw_km3"],
        "national_pumping_energy_pj": sum(irr["national"]["pumping_energy_pj_by_carrier"].values()),
        "national_pumping_energy_pj_commercial_price": irr["sensitivity_commercial_electricity_price"]["national_total_pj"],
        "depletion_km3_yr": case["groundwater"]["depletion_km3_yr"], "depletion_free_share": case["groundwater"]["depletion_free_share"],
        "e_gw_kj_m3": irr["e_gw_kj_m3"], "e_sw_kj_m3": irr["e_sw_kj_m3"],
        "e_gw_kj_m3_commercial_price": irr["sensitivity_commercial_electricity_price"]["e_gw_kj_m3"],
        "e_sw_kj_m3_commercial_price": irr["sensitivity_commercial_electricity_price"]["e_sw_kj_m3"],
        "carrier_share": irr["tool_carrier_share"], "tillage_share": case["tillage"]["share"],
        "generation_percent": case["generation_percent"]}

    # ---- exchange rates between resources along the chain (business as usual and S3)
    A["exchange"] = {}
    for sid in ("scenario1", "scenario4"):
        r = A["scenarios"][sid]
        A["exchange"][LABEL[sid]] = {
            "per_m3_irrigation": {"groundwater_m3": r["groundwater_m3"] / r["irrigation_m3"],
                                  "energy_mj": r["energy_for_water_gj"] * 1e3 / r["irrigation_m3"],
                                  "carbon_kg": r["carbon_pumping_t"] * 1e3 / r["irrigation_m3"],
                                  "water_for_energy_l": r["water_for_energy_m3"] * 1e3 / r["irrigation_m3"]},
            "per_m3_by_source": {s: {"energy_mj": inp[sid]["e_kj_m3"][s] / 1e3,
                                     "carbon_kg": inp[sid]["e_kj_m3"][s] / 1e6 * r["carbon_pumping_t"] * 1e3 / r["energy_for_water_gj"]}
                                 for s in ("groundwater", "surface")},
            "per_hectare": {"water_m3": r["irrigation_m3"] / r["land_food_ha"], "groundwater_m3": r["groundwater_m3"] / r["land_food_ha"],
                            "energy_gj": r["energy_gj"] / r["land_food_ha"], "carbon_t": r["carbon_t"] / r["land_food_ha"],
                            "dietary_energy_gcal": r["dietary_energy_kcal"] / GCAL / r["land_food_ha"]},
            "per_kg_nitrogen": {"carbon_kg": M.FERT_CO2_T_KG["N"] * 1e3, "embodied_energy_mj": M.FERT_KJ_KG["N"] / 1e3}}

    # ---- headroom and the size of single levers that would close the groundwater gap
    A["headroom"] = {}
    for sid in IDS:
        r = A["scenarios"][sid]
        h = r["headroom_groundwater"]
        mix = inp[sid]["water_mix"][0]
        A["headroom"][LABEL[sid]] = {"headroom": h, "gap_m3": r["groundwater_m3"] - r["groundwater_available_m3"],
                                     "single_link_reduction_pct": 100 * (1 - h), "groundwater_share_pct": mix,
                                     "groundwater_share_that_closes_pct": mix * h,
                                     "gap_closed_since_bau_pct": None}
    g0 = A["headroom"]["BAU"]["gap_m3"]
    for sid in IDS:
        A["headroom"][LABEL[sid]]["gap_closed_since_bau_pct"] = 100 * (1 - A["headroom"][LABEL[sid]]["gap_m3"] / g0)
        A["headroom"][LABEL[sid]]["ln_h"] = math.log(A["headroom"][LABEL[sid]]["headroom"])
    # the logarithm of the headroom is additive over the links: budget of business as usual and what each step closes of it
    lnh = [A["headroom"][LABEL[s]]["ln_h"] for s in IDS]
    A["headroom"]["log_budget"] = {"budget_bau": -lnh[0], "closed_by_outlook": lnh[1] - lnh[0], "closed_by_efficiency": lnh[2] - lnh[1],
                                   "closed_by_mix": lnh[3] - lnh[2], "remaining_s3": -lnh[3],
                                   "share_closed_pct": 100 * (lnh[3] - lnh[0]) / (-lnh[0])}

    # ---- pace of the budget and time to close the gap (Eq. 11 of the article), and the nexus inequality (Eq. 12)
    # The outlook is the step of the session that takes place in time: its two marketing years lie T years apart.
    T = YEAR["scenario2"] - YEAR["scenario1"]
    rho, rho_link = M.pace(tm["scenario1"]["groundwater"], tm["scenario2"]["groundwater"], T)
    rho_lever = M.by_lever(rho_link)
    lb = A["headroom"]["log_budget"]
    A["pace"] = {"resource": "groundwater", "step": "BAU_to_S1", "years": T, "pace_per_year": rho,
                 "pace_by_lever_per_year": rho_lever,
                 "pace_by_class_per_year": {c: sum(rho_lever[k] for k in GROUP[c]) for c in GROUP},
                 "residual_of_the_link_paces": sum(rho_lever.values()) - rho,          # zero: the paces of the links add up to the pace
                 "pace_from_headroom_per_year": lb["closed_by_outlook"] / T,           # the same pace from the headroom of the two scenarios
                 "time_to_close_years": {LABEL[s]: M.time_to_close(A["headroom"][LABEL[s]]["headroom"], rho) for s in IDS},
                 "budget_closed_by_step_years": {k: lb[k] / rho for k in ("closed_by_outlook", "closed_by_efficiency", "closed_by_mix")},
                 "remaining_s3_years": lb["remaining_s3"] / rho}
    # the gap closes within T* years if and only if the paces of the links add up to at least -ln h / T*
    A["nexus_inequality"] = {"resource": "groundwater", "target_year": TARGET_YEAR, "pace_of_outlook_per_year": rho, "scenarios": {}}
    for sid in IDS:
        h = A["headroom"][LABEL[sid]]["headroom"]
        t_star = TARGET_YEAR - YEAR[sid]
        need = M.required_pace(h, t_star)
        A["nexus_inequality"]["scenarios"][LABEL[sid]] = {
            "year": YEAR[sid], "years_to_target": t_star, "budget": -math.log(h), "required_pace_per_year": need,
            "required_pace_over_pace_of_outlook": need / rho, "holds_at_pace_of_outlook": rho >= need}

    # ---- nourishment profile by crop (business as usual): resources per gigacalorie of dietary energy in the harvest
    a = acc["scenario1"]
    r0 = A["scenarios"]["scenario1"]
    kappa = r0["carbon_pumping_t"] / r0["energy_for_water_gj"]            # t CO2 per GJ of energy for water
    e_bar = r0["energy_for_water_gj"] / r0["irrigation_m3"]               # GJ per m3 of irrigation water
    for c, x in a["crops"].items():
        g = x["dietary_energy_kcal"] / GCAL
        pump_gj = x["irrigation_m3"] * e_bar
        carbon = pump_gj * kappa + x["farm_kj"] / M.DIESEL_KJ_PER_GAL * M.FARM_CO2_T_PER_GAL + x["fert_carbon_t"]
        A["crops_bau"][crop_class(c)] = {
            "production_t": x["production_t"], "use_t": x["consumption_t"], "land_ha": x["land_ha"], "irrigation_m3": x["irrigation_m3"],
            "dietary_energy_gcal": g, "energy_gj": pump_gj + x["farm_kj"] / 1e6, "carbon_t": carbon,
            "share_of": {"land": x["land_ha"] / a["land_ha"], "irrigation": x["irrigation_m3"] / a["irrigation_m3"],
                         "dietary_energy": x["dietary_energy_kcal"] / a["dietary_energy_kcal"], "carbon": carbon / r0["carbon_t"] if r0["carbon_t"] else None},
            "per_gcal": {"land_m2": x["land_ha"] * 1e4 / g, "water_m3": x["irrigation_m3"] / g,
                         "energy_mj": (pump_gj + x["farm_kj"] / 1e6) * 1e3 / g, "carbon_kg": carbon * 1e3 / g}}
    # ---- burden shifting of the mix levers (S2 to S3)
    s2, s3 = A["scenarios"]["scenario3"], A["scenarios"]["scenario4"]
    A["mix_shift"] = {k: s3[k] - s2[k] for k in ("groundwater_m3", "surface_water_m3", "energy_for_water_gj", "carbon_pumping_t",
                                                 "water_for_energy_m3", "land_energy_ha", "energy_tab_cost_usd")}
    A["mix_shift_pct"] = {k: 100 * (s3[k] - s2[k]) / s2[k] for k in A["mix_shift"]}
    A["notes"]["dietary_energy"] = "kcal contained in the harvested production: production (t) x 10^4 x kcal per 100 g x edible share"
    A["notes"]["energy_total"] = "energy for water plus field-operation energy; the Energy-tab demand repeats the energy for water and is not added"

    json.dump(A, io.open(os.path.join(OUT, "analysis.json"), "w", encoding="utf-8"), indent=1)

    # ---- tables
    def table(name, header, rows):
        with io.open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)

    keys = ["population", "use_t", "production_t", "dietary_energy_kcal", "land_food_ha", "land_energy_ha", "irrigation_m3", "groundwater_m3",
            "surface_water_m3", "water_for_energy_m3", "groundwater_available_m3", "headroom_groundwater", "shortfall_m3", "energy_for_water_gj",
            "field_energy_gj", "fertilizer_energy_gj", "carbon_pumping_t", "carbon_field_t", "carbon_fertilizer_t", "land_ha", "water_m3",
            "energy_gj", "carbon_t"]
    table("table_scenarios.csv", ["quantity"] + [LABEL[s] for s in IDS], [[k] + [A["scenarios"][s][k] for s in IDS] for k in keys] +
          [["per_gcal_" + k] + [A["scenarios"][s]["per_gcal"][k] for s in IDS] for k in ("land_m2", "water_m3", "groundwater_m3", "energy_mj", "carbon_kg")] +
          [["chain_" + k] + [A["scenarios"][s]["chain"][k] for s in IDS] for k in A["scenarios"]["scenario1"]["chain"]])
    rows = []
    for step, blk in A["attribution"].items():
        for agg in AGGS:
            b = blk[agg]
            for k in M.LEVERS:
                rows.append([step, agg, k, b["lmdi"][k], b["lmdi_pct"][k], b["shapley"][k], b["shapley_pct"][k]])
            rows.append([step, agg, "Total change", b["change"], b["change_pct"], b["change"], b["change_pct"]])
    table("table_attribution.csv", ["step", "aggregate", "lever", "lmdi", "lmdi_percent_of_start", "shapley", "shapley_percent_of_start"], rows)
    links_ = sorted(A["elasticity"]["BAU"]["carbon"])
    table("table_elasticities.csv", ["scenario", "aggregate"] + links_,
          [[sc, agg] + [A["elasticity"][sc][agg].get(k, 0.0) for k in links_] for sc in ("BAU", "S1", "S2", "S3") for agg in AGGS])
    table("table_crops_bau.csv", ["crop", "production_t", "use_t", "land_ha", "irrigation_m3", "dietary_energy_gcal", "energy_gj", "carbon_t",
                                  "land_m2_per_gcal", "water_m3_per_gcal", "energy_mj_per_gcal", "carbon_kg_per_gcal"],
          [[c, x["production_t"], x["use_t"], x["land_ha"], x["irrigation_m3"], x["dietary_energy_gcal"], x["energy_gj"], x["carbon_t"],
            x["per_gcal"]["land_m2"], x["per_gcal"]["water_m3"], x["per_gcal"]["energy_mj"], x["per_gcal"]["carbon_kg"]] for c, x in A["crops_bau"].items()])
    # headroom, budget, pace and nexus inequality of groundwater; a quantity of a step stands in the column of the scenario it leads to
    hd, pc, nq = A["headroom"], A["pace"], A["nexus_inequality"]["scenarios"]
    labs = [LABEL[s] for s in IDS]
    steps = ("closed_by_outlook", "closed_by_efficiency", "closed_by_mix")
    table("table_pace.csv", ["quantity"] + labs,
          [["marketing_year"] + ["%d/%02d" % (YEAR[s], (YEAR[s] + 1) % 100) for s in IDS],
           ["groundwater_m3"] + [A["scenarios"][s]["groundwater_m3"] for s in IDS],
           ["groundwater_available_m3"] + [A["scenarios"][s]["groundwater_available_m3"] for s in IDS],
           ["headroom"] + [hd[k]["headroom"] for k in labs],
           ["budget"] + [-hd[k]["ln_h"] for k in labs],
           ["budget_closed_by_step", ""] + [lb[k] for k in steps],
           ["pace_of_outlook_percent_per_year", "", 100 * pc["pace_per_year"], "", ""]] +
          [["pace_of_outlook_percent_per_year_" + k.lower().replace(" ", "_"), "", 100 * pc["pace_by_lever_per_year"][k], "", ""] for k in M.LEVERS] +
          [["budget_closed_by_step_years_at_pace_of_outlook", ""] + [pc["budget_closed_by_step_years"][k] for k in steps],
           ["time_to_close_years_at_pace_of_outlook"] + [pc["time_to_close_years"][k] for k in labs],
           ["years_to_%d/%02d" % (TARGET_YEAR, (TARGET_YEAR + 1) % 100)] + [nq[k]["years_to_target"] for k in labs],
           ["required_pace_percent_per_year"] + [100 * nq[k]["required_pace_per_year"] for k in labs],
           ["required_pace_over_pace_of_outlook"] + [nq[k]["required_pace_over_pace_of_outlook"] for k in labs],
           ["nexus_inequality_holds_at_pace_of_outlook"] + [nq[k]["holds_at_pace_of_outlook"] for k in labs]])

    # ---- summary on screen
    for sid in IDS:
        r = A["scenarios"][sid]
        print("%-3s land %.3f Mha | water %.3f km3 (gw %.3f, sw %.3f, for energy %.4f) | energy %.1f PJ (water %.2f, field %.1f) | carbon %.3f Mt (%.3f, %.3f, %.3f) | %.4f e15 kcal | h %.3f" % (
            r["label"], r["land_ha"] / 1e6, r["water_m3"] / 1e9, r["groundwater_m3"] / 1e9, r["surface_water_m3"] / 1e9, r["water_for_energy_m3"] / 1e9,
            r["energy_gj"] / 1e6, r["energy_for_water_gj"] / 1e6, r["field_energy_gj"] / 1e6, r["carbon_t"] / 1e6, r["carbon_pumping_t"] / 1e6,
            r["carbon_field_t"] / 1e6, r["carbon_fertilizer_t"] / 1e6, r["dietary_energy_kcal"] / 1e15, r["headroom_groundwater"]))
        print("    per Gcal: land %.1f m2, water %.2f m3, groundwater %.2f m3, energy %.1f MJ, carbon %.2f kg | chain %s" % (
            r["per_gcal"]["land_m2"], r["per_gcal"]["water_m3"], r["per_gcal"]["groundwater_m3"], r["per_gcal"]["energy_mj"], r["per_gcal"]["carbon_kg"],
            {k: float("%.4g" % v) for k, v in r["chain"].items()}))
    print("closure (largest):", max(max(v.values()) for v in A["closure"].values()))
    for agg in AGGS:
        b = A["attribution"]["BAU_to_S3"][agg]
        print("%-11s %+.2f%% | " % (agg, b["change_pct"]) + "  ".join("%s %+.2f" % (k[:12], b["lmdi_pct"][k]) for k in M.LEVERS) +
              " | max LMDI-Shapley %.3f points, residuals %.1e %.1e" % (b["largest_difference_pct_points"], b["lmdi_residual"], b["shapley_residual"]))
    print("carbon branches BAU:", {k: round(v, 4) for k, v in A["elasticity"]["BAU"]["carbon_branch_share"].items()})
    print("numerical elasticity check:", {k: {a_: round(v, 4) for a_, v in x.items()} for k, x in A["elasticity"]["numerical_check_BAU"].items()})
    print("headroom:", {k: {q: (round(v, 3) if isinstance(v, float) else v) for q, v in x.items()} for k, x in A["headroom"].items()})
    print("exchange BAU:", json.dumps(A["exchange"]["BAU"], default=float)[:600])
    print("mix shift S2->S3 %:", {k: round(v, 2) for k, v in A["mix_shift_pct"].items()})
    print("prediction S1->S2:", {k: (round(v["predicted_pct"], 4), round(v["tool_pct"], 4)) for k, v in A["prediction"]["S1_to_S2"].items()})
    print("prediction S2->S3 source mix:", {k: round(v, 4) for k, v in A["prediction"]["S2_to_S3_source_mix"].items()})
    print("generation mix:", {k: round(v, 4) for k, v in A["prediction"]["generation_mix"].items()})
    print("log budget:", {k: round(v, 4) for k, v in A["headroom"]["log_budget"].items()})
    print("pace (Eq. 11): %.4f%% per year over %d years, residual of the link paces %.1e | by lever (%% per year): %s" % (
        100 * pc["pace_per_year"], pc["years"], pc["residual_of_the_link_paces"],
        {k: round(100 * v, 4) for k, v in pc["pace_by_lever_per_year"].items() if v}))
    print("    time to close (years):", {k: round(v, 1) for k, v in pc["time_to_close_years"].items()},
          "| steps (years):", {k: round(v, 1) for k, v in pc["budget_closed_by_step_years"].items()},
          "| remaining after S3: %.1f" % pc["remaining_s3_years"])
    print("nexus inequality (Eq. 12), gap closed by %d/%02d:" % (TARGET_YEAR, (TARGET_YEAR + 1) % 100),
          {k: "%d years, %.3f%% per year required, %.2f times the pace of the outlook, holds: %s" % (
              v["years_to_target"], 100 * v["required_pace_per_year"], v["required_pace_over_pace_of_outlook"], v["holds_at_pace_of_outlook"])
           for k, v in nq.items()})
    print("context:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in A["context"].items() if not isinstance(v, dict)})
    for c, x in A["crops_bau"].items():
        print("  %-9s per Gcal: land %.1f m2  water %.2f m3  energy %.1f MJ  carbon %.2f kg | shares %s" % (
            c, x["per_gcal"]["land_m2"], x["per_gcal"]["water_m3"], x["per_gcal"]["energy_mj"], x["per_gcal"]["carbon_kg"],
            {k: round(v, 3) for k, v in x["share_of"].items()}))


if __name__ == "__main__":
    main()
