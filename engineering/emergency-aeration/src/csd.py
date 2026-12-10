#!/usr/bin/env python3
"""Generates TIL-PILOT-EL-CSD-002 Rev 00 - control schematic (relay logic & fail-safe) A3 SVG."""
import sys, textwrap
from svglib import *

s = Svg()
LP, LN = 32, 166       # ladder rails (+12 V, 0 V)
CW = 0.32              # control wire width
CC = "#000"

def box(x, y, w, h, title):
    s.rect(x, y, w, h, c=GRY, sw=0.25)
    s.rect(x, y, w, 4.4, c=GRY, sw=0.25, fill="#f2f2f2")
    s.text(x + 1.5, y + 3.1, title, size=2.0, weight="bold")

def wire(x1, x2, y): s.line(x1, y, x2, y, c=CC, w=CW)

def no(x, y, top="", bot="", c=CC):
    """NO contact occupying x..x+8"""
    wire(x, x + 2.5, y); wire(x + 5.5, x + 8, y)
    s.line(x + 2.5, y + 1.6, x + 2.5, y - 1.6, c=c, w=CW); s.line(x + 5.5, y + 1.6, x + 5.5, y - 1.6, c=c, w=CW)
    if top: s.text(x + 4, y - 2.5, top, size=1.4, anchor="middle", weight="bold")
    if bot: s.text(x + 4, y + 3.6, bot, size=1.25, anchor="middle", c=GRY)

def nc(x, y, top="", bot=""):
    no(x, y, top, bot); s.line(x + 1.6, y + 2.2, x + 6.4, y - 2.2, c=CC, w=CW)

def coil(x, y, t, bot=""):
    wire(x, x + 2, y); s.rect(x + 2, y - 1.9, 7, 3.8, c=CC, sw=0.35, fill="#fff"); wire(x + 9, x + 11, y)
    s.text(x + 5.5, y + 0.6, t, size=1.45, anchor="middle", weight="bold")
    if bot: s.text(x + 5.5, y + 3.8, bot, size=1.25, anchor="middle", c=GRY)

def lamp(x, y, t, bot=""):
    wire(x, x + 3, y); s.circle(x + 5, y, 2, c=CC, sw=0.3, fill="#fff")
    s.line(x + 3.6, y - 1.4, x + 6.4, y + 1.4, c=CC, w=0.25); s.line(x + 3.6, y + 1.4, x + 6.4, y - 1.4, c=CC, w=0.25)
    wire(x + 7, x + 11, y)
    s.text(x + 5, y - 2.8, t, size=1.4, anchor="middle", weight="bold")
    if bot: s.text(x + 5, y + 4.2, bot, size=1.25, anchor="middle", c=GRY)

def fuse(x, y, t):
    s.fuse_h(x, y, c=CC, L=6); s.text(x + 3, y - 2.2, t, size=1.35, anchor="middle", weight="bold")

def rung(y, n, elems, note=""):
    """elems: list of (kind, args); coil/lamp is last, right-aligned to LN"""
    s.text(LP - 3.5, y + 0.5, str(n), size=1.5, anchor="end", c=GRY)
    s.dot(LP, y, c=CC, r=0.55)
    x = LP + 2; wire(LP, x, y)
    *contacts, load = elems
    for k, a in contacts:
        {"no": no, "nc": nc, "fuse": fuse}[k](x, y, *a); x += 8 if k != "fuse" else 6
        wire(x, x + 3, y); x += 3
    xl = LN - 13
    wire(x, xl, y)
    {"coil": coil, "lamp": lamp}[load[0]](xl, y, *load[1])
    wire(xl + 11, LN, y); s.dot(LN, y, c=CC, r=0.55)
    if note:
        s.text(LN + 2, y + 0.5, note, size=1.3, c=SIG)

# ------------------------------------------------------------------ ladder
box(23, 13, 150, 196, "A. 12 V DC HARDWIRED FAIL-SAFE CIRCUIT (TB-DC1)")
s.line(LP, 20, LP, 168, c=DC, w=0.6); s.line(LN, 20, LN, 168, c=CC, w=0.6)
s.text(LP, 19.0, "L+ 12.8 V (F34 / F35)", size=1.45, anchor="middle", c=DC, weight="bold")
s.text(LN, 19.0, "0 V (-BUS)", size=1.45, anchor="middle", weight="bold")

