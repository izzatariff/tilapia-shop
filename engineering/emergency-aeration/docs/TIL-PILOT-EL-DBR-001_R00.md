# TIL-PILOT-EL-DBR-001 Rev 00: Design Basis, Calculations & Independent Engineering Audit

| Item | Detail |
|---|---|
| Project | Tilapia Aquaculture Pilot Project, Kemaman, Terengganu, Malaysia |
| System | Dedicated DC Automatic Emergency Aeration Backup System (Solar-Ready) |
| Status | **PRELIMINARY, FOR ENGINEERING REVIEW. NOT FOR CONSTRUCTION.** |
| Date / Rev | 2026-12-10 / 00 |
| Prepared / Checked / Approved (ST-registered competent person) | TBD / TBD / TBD |

Read with: TIL-PILOT-EL-SLD-001 (single line diagram), TIL-PILOT-EL-CSD-002 (control schematic), TIL-PILOT-EL-REG-001 (registers workbook), `calc/design_calcs.py` (reproducible calculations).

---

## 0. Executive summary (bottom line)

1. **The preliminary single 12.8 V 100 Ah battery does not reliably meet the 12-hour minimum.** Retail listings give the Hailea ACO-006D as **35 W** and also as **55 W**. With the 55 W rating, plus DC-DC losses and the critical monitoring load, the battery-side load is about 73 W. At end of life that gives **10.7 h**, which fails the minimum. At 35 W (about 50 W battery side) it gives 15.6 h, which passes 12 h but misses the 24 h target.
2. **Recommended configuration:** **2 × 12.8 V 100 Ah LiFePO4 in parallel** (2,560 Wh). Each battery has its own BMS and terminal fuse. This gives **31 h (35 W pump) / 21 h (55 W pump)** at end of life. It also removes the "one BMS trip = no aeration" single point of failure. The charger is upgraded to **Blue Smart IP22 12/30**, which recharges in about 5 h.
3. **The emergency aerator must not be accepted as specified.** Its power rating is in conflict. One seller of Hailea 12 V DC piston pumps states they are for backup use only and *not rated for continuous usage*. Also, a single 85 L/min unit can sustain only about **20–130 kg of tilapia** (indicative oxygen balance, §6.13). That may be below the tank's biomass. Provision for P-002B is shown.
4. **The control is fail-safe "de-energise to run".** Relay K2 must be energised to hold the emergency aerator in standby. Loss of TNB, primary circuit trip, low or high air pressure, low DO, DO sensor fault, PLC failure, control fuse failure, or the selector not in AUTO all start the emergency aerator. Return to standby needs *verified* primary aeration (air pressure for 300 s and DO ≥ 5 mg/L for 600 s).
5. **No DC motor current passes through relay contacts.** The aerator is switched electronically by the Victron Smart BatteryProtect remote input (BP-001). This removes the contact-welding and DC-arcing risk of the proposed RLY-002 contactor. BP-001 is also the low-voltage disconnect. The BMS is never bypassed.
6. **A regulated DC-DC converter (Orion-Tr 12/12-18 isolated) is recommended.** The battery's operating voltage (10.0–14.6 V) is outside what a nominal 12 V motor pump is normally specified for. The converter holds the pump at a constant 12.5 V (TBC), at a cost of about 13 % energy loss and one extra component.
7. **PV is compatible with one panel only.** Two Tiger Neo 580 W modules in series give Voc,max ≈ 106.6 V, which exceeds the MPPT 100/50 limit of 100 V. Combined charging is limited to 50 A (charger 30 A + MPPT 20 A), subject to the Sunpal BMS rating.
8. **Indicative CAPEX (RM, not quotations):** Phase 1 emergency system **RM 24,100–50,700** (incl. 15 % contingency). Future solar **RM 3,500–6,600**. The largest uncertainty is the industrial optical DO sensor (RM 3.5k–9k).

---

## 1. Information classification

| Class | Meaning | Examples |
|---|---|---|
| **VERIFIED** | Cross-checked against a manufacturer publication found during this review (refs §11) | MPPT 100/50: 100 V Voc, 60 A Isc, 700 W @12 V, 1400 W @24 V; Smart BatteryProtect 65 A: 65 A continuous / 250 A 30 s, remote H/L logic; IP22 Li-ion 14.2 V absorption / 13.5 V; Orion-Tr 12/12-18: 8–17 V input, 10–15 V output; Tiger Neo family: Voc coefficient −0.25 %/°C |
| **CLIENT** | Given in the brief | 1,280 Wh, 80 % SOH, 80 % DoD, 95 % efficiency, 12 h / 24 h, DO 5 / 4 mg/L |
| **ASSUMED** | Engineering assumption to be confirmed | DC-DC η 0.87; control loads; battery internal resistance 8 mΩ; aerator delivers 60 % of free-air flow at depth; SOTE 1.5–4 %; min cell temp 15 °C |
| **CONFLICT / TBV** | Data found but inconsistent or unofficial | ACO-006D 35 W vs 55 W; continuous-duty rating; PV module exact Voc/Isc |
| **TBD** | Missing input; result indicative only | Tank volume/depth/biomass, P-001 rating, Sunpal BMS limits, TNB earthing/PSCC, flood level |

---

## 2. Design basis

| Parameter | Value | Class |
|---|---|---|
| Supply | TNB 230 V 1P+N 50 Hz, TT earthing assumed | CLIENT / TBC |
| Minimum backup | 12 h; target 24 h | CLIENT |
| Usable energy factor | 0.80 SOH × 0.80 DoD × 0.95 η = **0.608** | CLIENT |
| Emergency load target | ≤ 50 W (brief); **design check at 50 W and 73 W** | CLIENT / derived |
| Solar during worst-case blackout | 0 | CLIENT |
| Ambient | 24–35 °C, RH up to ~95 %, NE monsoon Nov–Mar, flood-prone | ASSUMED (site data TBD) |
| DC system | 12.8 V nominal LiFePO4, operating 10.0–14.6 V | VERIFIED class / TBV values |

---

## 3. Changes to the preliminary equipment selection

| Tag | Brief | This design | Reason |
|---|---|---|---|
| BAT-001 | 1 × 12.8 V 100 Ah | **2 × 12.8 V 100 Ah parallel**, each fused | 12 h fails at 55 W case; BMS redundancy |
| CH-001 | IP22 12/20 | **IP22 12/30** | Recharge 200 Ah bank in ~5 h (12/20 ≈ 7 h) |
| RLY-002 | DC motor-rated relay/contactor in power path | **K2 signal relay driving BP-001 remote input** | No arcing/welding contacts in the DC motor circuit; de-energise-to-run |
| BP-001 | LVD only | **LVD + electronic run switch** for aerator; **BP-002 added** for load shed | One device does two jobs; non-critical loads shed first |
| BM-001 | SmartShunt IP65 | **BMV-712 Smart** | Needs a relay output (low SOC) and a local display; SmartShunt has no relay |
| RLY-001 | One AC-fail relay | **K1A** (primary circuit live) + **K1B** (TNB present) | Detects primary breaker trip/isolation as well as TNB loss, and tells them apart |
| DC-DC | Not specified | **Orion-Tr 12/12-18 isolated** | Constant pump voltage across 10–14.6 V (see §7) |
| FS-001 | Airflow *or* pressure | **Pressure low + high trips**, plus **FS-002** on emergency line | Low P = hose burst/aerator stop; **high P = blocked diffuser** (a low switch alone misses it); FS-002 proves emergency air |
| P-002 | ACO-006D | **Under review**; P-002B provision; critical spare | Rating conflict, duty rating, O₂ capacity |
| New | – | PLC-001 smart relay, HS-001 AUTO/TEST/HAND (no OFF), Q-DC2 with aux, NRVs, SPDs, RCCB S-type, enclosures CP-001/BC-001 | Requirements 2, 3, 9, 10 of brief |

