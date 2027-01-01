"""Material carbon footprint (cradle-to-gate) of an average European car.

footprint = sum over materials of (kg of material in the car) x (kg CO2e per kg)

Two bounds per material:
  low  = recycled or low-carbon production route
  high = primary (new) material
Real cars sit somewhere between, depending on recycled content.

Inputs:
  site/data.json                      material masses per drivetrain, size, year
  FutuRaM CSVs (folder, argv[1])      platinum, palladium, rhodium inside the
                                      catalytic converter material
Output:
  site/footprint.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

SRC = Path(sys.argv[1])
SITE = Path(sys.argv[2])
D = json.loads((SITE / "data.json").read_text())
YEARS = D["years"]

# kg CO2e per kg of material: (low, high, source id, note)
F = {
    "mild":     (0.76, 2.65, "ws", "Crude steel: scrap-EAF route (low) vs blast furnace route (high). Rolling and coating not included."),
    "hss":      (0.76, 2.65, "ws", "As mild steel."),
    "ahss":     (0.76, 2.65, "ws", "As mild steel."),
    "uhss":     (0.76, 2.65, "ws", "As mild steel."),
    "castiron": (1.6, 3.0, "zhu", "Range for ductile iron castings (US foundries)."),
    "alcast":   (0.41, 10.1, "ea", "Recycled casting-alloy ingot (low) vs primary aluminium used in Europe (high). Casting step not included."),
    "alsheet":  (0.67, 10.51, "ea", "Remelted ingot 0.26 + rolling 0.41 (low); primary 10.1 + rolling 0.41 (high)."),
    "alext":    (0.64, 10.48, "ea", "Remelted ingot 0.26 + extrusion 0.38 (low); primary 10.1 + extrusion 0.38 (high)."),
    "alforg":   (0.67, 10.51, "ea", "Forging step assumed equal to rolling (0.41); no published European forging value."),
    "mg":       (4.94, 28.0, "mg", "Recycled AM50A alloy (low) vs current Chinese Pidgeon-process average (high)."),
    "cu":       (3.965, 3.965, "ica", "Global copper cathode average. No recycled-copper value used, so low = high."),
    "ndfeb":    (3.25, 19.0, "nd", "Recycled (low) vs primary (high) NdFeB magnet, China."),
    "pcb":      (5.0, 15.0, "asm", "ASSUMPTION. Embedded electronics (actuators, controllers, headlights). No free per-kg source found."),
    "pe":       (10.0, 30.0, "asm", "ASSUMPTION. Power electronics (inverters, converters). No free per-kg source found."),
    "batt":     (8.5, 18.0, "ivl", "61-106 kg CO2e/kWh (IVL 2019) x 0.14-0.17 kWh per kg of pack (from the dataset's own battery file)."),
    "rest":     (1.5, 3.0, "asm", "ASSUMPTION. Plastics, rubber, glass, fluids, textiles. Polypropylene alone is 1.4-2.4."),
    # catalytic converter handled below (metals + carrier)
}
PGM = {"Pt": (477, 36828), "Pd": (497, 28094), "Rh": (497, 38027)}  # IPA 2022
CAT_REST = (3.0, 3.0)  # ASSUMPTION for the non-PGM part of the catalyst material

SOURCES = {
    "ws": "worldsteel, Sustainability Indicators 2026 (2025 data): GHG intensity 2.65 t CO2e/t (BF-BOF), 0.76 t CO2e/t (scrap-EAF), 2.17 t CO2e/t global average.",
    "zhu": "Zhu, Keoleian & Cooper (2022), A parametric LCA model for ductile cast iron components, Resour. Conserv. Recycl. 189:106729: 1.6-3.0 kg CO2e/kg.",
    "ea": "European Aluminium, Environmental Profile Report 2024 (v2.0, 2025): primary used in Europe 10.1; rolling 0.41; extrusion 0.38; remelting 0.26; refining 0.41 kg CO2e/kg.",
    "mg": "Pidgeon average 28 kg CO2e/kg and recycled AM50A 4.94 kg CO2e/kg, as reported in Processes 14(1):44 (MDPI).",
    "ica": "International Copper Association, Copper Environmental Profile, Global 2023: 3.965 kg CO2e/kg cathode (2019 data).",
    "nd": "Sprecher et al. (2014), Environ. Sci. Technol. 48:3951: primary NdFeB 19, recycled 3.25 kg CO2/kg.",
    "ipa": "International Platinum Group Metals Association, LCA of PGMs (2022 data, 2025): primary Pt 36,828, Pd 28,094, Rh 38,027; recycled Pt 477, Pd 497, Rh 497 kg CO2e/kg.",
    "ivl": "IVL Swedish Environmental Research Institute (2019), Report C 444: 61-106 kg CO2e per kWh for NMC batteries.",
    "asm": "Assumption by the author, not from a published source. Treat with care.",
}

# platinum-group metals inside the catalytic converter material
SEG = {"0000": "Standard car", "0101": "A", "0102": "B", "0103": "C", "0104": "D",
       "0105": "E", "0106": "F", "0201": "JA", "0202": "JB", "0203": "JC",
       "0204": "JD", "0205": "JE", "0206": "JF"}
pgm = {}
for dt in D["drivetrains"]:
    d = pd.read_csv(SRC / f"ELV_1980_2050_{dt}.csv", low_memory=False,
                    usecols=["productKeyLevel2", "productionYear", "materialKeyLevel1",
                             "parameterCode", "element", "value"])
    e = d[(d.parameterCode == "e-m") & (d.materialKeyLevel1 == "catalysts")]
    e = e.assign(seg=e.productKeyLevel2.str[-4:].map(SEG))
    g = e.groupby(["seg", "productionYear", "element"]).value.sum()
    for (s, y, el), v in g.items():
        pgm[(dt, s, int(y), el)] = float(v)


def arr(v):
    return v["kg"] if isinstance(v, dict) else v


out = {"years": YEARS, "factors": {}, "sources": SOURCES, "fp": {}}
for k, (lo, hi, src, note) in F.items():
    out["factors"][k] = {"low": lo, "high": hi, "src": src, "note": note}
out["factors"]["cat"] = {"low": None, "high": None, "src": "ipa",
                         "note": "Platinum, palladium and rhodium at IPA values; rest of the catalyst material assumed 3 kg CO2e/kg."}

for dt in D["drivetrains"]:
    out["fp"][dt] = {}
    for s in D["segments"]:
        mats = D["mat"][dt][s]
        res = {"low": [], "high": [], "byLow": {}, "byHigh": {}}
        for k in list(F) + ["cat"]:
            res["byLow"][k] = []
            res["byHigh"][k] = []
        for i, y in enumerate(YEARS):
            tl = th = 0.0
            for k in mats:
                kg = arr(mats[k])[i]
                if k == "cat":
                    metals = {el: pgm.get((dt, s, y, el), 0.0) for el in PGM}
                    restkg = max(kg - sum(metals.values()), 0.0)
                    lo = sum(metals[el] * PGM[el][0] for el in PGM) + restkg * CAT_REST[0]
                    hi = sum(metals[el] * PGM[el][1] for el in PGM) + restkg * CAT_REST[1]
                else:
                    lo, hi = kg * F[k][0], kg * F[k][1]
                res["byLow"][k].append(lo)
                res["byHigh"][k].append(hi)
                tl += lo
                th += hi
            for k in res["byLow"]:
                if len(res["byLow"][k]) < i + 1:
                    res["byLow"][k].append(0.0)
                    res["byHigh"][k].append(0.0)
            res["low"].append(tl)
            res["high"].append(th)
        r4 = lambda xs: [float(f"{x:.4g}") for x in xs]
        res = {"low": r4(res["low"]), "high": r4(res["high"]),
               "byLow": {k: r4(v) for k, v in res["byLow"].items() if any(v)},
               "byHigh": {k: r4(v) for k, v in res["byHigh"].items() if any(v)}}
        out["fp"][dt][s] = res

(SITE / "footprint.json").write_text(json.dumps(out, separators=(",", ":")))
print("written", (SITE / "footprint.json").stat().st_size, "bytes")
