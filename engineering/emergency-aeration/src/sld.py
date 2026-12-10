#!/usr/bin/env python3
"""Generates TIL-PILOT-EL-SLD-001 Rev 00 (A3 landscape SVG)."""
import textwrap, sys
from svglib import *

s = Svg()
FUT = DASH_FUT

def lbl(x, y, lines, size=1.6, lh=None, **kw):
    lines = [(t[2:],) if t.startswith("**") else t for t in lines]
    return s.mtext(x, y, lines, size=size, lh=lh or size * 1.22, **kw)

def zone(x, y, w, h, title, dash=DASH_BOX, c=GRY):
    s.rect(x, y, w, h, c=c, sw=0.2, dash=dash)
    s.rect(x, y, 1.25 * len(title) * 1.02 + 3, 4.2, c=c, sw=0.2, fill="#f2f2f2")
    s.text(x + 1.5, y + 3.0, title, size=2.0, weight="bold", c="#222")

# =============================================================== ZONES
zone(23, 13, 211, 88, "ZONE 1 - AC POWER CIRCUIT  230 V AC, 1P+N, 50 Hz")
zone(238, 13, 79, 88, "ZONE 2 - FUTURE SOLAR (DASHED)", dash="3,1.5", c=DC)
zone(23, 104, 294, 117, "ZONE 3 - DC POWER CIRCUIT  12.8 V DC NOMINAL (OPERATING 10.0-14.6 V)")
zone(23, 224, 294, 61, "ZONE 4 - CONTROL, INSTRUMENTATION & PROCESS AIR (SIGNALS DASHED BLUE)")

# =============================================================== ZONE 1  AC
yi = 28
# TNB source
s.circle(30, yi, 3.6)
s.add(f'<path d="M 27.8 {yi} q 1.1 -1.8 2.2 0 t 2.2 0" fill="none" stroke="#000" stroke-width="0.3"/>')
lbl(25.5, 35.5, ["**PS-001 TNB SUPPLY", "230 V 1P+N 50 Hz", "Earthing: TT (TBC TNB)", "PSCC: TBD kA", "Max demand: TBD A"])
s.line(33.6, yi, 41, yi)
s.rect(41, yi - 3.5, 8, 7); s.text(45, yi + 0.7, "kWh", size=1.7, anchor="middle", weight="bold")
lbl(41, 35.5 + 0 * 2, [], size=1.5)
s.line(49, yi, 56, yi)
s.switch_h(56, yi, L=8, kind="isolator")
s.line(64, yi, 72, yi)
s.switch_h(72, yi, L=8, kind="breaker")
s.rcd_mark_h(83, yi)
s.line(80, yi, 100, yi)
lbl(47, 21.0, ["TNB METER", "(BY TNB)"], size=1.45, anchor="middle")
lbl(52.5, 35.5, ["**Q-001 MAIN SWITCH", "2P 63 A (TBC)", "AC-22A, lockable"], size=1.5)
lbl(74.5, 35.5, ["**RCCB-001", "2P 63 A, 100 mA", "Type A, S (TBC)"], size=1.5)
# busbar
YB = 46
s.line(100, yi, 100, YB)
s.line(100, YB, 228, YB, w=W_BUS)
s.text(130, YB - 2.0, "DB-001  230 V AC BUSBAR 63 A (IEC 61439-3, IP65 enclosure)", size=1.6, weight="bold")

# SPD branch x=108
x = 108
s.dot(x, YB); s.line(x, YB, x, 50)
s.switch_v(x, 50, L=7, kind="breaker"); s.line(x, 57, x, 61)
s.rect(x - 2.6, 61, 5.2, 7, fill="#fff")
s.pl([(x - 1.2, 62.5), (x + 0.4, 64.2), (x - 0.4, 64.8), (x + 1.2, 66.6)], w=0.25)
s.line(x, 68, x, 92, c=PE, w=0.35)
lbl(104.0, 51.5, ["**F-SPD", "MCB 2P C20 (per", "SPD mfr, TBC)"], size=1.45, anchor="end")
lbl(104.0, 62.0, ["**SPD-001", "Type 2, 1P+N", "In 20 kA, Up<=1.5 kV", "IEC 61643-11 (TBC)"], size=1.45, anchor="end")

# Q1 primary aerator x=126
x = 126
s.dot(x, YB); s.line(x, YB, x, 49)
s.switch_v(x, 49, L=8, kind="breaker"); s.rcd_mark_v(x, 59.5)
s.line(x, 57, x, 68)
lbl(x + 3, 51.0, ["**Q1 RCBO 1P+N", "C10 A 30 mA Type A", "(TBD to P-001 FLC)"], size=1.45)
# K1A tap
s.dot(x, 64.5); s.line(x, 64.5, 133, 64.5)
s.fuse_h(133, 64.5, c=AC, L=6); s.line(139, 64.5, 144, 64.5)
s.coil(147.5, 64.5, w=7, h=3.4, label="K1A")
s.line(151, 64.5, 153, 64.5, c=SIG, w=W_SIG, dash=DASH_SIG)
s.tag_flag(153, 64.5, "C2")
lbl(133, 69.3, ["F-K1A 2 A", "**K1A 230 VAC 2PDT", "PRIMARY CCT LIVE"], size=1.4)
s.switch_v(x, 68, L=7, kind="isolator"); s.line(x, 75, x, 81)
lbl(x - 4.5, 70.0, ["**LI-001", "LOCAL ISOL.", "lockable"], size=1.4, anchor="end")
s.motor(x, 85.5, r=4.3, sub="1~")
s.line(x + 4.3, 85.5, x + 6.5, 85.5, c=PE, w=0.3); s.earth(x + 6.5, 85.5)
lbl(x + 10, 82.2, ["**P-001 PRIMARY AC AERATOR", "230 V 1~, kW / FLC / LRC: TBD", "Capacity (Nm3/h @ depth): TBD"], size=1.45)

