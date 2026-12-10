"""Minimal IEC 60617-style symbol library for SVG engineering drawings (units: mm)."""
from xml.sax.saxutils import escape

AC = "#000000"; DC = "#b00000"; SIG = "#0047ab"; PE = "#1a7f37"; AIR = "#6b6b6b"; GRY = "#555555"
W_PWR = 0.45; W_SIG = 0.25; W_THIN = 0.18; W_BUS = 1.4
DASH_FUT = "3.2,1.6"; DASH_SIG = "1.4,0.9"; DASH_AIR = "3,1,0.6,1"; DASH_BOX = "2,1"


class Svg:
    def __init__(self, w=420, h=297):
        self.w, self.h, self.el = w, h, []

    def add(self, s):
        self.el.append(s)

    # ---------- primitives
    def line(self, x1, y1, x2, y2, c=AC, w=W_PWR, dash=None, cap="butt"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" '
                 f'stroke-width="{w}"{d} stroke-linecap="{cap}"/>')

    def pl(self, pts, c=AC, w=W_PWR, dash=None, fill="none"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.add(f'<polyline points="{p}" fill="{fill}" stroke="{c}" stroke-width="{w}"{d} stroke-linejoin="miter"/>')

    def rect(self, x, y, w, h, c=AC, sw=W_PWR, fill="none", dash=None, rx=0):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" '
                 f'stroke="{c}" stroke-width="{sw}"{d}/>')

    def circle(self, x, y, r, c=AC, sw=W_PWR, fill="none", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="{sw}"{d}/>')

    def dot(self, x, y, c=AC, r=0.75):
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" stroke="none"/>')

    def text(self, x, y, s, size=1.8, anchor="start", weight="normal", c="#000", italic=False, rot=0):
        st = ' font-style="italic"' if italic else ""
        tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ""
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" '
                 f'font-weight="{weight}" fill="{c}"{st}{tr}>{escape(s)}</text>')

    def mtext(self, x, y, lines, size=1.8, lh=None, **kw):
        lh = lh or size * 1.25
        for i, s in enumerate(lines):
            if isinstance(s, tuple):
                self.text(x, y + i * lh, s[0], size=size, **dict(kw, weight="bold"))
            else:
                self.text(x, y + i * lh, s, size=size, **kw)
        return y + len(lines) * lh

    # ---------- IEC symbols, vertical orientation, (x, y1) top -> (x, y2) bottom
    def fuse_v(self, x, y, c=DC, dash=None, L=7):
        """fuse body centred on (x, y+L/2); leads drawn by caller"""
        self.rect(x - 1.3, y, 2.6, L, c=c, sw=W_PWR * 0.8, fill="#fff", dash=dash)
        self.line(x, y, x, y + L, c=c, w=W_THIN, dash=dash)

    def fuse_h(self, x, y, c=DC, dash=None, L=7):
        self.rect(x, y - 1.3, L, 2.6, c=c, sw=W_PWR * 0.8, fill="#fff", dash=dash)
        self.line(x, y, x + L, y, c=c, w=W_THIN, dash=dash)

    def switch_v(self, x, y, L=8, c=AC, kind="isolator", dash=None):
        """contact gap from y to y+L. kind: isolator | breaker | contactor | plain"""
        a = y + L * 0.3; b = y + L
        self.line(x, y, x, a, c=c, dash=dash)
        self.line(x, b - L * 0.05, x, b, c=c, dash=dash)
        self.line(x, a, x - L * 0.38, b - L * 0.12, c=c, dash=dash)   # blade
        if kind == "breaker":
            s = 0.9; self.line(x - s, a - s, x + s, a + s, c=c, w=W_THIN * 1.6); self.line(x - s, a + s, x + s, a - s, c=c, w=W_THIN * 1.6)
        elif kind == "isolator":
            self.line(x - 1.1, a, x + 1.1, a, c=c, w=W_PWR)
        elif kind == "contactor":
            self.add(f'<path d="M {x-0.9:.2f} {a-0.1:.2f} a 0.9 0.9 0 0 0 1.8 0" fill="none" stroke="{c}" stroke-width="{W_THIN*1.5}"/>')
        self.line(x, b - L * 0.05, x, b, c=c)

    def switch_h(self, x, y, L=8, c=AC, kind="isolator", dash=None):
        a = x + L * 0.3; b = x + L
        self.line(x, y, a, y, c=c, dash=dash)
        self.line(a, y, b - L * 0.12, y - L * 0.38, c=c, dash=dash)
        if kind == "breaker":
            s = 0.9; self.line(a - s, y - s, a + s, y + s, c=c, w=W_THIN * 1.6); self.line(a - s, y + s, a + s, y - s, c=c, w=W_THIN * 1.6)
        elif kind == "isolator":
            self.line(a, y - 1.1, a, y + 1.1, c=c, w=W_PWR)
        self.line(b - L * 0.05, y, b, y, c=c, dash=dash)

    def rcd_mark_v(self, x, y, c=AC):
        """residual-current toroid (ellipse across conductor) + mechanical link"""
        self.add(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="2.2" ry="0.9" fill="none" stroke="{c}" stroke-width="{W_THIN*1.5}"/>')

    def rcd_mark_h(self, x, y, c=AC):
        self.add(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="0.9" ry="2.2" fill="none" stroke="{c}" stroke-width="{W_THIN*1.5}"/>')

    def earth(self, x, y, c=PE):
        self.line(x, y, x, y + 1.5, c=c, w=W_THIN * 1.6)
        for i, hw in enumerate((2.2, 1.4, 0.6)):
            self.line(x - hw, y + 1.5 + i * 0.8, x + hw, y + 1.5 + i * 0.8, c=c, w=W_THIN * 1.6)

    def motor(self, x, y, r=4.2, label="M", sub="1~", c=AC, dash=None):
        self.circle(x, y, r, c=c, fill="#fff", dash=dash)
        self.text(x, y + 0.2, label, size=2.6, anchor="middle", weight="bold", c=c)
        self.text(x, y + 2.6, sub, size=1.6, anchor="middle", c=c)

    def converter(self, x, y, w, h, top, bot, c=AC, dash=None, fill="#fff"):
        self.rect(x, y, w, h, c=c, fill=fill, dash=dash)
        self.line(x, y + h, x + w, y, c=c, w=W_THIN, dash=dash)
        self.text(x + w * 0.27, y + h * 0.38, top, size=2.2, anchor="middle", c=c, weight="bold")
        self.text(x + w * 0.73, y + h * 0.86, bot, size=2.2, anchor="middle", c=c, weight="bold")

    def battery_v(self, x, y, c=DC, cells=2):
        """battery centred at (x,y); + terminal top at y-4, - terminal bottom at y+4"""
        self.line(x, y - 4, x, y - 1.6 - (cells - 1) * 1.6, c=c)
        yy = y - 1.6 - (cells - 1) * 1.6
        for i in range(cells):
            self.line(x - 3.2, yy, x + 3.2, yy, c=c, w=W_PWR * 1.2)
            self.line(x - 1.6, yy + 1.0, x + 1.6, yy + 1.0, c=c, w=W_PWR * 2.6)
            yy += 2.2
        self.line(x, yy - 1.2, x, y + 4, c=c)
        self.text(x - 3.6, y - 2.6, "+", size=2, anchor="end", c=c, weight="bold")

    def coil(self, x, y, w=6, h=3.5, c=AC, label=None, dash=None):
        self.rect(x - w / 2, y - h / 2, w, h, c=c, fill="#fff", dash=dash)
        if label:
            self.text(x, y + 0.65, label, size=1.6, anchor="middle", c=c)

    def bubble(self, x, y, top, bot, c=SIG, r=4.0):
        """ISA-style field instrument bubble"""
        self.circle(x, y, r, c=c, sw=W_SIG * 1.4, fill="#fff")
        self.text(x, y - 0.3, top, size=1.6, anchor="middle", c=c, weight="bold")
        self.line(x - r, y + 0.4, x + r, y + 0.4, c=c, w=W_THIN)
        self.text(x, y + 2.3, bot, size=1.5, anchor="middle", c=c)

    def tag_flag(self, x, y, s, c=SIG, direction="right"):
        """off-zone signal reference flag"""
        w = 1.25 * len(s) + 2.6
        if direction == "right":
            pts = [(x, y - 1.6), (x + w, y - 1.6), (x + w + 1.6, y), (x + w, y + 1.6), (x, y + 1.6), (x, y - 1.6)]
            tx = x + w / 2 + 0.2
        else:
            pts = [(x, y - 1.6), (x - w, y - 1.6), (x - w - 1.6, y), (x - w, y + 1.6), (x, y + 1.6), (x, y - 1.6)]
            tx = x - w / 2 - 0.2
        self.pl(pts, c=c, w=W_SIG, fill="#fff")
        self.text(tx, y + 0.65, s, size=1.6, anchor="middle", c=c, weight="bold")
        return w + 1.6

    def svg(self, title):
        head = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="Arial, Helvetica, sans-serif">\n'
                f'<title>{escape(title)}</title>\n<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="#ffffff"/>\n')
        return head + "\n".join(self.el) + "\n</svg>\n"


def frame_and_titleblock(s, title_lines, dwg_no, sheet_title_short, refs):
    # ISO 5457-style A3 frame: 20 mm filing margin left, 10 mm elsewhere
    s.rect(20, 10, 390, 277, sw=0.7)
    # zone marks
    for i in range(8):
        x = 20 + i * 390 / 8 + 390 / 16
        s.text(x, 8.6, str(i + 1), size=2, anchor="middle", c=GRY)
        s.text(x, 290.6, str(i + 1), size=2, anchor="middle", c=GRY)
    for j, L in enumerate("ABCDEF"):
        y = 10 + j * 277 / 6 + 277 / 12
        s.text(16.5, y, L, size=2, anchor="middle", c=GRY)
        s.text(413.5, y, L, size=2, anchor="middle", c=GRY)
    for i in range(1, 8):
        x = 20 + i * 390 / 8
        s.line(x, 10, x, 8, c=GRY, w=0.2); s.line(x, 287, x, 289, c=GRY, w=0.2)
    for j in range(1, 6):
        y = 10 + j * 277 / 6
        s.line(20, y, 18, y, c=GRY, w=0.2); s.line(410, y, 412, y, c=GRY, w=0.2)

    # title block: x 320..410, y 226..287
    X, Y, W = 320, 226, 90
    s.rect(X, Y, W, 61, sw=0.6)
    s.line(X, Y + 6, X + W, Y + 6, w=0.25)
    s.text(X + 1.5, Y + 2.6, "PROJECT", size=1.4, c=GRY)
    s.text(X + 1.5, Y + 5.0, "TILAPIA AQUACULTURE PILOT PROJECT - KEMAMAN, TERENGGANU, MALAYSIA", size=1.75, weight="bold")
    s.text(X + 1.5, Y + 8.4, "DRAWING TITLE", size=1.4, c=GRY)
    yy = Y + 11.4
    for t in title_lines:
        s.text(X + 1.5, yy, t, size=2.35, weight="bold"); yy += 2.9
    s.line(X, Y + 22.5, X + W, Y + 22.5, w=0.25)
    # grid rows
    rows = [("DRAWING No.", dwg_no, "REV", "00"),
            ("STATUS", "PRELIMINARY - FOR ENGINEERING REVIEW", "SHEET", "1 OF 1"),
            ("SCALE", "NTS", "SIZE", "A3 (420 x 297)"),
            ("DATE", "2026-12-10", "DISCIPLINE", "ELECTRICAL")]
    y0 = Y + 22.5
    for i, (a, b, c, d) in enumerate(rows):
        yr = y0 + i * 5.2
        s.line(X, yr + 5.2, X + W, yr + 5.2, w=0.2)
        s.text(X + 1.5, yr + 1.9, a, size=1.3, c=GRY)
        s.text(X + 1.5, yr + 4.3, b, size=1.9 if i else 2.4, weight="bold", c="#b00000" if i == 1 else "#000")
        s.line(X + 62, yr, X + 62, yr + 5.2, w=0.2)
        s.text(X + 63.5, yr + 1.9, c, size=1.3, c=GRY)
        s.text(X + 63.5, yr + 4.3, d, size=1.9 if i else 2.4, weight="bold")
    # approvals
    ya = y0 + 4 * 5.2
    cols = [("DESIGNED", "TBD"), ("CHECKED", "TBD"), ("APPROVED (CP)", "TBD"), ("ST REG. No.", "TBD")]
    for i, (a, b) in enumerate(cols):
        xa = X + i * W / 4
        if i: s.line(xa, ya, xa, ya + 6.0, w=0.2)
        s.text(xa + 1.2, ya + 2.0, a, size=1.3, c=GRY)
        s.text(xa + 1.2, ya + 4.8, b, size=1.8, weight="bold")
    s.line(X, ya + 6.0, X + W, ya + 6.0, w=0.2)
    yr = ya + 6.0
    s.text(X + 1.5, yr + 2.2, "REFERENCES: " + refs, size=1.35)
    s.text(X + 1.5, yr + 4.2, "NOT FOR CONSTRUCTION. Valid only after verification and approval by a competent", size=1.35, c="#b00000")
    s.text(X + 1.5, yr + 5.9, "electrical professional registered with Suruhanjaya Tenaga.", size=1.35, c="#b00000")

    # revision table just above title block
    s.rect(X, 214, W, 12, sw=0.4)
    s.line(X, 218, X + W, 218, w=0.2)
    for xx in (X + 8, X + 26, X + 74, X + 82):
        s.line(xx, 214, xx, 226, w=0.2)
    for xx, t in ((X + 1, "REV"), (X + 9, "DATE"), (X + 27, "DESCRIPTION"), (X + 75, "BY"), (X + 83, "CHK")):
        s.text(xx, 216.9, t, size=1.4, weight="bold")
    for xx, t in ((X + 1, "00"), (X + 9, "2026-12-10"), (X + 27, "PRELIMINARY - FOR ENGINEERING REVIEW"), (X + 75, "TBD"), (X + 83, "TBD")):
        s.text(xx, 221.3, t, size=1.4)
