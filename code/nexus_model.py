"""Reference implementation of the accounting chain of the WEF Nexus Tool 2.0+ and of the nexus identity.

Part 1 (function account) writes the accounting equations of the tool out again, independently of the tool's code,
for the configuration used in the demonstration: food account -> water account -> energy account.
Part 2 expresses the same account as a chain of links (the nexus identity) and provides the instruments built on it:
exact attribution of a change to the links (logarithmic mean Divisia index), the Shapley value as an independent check,
elasticities, headroom with the pace of its budget and the nexus inequality, and the nourishment profile.

No file of the tool is imported or used here.
"""
import itertools
import math

# ----------------------------------------------------------------------------------------------- coefficients of the tool
FERT_KJ_KG = {"N": 66140.0, "P": 12440.0, "K": 11150.0}          # embodied energy of fertilizer, kJ per kg of nutrient
FERT_CO2_T_KG = {"N": 0.00496, "P": 0.00161, "K": 0.00057}        # t CO2 per kg of nutrient
DIESEL_KJ_PER_GAL = 146520.0
FARM_CO2_T_PER_GAL = 0.01046                                      # diesel used in field operations
GEN = {    # electricity generation, per MWh generated
    "water": {"coal": 2.08, "oil": 2.65, "gas": 0.91, "nuclear": 2.54, "hydro": 0.0, "solar": 0.045, "wind": 0.0, "bio": 2.13,
              "geothermal": 0.095, "imported": 0.0},
    "fuel_cycle_water": {"coal": 0.231, "oil": 0.891, "gas": 0.128, "nuclear": 0.156, "hydro": 0.0, "solar": 0.0, "wind": 0.0,
                         "bio": 0.0, "geothermal": 0.0, "imported": 0.0},
    "land": {"coal": 10.0, "oil": 4.1, "gas": 4.1, "nuclear": 0.071, "hydro": 6.5, "solar": 20.0, "wind": 1.3, "bio": 1.3,
             "geothermal": 0.45, "imported": 0.0},                # m2 per MWh
    "carbon": {"coal": 1.001, "oil": 0.84, "gas": 0.486, "nuclear": 0.013, "hydro": 0.021, "solar": 0.043, "wind": 0.013,
               "bio": 0.052, "geothermal": 0.037, "imported": 0.0},   # t CO2 per MWh
    "cost": {"coal": 73.0, "oil": 200.0, "gas": 85.0, "nuclear": 69.0, "hydro": 57.0, "solar": 43.0, "wind": 34.0, "bio": 87.0,
             "geothermal": 60.0, "imported": 90.0}}               # USD per MWh
FUEL = {   # direct use of fuels, per GJ
    "water": {"coal": 0.043, "oil": 0.121, "gas": 0.004, "bio": 0.0, "solar": 0.0, "wind": 0.0},
    "land": {"coal": 0.0, "oil": 0.0, "gas": 0.0, "bio": 0.0, "solar": 0.323, "wind": 0.361},     # m2 per GJ
    "carbon": {"coal": 0.0946, "oil": 0.0741, "gas": 0.0561, "bio": 0.0, "solar": 0.001676, "wind": 0.00361},
    "cost": {"coal": 5.42, "oil": 13.19, "gas": 10.39, "bio": 10.44, "solar": 18.72, "wind": 9.44}}
GJ_PER_MWH = 3.6
SOURCES = ("groundwater", "surface", "treated", "desal")


def elec_factor(gen_mix, metric):
    """Footprint of one GJ of electricity for a generation mix given in percent."""
    tot = 0.0
    for g, share in gen_mix.items():
        f = GEN[metric][g] + (GEN["fuel_cycle_water"][g] if metric == "water" else 0.0)
        tot += share / 100.0 * f
    return tot / GJ_PER_MWH


def carrier_factor(carrier, gen_mix, metric):
    return elec_factor(gen_mix, metric) if carrier == "electricity" else FUEL[metric][carrier]