---

## 4. System description

See SLD-001. **Zone 1 (AC):** TNB → Q-001 → RCCB-001 (100 mA S) → DB-001 → RCBOs 30 mA: Q1 primary aerator, Q2 charger, Q3 control/TNB monitor, Q4 spare. SPD-001 Type 2. TT earth electrode at the MET.
**Zone 3 (DC):** BAT-001A/B → F01A/B (at + terminal) → Q-DC1 → +BUS. Negative returns go via the BM-001 shunt to −BUS. Branches: F11 charger, F12 MPPT (future), F13 → BP-001 → DCDC-001 → F22 → Q-DC2 → P-002A, F14 critical control (not shed), F15 → BP-002 non-critical, F16 spare. Charger and MPPT connect on the battery side, because BatteryProtect is unidirectional.
**Zone 2 (future, dashed):** PV-001 (1S1P) → Q-PV1 → SPD-PV1 → MPPT-001 → F12 → +BUS.
**Zone 4:** PLC-001, K2/K3/K4, HS-001, FS-001/002, DO-001, ALM-001 (4G SMS), ALM-002, BM-001 display.

---

## 5. Control philosophy (summary; full logic in CSD-002)

| Scenario | Response |
|---|---|
| Normal | P-001 runs; K2 energised (Q1 = verified); BP-001 OFF; charger floats battery; H1 on |
| TNB failure | K1A and K1B drop → K2 drops (hardwired, no PLC needed) → BP-001 ON → P-002A runs; H4, beacon, SMS (DI1, DI2 direct from relays) |
| Primary aerator failure with TNB on | FS-001L (hardwired in K2 chain) or FS-001H (via PLC) → RUN + SMS |
| Low DO | DO < 4.0 mg/L or sensor fault → RUN + alarm; reset requires DO ≥ 5.0 mg/L for 10 min (1.0 mg/L hysteresis) |
| TNB restored | Restart P-001. Emergency stays ON until TNB stable 120 s **and** primary air pressure normal 300 s **and** DO ≥ 5.0 mg/L 600 s. Charger recharges automatically |
| Low battery | SOC ≤ 40 %: SMS + shed BP-002 loads. P-002A continues to BP-001 LVD (set above BMS UVP). BMS is the final protection, never bypassed. GSM's own battery sends a final alarm |
| Solar (future) | MPPT charges and carries the daytime load; same charge profile; combined limit 50 A |
| Testing | HS-001 TEST/HAND force RUN; weekly automatic 5-min exercise with FS-002 proof; fail-to-start and unexpected-run alarms |

**DO thresholds (literature check).** FAO reports tilapia *surviving* 0.1–0.5 mg/L. A 2021 *Scientific Reports* study found a critical O₂ level of about 1.9 mg/L. Feed intake falls sharply at low saturation (FAO, 28 °C). The 5 mg/L target and 4 mg/L emergency start are therefore **conservative and appropriate for a welfare-first backup system**. They stay TBC with the aquaculture lead (OI-12), because the start point governs battery use during non-outage events.

---

## 6. Calculations

All values are reproduced by `calc/design_calcs.py` (output in `calc/design_calcs_output.txt`).

### 6.1 Emergency load schedule

| Tag | Description | Supply | Normal W | Emerg. W (35 W) | Emerg. W (55 W) |
|---|---|---|---|---|---|
| P-001 | Primary AC aerator | 230 V AC (Q1) | TBD | 0 | 0 |
| CH-001 | Battery charger (input, max) | 230 V AC (Q2) | ~470 (bulk) / ~20 (float) | 0 | 0 |
| K1A, K1B | AC monitoring relay coils | 230 V AC | ~2 | 0 | 0 |
| P-002A via DCDC-001 | Emergency DC aerator incl. converter loss (eta 0.87) | 12 V DC BP-001 | 0 | 40.2 | 63.2 |
| PLC-001 | Smart relay + expansion | 12 V DC F31 | 2.0 | 2.0 | 2.0 |
| DO-001 | DO sensor + controller | 12 V DC F32 | 3.0 | 3.0 | 3.0 |
| ALM-001 | 4G GSM alarm (average) | 12 V DC F33 | 2.5 | 2.5 | 2.5 |
| K2 | Permissive relay coil | 12 V DC F34 | 0.5 | 0 | 0 |
| K3 | Air proven relay coil | 12 V DC F34 | 0 | 0.5 | 0.5 |
| H1-H5 | Indicators (H1+H5 normal; H2+H4 emergency) | 12 V DC F35 | 1.0 | 1.0 | 1.0 |
| ALM-002 | Beacon/sounder (time-limited, averaged) | 12 V DC F36 | 0 | 0.5 | 0.5 |
| BP/BM | BatteryProtect x2 + BMV self-consumption | 12 V DC | 0.1 | 0.1 | 0.1 |
| RTR-001 | 4G router (non-critical, shed at SOC 40 %) | 12 V DC BP-002 | 5.0 | 5.0 | 5.0 |


**Critical battery-side load: 49.8 W (35 W pump case) / 72.8 W (55 W pump case)**, plus 5 W non-critical until shed. K2 is de-energised during an emergency, which saves its coil load. This is a side benefit of the fail-safe design.

### 6.2 Usable energy
E_usable = E_nom × 0.8 × 0.8 × 0.95: **100 Ah → 778 Wh; 200 Ah (2 × 100 Ah or 24 V 100 Ah) → 1,557 Wh; 300 Ah → 2,335 Wh.**

### 6.3 Backup duration (EOL, h)

| Battery-side load | 1 × 100 Ah | 2 × 100 Ah | 3 × 100 Ah |
|---|---|---|---|
| 35 W | 22.2 | 44.5 | 66.7 |
| 40 W | 19.5 | 38.9 | 58.4 |
| 50 W | 15.6 | 31.1 | 46.7 |
| 60 W | 13.0 | 25.9 | 38.9 |
| 73 W (55 W pump) | **10.7 ✗** | 21.3 | 32.0 |
| 80 W | **9.7 ✗** | 19.5 | 29.2 |

### 6.4 Minimum capacity (design margin 1.25)
E = P × t × 1.25 / 0.608 → 50 W: **1,234 Wh (12 h)**, **2,467 Wh (24 h)**. 75 W: **1,850 Wh (12 h)**, **3,701 Wh (24 h)**.
A single 1,280 Wh battery meets only the 50 W / 12 h case, with 4 % margin. **2,560 Wh meets 12 h in both cases and 24 h in the 50 W case.**

### 6.5 Recharge duration
EOL bank, 80 % DoD removed. Assumed: 98 % coulombic efficiency, 1 A standing load, 90 % in bulk, 1 h taper.
100 Ah: 20 A ≈ 4.1 h, 30 A ≈ 3.0 h. **200 Ah: 20 A ≈ 7.2 h, 30 A ≈ 5.1 h.**
Repeated blackout (2 × 100 Ah, 75 W): after 2 / 4 / 6 h of recharge, the second outage lasts about **9.5 / 19 / 21 h**.

