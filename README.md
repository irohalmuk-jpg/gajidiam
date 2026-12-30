# GajiDiam — Private UMKM Payroll on AnomaPay

**BNB Chain Privacy Hackathon · AnomaPay track ($10,000) · deadline 16 Jan 2027 06:59 WIB**

Indonesian UMKM owners pay staff by bank transfer / e-wallet — every salary is
visible to anyone who sees the ledger, and staff compare pay. GajiDiam lets an
owner run a payroll batch where **individual salaries stay hidden**, while
bookkeeping still works:

| Audience | Sees | Never sees |
|---|---|---|
| Public / onchain | business, period, headcount, Merkle root | names, amounts, pay addresses |
| Accountant / tax | + total payroll, headcount by role | per-person salary |
| Each employee | own amount + Merkle proof (selective disclosure) | coworkers' salaries |

## What runs today (local, real)
- AnomaPay **Pay Address format validation** per docs.anoma.net: 135 bytes
  (authority/discovery/encryption keys + nullifier commitment + CRC32),
  Base64URL, 180 chars — tamper-evident.
- CSV payroll import with duplicate name/address guards (linkability risk),
  budget cap, positive-amount validation.
- Salted Merkle commitment per batch; per-employee selective-disclosure
  receipt that verifies against the public root; tampered amount fails.
- **Leak checker**: proves the public export contains no name/amount/address.
- Auditor pack: totals for pembukuan without per-person disclosure.

## Honest limit (not faked)
Shielded mint → transfer → burn needs Heliax-issued backend/indexer
credentials (docs.anoma.net/build-simple-app). `send_shielded()` raises
`CredentialsRequired` instead of simulating settlement. Demo Pay Addresses
are deterministic, in real format, labelled demo — production uses
`@anomaorg/anoma-app-sdk` `createUserKeyring()` + `getPayAddressFromKeyring()`
in-browser (Node ≥22), keys never uploaded.

## Run
```bash
python3 demo/run_demo.py
python3 -m unittest discover -s tests -v
```
Stdlib only, no network, no API key, no wallet, no funds.

## Why this wins the track
Not another payment link / bill-split: payroll is recurring, high-trust, and
privacy-sensitive for 65M+ Indonesian UMKM — and selective disclosure solves
the real blocker (accountants need totals, staff must not see each other).