# Q2 charger x=176
x = 176
s.dot(x, YB); s.line(x, YB, x, 49)
s.switch_v(x, 49, L=8, kind="breaker"); s.rcd_mark_v(x, 59.5)
s.line(x, 57, x, 107)
lbl(x + 3, 51.0, ["**Q2 RCBO 1P+N", "C10 A 30 mA", "Type A"], size=1.45)
lbl(x + 3, 66.0, ["L+N+PE", "2.5 mm2 Cu", "(TBC)"], size=1.4, c=GRY)

# Q3 control monitor x=200
x = 200
s.dot(x, YB); s.line(x, YB, x, 49)
s.switch_v(x, 49, L=8, kind="breaker"); s.rcd_mark_v(x, 59.5)
s.line(x, 57, x, 70)
s.coil(x, 72, w=7, h=3.4, label="K1B")
s.line(x, 73.7, x, 76.5, c=SIG, w=W_SIG, dash=DASH_SIG)
s.tag_flag(x - 3.3, 79.0, "C1")
lbl(x + 3, 51.0, ["**Q3 RCBO", "B6 A 30 mA", "Type A"], size=1.45)
lbl(x + 4.5, 70.6, ["**K1B 230 VAC", "4PDT", "TNB PRESENT"], size=1.4)

# Q4 spare x=222
x = 222
s.dot(x, YB); s.line(x, YB, x, 49)
s.switch_v(x, 49, L=8, kind="breaker"); s.rcd_mark_v(x, 59.5)
s.line(x, 57, x, 64); s.circle(x, 65, 1.0, fill="#fff")
lbl(x, 70.0, ["**Q4 RCBO C16 A", "30 mA SPARE /", "MAINT. SOCKET"], size=1.4, anchor="middle")

# MET / earthing
s.line(40, 92, 112, 92, c=PE, w=0.9)
s.earth(44, 92)
s.line(108, 92, 112, 92, c=PE, w=0.9)
lbl(48, 96.0, ["**MET - MAIN EARTHING TERMINAL", "TT electrode: RA x IdeltaN <= 50 V (MS IEC 60364-4-41)"], size=1.45)
s.text(74, 90.6, "PE", size=1.6, c=PE, weight="bold")

# =============================================================== ZONE 2  SOLAR (future)
x = 262
s.rect(255, 21, 14, 10, c=DC, dash=FUT, fill="#fff")
s.line(255, 31, 269, 21, c=DC, w=W_THIN, dash=FUT)
for i in range(3):
    s.line(250.5 + i * 1.6, 18.2, 253.5 + i * 1.6, 21.6, c=DC, w=0.2)
s.text(258.7, 25.4, "PV", size=1.7, anchor="middle", c=DC, weight="bold")
lbl(272, 22.0, ["**PV-001 (FUTURE)", "Jinko Tiger Neo N-type 580 W", "1S1P ONLY (see note 7)", "Voc~52 V, Isc~14.2 A (TBV)"], size=1.45, c=DC)
s.line(255, 26, 249, 26, c=PE, w=0.3); s.earth(249, 26)
s.line(x, 31, x, 36, c=DC, dash=FUT)
s.switch_v(x, 36, L=8, kind="isolator", c=DC, dash=FUT)
s.line(x, 44, x, 70, c=DC, dash=FUT)
lbl(x + 3, 38.2, ["**Q-PV1 PV DC SWITCH-DISC.", "2P >=25 A, >=150 V DC", "DC-PV2, IEC 60947-3 (TBC)"], size=1.45, c=DC)
s.dot(x, 52, c=DC); s.line(x, 52, 280, 52, c=DC, dash=FUT)
s.line(280, 52, 280, 55, c=DC, dash=FUT)
s.rect(277.4, 55, 5.2, 7, c=DC, fill="#fff", dash=FUT)
s.pl([(278.8, 56.5), (280.4, 58.2), (279.6, 58.8), (281.2, 60.6)], c=DC, w=0.25)
s.line(280, 62, 280, 64, c=PE, w=0.3); s.earth(280, 64)
lbl(285, 55.8, ["**SPD-PV1 Type 2 DC", "IEC 61643-31", "Ucpv >= 1.2 Voc,max (TBC)"], size=1.45, c=DC)
s.converter(254, 70, 16, 14, "=", "=", c=DC, dash=FUT)
lbl(273, 72.5, ["**MPPT-001 (FUTURE)", "SmartSolar MPPT 100/50", "PV: Voc<=100 V, Isc<=60 A", "Charge limit SET 20 A (TBC)"], size=1.45, c=DC)
s.line(x, 84, x, 119, c=DC, dash=FUT)
lbl(x + 3, 91.0, ["16 mm2 Cu", "2C, <=1.0 m"], size=1.4, c=DC)

