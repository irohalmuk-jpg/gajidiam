import json, sys, unittest
sys.path.insert(0, "src")
from payroll import *

def sample():
    return [Employee("Sari", demo_pay_address("sari"), 3_500_000, "kasir"),
            Employee("Budi", demo_pay_address("budi"), 4_200_000, "gudang"),
            Employee("Ani", demo_pay_address("ani"), 5_000_000, "supervisor")]

class T(unittest.TestCase):
    def test_pay_address_format(self):
        a = demo_pay_address("x"); self.assertEqual(len(a), 180); self.assertTrue(is_valid_pay_address(a))
        self.assertEqual(len(decode_pay_address(a)), 131)
    def test_pay_address_tamper(self):
        a = list(demo_pay_address("x")); a[10] = "A" if a[10] != "A" else "B"
        self.assertFalse(is_valid_pay_address("".join(a)))
    def test_csv_and_duplicates(self):
        emps = sample()
        csv = "name,pay_address,amount_idr,role\n" + "\n".join(f"{e.name},{e.pay_address},{e.amount_idr},{e.role}" for e in emps)
        self.assertEqual(len(parse_csv(csv)), 3)
        with self.assertRaises(PayrollError): parse_csv(csv + f"\nSari,{demo_pay_address('z')},1000,staff")
    def test_budget_cap(self):
        with self.assertRaises(PayrollError): PayrollBatch("Toko", "2027-01", sample(), budget_idr=1_000_000)
    def test_public_summary_no_leak(self):
        b = PayrollBatch("Toko Berkah", "2027-01", sample(), salt="testsalt")
        self.assertEqual(leak_check(b.public_summary(), sample()), [])
        self.assertNotIn(str(b.total), json.dumps(b.public_summary()))
    def test_auditor_pack_total_only(self):
        b = PayrollBatch("Toko Berkah", "2027-01", sample(), salt="testsalt")
        p = b.auditor_pack(); self.assertEqual(p["total_idr"], 12_700_000)
        self.assertEqual(leak_check({k: v for k, v in p.items() if k != "total_idr"}, sample()), [])
    def test_receipt_selective_disclosure(self):
        b = PayrollBatch("Toko Berkah", "2027-01", sample(), salt="testsalt")
        r = b.receipt("Budi"); self.assertTrue(verify_receipt(r))
        self.assertNotIn("Sari", json.dumps(r)); self.assertNotIn("3500000", json.dumps(r))
    def test_receipt_tamper_fails(self):
        b = PayrollBatch("Toko Berkah", "2027-01", sample(), salt="testsalt")
        r = b.receipt("Budi"); r["amount_idr"] = 99_000_000; self.assertFalse(verify_receipt(r))
    def test_send_shielded_honest(self):
        b = PayrollBatch("Toko", "2027-01", sample())
        with self.assertRaises(CredentialsRequired): send_shielded(b)
    def test_invalid_amount(self):
        with self.assertRaises(PayrollError): Employee("X", demo_pay_address("x"), 0).validate()

if __name__ == "__main__": unittest.main()

class T2(unittest.TestCase):
    def test_single_employee(self):
        b = PayrollBatch("Toko", "2027-01", sample()[:1], salt="s")
        self.assertTrue(verify_receipt(b.receipt("Sari")))
    def test_odd_and_even_counts(self):
        for n in (2, 3, 4, 5):
            emps = [Employee(f"E{i}", demo_pay_address(f"e{i}"), 1_000_000 + i) for i in range(n)]
            b = PayrollBatch("Toko", "2027-01", emps, salt="s")
            for e in emps: self.assertTrue(verify_receipt(b.receipt(e.name)))
    def test_period_binding(self):
        r = PayrollBatch("Toko", "2027-01", sample(), salt="s").receipt("Budi")
        r2 = dict(r, period="2027-02"); self.assertFalse(verify_receipt(r2))
    def test_budget_exact_ok_over_fails(self):
        PayrollBatch("Toko", "2027-01", sample(), budget_idr=12_700_000, salt="s")
        with self.assertRaises(PayrollError):
            PayrollBatch("Toko", "2027-01", sample(), budget_idr=12_699_999, salt="s")
    def test_leak_check_catches_leak(self):
        b = PayrollBatch("Toko", "2027-01", sample(), salt="s")
        bad = {**b.public_summary(), "note": "Budi 4200000"}
        self.assertTrue(leak_check(bad, sample()))
    def test_csv_indonesian_amount(self):
        e = sample()[0]
        csv = f"name,pay_address,amount_idr,role\nSari,{e.pay_address},3.500.000,kasir"
        self.assertEqual(parse_csv(csv)[0].amount_idr, 3_500_000)
