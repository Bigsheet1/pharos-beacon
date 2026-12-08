# Pharos Beacon

Skill Claude untuk membuat **mockup/prototype halaman Exodus** (aplikasi sales Pharos) yang tampilannya identik dengan aplikasi aslinya, memakai design system baru (Mantine + tema Pharos).

Cocok untuk: list, form, detail, dashboard, modal, drawer filter, sampai memvisualkan user story, untuk modul seperti entertainment, outlet, produk, customer, karyawan, sales target, DPL/DPF, klaim, dan approval SM/NSM.

> ⚠️ **Internal only.** Repo ini private dan berisi design internal Exodus. Jangan bagikan file skill atau hasil mockup ke luar tim.

**Versi terbaru: `v1.0.0`** · [Riwayat versi](#riwayat-versi)

---

## Daftar Isi

1. [Pilih Jalur Install](#1-pilih-jalur-install)
2. [Jalur A: Claude Code](#2-jalur-a-claude-code)
3. [Jalur B: Chat Claude (claude.ai)](#3-jalur-b-chat-claude-claudeai)
4. [Jalur C: Antigravity](#4-jalur-c-antigravity)
5. [Cara Pakai](#5-cara-pakai)
6. [Cek Versi yang Terpasang](#6-cek-versi-yang-terpasang)
7. [Troubleshooting](#7-troubleshooting)
8. [FAQ](#8-faq)
9. [Riwayat Versi](#riwayat-versi)

---

## 1. Pilih Jalur Install

Skill ini bisa dipakai di tiga tempat. Pilih salah satu sesuai yang kamu pakai sehari-hari:

| | **Jalur A: Claude Code** (disarankan) | **Jalur B: Chat Claude** | **Jalur C: Antigravity** (beta) |
|---|---|---|---|
| Dipakai di | Tab **Code** di aplikasi Claude desktop, terminal (`claude`), VS Code / JetBrains | Tab **Chat** di aplikasi Claude desktop, atau website claude.ai | Google Antigravity |
| Cara install | Perintah `/plugin`, langsung dari repo ini | Download zip, lalu upload di Settings | Perintah `agy plugin install`, langsung dari repo ini |
| Cara update | Satu perintah | Download dan upload ulang zip-nya | Jalankan ulang perintah install |
| Butuh Git | Ya | Tidak | Ya |
| Pratinjau Desktop/Mobile dalam satu link | ✅ | ✅ | ❌ (hasil berupa file HTML) |

> Tidak yakin? Kalau kamu biasa chat dengan Claude lewat website atau tab Chat, pilih **Jalur B**.
>
> **Jalur C masih beta:** skill ini dirancang untuk Claude. Di Antigravity, hasilnya berupa file HTML biasa (tanpa link artifact) dan belum dites menyeluruh. Laporkan ke maintainer kalau ada yang tidak jalan.

---

## 2. Jalur A: Claude Code

### Persiapan

| Kebutuhan | Cara cek / dapatkan |
|---|---|
| **Claude Code** | Aplikasi Claude desktop (tab **Code**) atau CLI. Cek di terminal: `claude --version` |
| **Git** | Cek di terminal: `git --version`. Kalau belum ada, install [Git for Windows](https://git-scm.com/download/win) / `brew install git` (Mac) |
| **Python 3** | Cek di terminal: `python --version`. Skill memakai script Python untuk merakit mockup. Kalau belum ada, install dari [python.org](https://www.python.org/downloads/) |
| **Playwright** (opsional) | Untuk pengecekan tampilan otomatis di 3 lebar layar: `pip install playwright` lalu `playwright install chromium`. Tanpa ini mockup tetap jadi, hanya tidak dicek otomatis |
| **Akses ke repo ini** | Minta ke maintainer untuk ditambahkan ke repo, lalu cek email dan klik **Accept invitation** |

### Install (cukup sekali)

**Langkah 1: Pastikan Git bisa login ke repo**

Buka terminal (PowerShell / Terminal), lalu coba clone repo ini sekali:

```bash
git clone https://github.com/Bigsheet1/pharos-beacon.git
```

- Kalau muncul jendela browser untuk login, login dengan akun GitHub kamu. Kredensialnya akan tersimpan otomatis.
- Kalau clone **berhasil**, akses kamu sudah benar dan folder hasil clone boleh dihapus.
- Kalau **gagal**, lihat bagian [Troubleshooting](#7-troubleshooting).

**Langkah 2: Daftarkan marketplace Pharos**

Buka Claude Code, lalu ketik:

```
/plugin marketplace add https://github.com/Bigsheet1/pharos-beacon.git
```

**Langkah 3: Install skill**

```
/plugin install pharos-beacon@pharos
```

**Langkah 4: Restart Claude Code**

Tutup lalu buka lagi Claude Code supaya skill terbaca.

**Langkah 5: Cek apakah berhasil**

Ketik `/plugin`, lalu pastikan **pharos-beacon** muncul di daftar plugin yang terpasang.

> 💡 **Pakai aplikasi desktop?** Kalau perintah `/plugin` tidak tersedia di tab Code, jalankan Langkah 2–3 lewat terminal: ketik `claude`, lalu masukkan perintahnya di sana.

### Update

Kalau ada pengumuman versi baru:

```
/plugin marketplace update pharos
```

Lalu restart Claude Code.

### Uninstall

```
/plugin uninstall pharos-beacon@pharos
```

---

## 3. Jalur B: Chat Claude (claude.ai)

### Persiapan

- Akses ke repo ini (minta ke maintainer, lalu **Accept invitation** dari email).
- Di Claude, buka **Settings → Capabilities** dan pastikan **Code execution and file creation** aktif. Skill ini menjalankan script untuk merakit mockup.

### Install

1. Buka halaman **[Releases](https://github.com/Bigsheet1/pharos-beacon/releases)** repo ini.
2. Di versi terbaru, download file **`pharos-beacon.zip`**.
   > ⚠️ Jangan pakai tombol hijau **Code → Download ZIP**. Isinya seluruh repo, bukan format yang bisa di-upload sebagai skill.
3. Di Claude, buka **Settings → Capabilities → Skills**, lalu **Upload skill** dan pilih `pharos-beacon.zip`.
4. Pastikan **pharos-beacon** muncul di daftar skill dan dalam keadaan aktif.

### Update

1. Hapus skill **pharos-beacon** yang lama di **Settings → Capabilities → Skills**.
2. Download `pharos-beacon.zip` versi terbaru dari **Releases**, lalu upload lagi.

### Uninstall

Hapus **pharos-beacon** di **Settings → Capabilities → Skills**.

---

## 4. Jalur C: Antigravity

> 🧪 **Beta.** Hasilnya berupa file HTML per halaman, bukan link pratinjau seperti di Claude. Lihat [Hasilnya](#hasilnya).

### Persiapan

| Kebutuhan | Cara cek / dapatkan |
|---|---|
| **Antigravity + perintah `agy`** | Cek di terminal: `agy --version` |
| **Git** | Cek di terminal: `git --version`. Kalau belum ada, install [Git for Windows](https://git-scm.com/download/win) / `brew install git` (Mac) |
| **Python 3** | Cek di terminal: `python --version`. Kalau belum ada, install dari [python.org](https://www.python.org/downloads/) |
| **Playwright** (opsional) | `pip install playwright` lalu `playwright install chromium`, untuk pengecekan tampilan otomatis |
| **Akses ke repo ini** | Minta ke maintainer untuk ditambahkan ke repo, lalu cek email dan klik **Accept invitation** |

### Install

**Langkah 1: Pastikan Git bisa login ke repo**

Sama seperti Jalur A: coba clone repo ini sekali di terminal. Kalau berhasil, folder hasil clone boleh dihapus.

```bash
git clone https://github.com/Bigsheet1/pharos-beacon.git
```

**Langkah 2: Install plugin**

```bash
agy plugin install https://github.com/Bigsheet1/pharos-beacon
```

**Langkah 3: Mulai sesi baru**

Skill dibaca saat sesi dimulai, jadi buka sesi atau percakapan baru di Antigravity.

Plugin tersimpan di folder `~/.gemini/config/plugins/pharos-beacon/`.

### Update

Antigravity tidak punya perintah update. Jalankan ulang perintah install; repo akan di-clone ulang dan menggantikan versi lama:

```bash
agy plugin install https://github.com/Bigsheet1/pharos-beacon
```

Lalu mulai sesi baru.

### Nonaktifkan / Uninstall

```bash
agy plugin disable pharos-beacon     # matikan sementara
agy plugin uninstall pharos-beacon   # hapus
```

---

## 5. Cara Pakai

Ada dua cara memanggil skill ini, berlaku untuk semua jalur.

### Cara 1: Minta seperti biasa

Cukup minta dengan bahasa biasa. Claude akan otomatis memakai skill ini kalau permintaanmu menyangkut halaman Exodus:

```
tolong bikinin mockup form tambah customer di Exodus
```

### Cara 2: Panggil langsung (khusus Claude Code)

Ketik `/pharos-beacon` diikuti permintaanmu:

```
/pharos-beacon buatkan mockup halaman list outlet dengan filter area dan status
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
| Dari screenshot lama | Lampirkan screenshot halaman Exodus versi lama, lalu: `Buatkan versi design system baru dari halaman ini.` |

### Tips supaya hasilnya lebih pas

- **Sebut modulnya:** outlet, customer, sales target, DPL/DPF, klaim, dll.
- **Sebut jenis halamannya:** list, form, detail, dashboard, modal, drawer.
- **Sebut field atau kolom yang dibutuhkan.** Makin spesifik, makin mendekati kebutuhan.
- **Sebut state-nya kalau perlu,** misalnya kondisi kosong (empty state), error validasi, atau data banyak.
- **Kalau minta usulan perubahan,** bilang saja *"ini usulan"*. Claude akan menandai bagian mana yang berbeda dari layout Exodus yang sudah berjalan.
- **Revisi bertahap.** Setelah mockup jadi, minta perubahan kecil: *"tambahkan kolom area"*, *"pindahkan tombol export ke kanan atas"*.

### Hasilnya

Satu permintaan menghasilkan **satu prototype multi-halaman** (misalnya list → detail per baris → form), lengkap dengan pratinjau **Desktop (1440 px) / Mobile (390 px) / Keduanya**.

- **Jalur A & B:** kalau fitur artifact aktif, Claude akan memberi **link artifact** yang bisa langsung dibuka dan dibagikan ke tim.
- **Jalur C (Antigravity), atau kalau artifact tidak aktif:** hasilnya berupa **file HTML** di folder kerja. Buka di browser; link antarhalaman tetap jalan selama file-nya di folder yang sama.

> Mockup ini untuk **Exodus web** (desktop dan tampilan web di HP). Untuk desain aplikasi mobile native, tampilan Mobile-nya adalah versi web responsif.

---

## 6. Cek Versi yang Terpasang

Bandingkan versi yang kamu pakai dengan **Versi terbaru** di bagian atas README ini.

| Jalur | Cara cek |
|---|---|
| **A: Claude Code** | Ketik `/plugin`, lalu lihat versi di samping **pharos-beacon** pada daftar plugin terpasang |
| **B: Chat Claude** | Cek nama file zip yang terakhir kamu download dari Releases, atau tanyakan ke Claude: `skill pharos-beacon versi berapa?` |
| **C: Antigravity** | Buka `~/.gemini/config/plugins/pharos-beacon/skills/pharos-beacon/SKILL.md`, lihat baris `version` di bagian atas |

Kalau versimu lebih lama, ikuti langkah **Update** di jalur masing-masing.

---

## 7. Troubleshooting

| Masalah | Kemungkinan penyebab | Solusi |
|---|---|---|
| `authentication failed`, `403`, atau `repository not found` | Belum punya akses atau belum login Git | Pastikan sudah **Accept** undangan repo, lalu ulangi [Langkah 1](#install-cukup-sekali) |
| Halaman Releases atau repo menampilkan **404** | Belum punya akses ke repo atau belum login GitHub | Login ke GitHub dan pastikan undangan sudah di-**Accept** |
| Skill tidak muncul setelah install (Jalur A) | Claude Code belum di-restart | Restart Claude Code, lalu cek lagi lewat `/plugin` |
| `/plugin` tidak dikenali | Versi Claude Code lama, atau dijalankan dari aplikasi desktop | Update Claude Code, atau jalankan dari terminal dengan `claude` |
| Upload zip gagal (Jalur B) | Yang di-upload hasil **Code → Download ZIP** | Download `pharos-beacon.zip` dari halaman **Releases** |
| Skill terpasang tapi tidak bisa membuat mockup (Jalur B) | **Code execution** belum aktif | Aktifkan di **Settings → Capabilities** |
| Hasil mockup masih tampilan lama | Skill belum di-update | Ikuti langkah **Update** di jalur masing-masing |
| Ada dua skill mirip (`pharos-beacon` dan `pharos-beacon-v1` / `exodus-prototype`) | Versi lama hasil upload zip masih terpasang | Hapus versi lama di **Settings → Capabilities → Skills** |
| `agy plugin install` gagal clone (Jalur C) | Belum punya akses, atau Git belum login | Pastikan `git clone` di Langkah 1 berhasil dulu, lalu ulangi install |
| Skill tidak terpakai di Antigravity | Sesi lama masih jalan, atau plugin nonaktif | Mulai sesi baru; kalau masih, jalankan `agy plugin install ...` lagi |
| `ModuleNotFoundError: playwright` | Playwright belum terpasang | Opsional: `pip install playwright` lalu `playwright install chromium`. Mockup tetap bisa dibuat tanpa ini |
| Claude tidak memakai skill saat diminta biasa | Permintaan kurang jelas menyebut Exodus | Sebut "Exodus" di permintaan, atau panggil langsung dengan `/pharos-beacon ...` |

Masih bermasalah? Hubungi maintainer (lihat bagian bawah).

---

## 8. FAQ

**Apa itu skill?**
Skill adalah paket instruksi, template, dan script yang mengajari Claude cara mengerjakan tugas tertentu. Dalam hal ini, tugasnya merakit mockup Exodus dari komponen aslinya, jadi hasilnya konsisten dan tidak dikarang ulang setiap kali.

**Apakah saya perlu bisa coding?**
Tidak. Cukup jelaskan halaman yang kamu butuhkan dengan bahasa biasa. Script di dalam skill dijalankan oleh Claude, bukan oleh kamu.

**Data di mockup itu data asli?**
Bukan. Claude membuat data contoh fiktif yang realistis (nama, NIP, Ref ID, nominal Rupiah). Jangan memasukkan data customer atau karyawan asli ke prompt.

**Apakah saya boleh mengubah isi skill?**
Untuk usulan perubahan, hubungi maintainer supaya semua anggota tim tetap memakai versi yang sama.

---

## Riwayat Versi

| Versi | Tanggal | Perubahan |
|---|---|---|
| **v1.0.0** | 4 Des 2026 | Rilis pertama Pharos Beacon (penerus `exodus-prototype`). Pratinjau Desktop / Mobile / Keduanya, resep layout per menu dari kode exodus-fe, pola mobile asli (toolbar HP, DataCard, bar bawah, BulkActionBar, bottom sheet), pengecekan tampilan otomatis di 3 lebar layar. |

Detail teknis tiap versi ada di bagian *Riwayat versi* pada [`SKILL.md`](skills/pharos-beacon/SKILL.md).

---

## Untuk Maintainer: Merilis Versi Baru

Release dan `pharos-beacon.zip` dibuat **otomatis** oleh GitHub Actions ([`.github/workflows/release.yml`](.github/workflows/release.yml)) setiap ada tag versi baru.

1. Ubah isi skill di `skills/pharos-beacon/`.
2. Naikkan nomor versi di **tiga tempat**: `.claude-plugin/plugin.json` (`version`), `skills/pharos-beacon/SKILL.md` (`version` + riwayat), dan README ini (**Versi terbaru** + tabel **Riwayat Versi**).
3. Commit, push, lalu buat dan push tag-nya:
   ```bash
   git tag v1.1.0
   git push origin main --tags
   ```
4. Dalam 1–2 menit, release baru lengkap dengan `pharos-beacon.zip` muncul di halaman **Releases**. Progresnya bisa dilihat di tab **Actions**.
5. Umumkan ke tim: pengguna Claude Code cukup `/plugin marketplace update pharos`, pengguna Chat download zip baru dari Releases, pengguna Antigravity jalankan ulang `agy plugin install ...`.

---

**Maintainer:** [@Bigsheet1](https://github.com/Bigsheet1) · **Kontak:** Pharos Marketing Software - UI/UX Designer