# =============================================================== ZONE 3  DC
YP, YN = 134, 214
# charger
s.converter(170, 107, 12, 11, "~", "=", c=AC)
s.line(176, 118, 176, 120, c=DC)
s.fuse_v(176, 120, c=DC, L=7); s.line(176, 127, 176, YP, c=DC)
lbl(184.5, 108.5, ["**CH-001 BATTERY CHARGER", "Victron Blue Smart IP22 12/30", "(upgraded from 12/20 - see DBR)", "Li-ion profile: 14.2 / 13.5 V (TBC)"], size=1.45)
lbl(179, 123.2, ["F11 40 A, 10 mm2"], size=1.4)
s.line(170, 112.5, 167.5, 112.5, c=PE, w=0.3); s.earth(167.5, 112.5)
# MPPT fuse
s.fuse_v(262, 119, c=DC, L=7, dash=FUT); s.line(262, 126, 262, YP, c=DC, dash=FUT)
lbl(265, 123.2, ["F12 60 A (FUTURE)"], size=1.4, c=DC)

# +BUS
s.line(72, YP, 312, YP, c=DC, w=W_BUS)
lbl(276, YP - 1.8, ["**+BUS-001  >=150 A"], size=1.6, c=DC)
# batteries
for bx, t in ((30, "A"), (50, "B")):
    s.line(bx, YP + 4, bx, 140, c=DC)
    s.fuse_v(bx, 140, c=DC, L=7)
    s.line(bx, 147, bx, 156, c=DC)
    s.rect(bx - 4.8, 152.5, 9.6, 18.5, c=DC, sw=0.2, dash=DASH_BOX)
    s.battery_v(bx, 162, c=DC, cells=2)
    s.line(bx, 166, bx, 176, c=DC)
    lbl(bx + 2.2, 142.4, [f"F01{t}", "100 A"], size=1.35, c=DC)
    lbl(bx + 5.5, 156.0, [(f"BAT-001{t}"), "LiFePO4", "12.8 V 100 Ah", "1,280 Wh", "int. BMS"], size=1.35, c=DC)
s.line(30, YP + 4, 50, YP + 4, c=DC)
s.dot(50, YP + 4, c=DC)
s.line(50, YP + 4, 56, YP + 4, c=DC); s.line(56, YP + 4, 56, YP, c=DC)
s.switch_h(56, YP, L=10, kind="isolator", c=DC)
s.line(66, YP, 72, YP, c=DC)
lbl(25, 122.0, ["**BAT-001 = 2 x 100 Ah PARALLEL (2,560 Wh)", "F01A/B: battery-terminal fuse (MRBF/Class T),", "<=150 mm from + terminal, Icu >= Ipsc (TBD)"], size=1.4, c=DC)
lbl(58.5, 138.6, ["**Q-DC1", "2P 250 A DC"], size=1.35, c=DC)
s.text(27.6, 155.3, "BMS", size=1.1, anchor="middle", c=DC)
# negatives + shunt
s.line(30, 176, 56, 176, c=AC); s.dot(50, 176)
s.rect(56, 174.6, 9, 2.8, fill="#fff"); s.text(60.5, 176.6, "", size=1)
s.line(57.5, 174.6, 57.5, 173.2, c=SIG, w=W_SIG); s.line(63.5, 174.6, 63.5, 173.2, c=SIG, w=W_SIG)
s.line(65, 176, 74, 176); s.line(74, 176, 74, YN)
lbl(56, 180.2, ["**BM-001 SHUNT", "BMV-712 Smart", "500 A / 50 mV"], size=1.35)
s.line(60.5, 173.2, 60.5, 170.5, c=SIG, w=W_SIG, dash=DASH_SIG)
s.tag_flag(60.5, 169.0, "C7")
# -BUS
s.line(74, YN, 312, YN, c=AC, w=W_BUS)
lbl(276, YN + 3.6, ["**-BUS-001 (all DC returns)"], size=1.6)
s.line(306, YN, 306, YN + 2.5, c=PE, w=0.35); s.earth(306, YN + 2.5)
lbl(232, YN + 3.6, ["DC -/PE single-point bond (TBC)"], size=1.4, c=PE)

