"""Modul Zona: region (index.html) + 6 detail area (area-<kode>.html), satu artifact."""
import re, sys
sys.path.insert(0, '<skill-dir>/scripts')  # ganti <skill-dir> dengan path skill
from exo import *

def pct(x, d=1): return f'{x:.{d}f}%'.replace('.', ',')
def ach(p): return badge(pct(p), 'success' if p >= 100 else ('warning' if p >= 50 else 'critical'))
def chg(now, avg):
    return '—' if not avg else (f'{(now - avg) / avg * 100:+.0f}%'.replace('+', '+'))
def jt(x):  # x dalam juta
    if x == 0: return 'Rp0'
    if x < 1: return f'Rp{x * 1e6:,.0f}'.replace(',', '.')
    return f'Rp{x:,.2f} jt'.replace(',', 'X').replace('.', ',').replace('X', '.')

# kode, nama, ASM, NIP, target, proyeksi, aktual, avg3 sales, biaya, avg3 biaya, otx, outlet, avg3 otx, customer, avg3 pssp, sub area
# angka dalam juta Rupiah; sub area: (nama, kode, SPV, NIP, target, proyeksi, aktual, biaya, outlet, otx, customer)
AREAS = [
    ("0973", "CIKARANG PUSAT", "SARI INDAH", "P100396", 222.29, 0, 0, 236, 25.59, 68.21, 0, 23, 12, 193, 0, [
        ("CIKARANG PUSAT + CIBARUSA", "1125", "RATNA DEWI", "P100470", 151.98, 0, 0, 20.59, 12, 0, 108),
        ("CIKARANG PUSAT + LIPPO", "1124", None, None, 70.31, 0, 0, 5.0, 11, 0, 85)]),
    ("0974", "CIKARANG UTARA + CIBITUNG", "YUDI PRATAMA", "L100433", 181.68, 153.24, 20.90, 158.79, 19.74, 60.21, 2, 25, 9, 165, 1.84, [
        ("CIBITUNG + GRAMAPURI", "1037", "MUHAMAD RIZKI", "P100457", 31.33, 0.404404, 0.055146, 0, 21, 1, 69),
        ("CIKARANG UTARA + JABABEKA", "1225", None, None, 150.35, 152.84, 20.84, 19.74, 4, 1, 96)]),
    ("0975", "KARAWANG", "BUDI SANTOSO", "P100248", 482.17, 9.72, 1.33, 627.07, 117.60, 279.62, 2, 81, 38, 231, 0, [
        ("KARAWANG BARAT + GALUH MAS", "0998", None, None, 357.39, 0, 0, 102.49, 6, 0, 66),
        ("KARAWANG BARAT + RENGASDENGKLOK", "0985", "KEVIN WIJAYA", "P100481", 49.97, 0, 0, 6.91, 29, 0, 73),
        ("KARAWANG TIMUR", "1255", None, None, 74.81, 9.72, 1.33, 8.20, 46, 2, 92)]),
    ("0976", "PROJECT BEKASI KABUPATEN + KARAWANG", None, None, 0, 0, 0, 0.755883, 0, 0.000443, 0, 4, 1, 3, 0, [
        ("PROJECT BEKASI KABUPATEN + KARAWANG", "1260", None, None, 0, 0, 0, 0, 4, 0, 3)]),
    ("0977", "TAMBUN SELATAN + CIKARANG KOTA", "ARIF NUGROHO", "P100322", 170.99, 0, 0, 149.59, 35.66, 66.44, 0, 19, 9, 237, 0, [
        ("CIKARANG KOTA + SUKANI", "1256", "RIYADI SAPUTRA", "P100492", 51.27, 0, 0, 6.71, 14, 0, 126),
        ("TAMBUN SELATAN + KOMPAS", "1257", None, None, 119.72, 0, 0, 28.95, 5, 0, 111)]),
    ("0978", "TAMBUN SELATAN + CIKARANG SELATAN", "AGUS WIBOWO", "L100100", 141.11, 6.78, 0.924, 113.74, 11.81, 42.37, 1, 29, 18, 235, 0, [
        ("CIKARANG SELATAN", "1259", None, None, 90.53, 0, 0, 7.38, 5, 0, 76),
        ("TAMBUN SELATAN + SETU", "1258", None, None, 50.58, 6.78, 0.924, 4.43, 24, 1, 159)]),
]
REGION = "BEKASI KABUPATEN + KARAWANG"

def ratio(biaya, sales): return f'Rasio {pct(biaya / sales * 100)}' if sales else ('Belum ada sales' if biaya else 'Belum ada biaya')

def asm_cell(name, nip): return (name, nip) if name else badge("Vacant", "neutral")

