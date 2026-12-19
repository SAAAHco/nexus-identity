"""Further quantities derived from the record of the session with the nexus identity. No further run of the tool is involved:
every value is an evaluation of the chain of links that reproduces the totals of the tool (nexus_model.py).

1. paths          value and share of every path of every total in the four scenarios, and the concentration of each total
2. crops          totals of each crop in each scenario (sums of the paths of the crop)
3. intensity      the resource intensity of dietary energy written as a sum of products in which the three demand links are
                  replaced by the share of each crop in the dietary energy of the harvest, and its exact attribution (LMDI)
4. lever_space    groundwater withdrawal as the product of irrigation water and groundwater share, with the supply frontier
5. alternatives   response of the totals of business as usual to documented alternative coefficients
6. outlook_links  change of the links of each crop between 2023/24 and 2035/36

Usage: python -I analysis_extra.py        (after analysis.py)
Writes results/analysis_extra.json
"""
import copy
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nexus_model as M  # noqa: E402
import paperdata as D  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results")
LAB, AGGS, CROPS = D.LAB, D.AGGS, D.CROPS
GCAL = 1e6
ACRE_FOOT = 1233.48183754752
KEY_OF = dict(zip(CROPS, ["corn", "sorghum", "wheat", "rice", "soybeans"]))

LK = {lab: M.links(i["crops"], i["water_mix"], i["e_kj_m3"], i["fuel_mix"], i["gen_mix"], D.SC[lab]["population"],
                   {c: D.crop_class(c) for c in i["crops"]}) for lab, i in D.INP.items()}
TM = {lab: M.terms(LK[lab]) for lab in LAB}
STEPS = [("BAU", "S3"), ("BAU", "S1"), ("S1", "S2"), ("S2", "S3")]
INTENSITY_LEVERS = ["Composition of the harvest", "Land per ton", "Water per hectare", "Nitrogen rate", "Water source mix",
                    "Generation mix"]
UNIT = {"land": ("m2 per Gcal", 1e4), "water": ("m3 per Gcal", 1.0), "groundwater": ("m3 per Gcal", 1.0),
        "energy": ("MJ per Gcal", 1e3), "carbon": ("kg per Gcal", 1e3)}


def branch_of(agg, key):
    """Branch of a path, as it is named in the article."""
    if agg in ("groundwater", "surface_water"):
        return "irrigation"
    b = key[1]
    return "fertilizer " + key[2] if b == "fertilizer" else b


# ------------------------------------------------------------------------------------------------ 1. paths
def paths():
    out = {}
    for lab in LAB:
        out[lab] = {}
        for agg in AGGS:
            vals = [(key, M.value(t)) for key, t in TM[lab][agg].items()]
            tot = sum(v for _, v in vals)
            live = sorted([(k, v) for k, v in vals if v > 0], key=lambda z: -z[1])
            cum, need = 0.0, {}
            for n, (_, v) in enumerate(live, 1):
                cum += v / tot
                for lvl in (0.5, 0.8, 0.9, 0.99):
                    if lvl not in need and cum >= lvl - 1e-12:
                        need[lvl] = n
            out[lab][agg] = {
                "total": tot, "paths_defined": len(vals), "paths_nonzero": len(live),
                "paths_for_share": {"%d" % round(100 * k): v for k, v in need.items()},
                "share_top": {"1": live[0][1] / tot, "3": sum(v for _, v in live[:3]) / tot, "5": sum(v for _, v in live[:5]) / tot,
                              "10": sum(v for _, v in live[:10]) / tot},
                "ranked": [{"key": list(k), "value": v, "share": v / tot} for k, v in live]}
            # crop by branch, for the flow diagrams
            m = {}
            for k, v in vals:
                m.setdefault(k[0], {}).setdefault(branch_of(agg, k), 0.0)
                m[k[0]][branch_of(agg, k)] += v
            out[lab][agg]["crop_by_branch"] = m
        # water by crop and source; pumping energy and carbon by source and carrier
        src = {}
        for agg in ("groundwater", "surface_water"):
            for k, t in TM[lab][agg].items():
                src.setdefault(k[0], {})[k[1]] = M.value(t)
        out[lab]["water_by_crop_source"] = src
        for agg in ("energy", "carbon"):
            by = {}
            for k, t in TM[lab][agg].items():
                if k[1] == "pumping":
                    by.setdefault(k[2], {}).setdefault(k[3], 0.0)
                    by[k[2]][k[3]] += M.value(t)
            out[lab]["pumping_%s_by_source_carrier" % agg] = by
    return out