# L1 emergency aerator x=92
x = 92
s.dot(x, YP, c=DC); s.line(x, YP, x, 138, c=DC)
s.fuse_v(x, 138, c=DC, L=7); s.line(x, 145, x, 149, c=DC)
s.rect(x - 5, 149, 10, 9, c=DC, fill="#fff")
s.switch_v(x, 150, L=7, kind="plain", c=DC)
s.text(x + 2.6, 156.8, "BP", size=1.3, anchor="middle", c=DC, weight="bold")
s.line(x - 5, 153.5, x - 7, 153.5, c=SIG, w=W_SIG, dash=DASH_SIG)
s.tag_flag(x - 7, 153.5, "C5", direction="left")
s.line(x, 158, x, 162, c=DC)
s.converter(x - 6, 162, 12, 11, "=", "=", c=DC)
s.line(x, 173, x, 178, c=DC)
s.dot(x, 176, c=DC); s.line(x, 176, 122, 176, c=DC, dash=FUT)
s.fuse_v(x, 178, c=DC, L=6); s.line(x, 184, x, 187, c=DC)
s.switch_v(x, 187, L=7, kind="isolator", c=DC); s.line(x, 194, x, 197.5, c=DC)
s.line(x + 1.0, 190, x + 5, 190, c=SIG, w=W_SIG, dash=DASH_SIG)
s.motor(x, 202, r=4.3, label="M", sub="=", c=DC)
s.line(x, 206.3, x, YN, c=AC); s.dot(x, YN)
lbl(x + 2.5, 141.6, ["F13 40 A, 10 mm2"], size=1.4)
lbl(x + 6.5, 150.5, ["**BP-001 Smart", "BatteryProtect 65 A", "LVD 11.0 V (TBC)", "remote H-L = RUN"], size=1.35, c=DC)
lbl(x + 7.5, 164.0, ["**DCDC-001", "Orion-Tr 12/12-18", "isolated, 8-17 V in", "out set 12.5 V (TBC)"], size=1.35, c=DC)
lbl(x + 2.5, 181.3, ["F22 10 A"], size=1.35)
lbl(x + 6.0, 188.5, ["**Q-DC2", "2P DC isol."], size=1.35, c=DC)
s.tag_flag(x + 5, 194.2, "C8", direction="right")
lbl(x + 6.0, 200.3, ["**P-002A EMERGENCY", "DC AERATOR 12 V", "35 or 55 W (TBV)", "85 L/min @0 m (TBV)", "6 mm2, <=10 m"], size=1.35, c=DC)

# L2 provision P-002B x=122 (dashed)
x = 122
s.line(x, 176, x, 179, c=DC, dash=FUT)
s.fuse_v(x, 179, c=DC, L=6, dash=FUT); s.line(x, 185, x, 197.7, c=DC, dash=FUT)
s.motor(x, 202, r=4.3, label="M", sub="=", c=DC, dash=FUT)
s.line(x, 206.3, x, YN, c=AC, dash=FUT); s.dot(x, YN)
lbl(x + 2.5, 182.4, ["F23 10 A (PROV.)"], size=1.35, c=DC)
lbl(x + 6.0, 196.0, ["**P-002B (PROVISION)", "2nd DC aerator if", "O2 balance requires", "(DBR-001 sect. 13)"], size=1.35, c=DC)

# L3 control sub-distribution x=158
x = 158
s.dot(x, YP, c=DC); s.line(x, YP, x, 138, c=DC)
s.fuse_v(x, 138, c=DC, L=7); s.line(x, 145, x, 150, c=DC)
lbl(x + 2.5, 141.6, ["F14 10 A, 2.5 mm2"], size=1.4)
s.rect(146, 150, 50, 46, c=DC, fill="#fff")
lbl(148, 153.8, ["**TB-DC1  12 V DC CONTROL", "**SUB-DISTRIBUTION (CP-001)",
                 "F31 2 A  PLC-001 smart relay/PLC", "F32 2 A  DO-001 DO transmitter",
                 "F33 2 A  ALM-001 4G GSM alarm", "F34 2 A  K2 / K3 relay coils",
                 "F35 1 A  H1-H5 indicators", "F36 2 A  ALM-002 beacon/sounder",
                 "F37 1 A  BM-001 BMV-712 supply", "F38 2 A  spare",
                 "Critical: NOT load-shed (Note 4)"], size=1.4)
s.line(x, 196, x, YN, c=AC); s.dot(x, YN)

# L4 non-critical x=212
x = 212
s.dot(x, YP, c=DC); s.line(x, YP, x, 138, c=DC)
s.fuse_v(x, 138, c=DC, L=7); s.line(x, 145, x, 149, c=DC)
s.rect(x - 5, 149, 10, 9, c=DC, fill="#fff")
s.switch_v(x, 150, L=7, kind="plain", c=DC)
s.text(x + 2.6, 156.8, "BP", size=1.3, anchor="middle", c=DC, weight="bold")
s.line(x + 5, 153.5, x + 7, 153.5, c=SIG, w=W_SIG, dash=DASH_SIG)
s.tag_flag(x + 7, 153.5, "C6")
lbl(x + 2.5, 141.6, ["F15 10 A, 2.5 mm2"], size=1.4)
lbl(x + 17, 151.5, ["**BP-002 Smart BP 65 A", "load shed at SOC<=40 %"], size=1.35, c=DC)
s.line(x, 158, x, 166, c=DC)
s.rect(x - 8, 166, 36, 18, c=DC, fill="#fff")
lbl(x - 6, 169.6, ["**NON-CRITICAL LOADS", "RTR-001 4G router (opt.) 5 W", "Panel lighting (manual)", "Spare outlets (fused 5 A)"], size=1.35)
s.line(x, 184, x, YN, c=AC); s.dot(x, YN)

