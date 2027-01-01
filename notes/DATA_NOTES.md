# FutuRaM European car composition: summary files

Small summary files made from the six whole-car CSV files (about 1.1 GB) of:

> Roesslein M., Capelli M., Remmen K., Maisel F. & Tippner M. (2026).
> *FutuRaM – Composition – Consolidated Data – Vehicles*, version v2 (10 April 2026).
> Zenodo. https://doi.org/10.5281/zenodo.19493413 — licence CC BY 4.0.
>
> Paper: Rösslein et al. (2026), *Material Shifts and Trends: A Comprehensive Dataset of
> European Car Fleet Composition, 1980–2050*, Scientific Data 13:1554.
> https://doi.org/10.1038/s41597-026-07898-6

These files are a reshaped copy of that data: rows were summed. No new values were added.
All masses are kg per car.

## Files

| File | What it holds |
|---|---|
| `car_total_mass.csv` | Total mass of one car, by drivetrain, segment and year, with the summed lower and upper limits |
| `car_materials.csv` | Mass of each material (steel grades, aluminium alloys, copper, magnesium, battery, rest…) |
| `car_components.csv` | Mass of each component group (general components, electronics, motor, battery, rest…) |
| `car_elements.csv` | Mass of each chemical element (Fe, Al, Cu, Nd, Dy, Co, Au, Pd…) |
| `check_mass_balance.csv` | Checks that the totals add up |
| `make_summaries.py` | The script that made these files from the original CSVs |

Region: EU27+4, as given in the dataset.

Columns: `drivetrain` (Petrol, Diesel, BEV, HEV, PHEV, Others), `segment`, `year` (1980–2050), `kg`.

## Segment labels (to confirm)

The data uses codes. The labels below come from the code pattern and from the car masses rising in
the expected order (A smallest, F largest). They still need to be checked against the
FutuRaM Code List (https://doi.org/10.5281/zenodo.15681409) before publishing.

| Code ending | Label |
|---|---|
| 0000 | Standard car (weighted average) |
| 0101–0106 | A, B, C, D, E, F |
| 0201–0206 | JA, JB, JC, JD, JE, JF (crossovers) |

## Things to know before using the data

1. **Full car mass = the material rows (m-c), not the component rows (c-p).** The component rows
   leave out the traction battery and the "rest" (plastics, glass, fluids). For a 2024 standard BEV,
   component rows sum to about 1,453 kg, but the full car is about 2,087 kg.
2. **Small gap for electrified cars.** For BEV, HEV, PHEV and Others, the material total is 0.7–1.8%
   lower than component total + battery + rest. For petrol and diesel the gap is zero. This is
   within the dataset's ±20% uncertainty, but worth asking the authors about.
3. **Petrol and diesel cars are the same** in this dataset except the catalytic converter
   (its mass and its Pt, Pd, Rh, Ce, La). Don't present a petrol-vs-diesel material comparison as a finding.
4. **Values exist for electric cars from 1980**, but the paper says electrified cars are covered from
   their market introduction around 2000. Use 2000 onwards for BEV, HEV and PHEV.
5. **2030–2050 values are held constant** by design. They are assumptions, not forecasts.
6. **Uncertainty is about ±20%** (data quality level 2). The lower/upper limits in
   `car_total_mass.csv` are summed across rows, so they are a wide, cautious range.
7. **Odd material label:** mild steel is filed under `toolSteel` (level 3), while HSS, AHSS and UHSS
   sit under `lowCarbonSteel`. Use level 4 (mildSteel, HSS, AHSS, UHSS) for steel grades.
8. Element totals are smaller than material totals because the battery and "rest" have no element
   breakdown in these files. Battery elements are in the separate `BATT_consolidated_composition.xlsx`.
9. **Battery mass is constant over time** and shared across sizes: BEV A–B 324 kg, C–D 378 kg, E 452 kg,
   F 534 kg; every HEV 230 kg; PHEV A–B 230 kg, C–F 324 kg.
   **Hybrid batteries look far too heavy:** the dataset's own battery file gives about 12 kg of battery
   (cells plus pack) for a 1 kWh HEV and about 100 kg for a 20 kWh PHEV. HEV/PHEV totals are probably overstated.
10. **Copper in petrol and diesel cars looks low** (about 3.6 kg, C-size): most wiring seems to sit in "rest".
11. **Magnesium** is zero for A–C and JA–JC and very high for F/JF (about 210–250 kg in 2024).
12. Mass dips slightly in the early 1980s, around 2009 (smaller sizes) and 2016–2020, from the smoothed source trends.
13. Summary values are saved with 6 significant figures so trace metals (grams of Au, Pd, Rh) keep their precision.

14. **Weight growth vs the paper:** the paper (Fig. 12) reports real cars gaining about 11–14 kg/yr
    from 1990 to 2024 (except size A). In this dataset, petrol D, E and F gain about 16, 20 and 23 kg/yr
    (JD–JF 18–26 kg/yr), mostly because their 1990 values are lower.
15. **Magnesium:** the paper says it is used selectively in E and F; the data also has about 30 kg in D/JD.
16. **Size labels** A–F follow the paper's Table 2 (A mini, B small, C compact, D mid-size, E executive,
    F luxury); JA–JF are the matching crossovers. The code-to-letter mapping is inferred from the order
    of masses, which matches the paper's Fig. 12.
