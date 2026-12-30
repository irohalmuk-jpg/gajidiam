# Submission packet — GajiDiam (repo+app live, belum daftar HackQuest/submit)

- Track: AnomaPay $10.000, BNB Privacy Hackathon, deadline 16 Jan 2027 06:59 WIB
- Daftar: https://www.hackquest.io/hackathons/BNB-Privacy-Hackathon (langkah Almuk)
- Wajib 4 link: codebase https://github.com/irohalmuk-jpg/gajidiam · app website https://irohalmuk-jpg.github.io/gajidiam/ · X post @almuktahiji (draft di
  `docs/VIDEO-SCRIPT.md`) · video pitch (script 75 detik siap rekam)

## Judul + deskripsi copy-ready
**GajiDiam — Private UMKM Payroll on AnomaPay**
Indonesian UMKM salaries are visible in every bank mutation, and staff
compare pay. GajiDiam runs a payroll batch where individual salaries stay
hidden: the public sees headcount + a Merkle root, the accountant sees the
payroll total for bookkeeping, and each employee holds a selective-disclosure
receipt proving their own salary against the public root (tampering fails).
AnomaPay Pay Address format is validated for real (135 bytes, CRC32,
Base64URL 180 chars) in both the Python core and the static web app, whose
Merkle root matches the Python root byte-for-byte. Shielded settlement needs
Heliax-issued backend/indexer credentials, so the demo stops honestly before
it — nothing is simulated as real. Roadmap: in-browser SDK keyring
(`@anomaorg/anoma-app-sdk`), then credentialed shielded mint→transfer→burn.

## Bukti yang bisa dicek juri (lokal, <1 menit)
1. `python3 demo/run_demo.py` → PUBLIC summary + LEAK CHECK clean + receipt verifies
2. `python3 -m unittest discover -s tests -v` → 16/16 lulus
3. Buka `app/index.html` → Jalankan batch → Uji tamper → receipt GAGAL
4. `python3 demo/cli.py examples/payroll-demo.csv --receipt Budi`

## Checklist sebelum submit (semua butuh approval Almuk)
- [x] Publish repo publik (MIT)  - [ ] Daftar HackQuest
- [x] Deploy app website statis  - [ ] Rekam + upload video pitch
- [ ] X post dari @almuktahiji  - [ ] Cek terms payout/KYC HackQuest