# L5 spare x=252
x = 254
s.dot(x, YP, c=DC); s.line(x, YP, x, 138, c=DC)
s.fuse_v(x, 138, c=DC, L=7); s.line(x, 145, x, 148, c=DC); s.circle(x, 149, 1.0, fill="#fff", c=DC)
lbl(x + 2.5, 141.6, ["F16 20 A SPARE"], size=1.4)

# DC general text block (right of loads)
lbl(262, 147.5, ["**DC SYSTEM DATA", "Bank: 2 x 12.8 V 100 Ah LiFePO4 //",
                  "Usable @EOL: 1,557 Wh (0.8 SOH x", "0.8 DoD x 0.95)",
                  "Emerg. load: 50 W (35 W pump) /", "73 W (55 W pump) battery side",
                  "Runtime @EOL: 31 h / 21 h", "Charge: CH 30 A + MPPT 20 A",
                  "  = 50 A max combined (TBC)", "Recharge (30 A): ~5 h", "BP-001 LVD > BMS UVP (TBC)"], size=1.4)

# =============================================================== ZONE 4  CONTROL / PROCESS
# process air
yE, yPm = 243, 254
s.text(25, yE + 0.6, "FROM P-002A", size=1.35, c=AIR, weight="bold")
s.text(25, yPm + 0.6, "FROM P-001", size=1.35, c=AIR, weight="bold")
s.line(39, yE, 108, yE, c=AIR, w=0.4, dash=DASH_AIR); s.line(108, yE, 108, 276.5, c=AIR, w=0.4, dash=DASH_AIR)
s.line(39, yPm, 76, yPm, c=AIR, w=0.4, dash=DASH_AIR); s.line(76, yPm, 76, 276.5, c=AIR, w=0.4, dash=DASH_AIR)
for yy, tg in ((yE, "NRV-002"), (yPm, "NRV-001")):
    s.pl([(43, yy - 1.6), (43, yy + 1.6), (46, yy), (43, yy - 1.6)], c=AIR, w=0.3, fill="#fff")
    s.line(46, yy - 1.6, 46, yy + 1.6, c=AIR, w=0.35)
    s.text(44.5, yy + 3.7 if yy == yPm else yy - 2.3, tg, size=1.3, anchor="middle", c=AIR)
# tank
s.pl([(72, 260), (72, 282), (120, 282), (120, 260)], c="#2a6db0", w=0.45)
s.rect(72.3, 263, 47.4, 18.8, c="none", sw=0, fill="#e7f1fb")
s.line(72.3, 263, 119.7, 263, c="#2a6db0", w=0.2, dash="1,0.8")
s.line(108, 262, 108, 276.5, c=AIR, w=0.4, dash=DASH_AIR); s.line(76, 262, 76, 276.5, c=AIR, w=0.4, dash=DASH_AIR)
for dx in (76, 108):
    s.rect(dx - 3, 276.5, 6, 1.8, c=AIR, sw=0.3, fill="#ddd")
s.text(76, 280.9, "DF-001", size=1.25, anchor="middle", c=AIR)
s.text(108, 280.9, "DF-002", size=1.25, anchor="middle", c=AIR)
s.text(92, 268.0, "TANK-001", size=1.6, anchor="middle", weight="bold", c="#2a6db0")
s.text(92, 270.3, "vol./depth/biomass TBD", size=1.3, anchor="middle", c="#2a6db0")
# FS-002 bubble above emergency line
s.line(58, yE, 58, 238.5, c=SIG, w=W_SIG); s.bubble(58, 234.5, "PSL", "FS-002")
# FS-001 bubble below primary line
s.line(58, yPm, 58, 258.8, c=SIG, w=W_SIG); s.bubble(58, 262.8, "PSLH", "FS-001")
# DO bubble
s.bubble(116, 250, "AIT", "DO-001")
s.line(116, 254, 116, 271, c=SIG, w=W_SIG); s.circle(116, 272, 1.0, c=SIG, sw=0.3, fill="#fff")
lbl(25, 246.0, ["Pumps above max water", "level + anti-siphon loop"], size=1.25, c=AIR)
lbl(25, 271.0, ["FS-001: low P = air loss;", "high P = blocked diffuser"], size=1.25, c=SIG)
s.text(92, 272.8, "Prov.: air-lift to biofilter", size=1.2, c=AIR, anchor="middle")

