"""Independent check of footprint.json: recompute straight from the raw FutuRaM CSVs
(not from data.json) for every drivetrain and size in selected years."""
import json
import sys
from pathlib import Path

import pandas as pd

SRC, SITE = Path(sys.argv[1]), Path(sys.argv[2])
FP = json.loads((SITE / "footprint.json").read_text())
YEARS = [1990, 2000, 2015, 2024, 2030]

LOW = {"mild": .69, "hss": .69, "ahss": .69, "uhss": .69, "castiron": 1.6, "alcast": .41,
       "alsheet": .67, "alext": .64, "alforg": .67, "mg": 4.94, "cu": 3.965, "ndfeb": 3.25,
       "pcb": 5, "pe": 10, "batt": 8.5, "rest": 1.5}
HIGH = {"mild": 2.34, "hss": 2.34, "ahss": 2.34, "uhss": 2.34, "castiron": 3.0, "alcast": 10.1,
        "alsheet": 10.51, "alext": 10.48, "alforg": 10.51, "mg": 28, "cu": 3.965, "ndfeb": 19,
        "pcb": 15, "pe": 30, "batt": 18, "rest": 3.0}
PG = {"Pt": (477, 36828), "Pd": (497, 28094), "Rh": (497, 38027)}
SEG = {"0000": "Standard car", "0101": "A", "0102": "B", "0103": "C", "0104": "D", "0105": "E",
       "0106": "F", "0201": "JA", "0202": "JB", "0203": "JC", "0204": "JD", "0205": "JE", "0206": "JF"}


def key(r):
    l0, l1, l2, l3, l4 = (str(r[c]) for c in ["materialKeyLevel0", "materialKeyLevel1",
                                              "materialKeyLevel2", "materialKeyLevel3", "materialKeyLevel4"])
    if l4 == "mildSteel": return "mild"
    if l4 in ("HSS", "AHSS", "UHSS"): return l4.lower()
    if l3 == "castIron": return "castiron"
    al = {"castAlAlloys": "alcast", "sheetAlAlloys": "alsheet", "extrudedAlAlloys": "alext",
          "forgedAlAlloys": "alforg", "MgAndMgAlloys": "mg", "pureCu": "cu", "magnetAlloysNdFeB": "ndfeb"}
    if l2 in al: return al[l2]
    one = {"PCBelectronics": "pcb", "powerElectronics": "pe", "catalysts": "cat", "batteryMaterials": "batt"}
    if l1 in one: return one[l1]
    if l0 == "undefinedMaterials": return "rest"
    raise ValueError((l0, l1, l2, l3, l4))


worst = 0
n = 0
for dt in FP["fp"]:
    d = pd.read_csv(SRC / f"ELV_1980_2050_{dt}.csv", low_memory=False)
    d = d[d.productionYear.isin(YEARS)]
    d["seg"] = d.productKeyLevel2.str[-4:].map(SEG)
    mc = d[d.parameterCode == "m-c"].copy()
    mc["k"] = mc.apply(key, axis=1)
    cat = d[(d.parameterCode == "e-m") & (d.materialKeyLevel1 == "catalysts")]
    for (s, y), g in mc.groupby(["seg", "productionYear"]):
        kg = g.groupby("k").value.sum()
        if kg.sum() == 0:
            continue  # electrified cars before 2000 have no data
        lo = sum(v * LOW[k] for k, v in kg.items() if k != "cat")
        hi = sum(v * HIGH[k] for k, v in kg.items() if k != "cat")
        c = cat[(cat.seg == s) & (cat.productionYear == y)].groupby("element").value.sum()
        metals = sum(c.get(el, 0) for el in PG)
        rest = max(kg.get("cat", 0) - metals, 0)
        lo += sum(c.get(el, 0) * PG[el][0] for el in PG) + rest * 3
        hi += sum(c.get(el, 0) * PG[el][1] for el in PG) + rest * 3
        i = FP["years"].index(int(y))
        r = FP["fp"][dt][s]
        for a, b in ((lo, r["low"][i]), (hi, r["high"][i])):
            err = abs(a - b) / a
            worst = max(worst, err)
            n += 1
print(f"{n} values compared, largest difference {worst*100:.3f}%")
assert worst < 0.005