### 6.6–6.7 Cable sizing method and voltage drop
Method per MS IEC 60364-5-52: (1) design current I_b; (2) protective device I_n ≥ I_b; (3) conductor I_z (derated for 45 °C in-enclosure ambient, grouping, installation method) ≥ I_n; (4) voltage drop ΔV = 2·L·I·ρ/A with ρ₇₀ = 0.0225 Ω·mm²/m; (5) short-circuit withstand, k²S² ≥ I²t of the fuse; (6) DC voltage-drop targets: mains ≤ 1.5 %, branches ≤ 3 % (Annex G of IEC 60364-5-52 is informative guidance for AC; DC limits here are a design choice).

| Circuit | I (A) | L (m) | mm² | ΔV (V) | % |
|---|---|---|---|---|---|
| Battery → F01 → Q-DC1 → +BUS | 80 | 1.5 | 35 | 0.154 | 1.21 |
| CH-001 → F11 → +BUS | 30 | 1.5 | 10 | 0.202 | 1.49 |
| MPPT-001 → F12 (future, 50 A check) | 50 | 1.0 | 16 | 0.141 | 1.03 |
| +BUS → F13 → BP-001 → DCDC-001 | 30 | 1.0 | 10 | 0.135 | 1.12 |
| DCDC-001 → P-002A | 4.4 | 10 | **6** | 0.330 | 2.64 (4 mm² = 3.96 ✗) |
| PV-001 → MPPT-001 (Imp) | 13.5 | 10 | 6 | 1.012 | 2.41 |
| Control F14 | 6 | 1.0 | 2.5 | 0.108 | 0.90 |

AC circuits: 2.5 mm² Cu for Q1/Q2/Q4 and 1.5 mm² for Q3 (TBC once P-001 FLC and route lengths are known). Incoming cable TBD to the TNB service rating.

### 6.8 Protection coordination
I_b ≤ I_n ≤ I_z is satisfied for all DC branches: F01 100 A/35 mm², F11 40 A/10 mm², F12 60 A/16 mm², F13 40 A/10 mm², F14/F15 10 A/2.5 mm², F22 10 A/6 mm².
**Prospective battery short-circuit current:** with an assumed 8 mΩ it is ≈ 1.7 kA per battery, or ≈ 3.4 kA on the paralleled bus (TBD, obtain from Sunpal). F01A/B must be battery-terminal fuses (MRBF or Class T) with a breaking capacity well above this, mounted ≤ 150 mm from the + terminal. Downstream MIDI/MEGA fuses must have a DC breaking capacity ≥ the bus fault current, or be backed up by F01 (verify).
Selectivity: branch fuses ≤ 40 % of F01 (40 A vs 100 A), so they clear first for branch faults. AC: 30 mA RCBOs downstream of a 100 mA S-type RCCB are time- and current-selective. RCBO curves TBD to P-001 starting current.

### 6.9 DC switching device ratings
P-002A run current is about 4.4 A (55 W at 12.5 V). Motor start is assumed at 5–8 × run (22–35 A, < 0.5 s), which the Orion-Tr current-limits to about 18 A. **Confirm that the pump starts reliably at that current limit (bench test).** BP-001 rating: 65 A continuous / 250 A for 30 s, more than 6 × the input current. K2 switches only the BP remote signal, so a 2 A gold-flash relay is adequate. If a contactor is used instead (not recommended), it must be DC-rated (DC-3/DC-5 category per IEC 60947-4-1) at ≥ 14.6 V for ≥ 8 × run current making capacity.

### 6.10 Combined charge current
CH-001 30 A + MPPT up to 41 A (580 W / 14.2 V) = 71 A unrestricted. **Configured limit: 30 + 20 = 50 A.** That is 0.25 C on the healthy 200 Ah bank and 0.5 C on a single battery if the other BMS has opened. Each battery cable and fuse is sized for the full 71–80 A. **Confirm with the Sunpal BMS charge rating (OI-04).** Use VE.Smart networking (BMV-712 ↔ MPPT ↔ IP22, TBC) for shared voltage and temperature sensing.

### 6.11 PV compatibility (MPPT 100/50, verified limits)
Voc,max = n × 52.0 × [1 − 0.0025 × (15 − 25)] → **1S: 53.3 V OK; 2S: 106.6 V > 100 V NOT PERMITTED.** Isc × 1.25 = 17.8 A (1P) / 35.5 A (2P), both < 60 A. Vmp at 70 °C ≈ 37 V > V_bat + 5 V, so the controller starts. Nominal PV at 12 V is 700 W, so one 580 W module is OK. A second module needs 2P (or a 24 V system, 1,400 W). With a 20 A charge limit, the module is under-utilised on 12 V. This is accepted for the pilot and is another argument for 24 V at expansion. A single string needs no string fuse (IEC 62548 condition), but confirm the module's maximum series-fuse rating. Q-PV1 must be DC-PV2 rated ≥ Voc,max.

### 6.12 Thermal and enclosure
Heat losses at full charge: charger ≈ 32 W, DC-DC ≈ 8 W, MPPT ≈ 9 W, other ≈ 4 W, **total ≈ 53 W**. In a sealed 600 × 800 × 300 enclosure (k ≈ 4.5 W/m²K) that gives ΔT ≈ 9 K, or about 44 °C internal at 35 °C ambient before solar gain. **Therefore:** BC-001 (battery and charger) is a **shaded, louvred IP54 cabinet** with insect mesh and a rain hood. CP-001 (control) is **IP66** with a breather or anti-condensation heater. The IP22 charger must never be exposed to rain. Verify per IEC TR 60890 / IEC 61439-1 temperature-rise verification. Batteries go on the lower shelf, away from charger heat, **above the recorded flood level + 300 mm (TBD)**.

### 6.13 Aeration adequacy (oxygen balance; INDICATIVE)
Air delivered ≈ 85 L/min × 0.60 (assumed at about 0.8–1.0 m submergence) ≈ 3.1 m³/h, which carries ≈ 855 g O₂/h. Field transfer factor at 29 °C and 4 mg/L operating DO (α 0.9, θ 1.024) ≈ 0.45.

| SOTE | OTR (g O₂/h) | Biomass at 120 / 200 / 300 mg O₂/kg/h |
|---|---|---|
| 1.5 % | 5.8 | 48 / 29 / 19 kg |
| 2.5 % | 9.7 | 81 / 48 / 32 kg |
| 4.0 % | 15.5 | 129 / 78 / 52 kg |

Oxygen demand of 120 mg/kg/h corresponds to fasted 200 g Nile tilapia at about 30 °C (≈ 1.33 mL O₂/min·kg, published). 300 mg/kg/h allows for fed or small fish. **Conclusion:** one ACO-006D-class pump is plausible for roughly ≤ 50 kg of fish. Higher stocking needs P-002B, a larger 12/24 V DC blower, or pure-oxygen backup. **Feeding must stop during an outage.** These figures must be finalised with OI-01/02.

---

## 7. DC-DC converter assessment