# PLC box
PX, PY, PW, PH = 128, 229, 46, 54
s.rect(PX, PY, PW, PH, c=SIG, sw=0.4, fill="#fff")
lbl(PX + 1.5, PY + 3.3, ["**PLC-001 SMART RELAY / PLC 12 V DC", "(e.g. LOGO! 12/24RCE + DM8, or equiv.)",
                         "I1  K1B  TNB present          [C1]", "I2  K1A  primary circuit live  [C2]",
                         "I3  FS-001 PSL air pressure OK", "I4  FS-001 PSH not blocked",
                         "I5  K3 / FS-002 emerg. air proven", "I6  DO-001 DO OK (fail-safe relay)",
                         "I7  BM-001 SOC OK relay        [C7]", "I8  HS-001 in AUTO",
                         "I9  Q-DC2 aux closed           [C8]", "I10 DO-001 sensor fault / I11 reset",
                         "Q1  PRIMARY VERIFIED -> K2 coil", "Q2  COMMON HEALTHY (fail-safe)",
                         "Q3  beacon / sounder ALM-002", "Q4  BP-002 enable (load shed) [C6]",
                         "Logic & timers: CSD-002"], size=1.3, lh=1.6)
# signals to PLC
s.line(62, 234.5, PX, 234.5, c=SIG, w=W_SIG, dash=DASH_SIG)
s.line(120, 250, PX, 250, c=SIG, w=W_SIG, dash=DASH_SIG)
s.pl([(58, 266.8), (58, 284), (PX + 4, 284), (PX + 4, PY + PH)], c=SIG, w=W_SIG, dash=DASH_SIG)

# K2 permissive relay and remote run circuit
s.line(PX + PW, 236, 186, 236, c=SIG, w=W_SIG, dash=DASH_SIG)
s.coil(190, 236, w=8, h=3.6, label="K2")
lbl(184.5, 241.2, ["**K2 EMERGENCY PERMISSIVE", "12 V DC, energised = standby", "DE-ENERGISED = RUN (fail-safe)"], size=1.3)
s.line(194, 236, 199, 236, c=SIG, w=W_SIG, dash=DASH_SIG)
# NC contact symbol
s.line(199, 236, 201, 236, c=SIG, w=0.3); s.line(201, 236, 204.5, 233.8, c=SIG, w=0.3)
s.line(204.5, 233.2, 204.5, 236, c=SIG, w=0.3); s.line(204.5, 236, 207, 236, c=SIG, w=0.3)
s.line(207, 236, 210, 236, c=SIG, w=W_SIG, dash=DASH_SIG)
s.tag_flag(210, 236, "C5 -> BP-001 REMOTE")
s.text(203, 231.6, "K2 NC", size=1.2, anchor="middle", c=SIG)
# HS-001 selector
s.bubble(190, 258, "HS", "001")
lbl(195.5, 255.6, ["**HS-001 AUTO / TEST / HAND", "TEST & HAND force RUN;", "HAND also bridges C5 direct", "(no OFF position)"], size=1.3)
s.line(186, 258, PX + PW, 258, c=SIG, w=W_SIG, dash=DASH_SIG)
# GSM
GX, GY = 240, 243
s.rect(GX, GY, 40, 19, c=SIG, sw=0.35, fill="#fff")
s.line(GX + 36, GY, GX + 36, GY - 3, c=SIG, w=0.3); s.pl([(GX + 34.5, GY - 4.2), (GX + 36, GY - 2.7), (GX + 37.5, GY - 4.2)], c=SIG, w=0.3)
lbl(GX + 1.5, GY + 3.2, ["**ALM-001 4G LTE GSM/SMS ALARM", "DI1 TNB fail (K1B, direct)", "DI2 emerg. aeration running (K3)",
                         "DI3 common fault (PLC Q2, fail-safe)", "DI4 low SOC (BM-001 relay)",
                         "own backup battery, daily heartbeat"], size=1.3, lh=1.6)
s.pl([(PX + PW, 266), (236, 266), (236, 252), (GX, 252)], c=SIG, w=W_SIG, dash=DASH_SIG)
# beacon & HMI
s.circle(290, 249, 3.2, c=SIG, sw=0.35, fill="#fff")
for a in ((-5, -4.5), (5, -4.5), (0, -6.3)):
    s.line(290 + a[0] * 0.65, 249 + a[1] * 0.65, 290 + a[0], 249 + a[1], c=SIG, w=0.25)
s.text(290, 249.7, "ALM", size=1.2, anchor="middle", c=SIG, weight="bold")
lbl(295, 247.4, ["**ALM-002", "beacon +", "sounder IP65"], size=1.3)
s.line(PX + PW, 270, 290, 270, c=SIG, w=W_SIG, dash=DASH_SIG); s.line(290, 270, 290, 252.2, c=SIG, w=W_SIG, dash=DASH_SIG)
# lamps
ly = 277
for i, (t, col) in enumerate((("H1 PRIMARY OK", "G"), ("H2 EMERG RUN", "R"), ("H3 LOW SOC", "A"), ("H4 AC FAIL", "A"), ("H5 DC CTRL OK", "W"))):
    lx = 182 + i * 27
    s.circle(lx, ly, 1.6, c=SIG, sw=0.3, fill="#fff")
    s.line(lx - 1.1, ly - 1.1, lx + 1.1, ly + 1.1, c=SIG, w=0.25); s.line(lx - 1.1, ly + 1.1, lx + 1.1, ly - 1.1, c=SIG, w=0.25)
    s.text(lx + 2.4, ly + 0.6, f"{t} ({col})", size=1.3)