# ----------------------------------------------------------------------------------------------- part 1: the account
def account(crops, water_mix, e_kj_m3, availability, fuel_mix, gen_mix):
    """One scenario of the tool.

    crops        {name: region data of the crop: food, water, agriculture, fertilizer, nutrition, cost}
    water_mix    [groundwater, surface water, treated wastewater] in percent (Food tab)
    e_kj_m3      {source: kJ per m3} (Water tab)
    availability {source: m3 or None} (Water tab)
    fuel_mix     {carrier: percent} of the energy for water (Energy tab, one sector)
    gen_mix      {source: percent} of electricity generation (Energy tab)
    """
    o = {"crops": {}}
    tot = {k: 0.0 for k in ("consumption_t", "production_t", "import_t", "export_t", "land_ha", "irrigation_m3", "farm_kj",
                            "fert_kj", "fert_carbon_t", "net_food_cost_usd", "nutrition_energy")}
    for name, d in crops.items():
        fd = d["food"]
        P, I, X = float(fd["production"]), float(fd["import"]), float(fd["export"])
        area = float(round(P / fd["yield"]))            # harvested area as the region data editor of the tool derives it
        C = P + I - X                                   # consumption
        ssr = P / C * 100.0                             # self-sufficiency of the crop's own record
        RP = ssr * C / 100.0                            # required production
        RX = X
        RI = C - RP + RX
        if RI < 0:
            RX -= RI
            RI = 0.0
        L = RP / (P / area)                             # required land
        w = d["water"]["waterRequirementIrrigated"]
        ag = d["agriculture"]
        a = ag["initialharvesting"] + ag["initialtillage"] + ag["initialplanting"] + ag["initialspraying"]
        fr = d["fertilizer"]
        r = {"N": fr["nitrogenRequirement"], "P": fr["pRequirement"], "K": fr["kRequirement"]}
        cs, nu = d["cost"], d["nutrition"]
        rec = {"consumption_t": C, "production_t": RP, "import_t": RI, "export_t": RX, "land_ha": L, "irrigation_m3": L * w,
               "farm_kj": L * a, "fert_kj": L * sum(r[n] * FERT_KJ_KG[n] for n in r),
               "fert_carbon_t": L * sum(r[n] * FERT_CO2_T_KG[n] for n in r),
               "net_food_cost_usd": RP * cs["costOfProduction"] + RI * cs["importUSDTon"] - RX * cs["exportUSDTon"],
               "nutrition_energy": nu["energy"] * min(C, RP) * 1e6 * nu["edible"] / 100.0}
        for k in tot:
            tot[k] += rec[k]
        rec["dietary_energy_kcal"] = RP * 1e4 * nu["energy"] * nu["edible"] / 100.0     # contained in the harvest
        rec.update({"water_per_ha": w, "farm_kj_per_ha": a, "rates_kg_ha": r, "self_sufficiency_pct": ssr})
        o["crops"][name] = rec
    o.update(tot)
    o["farm_carbon_t"] = tot["farm_kj"] / DIESEL_KJ_PER_GAL * FARM_CO2_T_PER_GAL
    o["dietary_energy_kcal"] = sum(c["dietary_energy_kcal"] for c in o["crops"].values())
    # water account: agriculture linked to the food account, no other sector
    mix = {"groundwater": water_mix[0], "surface": water_mix[1], "treated": water_mix[2], "desal": 0.0}
    o["water_required_m3"] = {s: tot["irrigation_m3"] * mix[s] / 100.0 for s in SOURCES}
    o["water_energy_gj_by_source"] = {s: o["water_required_m3"][s] * e_kj_m3[s] / 1e6 for s in SOURCES}
    o["energy_for_water_gj"] = sum(o["water_energy_gj_by_source"].values())
    o["shortfall_m3"], o["headroom"] = {}, {}
    for s in SOURCES:
        av, req = availability.get(s), o["water_required_m3"][s]
        if av is None or req == 0:
            o["shortfall_m3"][s], o["headroom"][s] = 0.0, None
        else:
            o["shortfall_m3"][s], o["headroom"][s] = max(0.0, req - av), av / req
    # energy account: the energy for water is the demand of one sector
    D = o["energy_for_water_gj"]
    e = {c: D * share / 100.0 for c, share in fuel_mix.items()}
    en = {}
    for m in ("water", "land", "carbon", "cost"):
        en[m] = sum(e[c] * carrier_factor(c, gen_mix, m) for c in e)
    en["land"] /= 1e4                                   # m2 -> ha
    o["energy_tab"] = {"final_gj": D, "electricity_gj": e.get("electricity", 0.0), "water_m3": en["water"], "land_ha": en["land"],
                       "carbon_t": en["carbon"], "cost_usd": en["cost"]}
    # totals of the demonstration (the energy for water is counted once)
    o["total_water_m3"] = tot["irrigation_m3"] + en["water"]
    o["total_energy_gj"] = D + tot["farm_kj"] / 1e6
    o["total_land_ha"] = tot["land_ha"] + en["land"]
    o["total_carbon_t"] = en["carbon"] + o["farm_carbon_t"] + tot["fert_carbon_t"]
    return o


