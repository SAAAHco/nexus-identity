"""Assemble the United States case dataset from the official sources kept in data/sources.

Every number that enters the tool run is derived here, with the calculation written out, so that the dataset can be
rebuilt from the downloaded files alone.

    python -I build_dataset.py        (run from any folder)

Reads   data/sources/...                      downloaded files (see data/case/provenance.md)
        data/case/iwms_2023_selected_tables.csv   tidy copy of the irrigation survey tables (made by iwms_tidy.py)
        data/case/transcribed_inputs.json     values typed in from PDF tables
Writes  data/case/us_case_dataset.json        the derived dataset with units
        data/case/us_state_pumping.csv        pumping energy and intensity by state
        tool_runs/us_inputs.json              the entries made in the tool (region data and scenario settings)
"""
import csv
import glob
import hashlib
import io
import json
import os
import re

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "data", "sources")
CASE = os.path.join(ROOT, "data", "case")
RUNS = os.path.join(ROOT, "tool_runs")

# ---------------------------------------------------------------- units
LB = 0.45359237                 # kg per pound
ACRE = 0.40468564224            # ha per acre
ACRE_FOOT = 1233.48183754752    # m3 per acre-foot
GJ_PER_MMBTU = 1.05505585262    # GJ per million Btu
T_PER_UNIT = {"bu56": 56 * LB / 1000.0, "bu60": 60 * LB / 1000.0, "cwt": 100 * LB / 1000.0}
LB_ACRE_TO_KG_HA = LB / ACRE
DIESEL_KJ_PER_GAL = 146520.0    # energy content of diesel used by the tool for farm operations

CROPS = ["corn", "sorghum", "wheat", "rice", "soybeans"]
BASELINE_NAME = {"corn": "Corn", "sorghum": "Sorghum", "wheat": "Wheat", "rice": "Rice", "soybeans": "Soybeans"}
CROP_UNIT = {"corn": "bu56", "sorghum": "bu56", "wheat": "bu60", "soybeans": "bu60", "rice": "cwt"}
IWMS_NAME = {"corn": "Corn for grain or seed", "sorghum": "Sorghum for grain or seed", "wheat": "Wheat for grain or seed",
             "rice": "Rice", "soybeans": "Soybeans for beans"}
TOOL_NAME = {"corn": "Corn", "sorghum": "Sorghum", "wheat": "Wheat", "rice": "Rice", "soybeans": "Soybeans"}
FDC_FILE = {"corn": "corn.json", "sorghum": "sorghum.json", "wheat": "wheat_hrw.json", "rice": "rice_white.json",
            "soybeans": "soybeans.json"}

CARRIERS = ["Electricity", "Natural gas", "LP gas, propane, and butane", "Diesel and biodiesel fuel",
            "Gasoline, ethanol, and blends"]
CARRIER_KEY = {"Electricity": "electricity", "Natural gas": "natural_gas", "LP gas, propane, and butane": "lp_gas",
               "Diesel and biodiesel fuel": "diesel", "Gasoline, ethanol, and blends": "gasoline"}
SEDS_CODE = {"electricity": "ESICD", "natural_gas": "NGICD", "lp_gas": "PQICD", "diesel": "DFICD", "gasoline": "MGICD"}
TOOL_CARRIER = {"electricity": "electricity", "natural_gas": "gas", "lp_gas": "oil", "diesel": "oil", "gasoline": "oil"}

STATES = {"Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
          "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
          "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME",
          "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO",
          "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
          "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR",
          "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN",
          "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
          "Wisconsin": "WI", "Wyoming": "WY"}

# Scenario settings (levers) of the demonstration
LEVERS = {"applied_depth_factor": 0.85, "nitrogen_rate_factor": 0.90, "groundwater_share_shift_points": 10.0}
BASE_YEAR, OUTLOOK_YEAR = "2023/24", "2035/36"


def first(pattern):
    hits = sorted(glob.glob(os.path.join(SRC, pattern), recursive=True))
    if not hits:
        raise IOError("source file not found: " + pattern)
    return hits[0]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


USED = {}


def note(path):
    USED[os.path.relpath(path, ROOT).replace("\\", "/")] = {"bytes": os.path.getsize(path), "sha256": sha256(path)}
    return path


# ---------------------------------------------------------------- crop balances (USDA baseline)
def baseline(path, year):
    out = {}
    for r in csv.DictReader(io.open(note(path), encoding="utf-8-sig")):
        if r["year"] == year:
            out.setdefault(r["commodity"], {})[r["attribute"]] = (float(r["value"]), r["unit"])
    return out


