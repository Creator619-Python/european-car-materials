"""Turn the six FutuRaM whole-car CSVs into small summary files.

Source: Roesslein, Capelli, Remmen, Maisel & Tippner, FutuRaM - Composition -
Consolidated Data - Vehicles, Zenodo v2, doi:10.5281/zenodo.19493413, CC BY 4.0.

Rows in the source come in three kinds (column parameterCode):
  c-p  component mass in the car         (does NOT include battery or "rest")
  m-c  material mass inside a component  (DOES include battery and "rest")
  e-m  element mass inside a material
So the full car mass is the sum of m-c rows, not c-p rows.
"""
import sys
import pandas as pd
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

DRIVETRAINS = ["Petrol", "Diesel", "BEV", "HEV", "PHEV", "Others"]

# Segment labels inferred from the code pattern and the mass order
# (0000 = standard car, 01xx = A-F, 02xx = crossovers JA-JF).
# Still to be confirmed against the FutuRaM Code List (doi:10.5281/zenodo.15681409).
SEG = {"0000": "Standard car", "0101": "A", "0102": "B", "0103": "C",
       "0104": "D", "0105": "E", "0106": "F", "0201": "JA", "0202": "JB",
       "0203": "JC", "0204": "JD", "0205": "JE", "0206": "JF"}

COLS = ["productKeyLevel2", "productionYear", "componentKeyLevel0",
        "componentKeyLevel1", "materialKeyLevel0", "materialKeyLevel1",
        "materialKeyLevel2", "materialKeyLevel3", "materialKeyLevel4",
        "element", "parameterCode", "value", "valueLowerLimit",
        "valueUpperLimit", "unitOfMeasurementValue", "dataQuality"]

totals, materials, elements, components, checks = [], [], [], [], []

for dt in DRIVETRAINS:
    d = pd.read_csv(SRC / f"ELV_1980_2050_{dt}.csv", usecols=COLS, low_memory=False)
    assert (d.unitOfMeasurementValue == "kg/unit").all()
    d["drivetrain"] = dt
    d["segment"] = d.productKeyLevel2.str[-4:].map(SEG)
    assert d.segment.notna().all(), "unknown segment code"
    d["year"] = d.productionYear
    for c in ["componentKeyLevel1", "materialKeyLevel1", "materialKeyLevel2",
              "materialKeyLevel3", "materialKeyLevel4", "element"]:
        d[c] = d[c].fillna("N/A").replace("N/A", "")
    d["componentKeyLevel1"] = d.componentKeyLevel1.replace("", "(general components)")
    k = ["drivetrain", "segment", "year"]

    mc = d[d.parameterCode == "m-c"]
    cp = d[d.parameterCode == "c-p"]
    em = d[d.parameterCode == "e-m"]

    t = mc.groupby(k)[["value", "valueLowerLimit", "valueUpperLimit"]].sum()
    totals.append(t.reset_index())

    materials.append(mc.groupby(k + ["materialKeyLevel0", "materialKeyLevel1",
                                     "materialKeyLevel2", "materialKeyLevel3",
                                     "materialKeyLevel4"])
                     .value.sum().reset_index())
    components.append(mc.groupby(k + ["componentKeyLevel0", "componentKeyLevel1"])
                      .value.sum().reset_index())
    elements.append(em.groupby(k + ["element"]).value.sum().reset_index())

    # Mass-balance check: c-p total + battery + rest vs m-c total
    extra = mc[mc.componentKeyLevel0.isin(["elvRest", "elvEVspecific"]) &
               mc.componentKeyLevel1.isin(["elvRest", "elvEVspecificOther"])]
    chk = pd.DataFrame({
        "cp_total": cp.groupby(k).value.sum(),
        "battery_and_rest": extra.groupby(k).value.sum(),
        "mc_total": mc.groupby(k).value.sum(),
        "em_total": em.groupby(k).value.sum(),
    }).fillna(0)
    checks.append(chk.reset_index())
    print(dt, len(d), "rows")

def save(frames, name):
    df = pd.concat(frames, ignore_index=True)
    df = df.rename(columns={"value": "kg"})
    # keep 6 significant figures, so grams of gold or palladium are not rounded away
    df.to_csv(OUT / name, index=False, float_format="%.6g")
    print(name, len(df), "rows", round((OUT / name).stat().st_size / 1e6, 2), "MB")

save(totals, "car_total_mass.csv")
save(materials, "car_materials.csv")
save(components, "car_components.csv")
save(elements, "car_elements.csv")
save(checks, "check_mass_balance.csv")