# ------------------------------------------------------------------------------------------------ 2. crops
def crops():
    out = {}
    for lab in LAB:
        out[lab] = {}
        for c in CROPS:
            rec = {agg: sum(M.value(t) for k, t in TM[lab][agg].items() if k[0] == c) for agg in AGGS}
            rec["surface_water"] = sum(M.value(t) for k, t in TM[lab]["surface_water"].items() if k[0] == c)
            rec["dietary_energy_gcal"] = sum(M.value(t) for k, t in TM[lab]["nourishment"].items() if k[0] == c) / GCAL
            x = LK[lab]["crops"][c]
            rec["production_t"] = LK[lab]["population"] * x["use_per_person"] * x["sourcing"]
            rec["use_t"] = LK[lab]["population"] * x["use_per_person"]
            out[lab][c] = rec
    return out


# ------------------------------------------------------------------------------------------------ 3. intensity
def intensity_terms(lab, agg):
    """Paths of V/K: the share of the crop in the dietary energy of the harvest replaces population, use per person and sourcing."""
    lk = LK[lab]
    prod = {c: lk["population"] * x["use_per_person"] * x["sourcing"] for c, x in lk["crops"].items()}
    kg = {c: lk["crops"][c]["kcal_per_ton"] / GCAL for c in prod}                 # Gcal per ton
    K = sum(prod[c] * kg[c] for c in prod)
    out = {}
    for key, t in TM[lab][agg].items():
        c = key[0]
        rest = {k: v for k, v in t.items() if k not in ("population", "use per person", "sourcing")}
        out[key] = dict(rest, **{"share of dietary energy": prod[c] * kg[c] / K, "tons per unit of dietary energy": 1.0 / kg[c]})
    return out, K, {c: prod[c] * kg[c] / K for c in prod}


def intensity():
    out = {"levers": INTENSITY_LEVERS, "steps": {}, "structure": {}}
    for lab in LAB:
        _, K, sig = intensity_terms(lab, "land")
        out["structure"][lab] = {"dietary_energy_gcal": K, "share_of_dietary_energy": sig}
    for a, b in STEPS:
        blk = {}
        for agg in AGGS:
            t0, K0, _ = intensity_terms(a, agg)
            t1, K1, _ = intensity_terms(b, agg)
            i0, i1 = M.total(t0), M.total(t1)
            assert abs(i0 * K0 / M.total(TM[a][agg]) - 1) < 1e-12 and abs(i1 * K1 / M.total(TM[b][agg]) - 1) < 1e-12
            eff = M.lmdi(t0, t1)
            lev = {k: 0.0 for k in INTENSITY_LEVERS}
            other = 0.0
            for link, v in eff.items():
                if link == "share of dietary energy":
                    lev["Composition of the harvest"] += v
                elif link in M.LEVER_OF_LINK:
                    lev[M.LEVER_OF_LINK[link]] += v
                else:
                    other += v
            unit, f = UNIT[agg]
            blk[agg] = {"unit": unit, "intensity_0": i0 * f, "intensity_1": i1 * f, "change_pct": 100 * (i1 / i0 - 1),
                        "lmdi_pct": {k: 100 * v / i0 for k, v in lev.items()}, "other_links_pct": 100 * other / i0,
                        "residual": (sum(lev.values()) + other - (i1 - i0)) / i0,
                        "by_class_pct": {"structure": 100 * lev["Composition of the harvest"] / i0,
                                         "efficiency": 100 * (lev["Land per ton"] + lev["Water per hectare"] + lev["Nitrogen rate"]) / i0,
                                         "mix": 100 * (lev["Water source mix"] + lev["Generation mix"]) / i0}}
        out["steps"]["%s_to_%s" % (a, b)] = blk
    # intensity of each crop (it depends only on the efficiency and mix links of the crop and on its dietary energy per ton)
    out["crops"] = {}
    cr = crops()
    for lab in LAB:
        out["crops"][lab] = {c: {agg: cr[lab][c][agg] * UNIT[agg][1] / cr[lab][c]["dietary_energy_gcal"] for agg in AGGS} for c in CROPS}
    return out