def balance(b, crop):
    d = b[BASELINE_NAME[crop]]
    u = T_PER_UNIT[CROP_UNIT[crop]]

    def qty(a):
        v, unit = d[a]
        mult = {"Million bushels": 1e6, "Million cwt.": 1e6, "Thousand acres": 1e3, "Million acres": 1e6}[unit]
        return v * mult

    prod, imp, exp_ = qty("Production") * u, qty("Imports") * u, qty("Exports") * u
    if "Domestic use" in d:
        use = qty("Domestic use") * u
    else:
        use = (qty("Crush") + qty("Seed & residual")) * u
    stocks = (qty("Ending stocks") - qty("Beginning stocks")) * u
    area = qty("Harvested acres") * ACRE
    price = d["Farm price"][0] / u                                           # USD per metric ton
    cost = d["Variable cost of production (per acre)"][0] / ACRE / (prod / area)   # USD per metric ton
    return {"production_t": prod, "imports_t": imp, "exports_t": exp_, "domestic_use_t": use, "stock_change_t": stocks,
            "balance_residual_t": prod + imp - exp_ - use - stocks, "harvested_ha": area, "yield_t_ha": prod / area,
            "farm_price_usd_t": price, "variable_cost_usd_t": cost,
            "published_yield": d["Yield/harvested acre"][0], "published_yield_unit": d["Yield/harvested acre"][1]}