| Factor | Direct connection | Via Orion-Tr 12/12-18 |
|---|---|---|
| Pump voltage | 10.0–14.6 V (13.3–14.2 V when charging) | 12.5 V constant (adjustable 10–15 V) |
| Effect on a 12 V DC motor pump | +14–18 % overspeed and heat on float/absorption; reduced airflow late in discharge | Rated speed throughout; predictable airflow |
| Energy | 100 % | ≈ 87 % (≈ 13 % loss, TBV) |
| Reliability | Fewer parts | One more series component (mitigated by alarm, spare, weekly test) |
| Inrush | Unlimited (fuse nuisance risk) | Current-limited (verify start) |
| Cost | – | ≈ RM 650–950 |

**Decision:** include DCDC-001 **unless** the pump manufacturer confirms continuous operation from 10.0 to 14.6 V. In that case delete it, and P-002A gains about 13 % runtime.

---

## 8. Battery configuration comparison

| Opt | Configuration | Nominal Wh | Usable Wh | h @50 W | h @73 W | 12 h | 24 h | Cost delta | Comment |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 x 12.8 V 100 Ah (as brief) | 1280 | 778 | 15.6 | 10.7 | Yes @<=60 W; NO @73 W | No | Base | Lowest cost; single BMS = single point of failure; fails if pump is 55 W |
| B | 2 x 12.8 V 100 Ah parallel (RECOMMENDED) | 2560 | 1557 | 31.1 | 21.3 | Yes | Yes @50 W; 89 % @73 W | +RM 1.2-1.9k | Two BMS (redundant); same parts; expandable to 3 units; needs parallel approval |
| C | 1 x 12.8 V 200 Ah | 2560 | 1557 | 31.1 | 21.3 | Yes | Yes @50 W | +RM 0.9-1.8k | Single BMS SPOF; heavy single unit |
| D | 25.6 V 100 Ah (24 V system) | 2560 | 1557 | 31.1 | 21.3 | Yes | Yes @50 W | +RM 1.5-3k (24 V charger, 24/12 DC-DC, 24 V BP) | Half the currents, MPPT 1400 W @24 V; best base for commercial expansion; 12 V pump still needs DC-DC |
| E | 3 x 12.8 V 100 Ah parallel | 3840 | 2335 | 46.7 | 32.0 | Yes | Yes (both cases) | +RM 2.1-3.4k | Use if 55 W pump confirmed AND 24 h mandatory |


**Recommendation:** **Option B** for the pilot. It is the most economical configuration that satisfies the 12 h minimum in every load case, meets 24 h at 50 W, and removes the single-BMS failure point. Leave space and busbar studs for a third pack (Option E) in case the 55 W rating and the 24 h requirement are both confirmed. **Adopt 24 V (Option D) or 48 V as the standard for commercial-scale expansion.**

---

## 9. Applicable standards and regulations (to be verified for current edition)

| Reference | Use | Note |
|---|---|---|
| Electricity Supply Act 1990 (Act 447) & Electricity Regulations 1994 | Installation by competent persons registered with Suruhanjaya Tenaga; inspection and testing before energisation | Verify current amendments and applicable ST guidelines |
| MS IEC 60364 series (Malaysian adoption of IEC 60364) | -4-41 shock protection (TT: RA × IΔn ≤ 50 V), -4-44/-5-534 surge, -5-52 cable selection, -6 verification, -7-712 PV | Edition TBC |
| IEC 60617 | Graphical symbols (drawings) | Online database |
| IEC 60529 | IP codes for CP-001, BC-001, field devices | |
| IEC 61439-1/-2/-3 | Low-voltage assemblies (CP-001, DB-001) incl. temperature-rise verification; IEC TR 60890 calculation method | |
| IEC 62548 / IEC 62548-1 | PV array design (future) | Current edition TBC (IEC 62548-1:2023 replaces the earlier TS/edition, to be verified) |
| IEC 60947-2/-3/-4-1 | Breakers, DC switch-disconnectors (DC-PV2), contactors | |
| IEC 60269-6 / IEC 61643-11 / IEC 61643-31 | gPV fuses; AC SPD; PV DC SPD | |
| IEC 62619 / UN 38.3 | Industrial lithium battery safety / transport (request certificates from Sunpal) | Do not assume certification; request evidence |
| Manufacturer manuals | Victron (IP22, Smart BatteryProtect, BMV-712, Orion-Tr, MPPT 100/50), Sunpal, Jinko, Hailea | Prevail on device settings |
| Aquaculture references | Boyd & Tucker, *Pond Aquaculture Water Quality Management*; Timmons & Ebeling, *Recirculating Aquaculture*; Lekang, *Aquaculture Engineering*; FAO tilapia oxygen review; Popma & Masser SRAC 280 | Editions TBC |

No standard clause numbers are quoted except where the requirement itself is well established (TT condition). The designer shall confirm every clause reference before issue for construction.

---

## 10. Independent engineering audit

| # | Topic | Finding | Corrective action (incorporated?) |
|---|---|---|---|
| 1 | Single points of failure | Single battery/BMS; single relay; single pump; single DC-DC | 2 batteries (✔); relay failure → run (✔); P-002B provision + spare pump (✔); fail-to-start alarm + weekly exercise (✔). Residual: BP-001/DCDC-001/P-002A path. Option: manual BP bypass switch with warning label (BMS still active) |
| 2 | DC voltage compatibility | 12 V pump on 10–14.6 V bus; pump rating in conflict | DCDC-001 (✔); datasheet + bench test (OI-01) |
| 3 | Battery charging conflicts | MPPT + charger could exceed BMS limit; BP is unidirectional | Charge sources on battery side (✔); 50 A total limit (✔); identical profiles (✔) |
| 4 | BMS shutdown | Total loss of DC; BMS may need a charger "wake" after UVP | 2 BMS (✔); BP-001 LVD above UVP (✔); test recovery from UVP at commissioning (T&C B) |
| 5 | Relay contact welding | Proposed contactor in motor path | Replaced with electronic BP switching; K2 welded = runs (safe) (✔) |
| 6 | Primary aerator failure without AC failure | AC-fail relay alone cannot see it | FS-001L hardwired, FS-001H via PLC, K1A monitors circuit (✔) |
| 7 | Blocked hoses/diffusers | Low-pressure switch misses blockage | High-pressure trip; FS-002 on emergency line (✔) |
| 8 | Water backflow | Siphon into idle pump | NRVs, anti-siphon loop, pumps above water level, separate diffusers (✔) |
| 9 | Oxygen sensor failure | Fouled sensor could hold "OK" | Fault relay = DO low; optical sensor; calibration; recovery blocked when faulty (✔) |
| 10 | Internet loss | Cloud alarms fail | SMS unit independent of internet, own battery, heartbeat; local beacon (✔) |
| 11 | Condensation, flooding, corrosion | Kemaman monsoon floods; humid, near water | IP66/IP54 split, breather, elevation above flood level, tinned Cu, 316 SS (✔ / OI-06) |
| 12 | Cable overheating | 4 mm² aerator cable fails voltage drop; battery cables at 80 A | 6 mm² and 35 mm² specified (✔) |
| 13 | Shock and fire | Water and AC; LFP fault energy | 30 mA RCD all circuits, TT bonding; terminal fuses with adequate Icu; busbar covers (✔ / Ipsc TBD) |
| 14 | Battery degradation | Runtime falls with SOH | Sized at 80 % SOH; annual autonomy test; replace < 80 % (✔) |
| 15 | Repeated blackout | Partial recharge | 30 A charger; 19 h after 4 h recharge (✔) |
| 16 | Emergency circulation / filtration | In RAS, the biofilter starves when pumps stop | Air-lift from P-002A to biofilter (provision); assess with OI-11 |
| 17 | Future expansion | 12 V limits PV (700 W) and blower size | Modular per-tank units; 24/48 V for commercial; F12 holder pre-installed; space for 3rd battery (✔) |
| 18 | Operator error | Selector left off; isolator left open | No OFF position; padlock AUTO; 60-min alarms; Q-DC2 aux alarm (✔) |

