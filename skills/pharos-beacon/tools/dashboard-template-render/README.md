# Render ulang template web-dashboard-template

Hanya untuk memperbarui `dt-*.html`, katalog, dan CSS bagian 2 saat repo berubah. Tidak dipakai untuk membuat mockup.

## Sumber (di komputer user, minta akses baca)
- `C:\Pharos\web-dashboard-template`: `src/`, `bun.lock` (versi Mantine dan lainnya). `node_modules` tidak bisa disalin (hardlink cache bun).
- `C:\Pharos\mantine-themes`: `package.json`, `src/` (tema Pharos dan CSS Modules-nya).
- `C:\Pharos\design-tokens`: `package.json`, `src/`.

## Langkah (workspace, misalnya `/home/claude/render`)
0. Dependensi Python: `pip install --break-system-packages tinycss2`.
1. Salin ketiga repo ke `render/` (`wdt/`, `mantine-themes/`, `design-tokens/`), lalu salin folder `harness/` ini ke `render/harness/`.
2. Tokens: di `design-tokens/`, `npm i style-dictionary@^5.3.2 style-dictionary-utils@^6.0.1`, salin `src/build.ts` ke `src/build.mts`, jalankan `npx tsx src/build.mts`.
3. Harness: `npm i --legacy-peer-deps` paket dengan versi persis dari `bun.lock` (`@mantine/*`, `@tabler/icons-react`, `react`, `react-dom`, `recharts`, `dayjs`, `embla-carousel(-react)`, `lodash`), lalu `npm i -D --legacy-peer-deps vite @vitejs/plugin-react postcss postcss-preset-mantine postcss-simple-vars lightningcss esbuild`.
4. Paket lokal: salin `design-tokens/dist` + `package.json` ke `harness/node_modules/@utilities/design-tokens/`; `node build-theme.mjs ../mantine-themes node_modules/@utilities/mantine-themes` (meniru `scripts/build.ts` tema, jadi hash class `pharos-*` sama dengan app). Kalau hanya tema pharos yang disalin, arahkan import `./primaxcel`, `./econolab`, `./century` di `dist/themes/index.js` ke `./pharos/index.js`.
5. `ln -s <render>/harness/node_modules <render>/wdt/node_modules` dan `ln -s "<render>/wdt/src/app/(mainframe)/templates" <render>/harness/tpl`.
6. `npx vite --host 127.0.0.1` di `harness/` (background), lalu `python3 capture.py` (semua template, 1440 dan 390 px), `python3 capture_tabs.py` (isi tab yang tidak aktif), `python3 cap_sc.py` (komponen terbuka), `python3 capture_var.py` (kondisi data `?kondisi=`/`?peran=` dan offline, untuk katalog). Tombol "Demo" (DemoConditions) mengambang di luar `<main>`, jadi tidak ikut terekam; jangan disalin ke template. Kalau template baru ditambah di `templates-nav.ts`, tambahkan juga di `ROUTES` (`app/main.jsx`, `capture.py`) dan di tabel `T` (`assemble.py`).
7. `python3 delta_css.py <skill>/assets/exodus-mantine.css` (aturan Mantine/komponen yang class-nya belum ada di snapshot Exodus) dan `node theme_delta.cjs <skill>/assets/exodus-mantine.css` (aturan tema yang teksnya belum ada).
8. `python3 assemble.py harness/cap <skill> harness/delta.css harness/theme-delta.css` (template + CSS bagian 2) dan `python3 extract_components.py harness/cap <skill>` (katalog).
9. Cek: `check_mockup.py` untuk tiap `dt-*.html`, bundle semua template, `verify.py --shots`.

## Render bertahap (v1.5.0)
Kalau repo hanya menambah satu atau dua template (cek mtime file), jangan jalankan `assemble.py` untuk semua: ia menulis ulang seluruh CSS bagian 2. Tangkap rute baru saja (`python harness/capture.py freeze-column`), rakit lewat fungsi `build()` untuk entri itu, lalu cari CSS baru terhadap SELURUH CSS skill dengan `harness/delta_inc.py` dan `harness/theme_inc.cjs`, dan tambahkan hasilnya di akhir `assets/exodus-mantine.css` dengan komentar tanggal.
