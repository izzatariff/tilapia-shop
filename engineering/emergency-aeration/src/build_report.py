#!/usr/bin/env python3
"""Fill DBR-001 template from registers data and emit Markdown + printable HTML."""
import json, sys, markdown
tpl, data, out_md, out_html = sys.argv[1:5]
d = json.load(open(data)); s = open(tpl).read()
p1, p2 = d.pop("capex")["p1"], None
c = json.load(open(data))["capex"]
f = lambda v: f"{round(v, -2):,.0f}"
rep = {"p1l": f(c["p1"][2]), "p1h": f(c["p1"][3]), "p2l": f(c["p2"][2]), "p2h": f(c["p2"][3]),
       "p1l0": f(c["p1"][0]), "p1h0": f(c["p1"][1]), "p2l0": f(c["p2"][0]), "p2h0": f(c["p2"][1])}
rep.update({k: v for k, v in d.items()})
for k, v in rep.items(): s = s.replace("{{" + k + "}}", v)
assert "{{" not in s, s[s.index("{{"):s.index("{{")+30]
open(out_md, "w").write(s)
body = markdown.markdown(s, extensions=["tables"])
css = """@page{size:A4;margin:14mm 12mm 16mm 12mm}body{font-family:Arial,Helvetica,sans-serif;font-size:9.2pt;line-height:1.38;color:#111}
h1{font-size:15pt;border-bottom:2px solid #1f3864;padding-bottom:4px}h2{font-size:12pt;color:#1f3864;margin-top:16px;border-bottom:1px solid #ccc}
h3{font-size:10.5pt;color:#1f3864}table{border-collapse:collapse;width:100%;margin:6px 0 10px;font-size:7.8pt;page-break-inside:auto}
th{background:#1f3864;color:#fff;text-align:left}th,td{border:1px solid #999;padding:2px 4px;vertical-align:top}tr{page-break-inside:avoid}
code{font-size:8pt}strong{color:#000}hr{border:0;border-top:1px solid #bbb}"""
open(out_html, "w").write(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>TIL-PILOT-EL-DBR-001 Rev 00</title><style>{css}</style></head><body>{body}</body></html>")