---

## 11. Verification sources consulted (this review)

- Victron SmartSolar MPPT 100/30 & 100/50 manual, technical specifications: https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_100-30__100-50/en/technical-specifications.html
- Victron BlueSolar MPPT 100/50 specification table (700 W @12 V / 1400 W @24 V): https://www.victronenergy.com/media/pg/Manual_BlueSolar_100-30__100-50/en/technical-specifications.html
- Victron Smart BatteryProtect technical specifications: https://www.victronenergy.com/media/pg/Smart_BatteryProtect_12V_24V/en/technical-specifications.html
- Victron Blue Smart IP22 charger (230 V) technical specifications: https://victronenergy.com/media/pg/Blue_Smart_IP22_Charger_manual_230V/en/technical-specifications.html
- Victron Orion-Tr Smart isolated specifications: https://www.victronenergy.com/media/pg/Orion-Tr_Smart_DC-DC_Charger_-_Isolated/en/specifications.html
- Jinko Tiger Neo 72HL4 datasheets (family temperature coefficients): https://jinkosolar.com/uploads/JKM580-605N-72HL4-(V)-F8-EN.pdf
- ACO-006D retail listings showing the 35 W / 55 W conflict: https://www.aquacave.com/dc-12v-air-compressor-35w-85-l-min.html , https://hardwarepasal.com/product/55watt-dc-aerator-pump-aco-006d537936942
- Hailea DC piston pump "backup only, not rated for continuous usage" statement (seller): https://m.catch.com.au/product/hailea-aco-003-dc-piston-air-pump-w-air-compressor-vacuum-pump-for-aquariums-7681048/
- FAO tilapia oxygen review: https://www.fao.org/4/AC168E/AC168E00.htm
- Nile tilapia oxygen consumption & critical O₂ (Sci. Rep. 2021): https://www.nature.com/articles/s41598-021-03604-1

**Not found:** an official Sunpal 12.8 V 100 Ah datasheet and an official Hailea ACO-006D datasheet. Both are mandatory before issue for construction.

---

## 12. Expansion strategy (commercial scale)

1. **Treat this as a per-tank module:** one battery, control panel and emergency blower per tank or tank cluster, so no single failure affects the whole farm.
2. **Move to a 24 V or 48 V DC bus** for clusters. This halves or quarters the current, allows larger DC regenerative blowers and more PV per MPPT, and uses standard 24/48 V LiFePO4 rack batteries.
3. **At commercial scale, compare a standby generator with ATS plus pure-oxygen (LOX/cylinder) diffusion** against battery DC aeration. Oxygen cylinders give passive, electricity-free backup with very high transfer efficiency for short outages.
4. **Centralise monitoring:** Victron Cerbo GX/VRM, or PLC + 4G SCADA, keeping the hardwired fail-safe and SMS path in each module.

---

## 13. Registers (full versions in TIL-PILOT-EL-REG-001_R00.xlsx)

### 13.1 Equipment tag register
| Tag | Description | Preliminary specification | Status vs brief |
|---|---|---|---|
| PS-001 | TNB incoming supply | 230 V 1P+N 50 Hz; TT (TBC); PSCC TBD | As brief |
| Q-001 | Main switch-disconnector | 2P 63 A AC-22A lockable (TBC to service rating) | Added |
| RCCB-001 | Main RCCB, time-delayed | 2P 63 A 100 mA Type A S-type (TBC) | Added |
| DB-001 | AC distribution board | IP65, IEC 61439-3 DBO, 12-way | As brief |
| SPD-001 | AC surge protective device + backup MCB F-SPD | Type 2 1P+N, In 20 kA, Up <= 1.5 kV | Added |
| Q1 | RCBO - primary aerator | 1P+N C10 A 30 mA Type A (TBD to P-001 FLC) | As brief |
| Q2 | RCBO - battery charger | 1P+N C10 A 30 mA Type A | As brief |
| Q3 | RCBO - control/TNB monitor | 1P+N B6 A 30 mA Type A | As brief |
| Q4 | RCBO - spare / maintenance socket | 1P+N C16 A 30 mA Type A | Added |
| LI-001 | Local isolator at primary aerator | 2P 20 A IP66 lockable | Added |
| P-001 | Primary AC aerator / blower | 230 V 1~; kW, airflow @ depth TBD | As brief (TBD) |
| K1A | Primary circuit live relay (RLY-001A) | 230 VAC coil 2PDT plug-in | Changed (was RLY-001) |
| K1B | TNB present relay (RLY-001B) | 230 VAC coil 4PDT plug-in | Changed (was RLY-001) |
| CH-001 | Battery charger | Victron Blue Smart IP22 12/30 (1 output), Li-ion profile | Changed (12/20 -> 12/30) |
| BAT-001A/B | LiFePO4 batteries, parallel | 2 x Sunpal 12.8 V 100 Ah, integral BMS (TBV) | Changed (1 -> 2 units) |
| F01A/B | Battery terminal fuses | 100 A MRBF/Class T; Icu >= Ipsc (TBD) | Added |
| Q-DC1 | Battery isolator | 2P >= 250 A DC (or 2 x 1P) | As brief |
| BUS+/BUS- | DC busbars | >= 150 A, insulated covers, M8 studs | As brief |
| BM-001 | Battery monitor + shunt | Victron BMV-712 Smart, 500 A/50 mV shunt, 1 relay | Changed (SmartShunt -> BMV-712) |
| BP-001 | Battery protect - emergency aerator (LVD + electronic switch) | Victron Smart BatteryProtect 12/24 V 65 A | Changed (function extended) |
| BP-002 | Battery protect - non-critical load shed | Victron Smart BatteryProtect 12/24 V 65 A | Added |
| DCDC-001 | Regulated DC-DC converter for aerator | Victron Orion-Tr 12/12-18 isolated, 8-17 V in, 10-15 V out (set 12.5 V) | Added |
| Q-DC2 | Emergency aerator isolator with aux contact | 2P 32 A DC lockable, aux NO/NC | Added |
| P-002A | Emergency DC aerator | Hailea ACO-006D 12 V: 35 W or 55 W (CONFLICT), 85 L/min @ 0 m (TBV) | Under review |
| P-002B | Second emergency DC aerator (provision) | As P-002A; install if O2 balance requires | Added (provision) |
| F11..F16, F22, F23 | DC branch fuses | MIDI/MEGA 32 V DC; ratings per SLD | Added |
| TB-DC1 (F31-F38) | 12 V control sub-distribution | Fused terminals 1-2 A | Added |
| PLC-001 | Smart relay / PLC | 12 V DC smart relay, 12 DI / 8 relay DO (e.g. LOGO! 12/24RCE + DM8) or equiv. | Added |
| K2 | Emergency permissive relay (RLY-002) | 12 V DC coil, 2PDT, gold-flash | Changed (motor contactor -> signal relay) |
| K3 | Emergency air proven relay | 12 V DC coil, 4PDT | Added |
| K4 | Low SOC interposing relay | 12 V DC coil, 4PDT | Added |
| HS-001 | Mode selector AUTO/TEST/HAND | 3-pos maintained, padlockable, 4 contact blocks | Added |
| S2 | Alarm reset / lamp test push-button | 22 mm, 1 NO | Added |
| H1-H5 | Indicator lamps | 22 mm LED 12 V DC (G, R, A, A, W) | Added |
| DO-001 | Dissolved oxygen sensor + controller | Optical DO, 4-20 mA + 2 relays (alarm, fault), 12-24 V DC (TBD) | As brief (TBD) |
| FS-001 | Primary air line pressure switch/transmitter (low + high) | Range TBD; 2 trip contacts | Clarified |
| FS-002 | Emergency air line pressure switch | Range TBD; 1 contact | Added |
| NRV-001/002 | Non-return valves on air lines | Low cracking pressure, corrosion resistant | Added |
| DF-001/002 | Diffusers | Separate sets per pump; type TBD | Added |
| ALM-001 | 4G LTE GSM/SMS alarm unit | 4 DI, internal backup battery, heartbeat | As brief |
| ALM-002 | Local beacon + sounder | 12 V DC IP65 | Added |
| RTR-001 | 4G router (optional, non-critical) | 12 V DC | Optional |
| CP-001 | Control panel | IP66 GRP/316 SS, breather, IEC 61439-1/-2 | Added |
| BC-001 | Battery & charger cabinet | IP54 louvred + insect mesh, rain hood | Added |
| MET | Main earthing terminal + electrode | TT electrode, RA x IdeltaN <= 50 V | As brief |
| PV-001 | PV module (FUTURE) | Jinko Tiger Neo N-type 580 W, 1S1P only | As brief |
| Q-PV1 | PV DC switch-disconnector (FUTURE) | 2P >= 25 A, >= 150 V DC, DC-PV2 | Added |
| SPD-PV1 | PV DC SPD (FUTURE) | Type 2 DC IEC 61643-31 | Added |
| MPPT-001 | Solar charge controller (FUTURE) | Victron SmartSolar MPPT 100/50, limited to 20 A | As brief |
| F12 | MPPT output fuse (FUTURE) | 60 A DC; holder installed in Phase 1 | Added |


