# What's inside a European car

An open explorer of the material make-up of an average European passenger car
(EU27+4), 1980–2030: steel grades, aluminium types, magnesium, copper, magnets,
electronics, catalytic converter, traction battery and the elements inside them,
plus a first carbon footprint estimate (LCA step 1) for producing those materials.

Six drivetrains (petrol, diesel, BEV, HEV, PHEV, others) and 13 sizes
(standard car, A–F and crossovers JA–JF).

**Live page:** https://creator619-python.github.io/european-car-materials/

## Source and licence

Data: Roesslein M., Capelli M., Remmen K., Maisel F., Tippner M. (2026).
*FutuRaM – Composition – Consolidated Data – Vehicles*, v2. Zenodo.
https://doi.org/10.5281/zenodo.19493413 — licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Paper: Rösslein et al. (2026). Material Shifts and Trends: A Comprehensive
Dataset of European Car Fleet Composition, 1980–2050. *Scientific Data* 13:1554.
https://doi.org/10.1038/s41597-026-07898-6

**Changes made:** the six whole-car CSV files were summarised into material
groups and elements per drivetrain, size and year, and rounded to 4 significant
figures. This project is not made or endorsed by the dataset authors.

Code (index.html, scripts/) is MIT licensed. The data stays CC BY 4.0.

## Read before quoting a number

See [notes/DATA_NOTES.md](notes/DATA_NOTES.md). Most important:

- Values are segment averages with about ±20% uncertainty.
- Hybrid (HEV) and plug-in hybrid (PHEV) battery masses in the source look far
  larger than the source's own battery file implies, so HEV/PHEV totals are
  probably overstated.

## Carbon footprint

Cradle-to-gate footprint of the materials only, with low (recycled route) and high (primary material) emission factors. Factor sources and assumptions are listed on the page and in notes/DATA_NOTES.md. Emission factors come from published sources cited there; three factors are the author's assumptions and are marked.

## Files

- `index.html` – the explorer (works offline with `data.json` beside it)
- `data.json` – summarised data used by the page
- `footprint.json` – material carbon footprint (low and high estimates) per drivetrain, size and year
- `scripts/` – Python scripts that build the summaries and check every value
  against the raw files

Built by Gokul Krishna T B with AI assistance (Claude).
