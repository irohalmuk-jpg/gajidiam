# Architecture — GajiDiam

```
CSV payroll (owner device only)
  name, pay_address, amount_idr, role
        │  parse_csv: format Pay Address (135B/CRC32/Base64URL),
        │  duplicate name/address guard, positive amount, budget cap
        ▼
PayrollBatch ── salted SHA-256 leaves ──► Merkle root (public commitment)
   │                    │
   │                    ├─► public_summary()  business/period/headcount/root
   │                    ├─► auditor_pack()    + total_idr, headcount_by_role
   │                    └─► receipt(name)     own amount + salt + Merkle proof
   └─ leak_check(export, employees)  fail if name/amount/address in export
        │
        ▼
send_shielded() ──► CredentialsRequired (Heliax backend/indexer creds)
                    production: @anomaorg/anoma-app-sdk keyring in-browser,
                    shielded mint → transfer → burn, keys never uploaded
```

## Trust model
- Owner device holds CSV + salt. Public root commits to the batch without
  revealing it; a receipt reveals exactly one salary to its owner.
- Salt in the receipt is per-batch: sharing a receipt lets the holder verify
  their leaf, not reconstruct coworkers (preimage resistance + unknown
  name/address/amount combos). Rotate salt per period (default: random).
- Duplicate pay-address guard prevents two salaries linkable to one address.
- Honest limit: no shielded settlement is simulated. `send_shielded()` raises
  until Heliax credentials exist; demo addresses are deterministic + labelled.

## Files
- `src/payroll.py` core (stdlib only) · `demo/run_demo.py` CLI demo
- `app/index.html` static interactive demo (same logic in browser, no network)
- `tests/test_payroll.py` unit tests · `examples/payroll-demo.csv` sample input
