import json, sys
sys.path.insert(0, "src")
from payroll import *
emps = [Employee("Sari", demo_pay_address("sari"), 3_500_000, "kasir"),
        Employee("Budi", demo_pay_address("budi"), 4_200_000, "gudang"),
        Employee("Ani", demo_pay_address("ani"), 5_000_000, "supervisor")]
b = PayrollBatch("Toko Berkah (UMKM demo)", "2027-01", emps, budget_idr=15_000_000, salt="demo-salt")
print("PUBLIC (safe to share):", json.dumps(b.public_summary(), indent=2))
print("LEAK CHECK:", leak_check(b.public_summary(), emps) or "clean")
print("AUDITOR PACK:", json.dumps(b.auditor_pack(), indent=2))
r = b.receipt("Budi"); print("BUDI RECEIPT verifies:", verify_receipt(r), "| amount:", r["amount_idr"])
try: send_shielded(b)
except CredentialsRequired as e: print("SETTLEMENT:", e)