s.text(182 - 2, 282.5, "CP-001 door indication (LED, 12 V DC) - wiring per CSD-002", size=1.25, c=GRY)
# BMV display
s.rect(240, 227.5, 40, 8.5, c=SIG, sw=0.35, fill="#fff")
lbl(241.5, 230.6, ["**BM-001 BMV-712 SMART DISPLAY", "SOC / V / A; relay SOC<=40 % [C7]"], size=1.3)
s.line(PX + PW, 230.0, 240, 230.0, c=SIG, w=W_SIG, dash=DASH_SIG)
lbl(283, 230.6, ["Bluetooth / VE.Smart", "network with CH-001", "& MPPT-001 (TBC)"], size=1.25, c=GRY)

# =============================================================== LEGEND
LX, LY = 320, 10
s.rect(LX, LY, 90, 106, sw=0.4)
s.text(LX + 1.5, LY + 3.6, "LEGEND", size=2.2, weight="bold")
s.line(LX, LY + 5, LX + 90, LY + 5, w=0.25)
r = LY + 9
items = [("line", AC, W_PWR, None, "AC power conductor (L+N+PE implied)"),
         ("line", DC, W_PWR, None, "DC power conductor (+ve / -ve per bus)"),
         ("line", DC, W_BUS, None, "Busbar"),
         ("line", DC, W_PWR, DASH_FUT, "FUTURE / PROVISION equipment & cable"),
         ("line", SIG, W_SIG, DASH_SIG, "Control / monitoring signal"),
         ("line", PE, 0.35, None, "Protective earth / bonding conductor"),
         ("line", AIR, 0.4, DASH_AIR, "Process air line")]
for k, c, w, d, t in items:
    s.line(LX + 2, r, LX + 14, r, c=c, w=w, dash=d)
    s.text(LX + 16, r + 0.6, t, size=1.5); r += 3.7
s.line(LX, r - 1.5, LX + 90, r - 1.5, w=0.15)
r += 2.5
sym = []
def L(xc, yc, k):
    if k == "mcb": s.switch_v(xc, yc - 4, L=8, kind="breaker")
    if k == "rcbo": s.switch_v(xc, yc - 4, L=8, kind="breaker"); s.rcd_mark_v(xc, yc + 1.5)
    if k == "iso": s.switch_v(xc, yc - 4, L=8, kind="isolator")
    if k == "fuse": s.line(xc, yc - 4, xc, yc + 4, w=W_THIN); s.fuse_v(xc, yc - 3, c=AC, L=6)
    if k == "bat": s.battery_v(xc, yc, c=DC, cells=1)
    if k == "mot": s.motor(xc, yc, r=3.2)
    if k == "chg": s.converter(xc - 4, yc - 3.5, 8, 7, "~", "=")
    if k == "dcdc": s.converter(xc - 4, yc - 3.5, 8, 7, "=", "=")
    if k == "bp": s.rect(xc - 3.5, yc - 3.5, 7, 7, c=DC); s.switch_v(xc, yc - 3, L=6, kind="plain", c=DC)
    if k == "spd": s.rect(xc - 2, yc - 3.5, 4, 7); s.pl([(xc - 1, yc - 2), (xc + 0.3, yc), (xc - 0.3, yc + 0.4), (xc + 1, yc + 2)], w=0.25)
    if k == "earth": s.earth(xc, yc - 2.5)
    if k == "coil": s.coil(xc, yc, w=6, h=3.2)
    if k == "nc": s.line(xc - 4, yc, xc - 1.5, yc, w=0.3); s.line(xc - 1.5, yc, xc + 1.5, yc - 2, w=0.3); s.line(xc + 1.5, yc - 2.5, xc + 1.5, yc, w=0.3); s.line(xc + 1.5, yc, xc + 4, yc, w=0.3)
    if k == "shunt": s.line(xc - 5, yc, xc + 5, yc, w=0.3); s.rect(xc - 3, yc - 1.2, 6, 2.4, fill="#fff")
    if k == "pv": s.rect(xc - 4, yc - 3, 8, 6, c=DC); s.line(xc - 4, yc + 3, xc + 4, yc - 3, c=DC, w=W_THIN)
    if k == "bub": s.bubble(xc, yc, "PSL", "FS", r=3.2)
    if k == "flag": s.tag_flag(xc - 4, yc, "Cn")
    if k == "dot": s.line(xc - 4, yc, xc + 4, yc, w=0.3); s.line(xc, yc, xc, yc + 3, w=0.3); s.dot(xc, yc)
    if k == "nrv": s.pl([(xc - 1.5, yc - 1.6), (xc - 1.5, yc + 1.6), (xc + 1.5, yc), (xc - 1.5, yc - 1.6)], c=AIR, w=0.3); s.line(xc + 1.5, yc - 1.6, xc + 1.5, yc + 1.6, c=AIR, w=0.35)