# ----------------------------------------------------------------------------------------------- part 2: the identity
def links(crops, water_mix, e_kj_m3, fuel_mix, gen_mix, population, base_of=None):
    """The links of the chain for one scenario, taken from the same entries as the account.

    base_of maps the crop names of the scenario to the names of the crop classes, so that a crop keeps its class when a
    variant of it is selected (for example "Corn 2035" -> "Corn").
    """
    acc = account(crops, water_mix, e_kj_m3, {}, fuel_mix, gen_mix)
    lk = {"population": population, "crops": {}, "source_share": {}, "energy_per_m3": {}, "carrier_share": {}, "gen_mix": dict(gen_mix)}
    for name, r in acc["crops"].items():
        key = base_of[name] if base_of else name
        lk["crops"][key] = {"use_per_person": r["consumption_t"] / population, "sourcing": r["production_t"] / r["consumption_t"],
                            "land_per_ton": r["land_ha"] / r["production_t"], "water_per_ha": r["water_per_ha"],
                            "farm_energy_per_ha": r["farm_kj_per_ha"], "rate_N": r["rates_kg_ha"]["N"],
                            "rate_P": r["rates_kg_ha"]["P"], "rate_K": r["rates_kg_ha"]["K"],
                            "kcal_per_ton": r["dietary_energy_kcal"] / r["production_t"]}
    for s, share in (("groundwater", water_mix[0]), ("surface", water_mix[1]), ("treated", water_mix[2])):
        if share > 0:
            lk["source_share"][s] = share / 100.0
            lk["energy_per_m3"][s] = e_kj_m3[s] / 1e6           # GJ per m3
    lk["carrier_share"] = {c: v / 100.0 for c, v in fuel_mix.items() if v > 0}
    return lk


def terms(lk):
    """Every flow of the account written as a product of links. Returns {aggregate: {term key: {link: value}}}."""
    out = {a: {} for a in ("land", "water", "groundwater", "surface_water", "energy", "carbon", "nourishment")}
    N = lk["population"]
    for c, x in lk["crops"].items():
        head = {"population": N, "use per person": x["use_per_person"], "sourcing": x["sourcing"], "land per ton": x["land_per_ton"]}
        out["land"][(c, "cropland")] = dict(head)
        out["nourishment"][(c,)] = {"population": N, "use per person": x["use_per_person"], "sourcing": x["sourcing"],
                                    "dietary energy per ton": x["kcal_per_ton"]}
        irr = dict(head, **{"water per hectare": x["water_per_ha"]})
        out["water"][(c, "irrigation")] = dict(irr)
        for s, m in lk["source_share"].items():
            src = dict(irr, **{"source share": m})
            out["groundwater" if s == "groundwater" else "surface_water"][(c, s)] = dict(src)
            for q, xq in lk["carrier_share"].items():
                en = dict(src, **{"energy per cubic meter": lk["energy_per_m3"][s], "carrier share": xq})
                out["energy"][(c, "pumping", s, q)] = dict(en)
                out["carbon"][(c, "pumping", s, q)] = dict(en, **{"carbon per unit of energy": carrier_factor(q, lk["gen_mix"], "carbon")})
                out["water"][(c, "water for energy", s, q)] = dict(en, **{"water per unit of energy": carrier_factor(q, lk["gen_mix"], "water")})
                out["land"][(c, "land for energy", s, q)] = dict(en, **{"land per unit of energy": carrier_factor(q, lk["gen_mix"], "land") / 1e4})
        out["energy"][(c, "field operations")] = dict(head, **{"field energy per hectare": x["farm_energy_per_ha"] / 1e6})
        out["carbon"][(c, "field operations")] = dict(head, **{"field energy per hectare": x["farm_energy_per_ha"] / 1e6,
                                                               "carbon per unit of field energy": FARM_CO2_T_PER_GAL / DIESEL_KJ_PER_GAL * 1e6})
        for n in ("N", "P", "K"):
            out["carbon"][(c, "fertilizer", n)] = dict(head, **{"nutrient rate": x["rate_" + n], "carbon per kilogram of nutrient": FERT_CO2_T_KG[n]})
    return out


def value(term):
    v = 1.0
    for x in term.values():
        v *= x
    return v


def total(tm):
    return sum(value(t) for t in tm.values())


def logmean(a, b):
    if a == b:
        return a
    return (a - b) / (math.log(a) - math.log(b))


def lmdi(tm0, tm1):
    """Additive logarithmic mean Divisia index (LMDI-I): contribution of every link to the change of an aggregate."""
    eff = {}
    for key in tm1:
        t0, t1 = tm0[key], tm1[key]
        v0, v1 = value(t0), value(t1)
        if v0 == 0 and v1 == 0:
            continue                                    # a flow that does not exist in either scenario
        if v0 <= 0 or v1 <= 0:
            raise ValueError("a flow is zero in one scenario: %r" % (key,))
        lm = logmean(v1, v0)
        for k in t1:
            eff[k] = eff.get(k, 0.0) + lm * math.log(t1[k] / t0[k])
    return eff


