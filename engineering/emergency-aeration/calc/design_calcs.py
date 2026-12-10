#!/usr/bin/env python3
"""
TIL-PILOT-EL-CAL-001 Rev 00 - Preliminary design calculations
Dedicated DC Automatic Emergency Aeration Backup System (Solar-Ready)
Tilapia Aquaculture Pilot Project, Kemaman, Terengganu.

Every input is tagged:
  [CLIENT] given in the design brief
  [VERIFIED] cross-checked against a manufacturer publication (see DBR-001 refs)
  [ASSUMED] engineering assumption - must be confirmed
  [TBD] missing input - placeholder only, result is indicative

Run:  python3 design_calcs.py  > design_calcs_output.txt
"""
import json, math

R = {}  # results collector (written to JSON for the report)

def h(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)

# ---------------------------------------------------------------- inputs
E_NOM_100 = 12.8 * 100          # Wh  [CLIENT] Sunpal 12.8 V 100 Ah
SOH_EOL   = 0.80                # [CLIENT] end-of-life state of health
DOD       = 0.80                # [CLIENT] max design depth of discharge
ETA_SYS   = 0.95                # [CLIENT] DC system efficiency (cabling, BP, shunt, battery discharge)
ETA_DCDC  = 0.87                # [ASSUMED] Orion-Tr 12/12-18 isolated at ~25 % load - confirm from Victron curve
DERATE    = SOH_EOL * DOD * ETA_SYS

# Emergency load schedule (battery-side W). Aerator rating is UNRESOLVED:
# retail listings quote ACO-006D as 35 W and as 55 W, both ~85 L/min @ 0 m.
AER_W = {"A (35 W listing)": 35.0, "B (55 W listing)": 55.0}
CRIT_AUX = [  # (tag, description, W, basis)
    ("PLC-001", "Smart relay / PLC 12 V incl. expansion", 2.0, "ASSUMED"),
    ("DO-001",  "Optical DO sensor + transmitter/controller", 3.0, "TBD"),
    ("ALM-001", "4G LTE GSM/SMS alarm unit (average)", 2.5, "ASSUMED"),
    ("K3",      "Interposing relay 'emergency air proven' (energised)", 0.5, "ASSUMED"),
    ("H2/H4",   "LED indicators: EMERG RUNNING + AC FAIL", 1.0, "ASSUMED"),
    ("ALM-002", "Beacon/sounder (10 min then silenced; averaged)", 0.5, "ASSUMED"),
    ("BP/BM",   "BatteryProtect x2 + BMV-712 self-consumption", 0.1, "ASSUMED"),
]
NONCRIT = [("RTR-001", "4G router (optional, shed at SOC 40 %)", 5.0, "ASSUMED")]
# K2 is de-energised during emergency (fail-safe) -> 0 W. K1A/K1B are AC coils -> 0 W on battery.

h("1. EMERGENCY LOAD SCHEDULE (battery side)")
aux = sum(x[2] for x in CRIT_AUX)
R["aux_W"] = aux
for k, w in AER_W.items():
    w_batt = w / ETA_DCDC
    tot = w_batt + aux
    R[f"load_{k[0]}"] = round(tot, 1)
    print(f"Case {k}: aerator {w:.0f} W / eta_DCDC {ETA_DCDC} = {w_batt:.1f} W"
          f" + critical aux {aux:.1f} W = {tot:.1f} W critical"
          f"  (+{NONCRIT[0][2]:.0f} W non-critical until shed)")
for t in CRIT_AUX + NONCRIT:
    print(f"   {t[0]:8s} {t[1]:55s} {t[2]:5.1f} W [{t[3]}]")

h("2. USABLE BATTERY ENERGY")
print(f"Derating = SOH {SOH_EOL} x DoD {DOD} x eta {ETA_SYS} = {DERATE:.3f}")
banks = {"12V 100Ah (1x)": 1280, "12V 200Ah (2x100Ah //)": 2560,
         "12V 300Ah (3x100Ah //)": 3840, "24V 100Ah (25.6V)": 2560}