symbols = [("mcb", "Circuit-breaker (MCB)"), ("rcbo", "RCBO / RCCB (RCD)"), ("iso", "Switch-disconnector"),
           ("fuse", "Fuse (DC-rated on DC)"), ("bat", "Battery (with BMS box)"), ("mot", "Motor / aerator"),
           ("chg", "AC/DC battery charger"), ("dcdc", "DC/DC conv. / MPPT"), ("bp", "Battery protect (LVD)"),
           ("spd", "Surge protective device"), ("earth", "Earth"), ("coil", "Relay coil"),
           ("nc", "NC contact"), ("shunt", "Current shunt"), ("pv", "PV module"),
           ("bub", "Field instrument"), ("flag", "Signal cross-ref"), ("nrv", "Non-return valve")]
for i, (k, t) in enumerate(symbols):
    col, row = i % 2, i // 2
    xc = LX + 6 + col * 45; yc = r + row * 7.4
    L(xc, yc, k)
    s.text(xc + 6.5, yc + 0.6, t, size=1.45)

# =============================================================== GENERAL NOTES
NX, NY = 320, 118
s.rect(NX, NY, 90, 94, sw=0.4)
s.text(NX + 1.5, NY + 3.6, "GENERAL NOTES", size=2.2, weight="bold")
s.line(NX, NY + 5, NX + 90, NY + 5, w=0.25)
notes = [
 "PRELIMINARY. Items marked TBD (missing input), TBC (to be confirmed) or TBV (manufacturer data to be verified) shall be closed before issue for construction. See DBR-001 outstanding-information list.",
 "DESIGN BASIS: usable energy = nominal x 0.80 SOH x 0.80 DoD x 0.95. A single 100 Ah battery gives 15.6 h at 50 W but only 10.7 h at 73 W (55 W pump case) - FAILS 12 h. BAT-001 is therefore 2 x 100 Ah in parallel (each fused, each BMS) = 21 h / 31 h at EOL.",
 "FAIL-SAFE: P-002A runs whenever K2 is de-energised: loss of TNB, primary circuit trip, low/high air pressure, low DO or DO sensor fault, PLC failure, control fuse failure, HS-001 not in AUTO. Return to standby only after verified primary aeration (CSD-002).",
 "BMS protection shall never be bypassed. BP-001 LVD set above BMS under-voltage cut-off. Critical control loads (TB-DC1) are not load-shed; non-critical loads are shed by BP-002 at SOC <= 40 %.",
 "BatteryProtect is unidirectional: CH-001 and MPPT-001 connect directly to +BUS (battery side), never through BP-001/002. Charge set-points identical on CH-001 and MPPT-001 per battery datasheet.",
 "All DC protective devices DC-rated at >= 1.25 x 14.6 V with breaking capacity >= prospective battery short-circuit current (TBD from Sunpal). Busbars, fuses, Q-DC1 in BC-001.",
 "PV (future): MPPT 100/50 limits 100 V Voc / 60 A Isc / 700 W at 12 V. 2 modules in series NOT permitted (Voc,max 106.6 V at 15 C). Design per IEC 62548 and MS IEC 60364-7-712.",
 "Earthing TT (TBC). Every final circuit 30 mA RCD. Bond tank, pipework and frames to MET. Single DC -ve/PE bond only (PELV), location TBC by designer.",
 "Enclosures (IEC 60529): CP-001 control panel IP66, UV-stable GRP/316 SS; BC-001 battery & charger cabinet IP54 louvred + insect mesh, shaded, mounted above recorded flood level (TBD) + 300 mm.",
 "Cable sizes are preliminary (DBR-001 sect. 6-7): DC mains <= 1.5 %, DC branches <= 3 % voltage drop. Tinned flexible Cu, UV-resistant sheath outdoors.",
 "Air lines: NRV on each pump discharge, anti-siphon loop, pumps above max water level; separate diffusers for P-001 and P-002A.",
 "Installation, inspection & testing by ST-registered competent persons per Electricity Regulations 1994 and MS IEC 60364-6. Control logic: TIL-PILOT-EL-CSD-002.",
]
ny = NY + 8.6
for i, n in enumerate(notes, 1):
    lines = textwrap.wrap(n, 78)
    for j, t in enumerate(lines):
        s.text(NX + 1.5, ny, f"{i}." if j == 0 else "", size=1.38, weight="bold")
        s.text(NX + 5.0, ny, t, size=1.38)
        ny += 1.72
    ny += 0.55
if ny > NY + 94:
    print("WARNING notes overflow", ny, file=sys.stderr)

frame_and_titleblock(s, ["DEDICATED DC AUTOMATIC EMERGENCY AERATION", "BACKUP SYSTEM - SINGLE LINE DIAGRAM", "(SOLAR-READY)"],
                     "TIL-PILOT-EL-SLD-001", "SLD",
                     "CSD-002 control schematic; DBR-001 design basis & calcs; REG-001 registers")

out = sys.argv[1] if len(sys.argv) > 1 else "TIL-PILOT-EL-SLD-001_R00.svg"
open(out, "w").write(s.svg("TIL-PILOT-EL-SLD-001 Rev 00 - Single Line Diagram"))
print("written", out, "notes end y=", round(ny, 1))