Y = 28
rung(Y, 1, [("fuse", ("F34 2A",)), ("no", ("HS-001", "AUTO")), ("no", ("K1A", "13-14")), ("no", ("FS-001L", "air OK")),
            ("no", ("PLC Q1", "verified")), ("coil", ("K2", "permissive"))])
s.text(LP + 2, Y + 7.6, "K2 energised = STANDBY. ANY open element (incl. loss of supply / PLC / F34) de-energises K2 = EMERGENCY RUN.", size=1.3, c=SIG)
s.text(LP + 2, Y + 9.4, "FS-001L hardwired in series so air loss stops K2 even if PLC output welds closed.", size=1.3, c=SIG)

# BP-001 remote loop (separate potential, BP terminals)
Y2 = 47
s.text(LP - 3.5, Y2 + 0.5, "2", size=1.5, anchor="end", c=GRY)
s.rect(LP + 4, Y2 - 3.5, 12, 7, c=DC, sw=0.35); s.text(LP + 10, Y2 + 0.6, "BP-001 H", size=1.3, anchor="middle", c=DC, weight="bold")
wire(LP + 16, LP + 30, Y2); nc(LP + 30, Y2, "K2", "21-22 NC"); wire(LP + 38, LN - 16, Y2)
s.rect(LN - 16, Y2 - 3.5, 12, 7, c=DC, sw=0.35); s.text(LN - 10, Y2 + 0.6, "BP-001 L", size=1.3, anchor="middle", c=DC, weight="bold")
s.dot(LP + 22, Y2, c=CC, r=0.5); s.dot(LP + 60, Y2, c=CC, r=0.5)
s.pl([(LP + 22, Y2), (LP + 22, Y2 + 7), (LP + 37, Y2 + 7)], c=CC, w=CW); no(LP + 37, Y2 + 7, "HS-001", "HAND / TEST")
s.pl([(LP + 45, Y2 + 7), (LP + 60, Y2 + 7), (LP + 60, Y2)], c=CC, w=CW)
s.text(LP + 66, Y2 + 6.2, "H-L bridged = BP-001 ON = DCDC-001 + P-002A RUN", size=1.3, c=SIG)
s.text(LP + 66, Y2 + 8.0, "(Victron remote input; LVD still active - BMS never bypassed)", size=1.3, c=SIG)

rung(64, 3, [("fuse", ("F34 2A",)), ("no", ("FS-002", "PSL P>set")), ("coil", ("K3", "air proven"))], "")
rung(74, 4, [("fuse", ("F37 1A",)), ("no", ("BM-001", "relay")), ("coil", ("K4", "low SOC"))], "")
s.text(LP + 2, 79.4, "BM-001 relay set to CLOSE at SOC <= 40 % (configurable). K4 multiplies the single BMV relay contact.", size=1.3, c=SIG)
rung(88, 5, [("fuse", ("F35 1A",)), ("no", ("K2", "13-14")), ("lamp", ("H1", "PRIMARY OK - G"))])
rung(98, 6, [("fuse", ("F35 1A",)), ("no", ("K3", "13-14")), ("lamp", ("H2", "EMERG RUN - R"))])
rung(108, 7, [("fuse", ("F35 1A",)), ("no", ("K4", "13-14")), ("lamp", ("H3", "LOW SOC - A"))])
rung(118, 8, [("fuse", ("F35 1A",)), ("nc", ("K1B", "31-32")), ("lamp", ("H4", "AC FAIL - A"))])
rung(128, 9, [("fuse", ("F35 1A",)), ("lamp", ("H5", "DC CTRL OK - W"))])
rung(138, 10, [("fuse", ("F36 2A",)), ("no", ("PLC Q3", "")), ("lamp", ("ALM-002", "beacon+sounder"))])
# BP-002 enable
Y3 = 150
s.text(LP - 3.5, Y3 + 0.5, "11", size=1.5, anchor="end", c=GRY)
s.rect(LP + 4, Y3 - 3.5, 12, 7, c=DC, sw=0.35); s.text(LP + 10, Y3 + 0.6, "BP-002 H", size=1.3, anchor="middle", c=DC, weight="bold")
wire(LP + 16, LP + 30, Y3); no(LP + 30, Y3, "PLC Q4", "enable"); wire(LP + 38, LN - 16, Y3)
s.rect(LN - 16, Y3 - 3.5, 12, 7, c=DC, sw=0.35); s.text(LN - 10, Y3 + 0.6, "BP-002 L", size=1.3, anchor="middle", c=DC, weight="bold")
s.text(LP + 2, Y3 + 7.0, "Q4 opens at low SOC (I7) -> non-critical loads shed. PLC failure also sheds them (fail-safe for battery).", size=1.3, c=SIG)
# PLC supply
rung(164, 12, [("fuse", ("F31 2A",)), ("coil", ("PLC-001", "L+/M supply"))])