# ---------------------------------------------------------------- region
def region_page():
    rows = []
    for a in AREAS:
        k, n, asm, nip, tgt, proy, akt, _, biaya, _, otx, out, _, cust, _, subs = a
        pa = proy / tgt * 100 if tgt else 0
        rows.append([(n, f"Area {k}", f"area-{k}.html"), asm_cell(asm, nip), (jt(proy), f"Target {jt(tgt)}"),
                     (jt(akt), f"{pct(akt / tgt * 100 if tgt else 0, 2)} dari target"), ach(pa), (jt(biaya), ratio(biaya, akt)),
                     (str(otx), f"dari {out} outlet"), (str(cust), "Estimasi PSSP Rp0")])
    main = header(REGION, back="Zona", badge_html=badge("Region", "neutral"),
                  meta="Zona 0687 · SM RINA PUTRI (L100137) · 6 area, 181 outlet",
                  actions=[button("Info pembaruan data sales", icon="info-circle"), button("Ekspor", icon="file-export")])
    main += stack(
        summary([("Proyeksi sales", "Rp169,74 jt", "14,2% dari target Rp1,20 M"),
                 ("Sales aktual", "Rp23,15 jt", "1,9% dari target · avg. 3 bulan Rp1,29 M"),
                 ("Biaya murni", "Rp210,40 jt", "Rasio 909% dari sales aktual"),
                 ("OTX", "5 outlet", "2,8% dari 181 outlet · avg. 3 bulan 89")]),
        alert("Biaya murni jauh di atas sales aktual", "Rasio biaya 909% di periode berjalan. Area KARAWANG menyumbang Rp117,60 jt dengan sales Rp1,33 jt.", "warning"),
        tabs("Area (6)", "Sub area (13)", "Territory (13)"),
        toolbar("Cari nama area atau ASM", period="Des 2026", view=False),
        table([("Area", "left", True), "ASM", ("Proyeksi", "right", True), ("Aktual", "right", True), "Ach.",
               ("Biaya murni", "right", True), ("OTX", "right", True), ("Customer", "right", True)], rows, footer=(6, 6, "area")))
    overlays = drawer_filter([field("select", "Project", "Semua project", required=False),
                              field("autocomplete", "ASM", "Cari NIP atau nama", required=False),
                              field("select", "Pencapaian proyeksi", "Semua pencapaian", required=False, description="Di bawah 50%, 50 sampai 99%, atau 100% ke atas."),
                              field("select", "Status ASM", "Semua status", required=False)])
    return ("Zona", "Zona", main, overlays)

# ---------------------------------------------------------------- detail area
def area_page(a):
    k, n, asm, nip, tgt, proy, akt, avg3, biaya, avgb, otx, out, avgo, cust, avgp, subs = a
    pa = proy / tgt * 100 if tgt else 0
    vac = [s for s in subs if not s[2]]
    meta = f"Area {k} · " + (f"ASM {asm} ({nip})" if asm else "ASM vacant") + f" · {len(subs)} sub area, {out} outlet, {cust} customer"
    main = header(n, back=REGION, back_href="index.html", badge_html=badge("Area", "neutral"), meta=meta,
                  actions=[button("Info pembaruan data sales", icon="info-circle"), button("Ekspor", icon="file-export")])
    tren = simple_table(["Metrik", ("Des 2026", "right"), ("Rata-rata 3 bulan", "right"), ("Perubahan", "right")], [
        ("Sales aktual", jt(akt), jt(avg3), chg(akt, avg3)),
        ("Biaya murni", jt(biaya), jt(avgb), chg(biaya, avgb)),
        ("OTX", f"{otx} outlet", f"{avgo} outlet", chg(otx, avgo)),
        ("Estimasi PSSP", "Rp0", jt(avgp), chg(0, avgp))])
    struktur = data_list([("ASM", (asm, nip) if asm else badge("Vacant", "neutral"))]
                         + [(f"SPV {s[0]}", (s[2], s[3]) if s[2] else badge("Vacant", "neutral")) for s in subs])
    blocks = [summary([("Proyeksi sales", jt(proy), f"{pct(pa)} dari target {jt(tgt)}"),
                       ("Sales aktual", jt(akt), f"{pct(akt / tgt * 100 if tgt else 0)} dari target · avg. 3 bulan {jt(avg3)}"),
                       ("Biaya murni", jt(biaya), ratio(biaya, akt) + " dari sales aktual" if akt else ratio(biaya, akt)),
                       ("OTX", f"{otx} outlet", f"{pct(otx / out * 100 if out else 0)} dari {out} outlet · avg. 3 bulan {avgo}")]),
              grid((7, card(tren, title="Dibanding rata-rata 3 bulan")), (5, card(struktur, title="Struktur area")))]
    if vac:
        names = ', '.join(s[0] for s in vac)
        blocks.append(alert(f"{len(vac)} sub area tanpa SPV", f"{names} belum punya SPV.", "warning"))
    rows = [[(s[0], f"Sub area {s[1]}"), asm_cell(s[2], s[3]), (jt(s[5]), f"Target {jt(s[4])}"),
             (jt(s[6]), f"{pct(s[6] / s[4] * 100 if s[4] else 0, 2)} dari target"), ach(s[5] / s[4] * 100 if s[4] else 0),
             (jt(s[7]), ratio(s[7], s[6])), (str(s[9]), f"dari {s[8]} outlet"), (str(s[10]), "Estimasi PSSP Rp0")] for s in subs]
    blocks += [tabs(f"Sub area ({len(subs)})", f"Territory ({len(subs)})"),
               toolbar("Cari nama sub area atau SPV", period="Des 2026", view=False),
               table([("Sub area", "left", True), "SPV", ("Proyeksi", "right", True), ("Aktual", "right", True), "Ach.",
                      ("Biaya murni", "right", True), ("OTX", "right", True), ("Customer", "right", True)], rows,
                     footer=(len(subs), len(subs), "sub area"))]
    overlays = drawer_filter([field("select", "Pencapaian proyeksi", "Semua pencapaian", required=False),
                              field("select", "Status SPV", "Semua status", required=False)])
    return (n, "Zona", stack(*blocks) if False else main + stack(*blocks), overlays)

if __name__ == '__main__':
    pages = {'index.html': region_page()}
    pages.update({f'area-{a[0]}.html': area_page(a) for a in AREAS})
    bundle('./out-zona', pages)
