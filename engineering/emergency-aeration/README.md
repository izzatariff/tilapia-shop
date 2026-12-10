# Dedicated DC Automatic Emergency Aeration Backup System (Solar-Ready)
**Tilapia Aquaculture Pilot Project, Kemaman, Terengganu. Rev 00, PRELIMINARY, FOR ENGINEERING REVIEW (not for construction).**

| # | Deliverable | File |
|---|---|---|
| 1 | Single line diagram, A3 landscape PDF | `drawings/TIL-PILOT-EL-SLD-001_R00.pdf` |
| 2 | High-resolution PNG preview | `drawings/TIL-PILOT-EL-SLD-001_R00.png` (+ `CSD-002` PNG) |
| 3 | Editable vector source (SVG; opens in Inkscape, Illustrator, draw.io import) | `drawings/*.svg`, generator `src/sld.py`, `src/csd.py` |
| 4 | Control schematic (relay logic & fail-safe) | `drawings/TIL-PILOT-EL-CSD-002_R00.pdf` |
| 5 | Equipment tag register | `registers/TIL-PILOT-EL-REG-001_R00.xlsx`, sheet *Tag Register*; DBR §13.1 |
| 6 | Preliminary BOM with quantities | sheet *BOM & CAPEX*; DBR §13.2 |
| 7 | Electrical load schedule | sheet *Load Schedule*; DBR §6.1 |
| 8 | Design calculations | `docs/TIL-PILOT-EL-DBR-001_R00.pdf` §6–8; `calc/design_calcs.py` + output |
| 9 | Cause & effect matrix | sheet *Cause & Effect*; DBR §13.3 |
| 10 | Testing & commissioning checklist | sheet *T&C Checklist*; DBR §13.4 |
| 11 | Technical risk register & outstanding verification list | sheets *Risk Register*, *Outstanding Info*; DBR §10, §13.5–13.6 |
| 12 | Estimated CAPEX (indicative RM ranges) | sheet *BOM & CAPEX* (live formulas); DBR §13.2 |

Rebuild everything: `./build.sh`. Edit the data in `src/registers.py` and the calculation inputs in `calc/design_calcs.py`; drawings are generated from `src/sld.py` / `src/csd.py`.