# AC monitoring rungs
s.line(23, 172, 173, 172, c=GRY, w=0.2)
s.text(25, 176.0, "230 V AC MONITORING RELAYS (DB-001)", size=1.8, weight="bold")
for i, (src, ff, k, t) in enumerate((("Q1 load side (P-001 cct)", "F-K1A 2A", "K1A", "2PDT, 230 VAC coil"),
                                    ("Q3 (TNB supply)", "F-K1B 2A", "K1B", "4PDT, 230 VAC coil"))):
    y = 184 + i * 11
    s.text(LP - 3.5, y + 0.5, str(13 + i), size=1.5, anchor="end", c=GRY)
    s.text(LP - 1, y - 2.6, "L", size=1.4, weight="bold"); s.text(LN + 0.6, y - 2.6, "N", size=1.4, weight="bold")
    wire(LP, LP + 2, y); fuse(LP + 2, y, ff); wire(LP + 8, LN - 13, y); coil(LN - 13, y, k, t); wire(LN - 2, LN, y)
    s.text(LP + 12, y - 1.2, src, size=1.3, c=GRY)
s.line(LP, 182, LP, 197, c=CC, w=0.5); s.line(LN, 182, LN, 197, c=CC, w=0.5)
s.text(LP + 2, 203.5, "K1A/K1B contact allocation: K1A 13-14 rung 1, 23-24 PLC I2.  K1B 11-14 PLC I1, 21-22 GSM DI1 (NC), 31-32 H4 (NC), 41-44 spare.", size=1.3, c=SIG)
s.text(LP + 2, 205.6, "K3 13-14 H2, 23-24 PLC I5, 33-34 GSM DI2.  K4 13-14 H3, 23-24 PLC I7 (NC), 33-34 GSM DI4.  K2 13-14 H1, 21-22 BP-001 remote.", size=1.3, c=SIG)

# HS-001 contact table
box(23, 212, 150, 73, "B. HS-001 SELECTOR, GSM INPUTS & SET-POINTS")
tx = 26
rows = [("HS-001 contact", "AUTO", "TEST", "HAND"), ("a: rung 1 (K2 chain)", "X", "-", "-"),
        ("b: rung 2 (bridge BP-001 H-L)", "-", "X", "X"), ("c: PLC I8 'AUTO'", "X", "-", "-"), ("d: PLC I12 'TEST'", "-", "X", "-")]
for i, r in enumerate(rows):
    y = 220 + i * 3.1
    for j, c in enumerate(r):
        s.text(tx + (0 if j == 0 else 34 + j * 10), y, c, size=1.35, weight="bold" if i == 0 else "normal", anchor="start" if j == 0 else "middle")
s.text(tx, 236.2, "3-position maintained, padlockable in AUTO. No OFF position (an OFF left selected would defeat the fail-safe).", size=1.25, c=SIG)
s.text(tx, 238.0, "Isolation for maintenance is by Q-DC2 (lockable) whose aux contact (PLC I9) raises 'EMERGENCY AERATOR ISOLATED' alarm + SMS.", size=1.25, c=SIG)
g = ["GSM ALM-001 (4 dry-contact inputs, own backup battery, 4G LTE):",
     "DI1  K1B 21-22 NC   TNB SUPPLY FAILED           (independent of PLC)",
     "DI2  K3 33-34 NO    EMERGENCY AERATION RUNNING  (independent of PLC)",
     "DI3  PLC Q2 NO      COMMON FAULT (Q2 energised = healthy; alarm on OPEN)",
     "DI4  K4 33-34 NO    BATTERY LOW SOC             (independent of PLC)",
     "+ module power-fail alarm, daily heartbeat SMS, >= 3 recipients, call-out escalation."]
for i, t in enumerate(g):
    s.text(tx, 243 + i * 2.5, t, size=1.32, weight="bold" if i == 0 else "normal", c="#000")