def population(path):
    ws = openpyxl.load_workbook(note(path), data_only=True, read_only=True)["US macroeconomics"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = next(r for r in rows if r and r[0] == "Item")
    row = next(r for r in rows if r and isinstance(r[0], str) and r[0].startswith("Total population"))
    return {str(int(float(h))): float(v) for h, v in zip(hdr[1:], row[1:]) if h is not None and v is not None}


# ---------------------------------------------------------------- irrigation survey
def iwms(path):
    d = {}
    for r in csv.DictReader(io.open(note(path), encoding="utf-8-sig")):
        if r["value"] != "":
            v = float(r["value"])
        elif r["flag"] in ("-", "(Z)"):
            v = 0.0
        else:
            v = None                                    # withheld (D) or not available
        d.setdefault((r["table"], r["area"], r["year"]), {})[r["column"]] = v
    return d


def pick(cols, start, *parts):
    """Value of the single column that starts with `start` and contains every text in `parts`."""
    hits = [k for k in cols if k.startswith(start) and all(p in k for p in parts)]
    if len(hits) != 1:
        raise KeyError("expected one column for %r %r, found %d" % (start, parts, len(hits)))
    return cols[hits[0]]


def seds(path):
    out = {}
    for r in csv.DictReader(io.open(note(path), encoding="utf-8-sig")):
        out[(r["State"], r["MSN"])] = r
    return out


def price(S, state, code, year):
    for st in (state, "US"):
        r = S.get((st, code))
        if r and r.get(year) not in (None, ""):
            try:
                v = float(r[year])
            except ValueError:
                continue
            if v > 0:
                return v
    raise KeyError((state, code, year))


def carrier_split(cols, name, us=None):
    """Share of a carrier's expense that belongs to well pumps, from acres and expense per acre of each source."""
    aw = pick(cols, name, "Acres in the open by water source Water from wells")
    as_ = pick(cols, name, "Acres in the open by water source Surface water")
    pw = pick(cols, name, "Expenses per irrigated acre for operations with only acres in the open", "Water from wells only")
    ps = pick(cols, name, "Expenses per irrigated acre for operations with only acres in the open", "Surface water only")
    if us is not None:
        pw = pw if pw else us["pw"]
        ps = ps if ps else us["ps"]
    if aw is None or as_ is None or pw is None or ps is None:
        return None, {"aw": aw, "as": as_, "pw": pw, "ps": ps}
    tot = aw * pw + as_ * ps
    return (aw * pw / tot if tot > 0 else None), {"aw": aw, "as": as_, "pw": pw, "ps": ps}


def pumping(I, S, year, elec_code="ESICD"):
    """On-farm pumping energy by state, source and carrier: expense divided by the state price of the carrier."""
    usc = I[("16", "United States", year)]
    us7 = I[("7", "United States", year)]
    us_split = {}
    for name in CARRIERS:
        phi, parts = carrier_split(usc, name)
        us_split[name] = {"phi": phi, "pw": parts["pw"], "ps": parts["ps"]}
    table, tot_exp = {}, {k: 0.0 for k in CARRIERS}
    vol = {"gw": 0.0, "sw": 0.0}
    for st, code in sorted(STATES.items()):
        cols, c7 = I.get(("16", st, year)), I.get(("7", st, year))
        if cols is None or c7 is None:
            continue
        rec = {"wells": {}, "surface": {}, "expense_usd": {}}
        for name in CARRIERS:
            k = CARRIER_KEY[name]
            exp_ = pick(cols, name, "Expenses ($1,000)")
            if exp_ is None:
                continue                                 # withheld: goes into the national remainder
            phi, _ = carrier_split(cols, name, us_split[name])
            if phi is None:
                phi = us_split[name]["phi"]
            p = price(S, code, elec_code if k == "electricity" else SEDS_CODE[k], year[:4])
            gj = exp_ * 1000.0 / p * GJ_PER_MMBTU
            rec["wells"][k], rec["surface"][k] = gj * phi, gj * (1 - phi)
            rec["expense_usd"][k] = exp_ * 1000.0
            tot_exp[name] += exp_
        gw = pick(c7, "Ground water from wells Applied in the open Total Acre-feet applied")
        on = pick(c7, "On-farm surface water Applied in the open Total Acre-feet applied")
        off = pick(c7, "Off-farm water from all suppliers Applied in the open Total Acre-feet applied")
        rec["gw_m3"] = gw * ACRE_FOOT if gw is not None else None
        rec["sw_m3"] = (on + off) * ACRE_FOOT if (on is not None and off is not None) else None
        vol["gw"] += rec["gw_m3"] or 0.0
        vol["sw"] += rec["sw_m3"] or 0.0
        table[st] = rec
    # national remainder of withheld cells, valued at national prices and national splits
    rest = {"wells": {}, "surface": {}, "expense_usd": {}}
    for name in CARRIERS:
        k = CARRIER_KEY[name]
        left = pick(usc, name, "Expenses ($1,000)") - tot_exp[name]
        if left > 0.5:
            p = price(S, "US", elec_code if k == "electricity" else SEDS_CODE[k], year[:4])
            gj = left * 1000.0 / p * GJ_PER_MMBTU
            phi = us_split[name]["phi"]
            rest["wells"][k], rest["surface"][k] = gj * phi, gj * (1 - phi)
            rest["expense_usd"][k] = left * 1000.0
    us_gw = pick(us7, "Ground water from wells Applied in the open Total Acre-feet applied") * ACRE_FOOT
    us_sw = (pick(us7, "On-farm surface water Applied in the open Total Acre-feet applied") +
             pick(us7, "Off-farm water from all suppliers Applied in the open Total Acre-feet applied")) * ACRE_FOOT
    rest["gw_m3"], rest["sw_m3"] = max(0.0, us_gw - vol["gw"]), max(0.0, us_sw - vol["sw"])
    table["Withheld remainder"] = rest
    nat = {"wells": {}, "surface": {}}
    for rec in table.values():
        for src in ("wells", "surface"):
            for k, v in rec[src].items():
                nat[src][k] = nat[src].get(k, 0.0) + v
    nat["gw_m3"], nat["sw_m3"] = us_gw, us_sw
    nat["e_gw_kj_m3"] = sum(nat["wells"].values()) * 1e6 / us_gw
    nat["e_sw_kj_m3"] = sum(nat["surface"].values()) * 1e6 / us_sw
    for st, rec in table.items():
        ew, es = sum(rec["wells"].values()), sum(rec["surface"].values())
        rec["e_gw_kj_m3"] = ew * 1e6 / rec["gw_m3"] if rec["gw_m3"] else None
        rec["e_sw_kj_m3"] = es * 1e6 / rec["sw_m3"] if rec["sw_m3"] else None
    return table, nat


def crop_irrigation(I, year):
    """Irrigated acres, applied depth and source shares of each crop by state (survey tables 39 and 40)."""
    out = {}
    for crop in CROPS:
        nm = IWMS_NAME[crop]
        us39, us40 = I[("39", "United States", year)], I[("40", "United States", year)]
        us_acres = pick(us39, nm + " Irrigated acres harvested")
        us_depth = pick(us39, nm + " Average acre-feet applied per acre")
        src_us = [pick(us40, nm + " Water source Ground water from wells Acres"),
                  pick(us40, nm + " Water source On-farm surface water Acres"),
                  pick(us40, nm + " Water source Water from off-farm suppliers Acres")]
        g_us = src_us[0] / sum(src_us)
        rows, acres_sum = {}, 0.0
        for st in sorted(STATES):
            c39, c40 = I.get(("39", st, year)), I.get(("40", st, year))
            if c39 is None:
                continue
            try:
                a = pick(c39, nm + " Irrigated acres harvested")
                dpt = pick(c39, nm + " Average acre-feet applied per acre")
            except KeyError:
                continue
            if not a or dpt is None:
                continue                                 # no acreage, or withheld
            g = None
            if c40 is not None:
                try:
                    s = [pick(c40, nm + " Water source Ground water from wells Acres"),
                         pick(c40, nm + " Water source On-farm surface water Acres"),
                         pick(c40, nm + " Water source Water from off-farm suppliers Acres")]
                    if None not in s and sum(s) > 0:
                        g = s[0] / sum(s)
                except KeyError:
                    pass
            rows[st] = {"acres": a, "depth_af_acre": dpt, "gw_share": g_us if g is None else g, "gw_share_from_state": g is not None}
            acres_sum += a
        left = us_acres - acres_sum
        if left > 0.5:
            rows["Withheld remainder"] = {"acres": left, "depth_af_acre": us_depth, "gw_share": g_us, "gw_share_from_state": False}
        vol = sum(r["acres"] * r["depth_af_acre"] for r in rows.values())
        out[crop] = {"states": rows, "us_acres": us_acres, "us_published_depth_af_acre": us_depth,
                     "depth_af_acre": vol / us_acres, "applied_af": vol,
                     "gw_share_volume": sum(r["acres"] * r["depth_af_acre"] * r["gw_share"] for r in rows.values()) / vol,
                     "us_source_acres": src_us}
    return out


def basket_energy(irr, table, nat):
    """Volume-weighted energy intensity of the basket by source, and the carrier mix of its pumping energy."""
    v = {"gw": 0.0, "sw": 0.0}
    e = {"gw": 0.0, "sw": 0.0}
    car = {}
    for crop in CROPS:
        for st, r in irr[crop]["states"].items():
            m3 = r["acres"] * r["depth_af_acre"] * ACRE_FOOT
            rec = table.get(st, {})
            for src, share, key, grp in (("gw", r["gw_share"], "e_gw_kj_m3", "wells"), ("sw", 1 - r["gw_share"], "e_sw_kj_m3", "surface")):
                inten = rec.get(key)
                mix = rec.get(grp)
                if inten is None or not mix or sum(mix.values()) <= 0:
                    inten, mix = nat["e_" + src + "_kj_m3"], nat[grp]
                kj = m3 * share * inten
                v[src] += m3 * share
                e[src] += kj
                tot = sum(mix.values())
                for k, gj in mix.items():
                    car[k] = car.get(k, 0.0) + kj * gj / tot
    tot = sum(car.values())
    tool = {}
    for k, x in car.items():
        tool[TOOL_CARRIER[k]] = tool.get(TOOL_CARRIER[k], 0.0) + x / tot
    return {"gw_share_volume": v["gw"] / (v["gw"] + v["sw"]), "e_gw_kj_m3": e["gw"] / v["gw"], "e_sw_kj_m3": e["sw"] / v["sw"],
            "carrier_share_energy": {k: x / tot for k, x in sorted(car.items())}, "tool_carrier_share": tool,
            "basket_applied_m3": v["gw"] + v["sw"], "basket_energy_gj": tot / 1e6}


# ---------------------------------------------------------------- generation mix
def gen_mix_2023(T):
    g = T["eia_generation_2023"]
    for fn in ("epa_03_01_a.xlsx", "epa_03_01_b.xlsx"):
        note(first("EIA_Electric_Power_Annual/" + fn))
    twh = {"coal": g["coal"], "oil": g["petroleum_liquids"] + g["petroleum_coke"], "gas": g["natural_gas"] + g["other_gas"],
           "nuclear": g["nuclear"], "hydro": g["hydro_conventional"], "solar": g["solar_utility_scale"] + g["solar_small_scale"],
           "wind": g["wind"], "bio": g["wood"] + g["landfill_gas"] + g["biogenic_municipal_solid_waste"] + g["other_waste_biomass"],
           "geothermal": g["geothermal"]}
    return {k: v / 1000.0 for k, v in twh.items()}


def check_transcribed_generation(T):
    """Each typed value must be present in the 2023 row of the two published workbooks."""
    found = set()
    for fn in ("epa_03_01_a.xlsx", "epa_03_01_b.xlsx"):
        wb = openpyxl.load_workbook(first("EIA_Electric_Power_Annual/" + fn), data_only=True, read_only=True)
        for ws in wb.worksheets:
            for r in ws.iter_rows(values_only=True):
                if r and str(r[0]).strip().startswith("2023"):
                    for c in r[1:]:
                        if isinstance(c, (int, float)):
                            found.add(round(float(c)))
    g = T["eia_generation_2023"]
    return {k: (round(v) in found) for k, v in g.items() if isinstance(v, (int, float))}


def gen_mix_2035():
    def rows(fn):
        # Annual Energy Outlook 2026, scenario cb2026 (Counterfactual Baseline), as named in the header rows of the workbooks
        ws = openpyxl.load_workbook(note(first("EIA_AEO2026_tables_8_16/" + fn)), data_only=True, read_only=True).worksheets[0]
        rr = list(ws.iter_rows(values_only=True))
        hdr = next(r for r in rr if 2035 in r)
        j = hdr.index(2035)
        return {str(r[0]).split(":")[-1]: r[j] for r in rr if r and r[0] and isinstance(r[j], (int, float))}
    t8, t16 = rows("aeotab8.xlsx"), rows("aeotab16.xlsx")
    return {"coal": t8["xx_CoalInSocks"], "oil": t8["xx_Petroleum"], "gas": t8["xx_NaturalGas"], "nuclear": t8["xx_NuclearPower"],
            "hydro": t16["x2_Hydropowers"], "solar": t16["x2_AllSunnyOut"], "wind": t16["x2_WetandDryWind"],
            "bio": t16["x2_AllSolidWaste"] + t16["x2_AllBiomass"], "geothermal": t16["x2_Geothermals"]}


def percent(shares, digits=2):
    """Percentages with the given number of decimals that add up to exactly 100 (the largest takes the remainder)."""
    tot = sum(shares.values())
    p = {k: round(100.0 * v / tot, digits) for k, v in shares.items()}
    big = max(p, key=p.get)
    p[big] = round(p[big] + (100.0 - sum(p.values())), digits)
    return p


# ---------------------------------------------------------------- per-hectare coefficients
def fertilizer(T):
    out = {}
    src = T["nass_chemical_use"]
    for crop in CROPS:
        d = src[crop]
        if "classes" in d:
            acres = {k: c["N"][2] * 1e6 / (c["N"][0] / 100.0 * c["N"][1]) for k, c in d["classes"].items()}
            lb = {n: sum(c[n][2] * 1e6 for c in d["classes"].values()) / sum(acres.values()) for n in ("N", "P2O5", "K2O")}
            out[crop] = {"survey_year": d["year"], "class_planted_acres": acres}
        else:
            lb = {n: d[n][0] / 100.0 * d[n][1] for n in ("N", "P2O5", "K2O")}
            out[crop] = {"survey_year": d["year"]}
        out[crop]["lb_per_planted_acre"] = lb
        out[crop]["kg_ha"] = {n: v * LB_ACRE_TO_KG_HA for n, v in lb.items()}
    return out


def farm_energy(T):
    m, t = T["machinery_carbon"], T["census_2022_table_47"]
    tot = t["no_till"] + t["reduced_till"] + t["conventional_till"]
    share = {"conventional_till": t["conventional_till"] / tot, "reduced_till": t["reduced_till"] / tot, "no_till": t["no_till"] / tot}
    kg_co2_per_gal = m["diesel_lb_co2_per_gallon"] * LB
    out = {"tillage_share": share, "diesel_kg_co2_per_gallon": kg_co2_per_gal, "crops": {}}
    for crop in CROPS:
        if crop == "rice":
            kgc = m["rice_conventional_share_of_corn"] * m["corn"]["conventional_till"]
        else:
            row = m["corn" if crop == "sorghum" else crop]
            kgc = sum(share[k] * row[k] for k in share)
        gal = kgc * 44.0 / 12.0 / kg_co2_per_gal
        out["crops"][crop] = {"kg_c_ha": kgc, "diesel_gal_ha": gal, "kj_ha": gal * DIESEL_KJ_PER_GAL}
    return out


def nutrition(milling_percent):
    out = {}
    code = {"energy": "208", "protein": "203", "fats": "204", "carbs": "205", "fiber": "291", "sugar": "269", "water": "255"}
    for crop in CROPS:
        d = json.load(io.open(note(first("USDA_FoodData_Central/" + FDC_FILE[crop])), encoding="utf-8-sig"))
        n = {str(x["nutrientNumber"]): x["value"] for x in d["foodNutrients"]}
        out[crop] = {k: float(n[c]) for k, c in code.items()}
        out[crop]["edible"] = milling_percent if crop == "rice" else 100.0
        out[crop]["fdc_id"] = d["fdcId"]
        out[crop]["description"] = d["description"]
    return out


# ---------------------------------------------------------------- main
def main():
    T = json.load(io.open(note(os.path.join(CASE, "transcribed_inputs.json")), encoding="utf-8"))
    b34 = baseline(first("USDA_ERS_Baseline_Database_2034/**/Projections2025.csv"), BASE_YEAR)
    b35 = baseline(first("USDA_ERS_Baseline_Database_2035/**/Projections2026.csv"), OUTLOOK_YEAR)
    pop34 = population(first("USDA_ERS_Baseline_Database_2034/**/*acro*.xlsx"))
    pop35 = population(first("USDA_ERS_Baseline_Database_2035/**/*acro*.xlsx"))
    I = iwms(os.path.join(CASE, "iwms_2023_selected_tables.csv"))
    S = seds(first("EIA_SEDS_prices/pr_all.csv"))

    table, nat = pumping(I, S, "2023")
    irr = crop_irrigation(I, "2023")
    bas = basket_energy(irr, table, nat)
    # checks of the pumping method: the same calculation for 2018, and with commercial electricity prices for 2023
    try:
        _, nat18 = pumping(I, S, "2018")
    except (KeyError, TypeError) as err:
        nat18 = None
        print("2018 check not available:", repr(err))
    table_c, nat_c = pumping(I, S, "2023", elec_code="ESCCD")
    bas_c = basket_energy(irr, table_c, nat_c)

    fert, farm = fertilizer(T), farm_energy(T)
    milling = b34["Rice"]["Milling rate, percent"][0]
    nut = nutrition(milling)
    c35 = T["census_2022_table_35"]
    us7 = I[("7", "United States", "2023")]
    all_acres = pick(us7, "Water applied from all sources Total area Acres irrigated")
    all_af = pick(us7, "Water applied from all sources Total area Acre-feet applied")
    gw_af = pick(us7, "Ground water from wells Applied in the open Total Acre-feet applied")

    crops = {}
    for crop in CROPS:
        f = c35[crop]["irrigated"] / float(c35[crop]["harvested"])
        depth_m3_ha = irr[crop]["depth_af_acre"] * ACRE_FOOT / ACRE
        crops[crop] = {"balance_2023": balance(b34, crop), "balance_2035": balance(b35, crop),
                       "irrigated_share_2022_census": f, "applied_depth_af_acre": irr[crop]["depth_af_acre"],
                       "applied_depth_m3_per_irrigated_ha": depth_m3_ha, "water_m3_per_harvested_ha": f * depth_m3_ha,
                       "survey_irrigated_acres_2023": irr[crop]["us_acres"], "survey_applied_af_2023": irr[crop]["applied_af"],
                       "survey_published_depth_af_acre": irr[crop]["us_published_depth_af_acre"],
                       "survey_gw_share_volume": irr[crop]["gw_share_volume"],
                       "fertilizer": fert[crop], "farm_energy": farm["crops"][crop], "nutrition": nut[crop]}

    # ---- source mix of the basket at the scale of the account (harvested area of 2023 x water per hectare)
    acct = {c: crops[c]["balance_2023"]["harvested_ha"] * crops[c]["water_m3_per_harvested_ha"] for c in CROPS}
    gw_share = sum(acct[c] * crops[c]["survey_gw_share_volume"] for c in CROPS) / sum(acct.values())
    # energy intensity by source: weighted with the survey volumes of the basket by state (function basket_energy)
    mix23, mix35 = gen_mix_2023(T), gen_mix_2035()
    dep = T["groundwater_depletion"]["km3_per_year"]
    gw_total_km3 = gw_af * ACRE_FOOT / 1e9
    free_share = 1.0 - dep / gw_total_km3
    gw_draw_bau = sum(acct.values()) * round(100 * gw_share, 1) / 100.0
    availability = gw_draw_bau * free_share

    data = {
        "meta": {"title": "United States case dataset of the nexus identity demonstration",
                 "base_year": BASE_YEAR, "outlook_year": OUTLOOK_YEAR, "crops": CROPS,
                 "units": "metric tons, hectares, cubic meters, kJ, GJ, USD; nutrients of fertilizer as N, P2O5 and K2O"},
        "population_million": {"2023": pop34["2023"], "2035": pop35["2035"]},
        "crops": crops,
        "tillage": {"share": farm["tillage_share"], "diesel_kg_co2_per_gallon": farm["diesel_kg_co2_per_gallon"]},
        "irrigation": {
            "survey_total_irrigated_acres": all_acres, "survey_total_applied_af": all_af,
            "basket_survey_acres": sum(irr[c]["us_acres"] for c in CROPS),
            "basket_survey_applied_af": sum(irr[c]["applied_af"] for c in CROPS),
            "basket_gw_share_account": gw_share, "basket_gw_share_survey_volumes": bas["gw_share_volume"],
            "e_gw_kj_m3": bas["e_gw_kj_m3"], "e_sw_kj_m3": bas["e_sw_kj_m3"],
            "carrier_share_energy": bas["carrier_share_energy"], "tool_carrier_share": bas["tool_carrier_share"],
            "national": {"pumping_energy_pj_by_carrier": {k: (nat["wells"].get(k, 0) + nat["surface"].get(k, 0)) / 1e6 for k in SEDS_CODE},
                         "wells_pj": sum(nat["wells"].values()) / 1e6, "surface_pj": sum(nat["surface"].values()) / 1e6,
                         "e_gw_kj_m3": nat["e_gw_kj_m3"], "e_sw_kj_m3": nat["e_sw_kj_m3"],
                         "gw_km3": nat["gw_m3"] / 1e9, "sw_km3": nat["sw_m3"] / 1e9},
            "check_2018": None if nat18 is None else {
                "total_pj": (sum(nat18["wells"].values()) + sum(nat18["surface"].values())) / 1e6,
                "by_carrier_pj": {k: (nat18["wells"].get(k, 0) + nat18["surface"].get(k, 0)) / 1e6 for k in SEDS_CODE}},
            "sensitivity_commercial_electricity_price": {
                "national_total_pj": (sum(nat_c["wells"].values()) + sum(nat_c["surface"].values())) / 1e6,
                "e_gw_kj_m3": bas_c["e_gw_kj_m3"], "e_sw_kj_m3": bas_c["e_sw_kj_m3"],
                "tool_carrier_share": bas_c["tool_carrier_share"]}},
        "generation_twh": {"2023": mix23, "2035": mix35},
        "generation_percent": {"2023": percent(mix23), "2035": percent(mix35)},
        "generation_2023_transcription_check": check_transcribed_generation(T),
        "groundwater": {"depletion_km3_yr": dep, "irrigation_groundwater_applied_km3": gw_total_km3,
                        "depletion_free_share": free_share, "basket_draw_bau_m3": gw_draw_bau,
                        "basket_availability_m3": availability},
        "levers": LEVERS,
        "sources_used": USED,
    }

    # ---------------- entries made in the tool
    def entry(crop, bal, depth_f=1.0, n_f=1.0):
        c = crops[crop]
        b = c[bal]
        x_eff = b["production_t"] + b["imports_t"] - b["domestic_use_t"]     # exports plus stock change
        return {
            "food": {"production": round(b["production_t"]), "export": round(x_eff), "import": round(b["imports_t"]),
                     "yield": round(b["yield_t_ha"], 6)},
            "water": {"waterRequirementIrrigated": round(c["water_m3_per_harvested_ha"] * depth_f, 2)},
            "agriculture": {"initialharvesting": 0, "initialtillage": round(c["farm_energy"]["kj_ha"]), "initialplanting": 0,
                            "initialspraying": 0},
            "fertilizer": {"nitrogenRequirement": round(c["fertilizer"]["kg_ha"]["N"] * n_f, 3),
                           "pRequirement": round(c["fertilizer"]["kg_ha"]["P2O5"], 3),
                           "kRequirement": round(c["fertilizer"]["kg_ha"]["K2O"], 3)},
            "nutrition": {k: c["nutrition"][k] for k in ("energy", "protein", "fats", "carbs", "fiber", "sugar", "water", "edible")},
            "cost": {"importUSDTon": round(b["farm_price_usd_t"], 2), "exportUSDTon": round(b["farm_price_usd_t"], 2),
                     "costOfProduction": round(b["variable_cost_usd_t"], 2), "sellingPrice": round(b["farm_price_usd_t"], 2),
                     "retailPrice": round(b["farm_price_usd_t"], 2), "cropLoss": 0}}

    region = {}
    for crop in CROPS:
        region[TOOL_NAME[crop] + " 2023"] = entry(crop, "balance_2023")
        region[TOOL_NAME[crop] + " 2035"] = entry(crop, "balance_2035")
        region[TOOL_NAME[crop] + " 2035 E"] = entry(crop, "balance_2035", LEVERS["applied_depth_factor"], LEVERS["nitrogen_rate_factor"])
    gw_pct = round(100 * gw_share, 1)
    gw_pct_s3 = round(gw_pct - LEVERS["groundwater_share_shift_points"], 1)
    fuel = percent(bas["tool_carrier_share"])
    fuel_mix = {"coal": 0, "oil": fuel.get("oil", 0), "gas": fuel.get("gas", 0), "bio": 0, "solar": 0, "wind": 0,
                "electricity": fuel.get("electricity", 0)}
    g23, g35 = dict(percent(mix23), imported=0), dict(percent(mix35), imported=0)
    scen = {
        "scenario1": {"label": "BAU", "name": "2023", "crops": [TOOL_NAME[c] + " 2023" for c in CROPS], "water": [gw_pct, round(100 - gw_pct, 1), 0], "genMix": g23},
        "scenario2": {"label": "S1", "name": "2035 outlook", "crops": [TOOL_NAME[c] + " 2035" for c in CROPS], "water": [gw_pct, round(100 - gw_pct, 1), 0], "genMix": g23},
        "scenario3": {"label": "S2", "name": "S1 and efficiency levers", "crops": [TOOL_NAME[c] + " 2035 E" for c in CROPS], "water": [gw_pct, round(100 - gw_pct, 1), 0], "genMix": g23},
        "scenario4": {"label": "S3", "name": "S2 and mix levers", "crops": [TOOL_NAME[c] + " 2035 E" for c in CROPS], "water": [gw_pct_s3, round(100 - gw_pct_s3, 1), 0], "genMix": g35}}
    inputs = {
        "region": region, "scenarios": scen,
        "water_tab": {"energy_kj_m3": {"groundwater": round(bas["e_gw_kj_m3"], 1), "surface": round(bas["e_sw_kj_m3"], 1), "treated": 1800, "desal": 14400},
                      "availability_m3": {"groundwater": round(availability), "surface": None, "treated": None, "desal": None}},
        "energy_tab": {"sector": "industrial", "fuelMix": fuel_mix,
                       "note": "The demand of the sector is the energy for water returned by the Water tab for the same scenario."},
        "food_tab": {"pump_mix": [0, 0, 0, 100, 0], "farm_fuel": [100, 0],
                     "note": "pump mix order: diesel, gasoline, wind, solar, hydropower; farm fuel order: diesel, gasoline"},
        "population_million": data["population_million"]}

    os.makedirs(RUNS, exist_ok=True)
    json.dump(data, io.open(os.path.join(CASE, "us_case_dataset.json"), "w", encoding="utf-8"), indent=1)
    json.dump(inputs, io.open(os.path.join(RUNS, "us_inputs.json"), "w", encoding="utf-8"), indent=1)
    with io.open(os.path.join(CASE, "us_state_pumping.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["state", "groundwater_applied_m3", "surface_water_applied_m3", "well_pump_energy_GJ", "surface_pump_energy_GJ",
                    "groundwater_kJ_per_m3", "surface_water_kJ_per_m3"] + ["expense_usd_" + k for k in SEDS_CODE] +
                   ["basket_groundwater_m3", "basket_surface_water_m3"])
        bw = {}
        for crop in CROPS:
            for st, r in irr[crop]["states"].items():
                m3 = r["acres"] * r["depth_af_acre"] * ACRE_FOOT
                x = bw.setdefault(st, [0.0, 0.0])
                x[0] += m3 * r["gw_share"]
                x[1] += m3 * (1 - r["gw_share"])
        for st, rec in table.items():
            w.writerow([st, rec["gw_m3"], rec["sw_m3"], sum(rec["wells"].values()), sum(rec["surface"].values()),
                        rec["e_gw_kj_m3"], rec["e_sw_kj_m3"]] + [rec["expense_usd"].get(k, "") for k in SEDS_CODE] +
                       bw.get(st, [0.0, 0.0]))

    # ---------------- summary on screen
    print("population (million): 2023 %.3f, 2035 %.3f" % (pop34["2023"], pop35["2035"]))
    for crop in CROPS:
        c = crops[crop]
        for y in ("balance_2023", "balance_2035"):
            b = c[y]
            print("%-8s %s P %.3f Mt  I %.3f  X %.3f  use %.3f  dS %.3f  res %.4f  area %.3f Mha  yield %.3f t/ha  price %.1f  cost %.1f USD/t" % (
                crop, y[-4:], b["production_t"] / 1e6, b["imports_t"] / 1e6, b["exports_t"] / 1e6, b["domestic_use_t"] / 1e6,
                b["stock_change_t"] / 1e6, b["balance_residual_t"] / 1e6, b["harvested_ha"] / 1e6, b["yield_t_ha"],
                b["farm_price_usd_t"], b["variable_cost_usd_t"]))
        print("         irrigated share %.4f  depth %.3f af/acre (published %.1f)  water %.1f m3/ha  gw share %.3f  N-P-K %.1f %.1f %.1f kg/ha  farm %.0f kJ/ha  kcal %.0f" % (
            c["irrigated_share_2022_census"], c["applied_depth_af_acre"], c["survey_published_depth_af_acre"], c["water_m3_per_harvested_ha"],
            c["survey_gw_share_volume"], c["fertilizer"]["kg_ha"]["N"], c["fertilizer"]["kg_ha"]["P2O5"], c["fertilizer"]["kg_ha"]["K2O"],
            c["farm_energy"]["kj_ha"], c["nutrition"]["energy"]))
    ir = data["irrigation"]
    print("basket: %.2f of %.2f M irrigated acres (%.1f%%), %.2f of %.2f M acre-feet (%.1f%%)" % (
        ir["basket_survey_acres"] / 1e6, all_acres / 1e6, 100 * ir["basket_survey_acres"] / all_acres,
        ir["basket_survey_applied_af"] / 1e6, all_af / 1e6, 100 * ir["basket_survey_applied_af"] / all_af))
    print("basket groundwater share: account %.4f, survey volumes %.4f" % (gw_share, bas["gw_share_volume"]))
    print("basket intensity kJ/m3: groundwater %.1f, surface %.1f | national %.1f, %.1f" % (bas["e_gw_kj_m3"], bas["e_sw_kj_m3"], nat["e_gw_kj_m3"], nat["e_sw_kj_m3"]))
    print("basket carrier shares:", {k: round(v, 4) for k, v in bas["carrier_share_energy"].items()}, "| tool:", fuel_mix)
    print("national pumping energy 2023 (PJ):", {k: round(v, 2) for k, v in ir["national"]["pumping_energy_pj_by_carrier"].items()},
          "total %.1f (wells %.1f, surface %.1f)" % (ir["national"]["wells_pj"] + ir["national"]["surface_pj"], ir["national"]["wells_pj"], ir["national"]["surface_pj"]))
    if nat18 is not None:
        print("check 2018 (PJ): total %.1f" % ir["check_2018"]["total_pj"], {k: round(v, 2) for k, v in ir["check_2018"]["by_carrier_pj"].items()})
    sc = ir["sensitivity_commercial_electricity_price"]
    print("commercial electricity price: national %.1f PJ, basket %.1f and %.1f kJ/m3, mix %s" % (
        sc["national_total_pj"], sc["e_gw_kj_m3"], sc["e_sw_kj_m3"], {k: round(v, 4) for k, v in sc["tool_carrier_share"].items()}))
    print("generation 2023 %:", data["generation_percent"]["2023"])
    print("generation 2035 %:", data["generation_percent"]["2035"])
    print("typed generation values found in the workbooks:", data["generation_2023_transcription_check"])
    print("groundwater: applied %.2f km3, depletion %.1f km3/yr, depletion-free share %.4f, basket draw %.3f km3, availability %.3f km3" % (
        gw_total_km3, dep, free_share, gw_draw_bau / 1e9, availability / 1e9))
    print("tillage shares:", {k: round(v, 4) for k, v in farm["tillage_share"].items()})
    print("water mix entered:", scen["scenario1"]["water"], scen["scenario4"]["water"])
    print("files used:", len(USED))


if __name__ == "__main__":
    main()
