#!/usr/bin/env python3
"""Builds TIL-PILOT-EL-REG-001 Rev 00 registers workbook (xlsx) + markdown extracts for DBR-001."""
import sys, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = sys.argv[1] if len(sys.argv) > 1 else "TIL-PILOT-EL-REG-001_R00.xlsx"
MD = sys.argv[2] if len(sys.argv) > 2 else "registers_extract.md"

# ------------------------------------------------------------------ TAG REGISTER
TAGS = [  # tag, description, location, preliminary spec, status vs brief, basis
 ("PS-001", "TNB incoming supply", "Site boundary", "230 V 1P+N 50 Hz; TT (TBC); PSCC TBD", "As brief", "TNB to confirm earthing & PSCC"),
 ("Q-001", "Main switch-disconnector", "DB-001", "2P 63 A AC-22A lockable (TBC to service rating)", "Added", "Isolation"),
 ("RCCB-001", "Main RCCB, time-delayed", "DB-001", "2P 63 A 100 mA Type A S-type (TBC)", "Added", "Selectivity with 30 mA RCBOs"),
 ("DB-001", "AC distribution board", "Pump house", "IP65, IEC 61439-3 DBO, 12-way", "As brief", ""),
 ("SPD-001", "AC surge protective device + backup MCB F-SPD", "DB-001", "Type 2 1P+N, In 20 kA, Up <= 1.5 kV", "Added", "High lightning exposure (East Coast)"),
 ("Q1", "RCBO - primary aerator", "DB-001", "1P+N C10 A 30 mA Type A (TBD to P-001 FLC)", "As brief", ""),
 ("Q2", "RCBO - battery charger", "DB-001", "1P+N C10 A 30 mA Type A", "As brief", ""),
 ("Q3", "RCBO - control/TNB monitor", "DB-001", "1P+N B6 A 30 mA Type A", "As brief", ""),
 ("Q4", "RCBO - spare / maintenance socket", "DB-001", "1P+N C16 A 30 mA Type A", "Added", ""),
 ("LI-001", "Local isolator at primary aerator", "At P-001", "2P 20 A IP66 lockable", "Added", "Maintenance safety"),
 ("P-001", "Primary AC aerator / blower", "Tank side", "230 V 1~; kW, airflow @ depth TBD", "As brief (TBD)", ""),
 ("K1A", "Primary circuit live relay (RLY-001A)", "DB-001 / CP-001", "230 VAC coil 2PDT plug-in", "Changed (was RLY-001)", "Detects TNB loss AND Q1 trip/LI-001 open"),
 ("K1B", "TNB present relay (RLY-001B)", "DB-001 / CP-001", "230 VAC coil 4PDT plug-in", "Changed (was RLY-001)", "Distinguishes TNB fail from circuit trip"),
 ("CH-001", "Battery charger", "BC-001", "Victron Blue Smart IP22 12/30 (1 output), Li-ion profile", "Changed (12/20 -> 12/30)", "Recharge 200 Ah bank in ~5 h"),
 ("BAT-001A/B", "LiFePO4 batteries, parallel", "BC-001", "2 x Sunpal 12.8 V 100 Ah, integral BMS (TBV)", "Changed (1 -> 2 units)", "12 h fails at 55 W pump; BMS redundancy"),
 ("F01A/B", "Battery terminal fuses", "BC-001 at + terminal", "100 A MRBF/Class T; Icu >= Ipsc (TBD)", "Added", ""),
 ("Q-DC1", "Battery isolator", "BC-001", "2P >= 250 A DC (or 2 x 1P)", "As brief", ""),
 ("BUS+/BUS-", "DC busbars", "BC-001", ">= 150 A, insulated covers, M8 studs", "As brief", ""),
 ("BM-001", "Battery monitor + shunt", "BC-001 / CP-001 door", "Victron BMV-712 Smart, 500 A/50 mV shunt, 1 relay", "Changed (SmartShunt -> BMV-712)", "Needs relay output + local display"),
 ("BP-001", "Battery protect - emergency aerator (LVD + electronic switch)", "BC-001", "Victron Smart BatteryProtect 12/24 V 65 A", "Changed (function extended)", "Replaces DC power relay RLY-002"),
 ("BP-002", "Battery protect - non-critical load shed", "BC-001", "Victron Smart BatteryProtect 12/24 V 65 A", "Added", "Load shedding"),
 ("DCDC-001", "Regulated DC-DC converter for aerator", "CP-001/BC-001", "Victron Orion-Tr 12/12-18 isolated, 8-17 V in, 10-15 V out (set 12.5 V)", "Added", "Pump sees 12.5 V across 10-14.6 V battery range"),
 ("Q-DC2", "Emergency aerator isolator with aux contact", "At P-002A", "2P 32 A DC lockable, aux NO/NC", "Added", ""),
 ("P-002A", "Emergency DC aerator", "Above tank max water level", "Hailea ACO-006D 12 V: 35 W or 55 W (CONFLICT), 85 L/min @ 0 m (TBV)", "Under review", "Continuous-duty rating unverified"),
 ("P-002B", "Second emergency DC aerator (provision)", "Ditto", "As P-002A; install if O2 balance requires", "Added (provision)", ""),
 ("F11..F16, F22, F23", "DC branch fuses", "BC-001 / CP-001", "MIDI/MEGA 32 V DC; ratings per SLD", "Added", ""),
 ("TB-DC1 (F31-F38)", "12 V control sub-distribution", "CP-001", "Fused terminals 1-2 A", "Added", ""),
 ("PLC-001", "Smart relay / PLC", "CP-001", "12 V DC smart relay, 12 DI / 8 relay DO (e.g. LOGO! 12/24RCE + DM8) or equiv.", "Added", "Timers, recovery verification"),
 ("K2", "Emergency permissive relay (RLY-002)", "CP-001", "12 V DC coil, 2PDT, gold-flash", "Changed (motor contactor -> signal relay)", "Fail-safe de-energise-to-run"),
 ("K3", "Emergency air proven relay", "CP-001", "12 V DC coil, 4PDT", "Added", ""),
 ("K4", "Low SOC interposing relay", "CP-001", "12 V DC coil, 4PDT", "Added", ""),
 ("HS-001", "Mode selector AUTO/TEST/HAND", "CP-001 door", "3-pos maintained, padlockable, 4 contact blocks", "Added", ""),
 ("S2", "Alarm reset / lamp test push-button", "CP-001 door", "22 mm, 1 NO", "Added", ""),
 ("H1-H5", "Indicator lamps", "CP-001 door", "22 mm LED 12 V DC (G, R, A, A, W)", "Added", ""),
 ("DO-001", "Dissolved oxygen sensor + controller", "Tank", "Optical DO, 4-20 mA + 2 relays (alarm, fault), 12-24 V DC (TBD)", "As brief (TBD)", ""),
 ("FS-001", "Primary air line pressure switch/transmitter (low + high)", "P-001 discharge", "Range TBD; 2 trip contacts", "Clarified", "Low = loss, high = blocked diffuser"),
 ("FS-002", "Emergency air line pressure switch", "P-002A discharge", "Range TBD; 1 contact", "Added", "Proves emergency air"),
 ("NRV-001/002", "Non-return valves on air lines", "Air lines", "Low cracking pressure, corrosion resistant", "Added", "Water backflow"),
 ("DF-001/002", "Diffusers", "Tank", "Separate sets per pump; type TBD", "Added", ""),
 ("ALM-001", "4G LTE GSM/SMS alarm unit", "CP-001", "4 DI, internal backup battery, heartbeat", "As brief", ""),
 ("ALM-002", "Local beacon + sounder", "Outside CP-001", "12 V DC IP65", "Added", ""),
 ("RTR-001", "4G router (optional, non-critical)", "CP-001", "12 V DC", "Optional", "Remote VRM/monitoring"),
 ("CP-001", "Control panel", "Shaded wall", "IP66 GRP/316 SS, breather, IEC 61439-1/-2", "Added", ""),
 ("BC-001", "Battery & charger cabinet", "Shaded, above flood level", "IP54 louvred + insect mesh, rain hood", "Added", ""),
 ("MET", "Main earthing terminal + electrode", "DB-001", "TT electrode, RA x IdeltaN <= 50 V", "As brief", ""),
 ("PV-001", "PV module (FUTURE)", "Roof/ground frame", "Jinko Tiger Neo N-type 580 W, 1S1P only", "As brief", "2S not permitted on MPPT 100/50"),
 ("Q-PV1", "PV DC switch-disconnector (FUTURE)", "Near MPPT", "2P >= 25 A, >= 150 V DC, DC-PV2", "Added", ""),
 ("SPD-PV1", "PV DC SPD (FUTURE)", "Near MPPT", "Type 2 DC IEC 61643-31", "Added", ""),
 ("MPPT-001", "Solar charge controller (FUTURE)", "BC-001", "Victron SmartSolar MPPT 100/50, limited to 20 A", "As brief", ""),
 ("F12", "MPPT output fuse (FUTURE)", "BC-001", "60 A DC; holder installed in Phase 1", "Added", ""),
]

