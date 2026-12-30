"""GajiDiam CLI: CSV -> public summary / auditor pack / receipt JSON.

Usage:
  python3 demo/cli.py examples/payroll-demo.csv --business "Toko Berkah" \
      --period 2027-01 --budget 15000000 --receipt Budi
Stdlib only, local only. Shielded settlement is not faked (see payroll.py).
"""
import argparse, json, sys
sys.path.insert(0, "src")
from payroll import PayrollBatch, parse_csv, leak_check, verify_receipt

p = argparse.ArgumentParser(description="GajiDiam private payroll batch")
p.add_argument("csv"); p.add_argument("--business", default="UMKM demo")
p.add_argument("--period", default="2027-01"); p.add_argument("--budget", type=int)
p.add_argument("--receipt", help="employee name for selective-disclosure receipt")
p.add_argument("--salt", default="demo-salt", help="demo only; production: random per period")
a = p.parse_args()

emps = parse_csv(open(a.csv).read())
b = PayrollBatch(a.business, a.period, emps, budget_idr=a.budget, salt=a.salt)
out = {"public": b.public_summary(), "leak_check": leak_check(b.public_summary(), emps) or "clean",
       "auditor": b.auditor_pack()}
if a.receipt:
    r = b.receipt(a.receipt); out["receipt"] = {**r, "verifies": verify_receipt(r)}
print(json.dumps(out, indent=2))
