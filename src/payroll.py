"""GajiDiam — private UMKM payroll planner for AnomaPay (BNB Privacy Hackathon).

Honest scope: everything here runs locally. Pay Address *format* validation
(135 bytes, CRC32, Base64URL 180 chars) mirrors Anoma docs. Shielded
mint->transfer->burn needs Heliax-issued backend/indexer credentials and is
NOT faked: send_shielded() raises CredentialsRequired.
"""
import base64, binascii, csv, hashlib, hmac, io, json, secrets
from dataclasses import dataclass, asdict

class PayrollError(ValueError): pass
class CredentialsRequired(RuntimeError): pass

# ---------- AnomaPay Pay Address format (docs.anoma.net/key-management) ----------
def encode_pay_address(pubkeys: bytes) -> str:
    if len(pubkeys) != 131: raise PayrollError("public keys must be 131 bytes")
    crc = binascii.crc32(pubkeys) & 0xffffffff
    return base64.urlsafe_b64encode(pubkeys + crc.to_bytes(4, "big")).decode().rstrip("=")

def decode_pay_address(addr: str) -> bytes:
    if not isinstance(addr, str) or not addr: raise PayrollError("empty pay address")
    try: raw = base64.urlsafe_b64decode(addr + "=" * (-len(addr) % 4))
    except Exception: raise PayrollError("pay address is not Base64URL")
    if len(raw) != 135: raise PayrollError(f"pay address must decode to 135 bytes, got {len(raw)}")
    body, crc = raw[:131], int.from_bytes(raw[131:], "big")
    if (binascii.crc32(body) & 0xffffffff) != crc: raise PayrollError("pay address CRC32 mismatch")
    return body

def is_valid_pay_address(addr) -> bool:
    try: decode_pay_address(addr); return True
    except Exception: return False

def demo_pay_address(label: str) -> str:
    """Deterministic DEMO address in real format. NOT a real keyring — labelled demo everywhere."""
    seed = hashlib.sha512(f"gajidiam-demo:{label}".encode()).digest()
    seed2 = hashlib.sha512(seed).digest(); seed3 = hashlib.sha512(seed2).digest()
    return encode_pay_address((seed + seed2 + seed3)[:131])

# ---------- Payroll batch ----------
@dataclass
class Employee:
    name: str; pay_address: str; amount_idr: int; role: str = "staff"
    def validate(self):
        if not self.name.strip(): raise PayrollError("employee name empty")
        if not is_valid_pay_address(self.pay_address): raise PayrollError(f"invalid pay address for {self.name}")
        if not isinstance(self.amount_idr, int) or self.amount_idr <= 0: raise PayrollError(f"amount must be positive int IDR for {self.name}")

def parse_csv(text: str):
    rows = list(csv.DictReader(io.StringIO(text.strip())))
    if not rows: raise PayrollError("CSV empty")
    out = []
    for r in rows:
        try: amt = int(str(r["amount_idr"]).replace(".", "").replace(",", ""))
        except Exception: raise PayrollError(f"bad amount_idr: {r.get('amount_idr')}")
        e = Employee(r["name"].strip(), r["pay_address"].strip(), amt, (r.get("role") or "staff").strip())
        e.validate(); out.append(e)
    names = [e.name.lower() for e in out]; addrs = [e.pay_address for e in out]
    if len(set(names)) != len(names): raise PayrollError("duplicate employee name")
    if len(set(addrs)) != len(addrs): raise PayrollError("duplicate pay address (salary linkability risk)")
    return out

def _leaf(emp: Employee, salt: str, period: str) -> str:
    msg = f"{period}|{emp.name}|{emp.pay_address}|{emp.amount_idr}|{salt}".encode()
    return hashlib.sha256(msg).hexdigest()