# ------------------------------------------------------------------ BOM + CAPEX (indicative RM ranges)
BOM = [  # item, tag, description, qty, unit, low, high, phase, note
 ("AC", "DB-001", "AC distribution board IP65 12-way c/w busbar, N & E bars", 1, "set", 250, 450, 1, ""),
 ("AC", "Q-001", "Main switch-disconnector 2P 63 A lockable", 1, "no", 60, 120, 1, ""),
 ("AC", "RCCB-001", "RCCB 2P 63 A 100 mA Type A S (time-delayed)", 1, "no", 250, 450, 1, ""),
 ("AC", "Q1, Q2", "RCBO 1P+N C10 A 30 mA Type A 6 kA", 2, "no", 90, 160, 1, ""),
 ("AC", "Q3", "RCBO 1P+N B6 A 30 mA Type A 6 kA", 1, "no", 90, 160, 1, ""),
 ("AC", "Q4", "RCBO 1P+N C16 A 30 mA Type A + maintenance socket IP66", 1, "set", 150, 280, 1, ""),
 ("AC", "SPD-001", "Type 2 SPD 1P+N + back-up MCB 2P", 1, "set", 250, 550, 1, ""),
 ("AC", "K1A, K1B", "Plug-in relays 230 VAC coil (2PDT, 4PDT) + DIN bases + fused terminals", 1, "set", 100, 200, 1, ""),
 ("AC", "LI-001", "Local isolator 2P 20 A IP66 lockable", 1, "no", 60, 120, 1, ""),
 ("AC", "MET", "Earth electrode, test link, MET, bonding conductors", 1, "lot", 300, 650, 1, ""),
 ("DC", "BAT-001A/B", "LiFePO4 12.8 V 100 Ah with BMS (Sunpal or verified equal)", 2, "no", 900, 1500, 1, "Confirm parallel capability"),
 ("DC", "F01A/B", "Battery-terminal fuse 100 A (MRBF/Class T) + holder", 2, "set", 60, 160, 1, ""),
 ("DC", "Q-DC1", "Battery isolator >= 250 A DC", 1, "no", 120, 300, 1, ""),
 ("DC", "BUS+/-", "DC busbars >= 150 A with insulating covers", 1, "set", 150, 400, 1, ""),
 ("DC", "F11-F16, F22, F23", "DC fuse holders MIDI/MEGA + fuses (incl. F12 holder for future)", 1, "lot", 250, 500, 1, ""),
 ("DC", "BM-001", "Victron BMV-712 Smart battery monitor (500 A shunt)", 1, "no", 750, 950, 1, ""),
 ("DC", "CH-001", "Victron Blue Smart IP22 12/30 (1 output) 230 V", 1, "no", 1000, 1400, 1, ""),
 ("DC", "BP-001, BP-002", "Victron Smart BatteryProtect 12/24 V 65 A", 2, "no", 380, 520, 1, ""),
 ("DC", "DCDC-001", "Victron Orion-Tr 12/12-18 isolated DC-DC converter", 1, "no", 650, 950, 1, ""),
 ("DC", "Q-DC2", "DC isolator 2P 32 A lockable with aux contact, IP66", 1, "no", 120, 260, 1, ""),
 ("Aeration", "P-002A", "12 V DC emergency aerator (continuous-duty rated, TBV)", 1, "no", 250, 600, 1, "Price range covers alternative if ACO-006D rejected"),
 ("Aeration", "P-002 spare", "Critical spare emergency aerator (same model)", 1, "no", 250, 600, 1, ""),
 ("Aeration", "NRV / DF-002", "Check valves, air hose, manifold, anti-siphon loop, diffusers", 1, "lot", 250, 500, 1, ""),
 ("Control", "PLC-001", "12 V DC smart relay + I/O expansion + programming cable/software", 1, "set", 900, 1400, 1, ""),
 ("Control", "K2, K3, K4", "Plug-in relays 12 V DC + bases", 3, "no", 40, 80, 1, ""),
 ("Control", "HS-001, S2, H1-H5", "Selector padlockable, push-button, 5 LED indicators", 1, "set", 200, 400, 1, ""),
 ("Control", "ALM-002", "Beacon + sounder 12 V DC IP65", 1, "no", 120, 300, 1, ""),
 ("Control", "ALM-001", "4G LTE GSM alarm unit 4 DI + backup battery (+ SIM)", 1, "no", 350, 900, 1, "Verify 4G coverage"),
 ("Instrument", "FS-001", "Pressure switch/transmitter with low & high trips", 1, "set", 300, 900, 1, ""),
 ("Instrument", "FS-002", "Pressure switch, emergency line", 1, "no", 150, 400, 1, ""),
 ("Instrument", "DO-001", "Optical DO sensor + controller (2 relays + 4-20 mA)", 1, "set", 3500, 9000, 1, "Largest cost uncertainty"),
 ("Enclosure", "CP-001", "Control panel IP66 GRP ~500x400x200, breather, mounting plate, DIN, duct", 1, "set", 450, 900, 1, ""),
 ("Enclosure", "BC-001", "Battery/charger cabinet IP54 louvred, insect mesh, rain hood", 1, "set", 900, 1800, 1, ""),
 ("Enclosure", "-", "Shade roof / mounting frame (above flood level)", 1, "lot", 300, 800, 1, ""),
 ("Install", "-", "Cables (35/16/10/6/2.5 mm2 tinned flex, control, AC), lugs, heat-shrink", 1, "lot", 800, 1500, 1, ""),
 ("Install", "-", "Glands IP68, terminals, ferrules, labels, engraved tags", 1, "lot", 250, 450, 1, ""),
 ("Optional", "RTR-001", "4G router 12 V DC (remote monitoring)", 1, "no", 200, 450, 1, "Optional"),
 ("Services", "-", "Installation labour, ST-registered competent person (4-6 man-days)", 1, "lot", 2000, 4500, 1, ""),
 ("Services", "-", "Testing & commissioning incl. 12 h autonomy test, as-built docs", 1, "lot", 800, 2000, 1, ""),
 ("Services", "-", "Design verification / endorsement by competent professional", 1, "lot", 1500, 4000, 1, "TBD"),
 ("Solar", "PV-001", "Jinko Tiger Neo N-type 580 W module", 1, "no", 450, 700, 2, ""),
 ("Solar", "-", "PV mounting structure (galvanised/Al), fixings", 1, "lot", 400, 900, 2, ""),
 ("Solar", "Q-PV1", "PV DC switch-disconnector 2P >= 25 A", 1, "no", 150, 300, 2, ""),
 ("Solar", "SPD-PV1", "PV DC SPD Type 2", 1, "no", 200, 400, 2, ""),
 ("Solar", "MPPT-001", "Victron SmartSolar MPPT 100/50", 1, "no", 1100, 1500, 2, ""),
 ("Solar", "F12", "60 A DC fuse", 1, "no", 30, 60, 2, ""),
 ("Solar", "-", "PV1-F 6 mm2 cable, MC4 connectors, conduit", 1, "lot", 150, 350, 2, ""),
 ("Solar", "-", "Solar installation & commissioning labour", 1, "lot", 600, 1500, 2, ""),
]
CONT = 0.15