sp = ["PRELIMINARY SET-POINTS (adjustable, TBC at commissioning):",
      "DO-001: emergency start < 4.0 mg/L; reset >= 5.0 mg/L for 10 min; sensor fault (<3.6 / >21 mA) = DO LOW",
      "FS-001L: low air pressure = 50 % of normal line pressure (TBD), 10 s delay;  FS-001H: blocked = 130 % (TBD), 30 s",
      "FS-002: emergency air proven = 50 % of measured P-002A line pressure (TBD)",
      "BP-001 LVD 11.0 V / restart 12.6 V (TBC vs BMS UVP);  BM-001 relay: close SOC <= 40 %, open SOC >= 60 %",
      "Timers: T1 TNB stable 120 s; T2 primary air verified 300 s; T3 DO verified 600 s; T4 fail-to-start 30 s"]
for i, t in enumerate(sp):
    s.text(tx, 260 + i * 2.5, t, size=1.32, weight="bold" if i == 0 else "normal")

# ------------------------------------------------------------------ right: I/O + logic + failure analysis
box(177, 13, 141, 74, "C. PLC-001 I/O ASSIGNMENT (smart relay 12 V DC, 8DI/4DO + 4DI/4DO expansion)")
io = [("I1", "K1B 11-14", "TNB present", "1 = OK"), ("I2", "K1A 23-24", "Primary aerator circuit live", "1 = OK"),
      ("I3", "FS-001L", "Primary air pressure above low limit", "1 = OK"), ("I4", "FS-001H", "Primary air not blocked (below high limit)", "1 = OK"),
      ("I5", "K3 23-24", "Emergency air proven (FS-002)", "1 = running"), ("I6", "DO-001 R1", "DO above threshold (relay energised)", "1 = OK"),
      ("I7", "K4 23-24 NC", "Battery SOC above alarm level", "1 = OK"), ("I8", "HS-001 c", "Selector in AUTO", "1 = AUTO"),
      ("I9", "Q-DC2 aux", "Emergency aerator circuit not isolated", "1 = OK"), ("I10", "DO-001 R2", "DO sensor healthy", "1 = OK"),
      ("I11", "S2 push-button", "Alarm reset / lamp test", "pulse"), ("I12", "HS-001 d", "Selector in TEST", "1 = TEST"),
      ("Q1", "-> rung 1", "PRIMARY AERATION VERIFIED (energise to hold standby)", ""), ("Q2", "-> GSM DI3", "COMMON HEALTHY (de-energise on any fault)", ""),
      ("Q3", "-> rung 10", "Beacon / sounder ALM-002", ""), ("Q4", "-> rung 11", "Non-critical load enable (BP-002)", "")]
for i, (a, b, c, d) in enumerate(io):
    y = 21 + i * 4.05
    s.text(180, y, a, size=1.45, weight="bold"); s.text(188, y, b, size=1.4); s.text(210, y, c, size=1.4); s.text(300, y, d, size=1.35, c=GRY)
    if i == 11: s.line(178, y + 1.6, 317, y + 1.6, c=GRY, w=0.15)
s.text(180, 21 + 16 * 4.05, "All inputs wired 'closed = healthy' (fail-safe): broken wire or lost sensor supply reads as a fault.", size=1.3, c=SIG)

box(177, 90, 141, 110, "D. CONTROL SEQUENCE (PLC-001 function blocks)")
seq = [
 "**D1  NORMAL", "Q1 = 1 -> K2 energised -> BP-001 OFF (P-002A standby). CH-001 floats battery. Q2 = 1. H1 on.",
 "**D2  EMERGENCY START - Q1 drops (5 s debounce) on ANY of:",
 "I1 = 0 TNB lost  |  I2 = 0 primary circuit dead/tripped  |  I3 = 0 > 10 s air loss  |  I4 = 0 > 30 s blocked diffuser",
 "I6 = 0 DO < 4.0 mg/L  |  I10 = 0 DO sensor fault  |  I8 = 0 not AUTO  |  I12 = 1 TEST  |  weekly exercise.",
 "Hardwired (no PLC needed): TNB loss / primary circuit loss via K1A, air loss via FS-001L, PLC or F34 failure.",
 "**D3  RUN VERIFICATION", "If K2 de-energised and I5 = 0 after T4 = 30 s -> CRITICAL 'EMERGENCY AERATOR FAIL' (Q2 = 0, Q3 = 1).",
 "If Q1 = 1 and I5 = 1 > 60 s -> 'UNEXPECTED RUN' (K2 coil open or K2 NC welded, BP-001 failed ON).",
 "**D4  RETURN TO STANDBY - Q1 = 1 only when ALL true continuously:",
 "I1 = 1 for T1 = 120 s (TNB stable)  AND  I2 = 1  AND  I3 = 1 & I4 = 1 for T2 = 300 s (primary air verified)",
 "AND  I6 = 1 & I10 = 1 for T3 = 600 s (DO >= 5.0 mg/L)  AND  I8 = 1  AND  I12 = 0.  Any dropout restarts the timers.",
 "If DO-001 is in fault, D4 is blocked -> P-002A keeps running alongside P-001 (safe; on TNB the charger carries it).",
 "**D5  LOW BATTERY", "I7 = 0 (SOC <= 40 %): Q4 = 0 sheds non-critical loads, alarm + SMS (GSM DI4 direct). P-002A continues",
 "until BP-001 LVD; BMS UVP remains the final, never-bypassed protection. GSM backup battery sends final alarm.",
 "**D6  WEEKLY EXERCISE (e.g. Tue 10:00, TNB present): Q1 = 0 for 5 min, check I5 within 30 s, log result + SMS on failure.",
 "**D7  TEST (HS-001 TEST): forces RUN via rung 2 and drops K2; Q2 stays 1 for 60 min then 'LEFT IN TEST' alarm.",
 "**D8  HAND: forces RUN via rung 2 independent of K2/PLC. 'NOT IN AUTO' alarm after 60 min.",
 "**D9  ALARM RESET (S2): silences ALM-002; latched alarms clear only when the cause has cleared.",
]
y = 97.5
for t in seq:
    b = t.startswith("**")
    s.text(180 if b else 183, y, t[2:] if b else t, size=1.36, weight="bold" if b else "normal")
    y += 2.35 if not b else 2.45