17. **Cast iron in electric cars looks too high:** a 2025 C-size BEV has about 173 kg, almost the same as the petrol car (177 kg), although it has no engine block. Some cast iron (for example brake discs) is expected. To confirm with the authors. Until then, run BEV results both as published and without cast iron; removing all of it is the largest possible correction (about 0.28-0.52 t CO2e).

## Carbon footprint of the materials (LCA step 1)

`footprint.json` (built by `scripts/make_footprint.py`, checked by `scripts/check_footprint.py`)
gives a cradle-to-gate greenhouse gas estimate for producing the materials in each car:
kg of material x kg CO2e per kg. Each material has a **low** factor (recycled or
low-carbon route) and a **high** factor (all-new, primary material). Real cars sit in between.

Not included: making parts from the materials (except aluminium rolling and extrusion),
assembly, transport, driving, end of life.

| Material | Low | High | Source |
|---|---|---|---|
| Steel grades (crude steel) | 0.76 | 2.65 | worldsteel Sustainability Indicators 2026, 2025 data, all greenhouse gases (scrap-EAF vs BF-BOF) |
| Cast iron | 1.6 | 3.0 | Zhu, Keoleian & Cooper 2022 (US ductile iron) |
| Cast aluminium | 0.41 | 10.1 | European Aluminium EPR 2024 (refined recycled ingot vs primary used in Europe) |
| Sheet aluminium | 0.67 | 10.51 | as above + rolling 0.41 |
| Extruded aluminium | 0.64 | 10.48 | as above + extrusion 0.38 |
| Forged aluminium | 0.67 | 10.51 | forging assumed equal to rolling |
| Magnesium | 4.94 | 28 | recycled AM50A vs Pidgeon average (Processes 14(1):44, MDPI) |
| Copper | 3.965 | 3.965 | ICA Copper Environmental Profile 2023 (global cathode) |
| NdFeB magnets | 3.25 | 19 | Sprecher et al. 2014 |
| Embedded electronics | 5 | 15 | **assumption** |
| Power electronics | 10 | 30 | **assumption** |
| Traction battery | 8.5 | 18 | IVL 2019 (61-106 kg CO2e/kWh) x 0.14-0.17 kWh/kg from the dataset's battery file |
| Rest (plastics, glass, fluids...) | 1.5 | 3.0 | **assumption** (polypropylene alone is 1.4-2.4) |
| Catalytic converter | Pt/Pd/Rh 477/497/497 | 36,828/28,094/38,027 | IPA LCA 2022 data; rest of catalyst material 3.0 (assumption) |

Results to keep in mind:
- The three assumed factors (embedded electronics, power electronics, rest) make up 11-33% of the high estimate and 15-40% of the low estimate in 2024, so they matter. Replacing them with database values is the next improvement.
- Hybrid (HEV, PHEV) battery footprints are probably too high, because the battery masses look too high.
- Magnesium dominates the high estimate for F and JF sizes, driven by uncertain magnesium masses.
- The 8 g or so of platinum-group metals in a petrol car's catalyst add up to about 0.26 t CO2e if newly mined.