### 13.2 Preliminary BOM and indicative CAPEX (RM, excl. contingency)
| Tag | Description | Qty | RM low | RM high | Phase |
|---|---|---|---|---|---|
| DB-001 | AC distribution board IP65 12-way c/w busbar, N & E bars | 1 | 250 | 450 | 1 |
| Q-001 | Main switch-disconnector 2P 63 A lockable | 1 | 60 | 120 | 1 |
| RCCB-001 | RCCB 2P 63 A 100 mA Type A S (time-delayed) | 1 | 250 | 450 | 1 |
| Q1, Q2 | RCBO 1P+N C10 A 30 mA Type A 6 kA | 2 | 180 | 320 | 1 |
| Q3 | RCBO 1P+N B6 A 30 mA Type A 6 kA | 1 | 90 | 160 | 1 |
| Q4 | RCBO 1P+N C16 A 30 mA Type A + maintenance socket IP66 | 1 | 150 | 280 | 1 |
| SPD-001 | Type 2 SPD 1P+N + back-up MCB 2P | 1 | 250 | 550 | 1 |
| K1A, K1B | Plug-in relays 230 VAC coil (2PDT, 4PDT) + DIN bases + fused terminals | 1 | 100 | 200 | 1 |
| LI-001 | Local isolator 2P 20 A IP66 lockable | 1 | 60 | 120 | 1 |
| MET | Earth electrode, test link, MET, bonding conductors | 1 | 300 | 650 | 1 |
| BAT-001A/B | LiFePO4 12.8 V 100 Ah with BMS (Sunpal or verified equal) | 2 | 1,800 | 3,000 | 1 |
| F01A/B | Battery-terminal fuse 100 A (MRBF/Class T) + holder | 2 | 120 | 320 | 1 |
| Q-DC1 | Battery isolator >= 250 A DC | 1 | 120 | 300 | 1 |
| BUS+/- | DC busbars >= 150 A with insulating covers | 1 | 150 | 400 | 1 |
| F11-F16, F22, F23 | DC fuse holders MIDI/MEGA + fuses (incl. F12 holder for future) | 1 | 250 | 500 | 1 |
| BM-001 | Victron BMV-712 Smart battery monitor (500 A shunt) | 1 | 750 | 950 | 1 |
| CH-001 | Victron Blue Smart IP22 12/30 (1 output) 230 V | 1 | 1,000 | 1,400 | 1 |
| BP-001, BP-002 | Victron Smart BatteryProtect 12/24 V 65 A | 2 | 760 | 1,040 | 1 |
| DCDC-001 | Victron Orion-Tr 12/12-18 isolated DC-DC converter | 1 | 650 | 950 | 1 |
| Q-DC2 | DC isolator 2P 32 A lockable with aux contact, IP66 | 1 | 120 | 260 | 1 |
| P-002A | 12 V DC emergency aerator (continuous-duty rated, TBV) | 1 | 250 | 600 | 1 |
| P-002 spare | Critical spare emergency aerator (same model) | 1 | 250 | 600 | 1 |
| NRV / DF-002 | Check valves, air hose, manifold, anti-siphon loop, diffusers | 1 | 250 | 500 | 1 |
| PLC-001 | 12 V DC smart relay + I/O expansion + programming cable/software | 1 | 900 | 1,400 | 1 |
| K2, K3, K4 | Plug-in relays 12 V DC + bases | 3 | 120 | 240 | 1 |
| HS-001, S2, H1-H5 | Selector padlockable, push-button, 5 LED indicators | 1 | 200 | 400 | 1 |
| ALM-002 | Beacon + sounder 12 V DC IP65 | 1 | 120 | 300 | 1 |
| ALM-001 | 4G LTE GSM alarm unit 4 DI + backup battery (+ SIM) | 1 | 350 | 900 | 1 |
| FS-001 | Pressure switch/transmitter with low & high trips | 1 | 300 | 900 | 1 |
| FS-002 | Pressure switch, emergency line | 1 | 150 | 400 | 1 |
| DO-001 | Optical DO sensor + controller (2 relays + 4-20 mA) | 1 | 3,500 | 9,000 | 1 |
| CP-001 | Control panel IP66 GRP ~500x400x200, breather, mounting plate, DIN, duct | 1 | 450 | 900 | 1 |
| BC-001 | Battery/charger cabinet IP54 louvred, insect mesh, rain hood | 1 | 900 | 1,800 | 1 |
| - | Shade roof / mounting frame (above flood level) | 1 | 300 | 800 | 1 |
| - | Cables (35/16/10/6/2.5 mm2 tinned flex, control, AC), lugs, heat-shrink | 1 | 800 | 1,500 | 1 |
| - | Glands IP68, terminals, ferrules, labels, engraved tags | 1 | 250 | 450 | 1 |
| RTR-001 | 4G router 12 V DC (remote monitoring) | 1 | 200 | 450 | 1 |
| - | Installation labour, ST-registered competent person (4-6 man-days) | 1 | 2,000 | 4,500 | 1 |
| - | Testing & commissioning incl. 12 h autonomy test, as-built docs | 1 | 800 | 2,000 | 1 |
| - | Design verification / endorsement by competent professional | 1 | 1,500 | 4,000 | 1 |
| PV-001 | Jinko Tiger Neo N-type 580 W module | 1 | 450 | 700 | 2 |
| - | PV mounting structure (galvanised/Al), fixings | 1 | 400 | 900 | 2 |
| Q-PV1 | PV DC switch-disconnector 2P >= 25 A | 1 | 150 | 300 | 2 |
| SPD-PV1 | PV DC SPD Type 2 | 1 | 200 | 400 | 2 |
| MPPT-001 | Victron SmartSolar MPPT 100/50 | 1 | 1,100 | 1,500 | 2 |
| F12 | 60 A DC fuse | 1 | 30 | 60 | 2 |
| - | PV1-F 6 mm2 cable, MC4 connectors, conduit | 1 | 150 | 350 | 2 |
| - | Solar installation & commissioning labour | 1 | 600 | 1,500 | 2 |