# ------------------------------------------------------------------------------------------------ 4. lever space
def lever_space():
    S = D.SC["BAU"]["groundwater_available_m3"]
    pts = {}
    for lab in LAB:
        r = D.SC[lab]
        pts[lab] = {"irrigation_m3": r["irrigation_m3"], "groundwater_share": r["groundwater_m3"] / r["irrigation_m3"],
                    "groundwater_m3": r["groundwater_m3"], "headroom": S / r["groundwater_m3"]}
    s3 = pts["S3"]
    return {"supply_m3": S, "points": pts,
            "frontier_product_m3": S,                                   # irrigation water x groundwater share = supply
            "from_S3": {"irrigation_m3_that_closes": S / s3["groundwater_share"], "groundwater_share_that_closes": S / s3["irrigation_m3"],
                        "reduction_pct": 100 * (1 - s3["headroom"])}}


# ------------------------------------------------------------------------------------------------ 5. alternatives
def totals(lk):
    tm = M.terms(lk)
    return {a: M.total(tm[a]) for a in AGGS}


def alternatives():
    base = LK["BAU"]
    t0 = totals(base)
    el = D.A["elasticity"]["BAU"]
    br = el["carbon_branch_share"]

    def resp(lk):
        t = totals(lk)
        return {a: 100 * (t[a] / t0[a] - 1) for a in AGGS}

    def scaled(share, phi):                                # Eq. (9): a link scaled by phi on the paths that carry it
        return {a: (100 * share * (phi - 1) if a == "carbon" else 0.0) for a in AGGS}

    out = []
    # (a) pumping intensities and carrier shares obtained with the electricity prices of the commercial sector
    sens = D.CASE["irrigation"]["sensitivity_commercial_electricity_price"]
    lk = copy.deepcopy(base)
    lk["energy_per_m3"] = {"groundwater": sens["e_gw_kj_m3"] / 1e6, "surface": sens["e_sw_kj_m3"] / 1e6}
    lk["carrier_share"] = dict(sens["tool_carrier_share"])
    out.append({"key": "pumping_prices", "label": "Pumping energy from commercial electricity prices",
                "entered": "industrial prices: %.1f and %.1f kJ/m3" % (base["energy_per_m3"]["groundwater"] * 1e6, base["energy_per_m3"]["surface"] * 1e6),
                "alternative": "commercial prices: %.1f and %.1f kJ/m3" % (sens["e_gw_kj_m3"], sens["e_sw_kj_m3"]),
                "low": resp(lk), "high": None})
    # (b) irrigation volumes of the crops as reported by the 2023 survey
    lk = copy.deepcopy(base)
    fac = {}
    for c in CROPS:
        name = [n for n in D.INP["BAU"]["crops"] if D.crop_class(n) == c][0]
        account = D.ACC["BAU"]["crops"][name]["irrigation_m3"]
        survey = D.CASE["crops"][KEY_OF[c]]["survey_applied_af_2023"] * ACRE_FOOT
        fac[c] = survey / account
        lk["crops"][c]["water_per_ha"] *= fac[c]
    out.append({"key": "survey_volumes", "label": "Irrigation volumes of the 2023 survey", "entered": "volumes of the account",
                "alternative": "volumes of the survey by crop", "factor_by_crop": fac, "low": resp(lk), "high": None})
    # (c) carbon factors of fertilizer production: ranges of Lal (2004), kg of carbon equivalent per kg converted with 44/12
    lal = {"N": (0.9, 1.8), "P": (0.1, 0.3), "K": (0.1, 0.2)}
    name = {"N": "Nitrogen", "P": "Phosphate", "K": "Potash"}
    for n in ("N", "P", "K"):
        lo, hi = (v * 44.0 / 12.0 for v in lal[n])
        used = M.FERT_CO2_T_KG[n] * 1e3
        share = br["fertilizer " + n]
        out.append({"key": "factor_" + n, "label": "%s carbon factor, range of Lal (2004)" % name[n], "entered": "%.2f kg per kg" % used,
                    "alternative": "%.2f to %.2f kg per kg" % (lo, hi), "share_of_carbon": share,
                    "low": scaled(share, lo / used), "high": scaled(share, hi / used), "range_kg_per_kg": [lo, hi], "used_kg_per_kg": used})
    # (d) emission factor of diesel in the source tabulation of the field energy
    alt, used = D.CASE["tillage"]["diesel_kg_co2_per_gallon"], M.FARM_CO2_T_PER_GAL * 1e3
    out.append({"key": "diesel_factor", "label": "Diesel factor of the source tabulation", "entered": "%.2f kg per gallon" % used,
                "alternative": "%.2f kg per gallon" % alt, "share_of_carbon": br["field operations"],
                "low": scaled(br["field operations"], alt / used), "high": None})
    return out