if y > 200: print("WARN seq overflow", y, file=sys.stderr)

box(177, 203, 141, 82, "E. SINGLE-FAILURE CHECK (fail-safe verification)")
fm = [("Failure", "Effect on fish", "Detection"),
      ("TNB supply lost", "P-002A starts (K1A, K2 hardwired)", "H4, GSM DI1+DI2"),
      ("Primary aerator seized / hose burst", "FS-001L opens rung 1 -> RUN", "PLC alarm, GSM DI2+DI3"),
      ("Diffuser blocked (pressure high)", "FS-001H via PLC -> RUN", "PLC alarm, GSM DI3"),
      ("PLC-001 dead / F31 blown", "Q1 opens -> RUN; Q2 opens", "GSM DI3 + DI2"),
      ("F34 blown / K2 coil open-circuit", "K2 de-energised -> RUN", "'unexpected run' D3, GSM DI2"),
      ("K2 NC contact welded", "P-002A runs continuously (safe)", "'unexpected run' D3"),
      ("K2 NC contact fails to make", "HS-001 HAND bridges BP-001", "fail-to-start D3, weekly test"),
      ("BP-001 / DCDC-001 / P-002A fails", "NO EMERGENCY AIR (residual risk)", "fail-to-start D3 + SMS; spares"),
      ("DO-001 fouled / failed", "RUN (sensor fault = DO low)", "PLC alarm, GSM DI3"),
      ("FS-002 failed", "aerator unaffected; false alarm", "weekly exercise"),
      ("Battery BMS trips (one pack)", "other pack continues (2 x 100 Ah)", "BM-001 current/voltage"),
      ("Both BMS / F01 open", "total DC loss (residual risk)", "GSM own battery: power-fail SMS"),
      ("Internet / 4G lost", "none on control", "heartbeat SMS missing; local beacon")]
for i, r in enumerate(fm):
    y = 211 + i * 3.2
    for j, c in enumerate(r):
        s.text((180, 228 + 9, 280)[j] if j else 180, y, c, size=1.33, weight="bold" if i == 0 else "normal",
               c="#b00000" if "NO EMERG" in c or "total DC" in c else "#000")
    if i == 0: s.line(178, y + 1.2, 317, y + 1.2, c=GRY, w=0.15)
s.text(180, 211 + 14 * 3.2 + 0.4, "Residual single points: BP-001, DCDC-001, P-002A, common bus. Mitigate: P-002B second", size=1.3, c=SIG)
s.text(180, 211 + 14 * 3.2 + 2.3, "aerator on own fuse, spare DCDC/BP on site, weekly exercise, optional BP bypass (DBR-001 sect. 10).", size=1.3, c=SIG)