# ------------------------------------------------------------------ LOAD SCHEDULE
LOADS = [  # tag, description, supply, normal W, emergency W (35 W pump case), emergency W (55 W case), duty, basis
 ("P-001", "Primary AC aerator", "230 V AC (Q1)", "TBD", 0, 0, "Continuous", "TBD"),
 ("CH-001", "Battery charger (input, max)", "230 V AC (Q2)", "~470 (bulk) / ~20 (float)", 0, 0, "Auto", "Calc from 30 A x 14.2 V / 0.93"),
 ("K1A, K1B", "AC monitoring relay coils", "230 V AC", "~2", 0, 0, "Continuous", "Assumed"),
 ("P-002A via DCDC-001", "Emergency DC aerator incl. converter loss (eta 0.87)", "12 V DC BP-001", 0, 40.2, 63.2, "Emergency", "35/55 W listing / 0.87"),
 ("PLC-001", "Smart relay + expansion", "12 V DC F31", 2.0, 2.0, 2.0, "Continuous", "Assumed"),
 ("DO-001", "DO sensor + controller", "12 V DC F32", 3.0, 3.0, 3.0, "Continuous", "TBD"),
 ("ALM-001", "4G GSM alarm (average)", "12 V DC F33", 2.5, 2.5, 2.5, "Continuous", "Assumed"),
 ("K2", "Permissive relay coil", "12 V DC F34", 0.5, 0, 0, "Standby only (fail-safe)", "Assumed"),
 ("K3", "Air proven relay coil", "12 V DC F34", 0, 0.5, 0.5, "Emergency only", "Assumed"),
 ("H1-H5", "Indicators (H1+H5 normal; H2+H4 emergency)", "12 V DC F35", 1.0, 1.0, 1.0, "Continuous", "Assumed"),
 ("ALM-002", "Beacon/sounder (time-limited, averaged)", "12 V DC F36", 0, 0.5, 0.5, "Alarm", "Assumed"),
 ("BP/BM", "BatteryProtect x2 + BMV self-consumption", "12 V DC", 0.1, 0.1, 0.1, "Continuous", "Assumed"),
 ("RTR-001", "4G router (non-critical, shed at SOC 40 %)", "12 V DC BP-002", 5.0, 5.0, 5.0, "Until shed", "Assumed"),
]

