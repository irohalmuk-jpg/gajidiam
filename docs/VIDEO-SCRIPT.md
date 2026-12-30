# Video pitch script — GajiDiam (75 detik, rekam layar + voiceover ID)

Format: 1080p, layar `app/index.html` + terminal demo. Jangan tampilkan
password/API key/wallet. Semua nominal = demo fiktif, sebut "demo".

| Waktu | Layar | Voiceover (copy-ready) |
|---|---|---|
| 0:00–0:10 | Judul GajiDiam | "Di UMKM, gaji semua orang kelihatan di mutasi. Karyawan saling banding, pemilik serba salah. Ini GajiDiam — payroll privat di atas AnomaPay." |
| 0:10–0:25 | Klik Jalankan batch, sorot kartu Publik | "Tiga karyawan, satu batch. Yang publik lihat cuma headcount dan Merkle root. Leak check: clean — tidak ada nama, nominal, atau pay address." |
| 0:25–0:40 | Kartu Akuntan | "Akuntan tetap bisa pembukuan: total Rp12,7 juta dan headcount per peran. Tapi gaji per orang tetap tertutup." |
| 0:40–0:55 | Kartu Receipt Budi → klik Uji tamper | "Budi memegang receipt-nya sendiri dan membuktikan gajinya masuk batch. Kalau nominal diubah — verifikasi langsung gagal." |
| 0:55–1:15 | Batas jujur + judul | "Format Pay Address Anoma divalidasi nyata: 135 byte, CRC32. Transfer shielded butuh kredensial Heliax, jadi demo berhenti jujur sebelum itu — tidak ada settlement palsu. Roadmap: keyring SDK di browser, lalu shielded transfer ter-kredensial. Gaji diam, pembukuan jalan." |

## Shot list
1. `python3 demo/run_demo.py` (terminal, 3 detik, zoom output PUBLIC + LEAK CHECK clean).
2. Browser `app/index.html`: klik Jalankan → tiga kartu terisi.
3. Klik Uji tamper → receipt merah GAGAL.
4. Tutup di tabel "Siapa melihat apa?".

## Caption / judul video
GajiDiam — Private UMKM Payroll on AnomaPay | BNB Privacy Hackathon

## X post draft (JANGAN post tanpa approval Almuk)
Gaji karyawan UMKM selama ini kelihatan semua di mutasi. 🔐
GajiDiam: payroll privat di @anoma Pay — publik lihat headcount+Merkle root,
akuntan lihat total, karyawan pegang receipt gajinya sendiri.
Demo + leak-check + tamper-proof receipt 👇 [link repo] [link app]
#BNBChain #PrivacyHackathon