# ------------------------------------------------------------------ right column: legend + notes
LX, LY = 320, 10
s.rect(LX, LY, 90, 58, sw=0.4)
s.text(LX + 1.5, LY + 3.6, "LEGEND", size=2.2, weight="bold"); s.line(LX, LY + 5, LX + 90, LY + 5, w=0.25)
yy = LY + 11
no(LX + 3, yy); s.text(LX + 15, yy + 0.6, "Normally-open contact (shown de-energised)", size=1.45); yy += 6
nc(LX + 3, yy); s.text(LX + 15, yy + 0.6, "Normally-closed contact (shown de-energised)", size=1.45); yy += 6
coil(LX + 1, yy, "K"); s.text(LX + 15, yy + 0.6, "Relay coil / device supply", size=1.45); yy += 6
lamp(LX + 1, yy, ""); s.text(LX + 15, yy + 0.6, "Indicator lamp (LED, 12 V DC)", size=1.45); yy += 6
fuse(LX + 3, yy, ""); s.text(LX + 15, yy + 0.6, "Fuse (TB-DC1 fused terminal)", size=1.45); yy += 6
s.rect(LX + 3, yy - 2.5, 9, 5, c=DC, sw=0.35); s.text(LX + 15, yy + 0.6, "Terminal of power device (BP remote H / L)", size=1.45); yy += 6
s.dot(LX + 7, yy, c=CC, r=0.55); s.line(LX + 3, yy, LX + 11, yy, c=CC, w=CW); s.text(LX + 15, yy + 0.6, "Connection / junction", size=1.45); yy += 5
s.text(LX + 1.5, yy + 0.6, "Blue text = functional description only (not wiring).", size=1.35, c=SIG)

NX, NY = 320, 70
s.rect(NX, NY, 90, 142, sw=0.4)
s.text(NX + 1.5, NY + 3.6, "NOTES", size=2.2, weight="bold"); s.line(NX, NY + 5, NX + 90, NY + 5, w=0.25)
notes = [
 "Fail-safe principle: the emergency aerator is commanded by REMOVING energy. K2 must be energised to keep P-002A in standby; every credible failure of the control chain therefore results in emergency aeration.",
 "No DC motor current is switched by relay contacts. P-002A is switched electronically by BP-001 remote input (signal level), eliminating DC arc / contact-welding risk on the power path.",
 "BP-001 remote H/L logic per Victron Smart BatteryProtect manual: ON when H and L are bridged (or L pulled to -, or H high). Confirm terminal use and remote mode setting at detailed design (TBV).",
 "Relays: K2, K3, K4 12 V DC coil (operate <= 9.6 V, TBC), sealed, plug-in with LED and mechanical indicator, gold-flash contacts for low-level signals. K1A/K1B 230 V AC coil, same family.",
 "PLC-001 shown as a generic 12 V DC smart relay with relay outputs (e.g. Siemens LOGO! 12/24RCE + DM8 12/24R or equivalent). Verify supply range covers 10.0-14.6 V and brown-out behaviour.",
 "DO-001 controller must provide two relays: R1 DO alarm (energised when DO OK, with hysteresis) and R2 sensor fault (energised when healthy).",
 "FS-001L and FS-001H may be one pressure transmitter with two trip relays, or two pressure switches. Set-points TBD from measured line pressure at commissioning.",
 "Timers and set-points are preliminary and shall be validated with the farm operator against biomass, water temperature and aquaculture references (DBR-001).",
 "All terminals in CP-001 shall be labelled to match this drawing. Wire colours per MS IEC 60446 / IEC 60445 identification (TBC by designer).",
 "This drawing is preliminary and NOT for construction. Read with TIL-PILOT-EL-SLD-001 and DBR-001.",
]
ny = NY + 8.6
for i, n in enumerate(notes, 1):
    for j, t in enumerate(textwrap.wrap(n, 78)):
        s.text(NX + 1.5, ny, f"{i}." if j == 0 else "", size=1.38, weight="bold"); s.text(NX + 5, ny, t, size=1.38); ny += 1.72
    ny += 0.55
if ny > NY + 142: print("WARN notes overflow", ny, file=sys.stderr)

frame_and_titleblock(s, ["DEDICATED DC AUTOMATIC EMERGENCY AERATION", "BACKUP SYSTEM - CONTROL SCHEMATIC", "RELAY LOGIC & FAIL-SAFE OPERATION"],
                     "TIL-PILOT-EL-CSD-002", "CSD", "SLD-001 single line diagram; DBR-001 design basis; REG-001 registers")
out = sys.argv[1] if len(sys.argv) > 1 else "TIL-PILOT-EL-CSD-002_R00.svg"
open(out, "w").write(s.svg("TIL-PILOT-EL-CSD-002 Rev 00 - Control Schematic"))
print("written", out, "notes end", round(ny, 1))