R["usable"] = {}
for n, e in banks.items():
    u = e * DERATE
    R["usable"][n] = round(u, 1)
    print(f"{n:26s} nominal {e:5.0f} Wh -> usable {u:7.1f} Wh")

h("3. BACKUP DURATION (h) = usable Wh / battery-side load W")
loads = [35, 40, 50, 60, 80, round(R['load_A']), round(R['load_B'])]
R["duration"] = {}
print("Load W  " + "".join(f"{n[:14]:>16s}" for n in banks))
for p in loads:
    row = [banks[n] * DERATE / p for n in banks]
    R["duration"][p] = [round(x, 1) for x in row]
    flag = ["" if x >= 24 else ("*" if x >= 12 else "!") for x in row]
    print(f"{p:6d}  " + "".join(f"{x:14.1f}{f:2s}" for x, f in zip(row, flag)))
print("  ! = fails 12 h minimum   * = meets 12 h, misses 24 h target   blank = meets 24 h")

h("4. MINIMUM BATTERY CAPACITY (with 1.25 design margin)")
MARGIN = 1.25  # [ASSUMED] covers load uncertainty, temperature, ageing beyond EOL definition
R["min_cap"] = {}
for p in (50, 75):
    for t in (12, 24):
        e = p * t * MARGIN / DERATE
        R["min_cap"][f"{p}W_{t}h"] = round(e)
        print(f"{p} W x {t} h x {MARGIN} / {DERATE:.3f} = {e:6.0f} Wh nominal"
              f" = {e/12.8:5.0f} Ah @12.8 V = {e/25.6:5.0f} Ah @25.6 V")

h("5. RECHARGE DURATION (after a full design discharge at EOL)")
ETA_COUL = 0.98      # [ASSUMED] LiFePO4 coulombic/charge efficiency
STANDING_A = 1.0     # [ASSUMED] ~13 W control+monitoring load carried by charger on AC
ABS_H = 1.0          # [ASSUMED] absorption/taper allowance
R["recharge"] = {}
for name, ah_bank in (("100Ah", 100), ("200Ah", 200)):
    removed = ah_bank * SOH_EOL * DOD
    for chg in (20, 30):
        net = chg - STANDING_A
        t = removed / (net * ETA_COUL) * 0.9 + ABS_H   # 90 % in CC bulk, balance in taper
        R["recharge"][f"{name}_{chg}A"] = round(t, 1)
        print(f"{name} bank: removed {removed:.0f} Ah, charger {chg} A (net {net:.0f} A)"
              f" -> ~{t:.1f} h to full")

h("5b. REPEATED BLACKOUT - runtime of 2nd outage after partial recharge (2x100Ah, 75 W)")
P = 75
usable = 2560 * DERATE
for tr in (2, 4, 6):
    rec_wh = min(usable, (30 - STANDING_A) * ETA_COUL * tr * 13.2 * ETA_SYS)
    print(f"Recharge window {tr} h -> recovered ~{rec_wh:5.0f} Wh -> 2nd outage runtime"
          f" ~{rec_wh / P:4.1f} h")

h("6/7. CABLE SIZING & VOLTAGE DROP (copper, rho70 = 0.0225 ohm.mm2/m)")
RHO = 0.0225
cables = [  # (circuit, I design A, one-way m, mm2, V ref, limit %)
    ("BAT-001A/B -> F01 -> Q-DC1 -> +BUS", 80, 1.5, 35, 12.8, 1.5),
    ("CH-001 output -> F11 -> +BUS", 30, 1.5, 10, 13.6, 1.5),
    ("MPPT-001 output -> F12 -> +BUS (future, 20 A limit; 50 A check)", 50, 1.0, 16, 13.6, 1.5),
    ("+BUS -> F13 -> BP-001 -> DCDC-001", 30, 1.0, 10, 12.0, 1.5),
    ("DCDC-001 -> F22 -> P-002A (55 W @12.5 V)", 4.4, 10, 6, 12.5, 3.0),
    ("DCDC-001 -> F22 -> P-002A (alt. 4 mm2)", 4.4, 10, 4, 12.5, 3.0),
    ("PV-001 -> Q-PV1 -> MPPT-001 (future, Imp)", 13.5, 10, 6, 42.0, 3.0),
    ("+BUS -> F14 control sub-distribution", 6, 1.0, 2.5, 12.0, 2.0),
]
R["cables"] = []
for c, i, l, a, v, lim in cables:
    vd = 2 * l * i * RHO / a
    pct = 100 * vd / v
    R["cables"].append([c, i, l, a, round(vd, 3), round(pct, 2), lim])
    print(f"{c:50s} I={i:5.1f} A L={l:4.1f} m {a:4.1f} mm2 -> dV={vd:.3f} V"
          f" = {pct:4.2f} % {'OK' if pct <= lim else 'EXCEEDS ' + str(lim) + ' %'}")