**Phase 1 subtotal RM 21,000–44,100 → with 15 % contingency RM 24,100–50,700. Phase 2 (solar) RM 3,100–5,700 → RM 3,500–6,600.**
Excludes P-001, tank and civil works, TNB charges. **Lean option:** a galvanic DO sensor (≈ RM 1.2–2.5k) and owner-performed non-electrical works could lower Phase 1 by about RM 3–8k, with higher DO maintenance. Prices are budgetary ranges, not quotations (OI-15).

### 13.3 Cause and effect matrix
| Cause | P-002A RUN | K2 de-energise | H1 off | H2 on | H3 on | H4 on | ALM-002 beacon | GSM SMS | BP-002 shed | Block return to standby | Hardwired (no PLC) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TNB supply failure (K1B off) | X | X | X | X |  | X | X | X(DI1,DI2) |  | X | X |
| Primary circuit dead / Q1 trip / LI-001 open (K1A off) | X | X | X | X |  |  | X | X(DI2,DI3) |  | X | X |
| Primary air pressure LOW (FS-001L) > 10 s | X | X | X | X |  |  | X | X(DI2,DI3) |  | X | X |
| Primary air pressure HIGH / blocked (FS-001H) > 30 s | X | X | X | X |  |  | X | X(DI2,DI3) |  | X |  |
| DO < 4.0 mg/L (DO-001 R1) | X | X | X | X |  |  | X | X(DI2,DI3) |  | X |  |
| DO sensor fault (DO-001 R2) | X | X | X | X |  |  | X | X(DI2,DI3) |  | X |  |
| PLC-001 failure / F31 open | X | X | X | X |  |  |  | X(DI2,DI3) | X | X | X |
| F34 open / K2 coil failure | X | X | X | X |  |  | X | X(DI2,DI3) |  |  | X |
| HS-001 TEST | X | X | X | X |  |  |  | X(after-60min) |  | X | X |
| HS-001 HAND | X | X | X | X |  |  |  | X(after-60min) |  | X | X |
| Q-DC2 isolated (aux) |  |  |  |  |  |  | X | X(DI3) |  |  |  |
| Fail-to-start: K2 off and FS-002 not proven in 30 s |  |  |  |  |  |  | X | X(DI3) |  |  |  |
| Unexpected run: Q1 on and FS-002 proven > 60 s |  |  |  | X |  |  | X | X(DI2,DI3) |  |  |  |
| Battery SOC <= 40 % (BM-001 relay -> K4) |  |  |  |  | X |  | X | X(DI4) | X |  | X |
| BP-001 low-voltage disconnect | STOP |  |  |  | X |  | X | X(DI4) | X |  | X |
| Weekly exercise (PLC, TNB present) | X(5min) | X | X | X |  |  |  | X(on-fail) |  |  |  |
| TNB restored + air verified 300 s + DO >= 5.0 for 600 s | STOP | RE-ENERGISE | ON(H1) | OFF |  | OFF | OFF | X(restored) | RESTORE |  |  |


### 13.4 Testing and commissioning checklist
| No. | Stage | Test / check | Reference |
|---|---|---|---|
| 1 | A Pre-energisation | Visual inspection vs SLD/CSD, labels, IP integrity of glands and enclosures | MS IEC 60364-6 |
| 2 | A Pre-energisation | Torque all DC lugs/busbar studs to manufacturer values; mark with torque paint | Mfr manuals |
| 3 | A Pre-energisation | Verify DC polarity at every device before connection (charger, BP, DCDC, MPPT) | Mfr manuals |
| 4 | A Pre-energisation | Continuity of protective conductors and bonding (tank metalwork, frames) | MS IEC 60364-6 |
| 5 | A Pre-energisation | Insulation resistance AC circuits (500 V DC) - disconnect electronics | MS IEC 60364-6 |
| 6 | A Pre-energisation | Earth electrode resistance RA; confirm RA x IdeltaN <= 50 V | MS IEC 60364-4-41 / -6 |
| 7 | A Pre-energisation | Confirm fuse ratings/types installed match SLD; battery fuses within 150 mm of + terminal | SLD-001 |
| 8 | B Batteries | Charge each battery individually to 100 % before paralleling; terminal voltages within 0.05 V | Battery mfr (TBV) |
| 9 | B Batteries | Record BMS settings (OVP, UVP, charge/discharge limits, high-temp cut-off) from manufacturer | Battery mfr |
| 10 | B Batteries | Check equal current sharing between BAT-001A/B under load (clamp meter) | Design |
| 11 | C AC energisation | RCD trip tests: each RCBO at IdeltaN and 5 x IdeltaN; RCCB S-type timing | MS IEC 60364-6 |
| 12 | C AC energisation | SPD status indicator healthy | Mfr |
| 13 | D DC configuration | CH-001: Li-ion profile, absorption/float per battery datasheet, current limit 30 A | Victron manual |
| 14 | D DC configuration | BP-001: LVD/restart set-points above BMS UVP; remote mode; BP-002 set-points | Victron manual |
| 15 | D DC configuration | BM-001: capacity 200 Ah, charged voltage, tail current, relay SOC set-points | Victron manual |
| 16 | D DC configuration | DCDC-001: output 12.5 V (TBC), remote on/off mode, input UVLO | Victron manual |
| 17 | E Functional | Each C&E row tested; record time-to-start of P-002A and alarm received by SMS | CSD-002 / C&E |
| 18 | E Functional | Open TNB main switch: P-002A starts <= 10 s; H4, beacon, SMS DI1+DI2 | C&E |
| 19 | E Functional | Close TNB: P-002A continues until T1+T2(+T3) satisfied, then stops; record times | C&E |
| 20 | E Functional | Remove PLC supply (F31): P-002A starts; SMS DI3 | C&E |
| 21 | E Functional | Pull F34: P-002A starts | C&E |
| 22 | E Functional | Simulate DO low & DO sensor fault (disconnect sensor) | C&E |
| 23 | E Functional | Clamp primary air hose (FS-001H) and disconnect hose (FS-001L) | C&E |
| 24 | E Functional | HS-001 TEST and HAND; padlock in AUTO afterwards | C&E |
| 25 | E Functional | Fail-to-start: isolate Q-DC2 during emergency demand - alarm in 30 s | C&E |
| 26 | E Functional | Weekly exercise routine runs and logs | CSD-002 D6 |
| 27 | F Performance | Measure P-002A current, voltage, air pressure and airflow at actual diffuser depth | DBR-001 sect. 13 |
| 28 | F Performance | Measure DO response with only P-002A running at design biomass (controlled trial) | Aquaculture |
| 29 | F Performance | AUTONOMY TEST: full battery, TNB off, run critical load >= 12 h; log V/SOC/A hourly | Design basis |
| 30 | F Performance | Recharge test: time to 100 % SOC with CH-001; check charger current/temperature | DBR-001 sect. 5 |
| 31 | F Performance | Thermal survey (IR camera) of BC-001/CP-001 after 1 h full charge | IEC TR 60890 |
| 32 | G Handover | As-built drawings, set-point sheet, O&M manual, spare parts list, training of operators | - |
| 33 | G Handover | Periodic test schedule agreed: weekly exercise review, monthly SMS test, 6-monthly autonomy check | - |