# ------------------------------------------------------------------ CAUSE & EFFECT
EFFECTS = ["P-002A RUN", "K2 de-energise", "H1 off", "H2 on", "H3 on", "H4 on", "ALM-002 beacon", "GSM SMS", "BP-002 shed", "Block return to standby", "Hardwired (no PLC)"]
CE = [
 ("TNB supply failure (K1B off)", "X X X X . X X X(DI1,DI2) . X X"),
 ("Primary circuit dead / Q1 trip / LI-001 open (K1A off)", "X X X X . . X X(DI2,DI3) . X X"),
 ("Primary air pressure LOW (FS-001L) > 10 s", "X X X X . . X X(DI2,DI3) . X X"),
 ("Primary air pressure HIGH / blocked (FS-001H) > 30 s", "X X X X . . X X(DI2,DI3) . X ."),
 ("DO < 4.0 mg/L (DO-001 R1)", "X X X X . . X X(DI2,DI3) . X ."),
 ("DO sensor fault (DO-001 R2)", "X X X X . . X X(DI2,DI3) . X ."),
 ("PLC-001 failure / F31 open", "X X X X . . . X(DI2,DI3) X X X"),
 ("F34 open / K2 coil failure", "X X X X . . X X(DI2,DI3) . . X"),
 ("HS-001 TEST", "X X X X . . . X(after-60min) . X X"),
 ("HS-001 HAND", "X X X X . . . X(after-60min) . X X"),
 ("Q-DC2 isolated (aux)", ". . . . . . X X(DI3) . . ."),
 ("Fail-to-start: K2 off and FS-002 not proven in 30 s", ". . . . . . X X(DI3) . . ."),
 ("Unexpected run: Q1 on and FS-002 proven > 60 s", ". . . X . . X X(DI2,DI3) . . ."),
 ("Battery SOC <= 40 % (BM-001 relay -> K4)", ". . . . X . X X(DI4) X . X"),
 ("BP-001 low-voltage disconnect", "STOP . . . X . X X(DI4) X . X"),
 ("Weekly exercise (PLC, TNB present)", "X(5min) X X X . . . X(on-fail) . . ."),
 ("TNB restored + air verified 300 s + DO >= 5.0 for 600 s", "STOP RE-ENERGISE ON(H1) OFF . OFF OFF X(restored) RESTORE . .")]