h("8. PROTECTION COORDINATION (Ib <= In <= Iz ; fuse breaking capacity >= Ipsc)")
R_INT = 0.008   # [ASSUMED] ohm, typical 100 Ah LFP cell-string + BMS + terminals; obtain from Sunpal
ipsc = 13.4 / R_INT
R["ipsc"] = round(ipsc)
print(f"Prospective short-circuit per battery ~13.4 V / {R_INT} ohm = {ipsc:,.0f} A (each)"
      f"; paralleled bus fault ~{2*ipsc:,.0f} A  [ASSUMED - obtain from manufacturer]")
print("=> terminal fuses must be battery-terminal type (e.g. MRBF/Class T) with Icu well above this.")
prot = [("F01A/B", "battery terminal", 80, 100, 35), ("F11", "charger 12/30", 30, 40, 10),
        ("F12", "MPPT 100/50", 50, 60, 16), ("F13", "BP-001/DCDC-001", 30, 40, 10),
        ("F22", "P-002A aerator", 4.4, 10, 6), ("F14", "control bus", 6, 10, 2.5),
        ("F15", "BP-002 non-critical", 5, 10, 2.5)]
IZ = {2.5: 24, 4: 32, 6: 41, 10: 57, 16: 76, 25: 101, 35: 125}  # [ASSUMED] PVC/XLPE flex in enclosure, 45 C, single circuit, derated
for t, d, ib, inn, a in prot:
    ok = ib <= inn <= IZ[a]
    print(f"{t:7s} {d:22s} Ib={ib:5.1f} A  In={inn:4d} A  Iz({a} mm2)~{IZ[a]:3d} A -> {'OK' if ok else 'CHECK'}")

h("9. DC SWITCHING DEVICE RATINGS")
I_run_55 = 55 / 12.5
print(f"P-002A run current (55 W @ 12.5 V regulated): {I_run_55:.1f} A")
print(f"Motor start (assumed 5-8 x run, <0.5 s): {5*I_run_55:.0f}-{8*I_run_55:.0f} A at DCDC output")
print("BP-001 (65 A cont / 250 A 30 s [VERIFIED]) switches the DCDC input electronically - no arcing contact.")
print("DCDC-001 Orion-Tr 12/12-18 output 18 A [VERIFIED] -> start current is current-limited; CONFIRM pump starts at limit.")
print("K2 switches only BP-001 remote input (signal level) -> 2 A general purpose relay adequate.")

h("10. COMBINED CHARGE CURRENT")
mppt_max = 580 / 14.2
print(f"MPPT-001 theoretical max output 580 W / 14.2 V = {mppt_max:.0f} A (limited by unit to 50 A)")
print(f"CH-001 12/30 + MPPT-001 unrestricted = {30 + mppt_max:.0f} A")
print("Recommended configured limit: CH-001 30 A + MPPT-001 20 A = 50 A total (= 0.25 C of 200 Ah bank, "
      "= 0.5 C of ONE 100 Ah battery if the other BMS has opened). Confirm against Sunpal BMS rating.")
R["charge_total"] = 50