# ------------------------------------------------------------------------------------------------ 6. links of the outlook
def outlook_links():
    a, b = LK["BAU"], LK["S1"]
    out = {"population_pct": 100 * (b["population"] / a["population"] - 1), "crops": {}}
    for c in CROPS:
        x0, x1 = a["crops"][c], b["crops"][c]
        out["crops"][c] = {"use_per_person_pct": 100 * (x1["use_per_person"] / x0["use_per_person"] - 1),
                           "sourcing_pct": 100 * (x1["sourcing"] / x0["sourcing"] - 1),
                           "land_per_ton_pct": 100 * (x1["land_per_ton"] / x0["land_per_ton"] - 1),
                           "production_pct": 100 * (b["population"] * x1["use_per_person"] * x1["sourcing"] /
                                                    (a["population"] * x0["use_per_person"] * x0["sourcing"]) - 1),
                           "use_per_person_t": [x0["use_per_person"], x1["use_per_person"]], "sourcing": [x0["sourcing"], x1["sourcing"]],
                           "land_per_ton_ha": [x0["land_per_ton"], x1["land_per_ton"]]}
    return out


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    X = {"paths": paths(), "crops": crops(), "intensity": intensity(), "lever_space": lever_space(), "alternatives": alternatives(),
         "outlook_links": outlook_links()}
    json.dump(X, io.open(os.path.join(OUT, "analysis_extra.json"), "w", encoding="utf-8"), indent=1)
    for agg in AGGS:
        p = X["paths"]["BAU"][agg]
        print("%-11s paths %2d (nonzero %2d) | top 1 %.3f, top 3 %.3f, top 5 %.3f | paths for 50/80/90%%: %s | first: %s" % (
            agg, p["paths_defined"], p["paths_nonzero"], p["share_top"]["1"], p["share_top"]["3"], p["share_top"]["5"],
            p["paths_for_share"], " / ".join(p["ranked"][0]["key"])))
    for step, blk in X["intensity"]["steps"].items():
        for agg in AGGS:
            b = blk[agg]
            print("%-10s %-11s %8.2f -> %8.2f %s (%+.2f%%) | " % (step, agg, b["intensity_0"], b["intensity_1"], b["unit"], b["change_pct"]) +
                  "  ".join("%s %+.2f" % (k[:11], v) for k, v in b["lmdi_pct"].items()) + " | residual %.1e" % b["residual"])
    print("share of dietary energy:", {lab: {c: round(v, 4) for c, v in X["intensity"]["structure"][lab]["share_of_dietary_energy"].items()} for lab in ("BAU", "S3")})
    print("lever space:", json.dumps(X["lever_space"]["from_S3"]), {k: round(v["headroom"], 4) for k, v in X["lever_space"]["points"].items()})
    for alt in X["alternatives"]:
        print("%-52s low %s  high %s" % (alt["label"], {a: round(v, 2) for a, v in alt["low"].items()},
                                        {a: round(v, 2) for a, v in alt["high"].items()} if alt["high"] else "-"))
    print("outlook links:", round(X["outlook_links"]["population_pct"], 2), {c: {k: round(v, 1) for k, v in x.items() if k.endswith("_pct")} for c, x in X["outlook_links"]["crops"].items()})


if __name__ == "__main__":
    main()