# ------------------------------------------------------------------ T&C
TC = [
 ("A Pre-energisation", "Visual inspection vs SLD/CSD, labels, IP integrity of glands and enclosures", "MS IEC 60364-6"),
 ("A Pre-energisation", "Torque all DC lugs/busbar studs to manufacturer values; mark with torque paint", "Mfr manuals"),
 ("A Pre-energisation", "Verify DC polarity at every device before connection (charger, BP, DCDC, MPPT)", "Mfr manuals"),
 ("A Pre-energisation", "Continuity of protective conductors and bonding (tank metalwork, frames)", "MS IEC 60364-6"),
 ("A Pre-energisation", "Insulation resistance AC circuits (500 V DC) - disconnect electronics", "MS IEC 60364-6"),
 ("A Pre-energisation", "Earth electrode resistance RA; confirm RA x IdeltaN <= 50 V", "MS IEC 60364-4-41 / -6"),
 ("A Pre-energisation", "Confirm fuse ratings/types installed match SLD; battery fuses within 150 mm of + terminal", "SLD-001"),
 ("B Batteries", "Charge each battery individually to 100 % before paralleling; terminal voltages within 0.05 V", "Battery mfr (TBV)"),
 ("B Batteries", "Record BMS settings (OVP, UVP, charge/discharge limits, high-temp cut-off) from manufacturer", "Battery mfr"),
 ("B Batteries", "Check equal current sharing between BAT-001A/B under load (clamp meter)", "Design"),
 ("C AC energisation", "RCD trip tests: each RCBO at IdeltaN and 5 x IdeltaN; RCCB S-type timing", "MS IEC 60364-6"),
 ("C AC energisation", "SPD status indicator healthy", "Mfr"),
 ("D DC configuration", "CH-001: Li-ion profile, absorption/float per battery datasheet, current limit 30 A", "Victron manual"),
 ("D DC configuration", "BP-001: LVD/restart set-points above BMS UVP; remote mode; BP-002 set-points", "Victron manual"),
 ("D DC configuration", "BM-001: capacity 200 Ah, charged voltage, tail current, relay SOC set-points", "Victron manual"),
 ("D DC configuration", "DCDC-001: output 12.5 V (TBC), remote on/off mode, input UVLO", "Victron manual"),
 ("E Functional", "Each C&E row tested; record time-to-start of P-002A and alarm received by SMS", "CSD-002 / C&E"),
 ("E Functional", "Open TNB main switch: P-002A starts <= 10 s; H4, beacon, SMS DI1+DI2", "C&E"),
 ("E Functional", "Close TNB: P-002A continues until T1+T2(+T3) satisfied, then stops; record times", "C&E"),
 ("E Functional", "Remove PLC supply (F31): P-002A starts; SMS DI3", "C&E"),
 ("E Functional", "Pull F34: P-002A starts", "C&E"),
 ("E Functional", "Simulate DO low & DO sensor fault (disconnect sensor)", "C&E"),
 ("E Functional", "Clamp primary air hose (FS-001H) and disconnect hose (FS-001L)", "C&E"),
 ("E Functional", "HS-001 TEST and HAND; padlock in AUTO afterwards", "C&E"),
 ("E Functional", "Fail-to-start: isolate Q-DC2 during emergency demand - alarm in 30 s", "C&E"),
 ("E Functional", "Weekly exercise routine runs and logs", "CSD-002 D6"),
 ("F Performance", "Measure P-002A current, voltage, air pressure and airflow at actual diffuser depth", "DBR-001 sect. 13"),
 ("F Performance", "Measure DO response with only P-002A running at design biomass (controlled trial)", "Aquaculture"),
 ("F Performance", "AUTONOMY TEST: full battery, TNB off, run critical load >= 12 h; log V/SOC/A hourly", "Design basis"),
 ("F Performance", "Recharge test: time to 100 % SOC with CH-001; check charger current/temperature", "DBR-001 sect. 5"),
 ("F Performance", "Thermal survey (IR camera) of BC-001/CP-001 after 1 h full charge", "IEC TR 60890"),
 ("G Handover", "As-built drawings, set-point sheet, O&M manual, spare parts list, training of operators", "-"),
 ("G Handover", "Periodic test schedule agreed: weekly exercise review, monthly SMS test, 6-monthly autonomy check", "-"),
]