def merkle_root(leaves):
    if not leaves: raise PayrollError("no leaves")
    lvl = list(leaves)
    while len(lvl) > 1:
        if len(lvl) % 2: lvl.append(lvl[-1])
        lvl = [hashlib.sha256((lvl[i] + lvl[i+1]).encode()).hexdigest() for i in range(0, len(lvl), 2)]
    return lvl[0]

def merkle_proof(leaves, idx):
    proof, lvl, i = [], list(leaves), idx
    while len(lvl) > 1:
        if len(lvl) % 2: lvl.append(lvl[-1])
        proof.append({"sibling": lvl[i ^ 1], "side": "right" if i % 2 == 0 else "left"})
        lvl = [hashlib.sha256((lvl[j] + lvl[j+1]).encode()).hexdigest() for j in range(0, len(lvl), 2)]
        i //= 2
    return proof

def verify_proof(leaf, proof, root):
    cur = leaf
    for p in proof:
        pair = cur + p["sibling"] if p["side"] == "right" else p["sibling"] + cur
        cur = hashlib.sha256(pair.encode()).hexdigest()
    return hmac.compare_digest(cur, root)

class PayrollBatch:
    def __init__(self, business, period, employees, budget_idr=None, salt=None):
        if not employees: raise PayrollError("no employees")
        for e in employees: e.validate()
        self.business, self.period, self.employees = business, period, employees
        self.salt = salt or secrets.token_hex(16)  # employer-held; never in public export
        self.total = sum(e.amount_idr for e in employees)
        if budget_idr is not None and self.total > budget_idr:
            raise PayrollError(f"total {self.total} exceeds budget {budget_idr}")
        self.leaves = [_leaf(e, self.salt, period) for e in employees]
        self.root = merkle_root(self.leaves)

    def public_summary(self):
        """Safe to post onchain / share: no names, no amounts, no pay addresses."""
        return {"business": self.business, "period": self.period, "headcount": len(self.employees),
                "merkle_root": self.root, "currency": "IDR",
                "note": "Individual salaries hidden. Verify via selective-disclosure receipt."}

    def auditor_pack(self):
        """For accountant/tax: totals for bookkeeping, still no per-person salary."""
        by_role = {}
        for e in self.employees: by_role[e.role] = by_role.get(e.role, 0) + 1
        return {**self.public_summary(), "total_idr": self.total, "headcount_by_role": by_role,
                "disclosure": "total+headcount only; per-employee amounts withheld"}

    def receipt(self, name):
        """Selective disclosure: one employee proves own salary is in the batch."""
        for i, e in enumerate(self.employees):
            if e.name == name:
                return {"business": self.business, "period": self.period, "employee": e.name,
                        "amount_idr": e.amount_idr, "salt": self.salt, "pay_address": e.pay_address,
                        "leaf": self.leaves[i], "proof": merkle_proof(self.leaves, i), "merkle_root": self.root}
        raise PayrollError(f"employee not found: {name}")

def verify_receipt(r):
    leaf = _leaf(Employee(r["employee"], r["pay_address"], r["amount_idr"]), r["salt"], r["period"])
    return leaf == r["leaf"] and verify_proof(leaf, r["proof"], r["merkle_root"])

def leak_check(public_obj, employees):
    """Fail if a supposedly-public export contains private payroll data."""
    blob = json.dumps(public_obj)
    leaks = []
    for e in employees:
        if e.name in blob: leaks.append(f"name leaked: {e.name}")
        if e.pay_address in blob: leaks.append(f"pay address leaked: {e.name}")
        if str(e.amount_idr) in blob: leaks.append(f"amount leaked: {e.name}")
    return leaks

def send_shielded(batch, credentials=None):
    if not credentials:
        raise CredentialsRequired(
            "Shielded AnomaPay transfer needs Heliax-issued backend/indexer credentials "
            "(docs.anoma.net/build-simple-app). Demo stops at validated batch + receipts; "
            "settlement is NOT simulated as real.")
    raise CredentialsRequired("Credentialed settlement path not wired in local demo.")
