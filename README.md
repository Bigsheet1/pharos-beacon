# Pharos Beacon

Skill Claude Code untuk membuat **mockup/prototype HTML halaman Exodus** (aplikasi sales Pharos) yang tampilannya identik dengan aplikasi aslinya — memakai design system baru (Mantine + tema Pharos).

Cocok untuk: list, form, detail, dashboard, modal, drawer filter, sampai memvisualkan user story — untuk modul seperti entertainment, outlet, produk, customer, karyawan, sales target, DPL/DPF, klaim, dan approval SM/NSM.

> ⚠️ **Internal only.** Repo ini private dan berisi design internal Exodus. Jangan bagikan file skill atau hasil mockup ke luar tim.

---

## Daftar Isi

1. [Persiapan](#1-persiapan)
2. [Install (cukup sekali)](#2-install-cukup-sekali)
3. [Cara Pakai](#3-cara-pakai)
4. [Update ke Versi Terbaru](#4-update-ke-versi-terbaru)
5. [Troubleshooting](#5-troubleshooting)
6. [Uninstall](#6-uninstall)

---

## 1. Persiapan

Pastikan tiga hal ini sudah siap:

| Kebutuhan | Cara cek / dapatkan |
|---|---|
| **Claude Code** | Aplikasi Claude desktop (tab **Code**) atau CLI. Cek di terminal: `claude --version` |
| **Git** | Cek di terminal: `git --version`. Kalau belum ada, install [Git for Windows](https://git-scm.com/download/win) / `brew install git` (Mac) |
| **Akses ke repo ini** | Minta ke maintainer untuk ditambahkan ke repo GitHub ini |

> 📩 Setelah ditambahkan, cek email dan klik **Accept invitation**. Tanpa ini akses belum aktif.

---

## 2. Install (cukup sekali)

### Langkah 1 — Pastikan Git bisa login ke repo

Buka terminal (PowerShell / Terminal), lalu coba clone repo ini sekali:

```bash
git clone https://github.com/<akun-github>/pharos-beacon.git
```

- Jika muncul jendela browser untuk login → login dengan akun GitHub kamu. Kredensial akan tersimpan otomatis.
- Jika clone **berhasil**, berarti akses kamu sudah benar. Folder hasil clone ini boleh langsung dihapus.
- Jika **gagal**, lihat bagian [Troubleshooting](#5-troubleshooting).

### Langkah 2 — Daftarkan marketplace Pharos

Buka Claude Code, lalu ketik:

```
/plugin marketplace add https://github.com/<akun-github>/pharos-beacon.git
```

### Langkah 3 — Install skill

```
/plugin install pharos-beacon@pharos
```

### Langkah 4 — Restart Claude Code

Tutup lalu buka lagi Claude Code supaya skill terbaca.

### Langkah 5 — Cek apakah berhasil

Ketik `/plugin` → pastikan **pharos-beacon** muncul di daftar plugin yang terpasang.

> 💡 **Pakai aplikasi desktop?** Kalau perintah `/plugin` tidak tersedia di tab Code, jalankan Langkah 2–3 lewat terminal: ketik `claude`, lalu masukkan perintahnya di sana. Setelah terpasang, skill juga bisa dipakai dari aplikasi desktop.

---

## 3. Cara Pakai

Ada dua cara memanggil skill ini.

### Cara A — Panggil langsung

Ketik `/pharos-beacon` diikuti permintaanmu:

```
/pharos-beacon buatkan mockup halaman list outlet dengan filter area dan status
```

### Cara B — Minta seperti biasa

Cukup minta dengan bahasa biasa. Claude akan otomatis memakai skill ini kalau permintaanmu menyangkut halaman Exodus:

```
tolong bikinin mockup form tambah customer di Exodus
```

### Contoh prompt

| Kebutuhan | Contoh prompt |
|---|---|
| Halaman list | `Mockup halaman list entertainment, kolom: tanggal, sales, outlet, nominal, status. Ada search dan filter periode.` |
| Form | `Buat form pengajuan klaim: pilih outlet, jenis klaim, nominal, upload bukti, catatan.` |
| Detail | `Halaman detail karyawan dengan tab Info Umum, Area, dan Riwayat Target.` |
| Dashboard | `Dashboard pencapaian sales target per area bulan ini, ada kartu ringkasan dan tabel per sales.` |
| Modal / drawer | `Drawer filter untuk list produk: kategori, brand, status aktif.` |
| Approval flow | `Mockup halaman approval SM untuk DPL, dengan tombol Approve / Reject dan kolom alasan.` |
| Dari user story | `Visualkan user story ini: "Sebagai NSM, saya ingin melihat daftar klaim yang menunggu approval agar bisa memprosesnya cepat."` |

### Tips supaya hasilnya lebih pas

- **Sebut modulnya** — outlet, customer, sales target, DPL/DPF, klaim, dll.
- **Sebut jenis halamannya** — list, form, detail, dashboard, modal, drawer.
- **Sebut field / kolom yang dibutuhkan** — makin spesifik, makin mendekati kebutuhan.
- **Sebut state-nya kalau perlu** — misalnya kondisi kosong (empty state), error validasi, atau data banyak.
- **Revisi bertahap** — setelah mockup jadi, minta perubahan kecil: *"tambahkan kolom area"*, *"pindahkan tombol export ke kanan atas"*.

### Hasilnya

Satu permintaan menghasilkan **satu prototype multi-halaman** (misalnya list → detail per baris → form), lengkap dengan pratinjau **Desktop (1440 px) / Mobile (390 px) / Keduanya**.

- Kalau fitur artifact aktif, Claude akan memberi **link artifact** yang bisa langsung dibuka dan dibagikan ke tim.
- Kalau tidak, hasilnya berupa **file HTML** di folder kerja — buka di browser; link antarhalaman tetap jalan selama file-nya di folder yang sama.

---

## 4. Update ke Versi Terbaru

Kalau maintainer mengumumkan versi baru, jalankan:

```
/plugin marketplace update pharos
```

Lalu restart Claude Code.

> Nama skill **tidak berubah** walaupun versinya naik — tetap `/pharos-beacon`. Riwayat perubahan bisa dilihat di tab **Tags / Releases** repo ini.

---

## 5. Troubleshooting

| Masalah | Kemungkinan penyebab | Solusi |
|---|---|---|
| `authentication failed`, `403`, atau `repository not found` | Belum punya akses / belum login Git | Pastikan sudah ditambahkan ke repo (dan sudah **Accept** undangan di GitHub), lalu ulangi [Langkah 1](#langkah-1--pastikan-git-bisa-login-ke-repo) |
| Skill tidak muncul setelah install | Claude Code belum di-restart | Restart Claude Code, lalu cek lagi lewat `/plugin` |
| `/plugin` tidak dikenali | Versi Claude Code lama, atau dijalankan dari aplikasi desktop | Update Claude Code, atau jalankan dari terminal dengan `claude` |
| Hasil mockup masih tampilan lama | Skill belum di-update | Jalankan `/plugin marketplace update pharos`, lalu restart |
| Claude tidak memakai skill saat diminta biasa | Permintaan kurang jelas menyebut Exodus | Panggil langsung dengan `/pharos-beacon ...` |

Masih bermasalah? Hubungi maintainer skill ini.

---

## 6. Uninstall

```
/plugin uninstall pharos-beacon@pharos
```

---

**Maintainer:** _<nama maintainer>_ · **Kontak:** _<channel Discord / Slack tim>_