# ------------------------------------------------------------------ RISK REGISTER  (L,C 1-5)
RISK = [
 ("R01", "Aerator power rating conflict (35 W vs 55 W) and not continuous-duty rated", 4, 5, "Obtain Hailea datasheet & duty rating; bench-test current/airflow; select continuous-duty DC blower if not confirmed; battery sized for 55 W case", "Designer/Procurement", "Open"),
 ("R02", "Single 12 V aerator insufficient O2 for actual biomass", 4, 5, "O2 balance with real biomass/depth (DBR-001 s13); P-002B provision; stop feeding during outage; emergency O2 cylinder option", "Aquaculture lead", "Open"),
 ("R03", "Single BMS trip removes all backup", 3, 5, "2 batteries in parallel each with own BMS and fuse", "Designer", "Mitigated"),
 ("R04", "BP-001 / DCDC-001 failure (residual single point)", 2, 5, "Fail-to-start alarm + SMS; weekly exercise; spares on site; optional manual BP bypass (BMS remains)", "O&M", "Mitigated"),
 ("R05", "DC relay contact welding / arcing", 2, 4, "No motor current through relay contacts; BP electronic switching; K2 welded = runs (safe)", "Designer", "Mitigated"),
 ("R06", "Primary aerator fails while TNB present", 3, 5, "FS-001 low/high pressure hardwired + PLC; K1A monitors circuit", "Designer", "Mitigated"),
 ("R07", "Blocked hose/diffuser undetected", 3, 4, "FS-001H high-pressure trip; FS-002 on emergency line; maintenance cleaning", "O&M", "Mitigated"),
 ("R08", "Water backflow into pumps", 3, 3, "NRVs, anti-siphon loop, pumps above max water level", "Installer", "Mitigated"),
 ("R09", "DO sensor drift/fouling", 4, 3, "Sensor fault = DO low; monthly calibration; optical sensor; DO not used to stop emergency aerator if faulty", "O&M", "Mitigated"),
 ("R10", "Internet / 4G loss", 3, 3, "SMS unit independent of internet; daily heartbeat; local beacon; verify coverage", "Owner", "Open"),
 ("R11", "Flooding (Kemaman monsoon NE, Nov-Mar)", 3, 5, "Mount BC-001/CP-001 above recorded flood level + 300 mm (TBD); cable entry from below; bund", "Owner/Designer", "Open"),
 ("R12", "Condensation & corrosion (humid, near water)", 4, 3, "IP66 control, breather/heater, tinned Cu, 316 SS fixings, conformal-coated boards where available", "Installer", "Mitigated"),
 ("R13", "Battery overheating / thermal ageing", 3, 4, "Shaded louvred cabinet; charger heat separated; BMS high-temp cut-off; thermal survey", "Installer", "Mitigated"),
 ("R14", "Repeated blackout before full recharge", 3, 4, "30 A charger (~5 h full); 2nd outage after 4 h recharge ~19 h at 75 W; SMS on low SOC", "Designer", "Mitigated"),
 ("R15", "Charging conflict / over-current with MPPT", 2, 3, "Same profile on both; total limit 50 A; VE.Smart network (TBC)", "Designer", "Mitigated"),
 ("R16", "Short-circuit fault energy at battery", 2, 5, "Terminal fuses with adequate Icu; insulated busbar covers; DC-rated devices", "Designer", "Open (Ipsc TBD)"),
 ("R17", "Electric shock near water (AC aerator)", 2, 5, "30 mA RCDs on all circuits, TT earthing, equipotential bonding, IP-rated equipment", "Designer", "Mitigated"),
 ("R18", "Biofilter / circulation stops during outage (RAS)", 3, 4, "Air-lift from P-002A to biofilter (provision); assess circulation need", "Aquaculture lead", "Open"),
 ("R19", "Battery degradation below 80 % SOH earlier than planned", 3, 3, "Annual autonomy test; BMV history; replace at <80 % SOH", "O&M", "Open"),
 ("R20", "Operator leaves selector in TEST/HAND or Q-DC2 isolated", 3, 4, "No OFF position; padlock AUTO; 60 min alarm; Q-DC2 aux alarm", "O&M", "Mitigated"),
 ("R21", "Future expansion limited by 12 V architecture", 4, 2, "Modular one-unit-per-tank; migrate to 24/48 V for commercial blowers; see DBR s12", "Owner", "Open"),
 ("R22", "Lightning surge damage", 3, 3, "SPD-001, SPD-PV1, bonding; GSM antenna surge arrester if external", "Designer", "Mitigated"),
]

# ------------------------------------------------------------------ OUTSTANDING INFORMATION
OUT_INFO = [
 ("OI-01", "Hailea ACO-006D official datasheet: power (35 vs 55 W), voltage tolerance, airflow vs pressure curve, continuous-duty rating, inrush", "Procurement / Hailea"),
 ("OI-02", "Tank volume, water depth, diffuser depth/type, stocking density, max biomass, water temperature range", "Farm operator"),
 ("OI-03", "Primary aerator P-001 type, kW, FLC/LRC, airflow at depth", "Farm operator"),
 ("OI-04", "Sunpal 12.8 V 100 Ah datasheet: BMS charge/discharge limits, UVP/OVP, parallel rules, internal resistance / short-circuit current, operating temperature, recommended voltages", "Procurement / Sunpal"),
 ("OI-05", "TNB service: earthing system (TT/TN), PSCC, service rating, meter position", "TNB / designer"),
 ("OI-06", "Site flood history (highest recorded level) and panel location", "Owner"),
 ("OI-07", "4G coverage and operator at site; SMS recipients", "Owner"),
 ("OI-08", "Exact PV module part no. and datasheet (Voc, Isc, Vmp, Imp, coefficients, max series fuse)", "Procurement"),
 ("OI-09", "DO sensor selection: supply voltage/power, relay outputs, calibration interval", "Designer"),
 ("OI-10", "Pressure switch ranges after measuring actual line pressures", "Commissioning"),
 ("OI-11", "Whether the system is RAS (needs circulation/biofilter oxygen) or static tank", "Farm operator"),
 ("OI-12", "Confirmation of DO thresholds vs literature and biomass (target >= 5 mg/L, emergency < 4 mg/L)", "Aquaculture lead"),
 ("OI-13", "Victron confirmation: BP remote H/L wiring, Orion-Tr efficiency at 25 % load and motor start behaviour, IP22 VE.Smart networking", "Designer / Victron dealer"),
 ("OI-14", "Cable route lengths (panel to tank, to PV array)", "Site survey"),
 ("OI-15", "Malaysian supplier quotations to replace indicative CAPEX", "Procurement"),
 ("OI-16", "Competent person (ST-registered) to verify, sign and submit as required", "Owner"),
]