# Grouping of the links into the levers reported in the article
LEVER_OF_LINK = {"population": "Population", "use per person": "Use per person", "sourcing": "Sourcing",
                 "land per ton": "Land per ton", "water per hectare": "Water per hectare",
                 "source share": "Water source mix", "nutrient rate": "Nitrogen rate",
                 "carbon per unit of energy": "Generation mix", "water per unit of energy": "Generation mix",
                 "land per unit of energy": "Generation mix"}
LEVERS = ["Population", "Use per person", "Sourcing", "Land per ton", "Water per hectare", "Nitrogen rate",
          "Water source mix", "Generation mix"]


def by_lever(eff):
    out = {k: 0.0 for k in LEVERS}
    other = 0.0
    for link, v in eff.items():
        if link in LEVER_OF_LINK:
            out[LEVER_OF_LINK[link]] += v
        else:
            other += v
    out["Other links"] = other
    return out


def mixed(lk0, lk1, on):
    """Links with the levers in `on` at their values of scenario 1 and all others at their values of scenario 0."""
    lk = {"population": lk1["population"] if "Population" in on else lk0["population"], "crops": {}}
    pairs = (("use_per_person", "Use per person"), ("sourcing", "Sourcing"), ("land_per_ton", "Land per ton"),
             ("water_per_ha", "Water per hectare"), ("rate_N", "Nitrogen rate"))
    for c in lk0["crops"]:
        x = dict(lk0["crops"][c])
        for field, lever in pairs:
            if lever in on:
                x[field] = lk1["crops"][c][field]
        lk["crops"][c] = x
    src = lk1 if "Water source mix" in on else lk0
    lk["source_share"], lk["energy_per_m3"] = dict(src["source_share"]), dict(lk0["energy_per_m3"])
    lk["carrier_share"] = dict(lk0["carrier_share"])
    lk["gen_mix"] = dict(lk1["gen_mix"] if "Generation mix" in on else lk0["gen_mix"])
    return lk


def shapley(lk0, lk1, aggregate):
    """Shapley value of every lever for the change of an aggregate: 2^n evaluations of the chain."""
    n = len(LEVERS)
    cache = {}

    def v(on):
        key = frozenset(on)
        if key not in cache:
            cache[key] = total(terms(mixed(lk0, lk1, key))[aggregate])
        return cache[key]

    out = {}
    for k in LEVERS:
        rest = [x for x in LEVERS if x != k]
        s = 0.0
        for size in range(n):
            wgt = math.factorial(size) * math.factorial(n - size - 1) / math.factorial(n)
            for sub in itertools.combinations(rest, size):
                s += wgt * (v(set(sub) | {k}) - v(set(sub)))
        out[k] = s
    return out, len(cache)


def elasticities(tm):
    """Elasticity of an aggregate to every link = share of the aggregate that passes through the link."""
    tot = total(tm)
    out = {}
    for t in tm.values():
        v = value(t)
        for k in t:
            out[k] = out.get(k, 0.0) + v / tot
    return out


def pace(tm0, tm1, years):
    """Pace at which the budget of a limited resource is closed between two scenarios that lie `years` apart (Eq. 11).

    The budget of a resource with headroom h is -ln h. Returns (rho, {link: rho_x}), both per year: rho = ln(V0 / V1) / years
    is the budget closed per year, and rho_x = -dV_x / (years * L(V1, V0)) is the pace contributed by link x, in which dV_x
    is the contribution of the link to the change of the requirement according to the logarithmic mean Divisia index and L
    is the logarithmic mean. The paces of the links add up to rho without a residual.
    """
    v0, v1 = total(tm0), total(tm1)
    lm = logmean(v1, v0)
    return math.log(v0 / v1) / years, {k: -v / (years * lm) for k, v in lmdi(tm0, tm1).items()}


def time_to_close(headroom, rho):
    """Years in which the gap of a resource with headroom h < 1 closes if the pace rho > 0 is maintained (Eq. 11)."""
    return -math.log(headroom) / rho


def required_pace(headroom, years):
    """Right-hand side of the nexus inequality (Eq. 12): the pace that closes the gap of a resource within `years`.

    The gap of a resource with headroom h < 1 closes within `years` if and only if the paces of the links add up to at least
    -ln h / years.
    """
    return -math.log(headroom) / years