### 13.5 Technical risk register (L × C, 1–5)
| ID | Risk | L | C | Score | Mitigation | Status |
|---|---|---|---|---|---|---|
| R01 | Aerator power rating conflict (35 W vs 55 W) and not continuous-duty rated | 4 | 5 | 20 | Obtain Hailea datasheet & duty rating; bench-test current/airflow; select continuous-duty DC blower if not confirmed; battery sized for 55 W case | Open |
| R02 | Single 12 V aerator insufficient O2 for actual biomass | 4 | 5 | 20 | O2 balance with real biomass/depth (DBR-001 s13); P-002B provision; stop feeding during outage; emergency O2 cylinder option | Open |
| R03 | Single BMS trip removes all backup | 3 | 5 | 15 | 2 batteries in parallel each with own BMS and fuse | Mitigated |
| R04 | BP-001 / DCDC-001 failure (residual single point) | 2 | 5 | 10 | Fail-to-start alarm + SMS; weekly exercise; spares on site; optional manual BP bypass (BMS remains) | Mitigated |
| R05 | DC relay contact welding / arcing | 2 | 4 | 8 | No motor current through relay contacts; BP electronic switching; K2 welded = runs (safe) | Mitigated |
| R06 | Primary aerator fails while TNB present | 3 | 5 | 15 | FS-001 low/high pressure hardwired + PLC; K1A monitors circuit | Mitigated |
| R07 | Blocked hose/diffuser undetected | 3 | 4 | 12 | FS-001H high-pressure trip; FS-002 on emergency line; maintenance cleaning | Mitigated |
| R08 | Water backflow into pumps | 3 | 3 | 9 | NRVs, anti-siphon loop, pumps above max water level | Mitigated |
| R09 | DO sensor drift/fouling | 4 | 3 | 12 | Sensor fault = DO low; monthly calibration; optical sensor; DO not used to stop emergency aerator if faulty | Mitigated |
| R10 | Internet / 4G loss | 3 | 3 | 9 | SMS unit independent of internet; daily heartbeat; local beacon; verify coverage | Open |
| R11 | Flooding (Kemaman monsoon NE, Nov-Mar) | 3 | 5 | 15 | Mount BC-001/CP-001 above recorded flood level + 300 mm (TBD); cable entry from below; bund | Open |
| R12 | Condensation & corrosion (humid, near water) | 4 | 3 | 12 | IP66 control, breather/heater, tinned Cu, 316 SS fixings, conformal-coated boards where available | Mitigated |
| R13 | Battery overheating / thermal ageing | 3 | 4 | 12 | Shaded louvred cabinet; charger heat separated; BMS high-temp cut-off; thermal survey | Mitigated |
| R14 | Repeated blackout before full recharge | 3 | 4 | 12 | 30 A charger (~5 h full); 2nd outage after 4 h recharge ~19 h at 75 W; SMS on low SOC | Mitigated |
| R15 | Charging conflict / over-current with MPPT | 2 | 3 | 6 | Same profile on both; total limit 50 A; VE.Smart network (TBC) | Mitigated |
| R16 | Short-circuit fault energy at battery | 2 | 5 | 10 | Terminal fuses with adequate Icu; insulated busbar covers; DC-rated devices | Open (Ipsc TBD) |
| R17 | Electric shock near water (AC aerator) | 2 | 5 | 10 | 30 mA RCDs on all circuits, TT earthing, equipotential bonding, IP-rated equipment | Mitigated |
| R18 | Biofilter / circulation stops during outage (RAS) | 3 | 4 | 12 | Air-lift from P-002A to biofilter (provision); assess circulation need | Open |
| R19 | Battery degradation below 80 % SOH earlier than planned | 3 | 3 | 9 | Annual autonomy test; BMV history; replace at <80 % SOH | Open |
| R20 | Operator leaves selector in TEST/HAND or Q-DC2 isolated | 3 | 4 | 12 | No OFF position; padlock AUTO; 60 min alarm; Q-DC2 aux alarm | Mitigated |
| R21 | Future expansion limited by 12 V architecture | 4 | 2 | 8 | Modular one-unit-per-tank; migrate to 24/48 V for commercial blowers; see DBR s12 | Open |
| R22 | Lightning surge damage | 3 | 3 | 9 | SPD-001, SPD-PV1, bonding; GSM antenna surge arrester if external | Mitigated |


### 13.6 Outstanding information / verification list
| ID | Information required | From |
|---|---|---|
| OI-01 | Hailea ACO-006D official datasheet: power (35 vs 55 W), voltage tolerance, airflow vs pressure curve, continuous-duty rating, inrush | Procurement / Hailea |
| OI-02 | Tank volume, water depth, diffuser depth/type, stocking density, max biomass, water temperature range | Farm operator |
| OI-03 | Primary aerator P-001 type, kW, FLC/LRC, airflow at depth | Farm operator |
| OI-04 | Sunpal 12.8 V 100 Ah datasheet: BMS charge/discharge limits, UVP/OVP, parallel rules, internal resistance / short-circuit current, operating temperature, recommended voltages | Procurement / Sunpal |
| OI-05 | TNB service: earthing system (TT/TN), PSCC, service rating, meter position | TNB / designer |
| OI-06 | Site flood history (highest recorded level) and panel location | Owner |
| OI-07 | 4G coverage and operator at site; SMS recipients | Owner |
| OI-08 | Exact PV module part no. and datasheet (Voc, Isc, Vmp, Imp, coefficients, max series fuse) | Procurement |
| OI-09 | DO sensor selection: supply voltage/power, relay outputs, calibration interval | Designer |
| OI-10 | Pressure switch ranges after measuring actual line pressures | Commissioning |
| OI-11 | Whether the system is RAS (needs circulation/biofilter oxygen) or static tank | Farm operator |
| OI-12 | Confirmation of DO thresholds vs literature and biomass (target >= 5 mg/L, emergency < 4 mg/L) | Aquaculture lead |
| OI-13 | Victron confirmation: BP remote H/L wiring, Orion-Tr efficiency at 25 % load and motor start behaviour, IP22 VE.Smart networking | Designer / Victron dealer |
| OI-14 | Cable route lengths (panel to tank, to PV array) | Site survey |
| OI-15 | Malaysian supplier quotations to replace indicative CAPEX | Procurement |
| OI-16 | Competent person (ST-registered) to verify, sign and submit as required | Owner |


---
*End of DBR-001 Rev 00. Preliminary, for engineering review. Final design, ratings and installation must be verified and approved by a competent electrical professional registered with Suruhanjaya Tenaga.*