# ================================================================== write xlsx
wb = Workbook()
HF = Font(bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F3864")
TFILL = PatternFill("solid", fgColor="D9E1F2"); thin = Side(style="thin", color="999999")
BRD = Border(left=thin, right=thin, top=thin, bottom=thin)
WR = Alignment(wrap_text=True, vertical="top")

def sheet(name, title, header, rows, widths):
    ws = wb.create_sheet(name)
    ws["A1"] = title; ws["A1"].font = Font(bold=True, size=13)
    ws["A2"] = "TIL-PILOT-EL-REG-001 Rev 00 | PRELIMINARY - FOR ENGINEERING REVIEW | 2026-12-10"
    ws["A2"].font = Font(italic=True, color="B00000")
    for j, h in enumerate(header, 1):
        c = ws.cell(row=4, column=j, value=h); c.font = HF; c.fill = HFILL; c.alignment = WR; c.border = BRD
    for i, r in enumerate(rows, 5):
        for j, v in enumerate(r, 1):
            c = ws.cell(row=i, column=j, value=v); c.alignment = WR; c.border = BRD
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A5"
    return ws

wb.remove(wb.active)
ws = wb.create_sheet("Index")
idx = [("TIL-PILOT-EL-REG-001 Rev 00 - Engineering registers", True),
       ("Dedicated DC Automatic Emergency Aeration Backup System (Solar-Ready) - Tilapia Pilot, Kemaman", False),
       ("STATUS: PRELIMINARY - FOR ENGINEERING REVIEW. Not for construction.", False), ("", False),
       ("Sheets: Tag Register | BOM & CAPEX | Load Schedule | Battery Options | Cause & Effect | T&C Checklist | Risk Register | Outstanding Info", False),
       ("Read with: TIL-PILOT-EL-SLD-001, TIL-PILOT-EL-CSD-002, TIL-PILOT-EL-DBR-001", False),
       ("Prices are indicative budgetary ranges in RM (Malaysia, Dec 2026) based on typical distributor/online pricing - NOT quotations. Replace with supplier quotes (OI-15).", False)]
for i, (t, b) in enumerate(idx, 1):
    ws.cell(row=i, column=1, value=t).font = Font(bold=b, size=13 if b else 11, color="B00000" if "STATUS" in t else "000000")
ws.column_dimensions["A"].width = 140

sheet("Tag Register", "EQUIPMENT TAG REGISTER", ["Tag", "Description", "Location", "Preliminary specification", "Status vs preliminary brief", "Reason / basis"],
      TAGS, [16, 42, 22, 52, 26, 40])

ws = sheet("BOM & CAPEX", "PRELIMINARY BILL OF MATERIALS & INDICATIVE CAPEX (RM)",
           ["Group", "Tag", "Description", "Qty", "Unit", "Unit RM low", "Unit RM high", "Phase", "Ext RM low", "Ext RM high", "Note"],
           [b[:8] + (None, None, b[8]) for b in BOM], [11, 16, 58, 6, 6, 12, 12, 7, 12, 12, 30])
n0, n1 = 5, 4 + len(BOM)
for r in range(n0, n1 + 1):
    ws[f"I{r}"] = f"=D{r}*F{r}"; ws[f"J{r}"] = f"=D{r}*G{r}"
    for c in "FGIJ": ws[f"{c}{r}"].number_format = "#,##0"
rr = n1 + 2
summ = [("Phase 1 subtotal (emergency system)", 1), ("Phase 2 subtotal (future solar)", 2)]
for k, (t, ph) in enumerate(summ):
    r = rr + k * 3
    ws[f"C{r}"] = t; ws[f"C{r}"].font = Font(bold=True)
    ws[f"I{r}"] = f'=SUMIF(H{n0}:H{n1},{ph},I{n0}:I{n1})'; ws[f"J{r}"] = f'=SUMIF(H{n0}:H{n1},{ph},J{n0}:J{n1})'
    ws[f"C{r+1}"] = f"Contingency {int(CONT*100)} %"; ws[f"I{r+1}"] = f"=I{r}*{CONT}"; ws[f"J{r+1}"] = f"=J{r}*{CONT}"
    ws[f"C{r+2}"] = t.replace("subtotal", "TOTAL incl. contingency"); ws[f"C{r+2}"].font = Font(bold=True)
    ws[f"I{r+2}"] = f"=I{r}+I{r+1}"; ws[f"J{r+2}"] = f"=J{r}+J{r+1}"
    for rx in (r, r + 1, r + 2):
        for c in "IJ": ws[f"{c}{rx}"].number_format = "#,##0"; ws[f"{c}{rx}"].fill = TFILL
ws[f"C{rr+7}"] = "Excludes: primary aerator P-001, tank/civil works, TNB connection charges, SST/delivery variations, DO sensor alternative pricing."

ws = sheet("Load Schedule", "ELECTRICAL LOAD SCHEDULE", ["Tag", "Description", "Supply / circuit", "Normal W", "Emergency W (35 W pump)", "Emergency W (55 W pump)", "Duty", "Basis"],
           LOADS, [20, 48, 18, 18, 16, 16, 22, 30])
r = 5 + len(LOADS)
ws[f"B{r}"] = "TOTAL DC critical (excl. RTR-001, battery side)"; ws[f"B{r}"].font = Font(bold=True)
ws[f"E{r}"] = f"=SUM(E8:E{r-2})"; ws[f"F{r}"] = f"=SUM(F8:F{r-2})"
ws[f"B{r+1}"] = "TOTAL DC incl. non-critical (before load shed)"; ws[f"E{r+1}"] = f"=E{r}+E{r-1}"; ws[f"F{r+1}"] = f"=F{r}+F{r-1}"
for rx in (r, r + 1):
    for c in "EF": ws[f"{c}{rx}"].number_format = "0.0"; ws[f"{c}{rx}"].fill = TFILL

BOPT = [
 ("A", "1 x 12.8 V 100 Ah (as brief)", 1280, 778, 15.6, 10.7, "Yes @<=60 W; NO @73 W", "No", "12/20 OK", "Base", "Lowest cost; single BMS = single point of failure; fails if pump is 55 W"),
 ("B", "2 x 12.8 V 100 Ah parallel (RECOMMENDED)", 2560, 1557, 31.1, 21.3, "Yes", "Yes @50 W; 89 % @73 W", "12/30", "+RM 1.2-1.9k", "Two BMS (redundant); same parts; expandable to 3 units; needs parallel approval"),
 ("C", "1 x 12.8 V 200 Ah", 2560, 1557, 31.1, 21.3, "Yes", "Yes @50 W", "12/30", "+RM 0.9-1.8k", "Single BMS SPOF; heavy single unit"),
 ("D", "25.6 V 100 Ah (24 V system)", 2560, 1557, 31.1, 21.3, "Yes", "Yes @50 W", "24 V charger", "+RM 1.5-3k (24 V charger, 24/12 DC-DC, 24 V BP)", "Half the currents, MPPT 1400 W @24 V; best base for commercial expansion; 12 V pump still needs DC-DC"),
 ("E", "3 x 12.8 V 100 Ah parallel", 3840, 2335, 46.7, 32.0, "Yes", "Yes (both cases)", "12/30", "+RM 2.1-3.4k", "Use if 55 W pump confirmed AND 24 h mandatory"),
]
sheet("Battery Options", "BATTERY CONFIGURATION COMPARISON (EOL: 0.8 SOH x 0.8 DoD x 0.95)",
      ["Opt", "Configuration", "Nominal Wh", "Usable Wh", "Runtime h @50 W", "Runtime h @73 W", "12 h min", "24 h target", "Charger", "Incremental cost", "Comment"],
      BOPT, [5, 36, 11, 11, 13, 13, 18, 20, 12, 26, 60])

ce_rows = []
for cause, eff in CE:
    toks = eff.split(" ")
    ce_rows.append((cause,) + tuple("" if t == "." else t for t in toks[:len(EFFECTS)]))
ws = sheet("Cause & Effect", "CAUSE & EFFECT MATRIX", ["Cause \\ Effect"] + EFFECTS, ce_rows, [52] + [13] * len(EFFECTS))

sheet("T&C Checklist", "TESTING & COMMISSIONING CHECKLIST", ["No.", "Stage", "Test / check", "Reference", "Result", "Sign / date"],
      [(i + 1,) + t + ("", "") for i, t in enumerate(TC)], [6, 20, 80, 22, 14, 14])

ws = sheet("Risk Register", "TECHNICAL RISK REGISTER (L x C, 1-5)", ["ID", "Risk", "L", "C", "Score", "Mitigation / corrective action", "Owner", "Status"],
           [(r[0], r[1], r[2], r[3], r[2] * r[3], r[4], r[5], r[6]) for r in RISK], [6, 50, 5, 5, 7, 70, 18, 16])
for i, r in enumerate(RISK, 5):
    sc = r[2] * r[3]
    ws[f"E{i}"].fill = PatternFill("solid", fgColor="F4B6B6" if sc >= 15 else ("FFE699" if sc >= 8 else "C6EFCE"))

sheet("Outstanding Info", "OUTSTANDING INFORMATION / VERIFICATION LIST", ["ID", "Information required to finalise", "From"], OUT_INFO, [8, 110, 26])
wb.save(OUT)

# ================================================================== markdown extract & CAPEX totals
p1l = sum(b[3] * b[5] for b in BOM if b[7] == 1); p1h = sum(b[3] * b[6] for b in BOM if b[7] == 1)
p2l = sum(b[3] * b[5] for b in BOM if b[7] == 2); p2h = sum(b[3] * b[6] for b in BOM if b[7] == 2)
tot = dict(p1=(p1l, p1h, p1l * (1 + CONT), p1h * (1 + CONT)), p2=(p2l, p2h, p2l * (1 + CONT), p2h * (1 + CONT)))
def t(h, rows):
    o = "| " + " | ".join(h) + " |\n|" + "---|" * len(h) + "\n"
    return o + "".join("| " + " | ".join(str(x) for x in r) + " |\n" for r in rows)
md = {}
md["tags"] = t(["Tag", "Description", "Preliminary specification", "Status vs brief"], [(a, b, d, e) for a, b, c, d, e, f in TAGS])
md["bom"] = t(["Tag", "Description", "Qty", "RM low", "RM high", "Phase"], [(b[1], b[2], b[3], f"{b[3]*b[5]:,}", f"{b[3]*b[6]:,}", b[7]) for b in BOM])
md["loads"] = t(["Tag", "Description", "Supply", "Normal W", "Emerg. W (35 W)", "Emerg. W (55 W)"], [l[:6] for l in LOADS])
md["bopt"] = t(["Opt", "Configuration", "Nominal Wh", "Usable Wh", "h @50 W", "h @73 W", "12 h", "24 h", "Cost delta", "Comment"], [b[:8] + b[9:] for b in BOPT])
md["ce"] = t(["Cause"] + EFFECTS, ce_rows)
md["tc"] = t(["No.", "Stage", "Test / check", "Reference"], [(i + 1,) + x for i, x in enumerate(TC)])
md["risk"] = t(["ID", "Risk", "L", "C", "Score", "Mitigation", "Status"], [(r[0], r[1], r[2], r[3], r[2] * r[3], r[4], r[6]) for r in RISK])
md["oi"] = t(["ID", "Information required", "From"], OUT_INFO)
md["capex"] = tot
json.dump(md, open(MD, "w"), indent=1)
print(f"Phase 1: RM {p1l:,.0f}-{p1h:,.0f} (+15 % = {tot['p1'][2]:,.0f}-{tot['p1'][3]:,.0f}); "
      f"Phase 2: RM {p2l:,.0f}-{p2h:,.0f} (+15 % = {tot['p2'][2]:,.0f}-{tot['p2'][3]:,.0f})")
