#!/usr/bin/env bash
# Rebuilds every deliverable from source. Requires python3 (openpyxl, markdown) and Node + Playwright/Chromium.
set -euo pipefail
cd "$(dirname "$0")"; T=$(mktemp -d)
python3 calc/design_calcs.py > calc/design_calcs_output.txt
(cd src && python3 sld.py ../drawings/TIL-PILOT-EL-SLD-001_R00.svg && python3 csd.py ../drawings/TIL-PILOT-EL-CSD-002_R00.svg)
for n in SLD-001 CSD-002; do node src/render.cjs drawings/TIL-PILOT-EL-$n\_R00.svg drawings/TIL-PILOT-EL-$n\_R00.pdf drawings/TIL-PILOT-EL-$n\_R00.png 2.5; done
python3 src/registers.py registers/TIL-PILOT-EL-REG-001_R00.xlsx "$T/reg.json"
python3 src/build_report.py src/DBR-001_template.md "$T/reg.json" docs/TIL-PILOT-EL-DBR-001_R00.md "$T/dbr.html"
node src/html2pdf.cjs "$T/dbr.html" docs/TIL-PILOT-EL-DBR-001_R00.pdf
echo "All deliverables rebuilt."