h("11. PV COMPATIBILITY (JKM580N-72HL4 family, values TO BE VERIFIED on exact datasheet)")
VOC, ISC, VMP = 52.0, 14.2, 42.9     # [ASSUMED typical] confirm from exact module datasheet
BVOC = -0.0025                       # [VERIFIED family] -0.25 %/C
T_MIN = 15                           # [ASSUMED] lowest cell temp, Kemaman pre-dawn
for ns in (1, 2):
    vmax = ns * VOC * (1 + BVOC * (T_MIN - 25))
    print(f"{ns}S: Voc,max @ {T_MIN} C = {vmax:.1f} V vs MPPT 100 V limit [VERIFIED] -> "
          f"{'OK' if vmax < 100 else 'NOT PERMITTED'}")
for np_ in (1, 2):
    print(f"{np_}P: Isc x 1.25 = {np_*ISC*1.25:.1f} A vs MPPT max PV Isc 60 A [VERIFIED] -> OK")
vmp_hot = VMP * (1 - 0.0029 * (70 - 25))
print(f"Vmp @ 70 C cell ~ {vmp_hot:.1f} V > Vbat + 5 V start threshold -> OK")
print(f"Nominal PV power at 12 V: 700 W [VERIFIED] -> 1 x 580 W OK; 2 x 580 W only on 24 V bus (1400 W)")

h("12. THERMAL (enclosure temperature rise, simplified IEC TR 60890 approach)")
loss = {"CH-001 12/30 @ full output (eta~0.93)": 30 * 14.2 * (1 / 0.93 - 1),
        "DCDC-001 @ 55 W out (eta 0.87)": 55 / 0.87 - 55,
        "MPPT-001 @ 20 A (eta~0.97)": 20 * 14 * (1 / 0.97 - 1),
        "BP-001/002, fuses, busbars, shunt": 4.0}
ptot = sum(loss.values())
for k, v in loss.items():
    print(f"   {k:42s} {v:5.1f} W")
k_eff, area = 4.5, 1.32     # [ASSUMED] W/m2K painted/GRP enclosure; 600x800x300 wall-mounted effective area
dT = ptot / (k_eff * area)
R["thermal"] = [round(ptot, 1), round(dT, 1)]
print(f"Total {ptot:.0f} W -> sealed enclosure dT ~ {dT:.0f} K; with 35 C shade ambient -> ~{35+dT:.0f} C internal"
      f" + solar gain if unshaded. => ventilated (louvred, IP54) battery/charger cabinet in shade.")

h("13. OXYGEN BALANCE - biomass one P-002A can sustain (INDICATIVE ONLY)")
Q0 = 85.0          # L/min @ 0 m [retail listing, unverified]
Q_FRAC = 0.60      # [ASSUMED] fraction of free-air flow delivered at ~0.8-1.0 m submergence incl. diffuser loss - needs pump curve
O2_PER_M3 = 0.21 * 1.33   # kg O2 per m3 air (21 % v/v, O2 density ~1.33 kg/m3)
T = 29.0; CS_T = 7.7; CS20 = 9.09; C_OP = 4.0; ALPHA = 0.9; THETA = 1.024   # [ASSUMED] fresh water
field = (CS_T - C_OP) / CS20 * THETA ** (T - 20) * ALPHA
q = Q0 * Q_FRAC * 60 / 1000
o2 = q * O2_PER_M3 * 1000   # g/h supplied in air
print(f"Air delivered ~{q:.2f} m3/h -> {o2:.0f} g O2/h in air stream; field transfer factor {field:.2f}")
R["o2"] = {}
for sote in (0.015, 0.025, 0.04):
    otr = o2 * sote * field
    row = [otr / d for d in (0.12, 0.20, 0.30)]
    R["o2"][sote] = [round(otr, 1)] + [round(x) for x in row]
    print(f"SOTE {sote*100:.1f} %: OTR {otr:5.1f} g/h -> biomass @120/200/300 mg O2/kg/h ="
          f" {row[0]:4.0f} / {row[1]:4.0f} / {row[2]:4.0f} kg")
print("=> One unit plausibly supports only ~20-130 kg of tilapia. Final sizing REQUIRES tank volume,"
      " depth, biomass, temperature, diffuser type and pump curve.")

with open(__file__.replace(".py", "_results.json"), "w") as f:
    json.dump(R, f, indent=1, default=str)
