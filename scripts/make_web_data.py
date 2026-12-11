"""Make data.json for the explorer page from the summary CSVs."""
import json, sys
import pandas as pd
from pathlib import Path

SRC = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
Y0, Y1 = 1980, 2030          # 2031-2050 are held at the 2030 values in the source
YEARS = list(range(Y0, Y1 + 1))
DT = ["Petrol", "Diesel", "BEV", "HEV", "PHEV", "Others"]
SEG = ["Standard car", "A", "B", "C", "D", "E", "F", "JA", "JB", "JC", "JD", "JE", "JF"]

MAT = [  # key, label, group, match on material levels
    ("mild", "Mild steel", "Steel & iron", dict(materialKeyLevel4="mildSteel")),
    ("hss", "High-strength steel (HSS)", "Steel & iron", dict(materialKeyLevel4="HSS")),
    ("ahss", "Advanced HSS (AHSS)", "Steel & iron", dict(materialKeyLevel4="AHSS")),
    ("uhss", "Ultra HSS (UHSS)", "Steel & iron", dict(materialKeyLevel4="UHSS")),
    ("castiron", "Cast iron", "Steel & iron", dict(materialKeyLevel3="castIron")),
    ("alcast", "Cast aluminium", "Light metals", dict(materialKeyLevel2="castAlAlloys")),
    ("alsheet", "Sheet aluminium (5xxx)", "Light metals", dict(materialKeyLevel2="sheetAlAlloys")),
    ("alext", "Extruded aluminium (6xxx)", "Light metals", dict(materialKeyLevel2="extrudedAlAlloys")),
    ("alforg", "Forged aluminium (2xxx)", "Light metals", dict(materialKeyLevel2="forgedAlAlloys")),
    ("mg", "Magnesium alloys", "Light metals", dict(materialKeyLevel2="MgAndMgAlloys")),
    ("cu", "Copper", "Copper & magnets", dict(materialKeyLevel2="pureCu")),
    ("ndfeb", "NdFeB magnets", "Copper & magnets", dict(materialKeyLevel2="magnetAlloysNdFeB")),
    ("pcb", "Embedded electronics (actuators, controllers, lights)", "Electronics & battery", dict(materialKeyLevel1="PCBelectronics")),
    ("pe", "Power electronics", "Electronics & battery", dict(materialKeyLevel1="powerElectronics")),
    ("cat", "Catalytic converter material", "Electronics & battery", dict(materialKeyLevel1="catalysts")),
    ("batt", "Traction battery", "Electronics & battery", dict(materialKeyLevel1="batteryMaterials")),
    ("rest", "Rest: plastics, glass, fluids…", "Rest", dict(materialKeyLevel0="undefinedMaterials")),
]

def r(x):
    return float(f"{x:.4g}") if x else 0

m = pd.read_csv(SRC / "car_materials.csv", keep_default_na=False)
e = pd.read_csv(SRC / "car_elements.csv", keep_default_na=False)
t = pd.read_csv(SRC / "car_total_mass.csv", keep_default_na=False)
m = m[m.year.between(Y0, Y1)]; e = e[e.year.between(Y0, Y1)]; t = t[t.year.between(Y0, Y1)]

# check every material row is in exactly one category
m["cat"] = ""
for key, _, _, cond in MAT:
    mask = pd.Series(True, index=m.index)
    for c, v in cond.items():
        mask &= m[c] == v
    assert (m.loc[mask, "cat"] == "").all(), key
    m.loc[mask, "cat"] = key
assert (m.cat != "").all(), m[m.cat == ""].head()

ELS = sorted(e.element.unique(), key=lambda s: -e[e.element == s].kg.sum())

def series(df, col, keys):
    p = df.pivot_table(index=["drivetrain", "segment", col], columns="year",
                       values="kg", aggfunc="sum", fill_value=0)
    out = {}
    for d in DT:
        out[d] = {}
        for s in SEG:
            out[d][s] = {}
            for k in keys:
                try:
                    row = p.loc[(d, s, k)]
                    vals = [r(row.get(y, 0)) for y in YEARS]
                except KeyError:
                    vals = [0] * len(YEARS)
                if any(vals):
                    out[d][s][k] = vals
    return out

tot = {}
for d in DT:
    tot[d] = {}
    for s in SEG:
        x = t[(t.drivetrain == d) & (t.segment == s)].set_index("year")
        tot[d][s] = {"kg": [r(x.kg[y]) for y in YEARS],
                     "lo": [r(x.valueLowerLimit[y]) for y in YEARS],
                     "hi": [r(x.valueUpperLimit[y]) for y in YEARS]}

data = {
    "years": YEARS,
    "drivetrains": DT,
    "segments": SEG,
    "materials": [{"key": k, "label": l, "group": g} for k, l, g, _ in MAT],
    "elements": ELS,
    "total": tot,
    "mat": series(m, "cat", [k for k, *_ in MAT]),
    "el": series(e, "element", ELS),
}

# self-check: materials sum to total
for d in DT:
    for s in SEG:
        a = sum(v[-1] for v in data["mat"][d][s].values())
        b = data["total"][d][s]["kg"][-1]
        assert abs(a - b) / b < 0.002, (d, s, a, b)

p = OUT / "data.json"
p.write_text(json.dumps(data, separators=(",", ":")))
print(p, round(p.stat().st_size / 1e6, 2), "MB", "elements:", ELS)
