"""Modul DPL/DPF: daftar (index.html) + detail per case alur (di sini satu case: Menunggu SM, detail-menunggu-sm.html) + form (buat.html),
satu artifact. Semua baris dengan case yang sama membuka detail case itu; dropdown pratinjau diisi bundle(flow=...)."""
import sys
sys.path.insert(0, '<skill-dir>/scripts')  # ganti <skill-dir> dengan path skill
from exo import *

def rp(x): return 'Rp' + f'{round(x):,}'.replace(',', '.')
def rpj(x): return 'Rp' + f'{x / 1e6:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.') + ' jt'

# Pool produk (nama, kode · principal, kategori, HNA, qty dasar, diskon PI, diskon distributor, campaign PI)
POOL = [("MICROLAX NEW PACKAGING", "006845 · PT PHAROS", "ETH", 20685, 30, 5, 5, 2),
        ("PRAXION 100MG/ML DROPS SUSPENSI", "007550 · PT SSB", "ETH", 27300, 30, 10, 5, 6),
        ("PRORIS SUSPENSI 60 ML", "003259 · PT PHAROS", "OTC", 25300, 60, 5, 5, 2),
        ("OZEN DROPS 12 ML", "006119 · PT SSB", "ETH", 74750, 10, 10, 5, 5),
        ("OZEN 5MG/5ML SYRUP 60 ML", "032178 · PT SSB", "ETH", 42158, 20, 10, 5, 4),
        ("NARFOZ 4 MG/5 ML SYRUP 30 ML", "015942 · PT SSB", "ETH", 64062, 10, 10, 5, 3),
        ("CLINOVIR 400 TABLET", "001488 · PT SSB", "ETH", 272250, 5, 10, 5, 5),
        ("POLYSILANE SUSPENSI 100 ML", "004909 · PT PHAROS", "OTC", 22279, 50, 5, 5, 2),
        ("SALBUVEN EXPECTORANT SYR 100ML", "007021 · PT SSB", "OTC", 44000, 15, 10, 5, 5),
        ("NYTEX 100 MG/5 ML DRY SYRUP 75 ML", "025941 · PT SSB", "ETH", 39000, 4, 10, 5, 8),
        ("BRION OINTMENT 20 G", "033080 · PT PML", "OTC", 98400, 6, 10, 5, 8)]

# id, tipe, segmen, tanggal, hari, outlet, kode, sektor, kota, pengaju, NIP, indeks produk dari POOL, faktor qty
ROWS = [("DPF2612020042", "DPF", "ETHICAL · AMS", "2 Des 2026", 1, "PULE MEDIKA, APT", "FG003724", "APOTEK", "KAB. BEKASI", "ARIF NUGROHO", "P100322", list(range(11)), 1.0),
        ("DPF2612010015", "DPF", "ETHICAL · AMS", "1 Des 2026", 2, "MANDAYA KARAWANG, RS", "FH000295", "HOSPITAL", "KAB. KARAWANG", "BUDI SANTOSO", "P100248", [1, 3, 6], 2.0),
        ("DPL2612010008", "DPL", "ETHICAL · PPG", "1 Des 2026", 2, "PEDULI SEHAT, KL", "FG003990", "KLINIK", "KAB. BEKASI", "ARIF NUGROHO", "P100322", [4, 7], 1.0),
        ("DPF2611300080", "DPF", "ETHICAL · AMS", "30 Nov 2026", 3, "PULE MEDIKA, APT", "FG003724", "APOTEK", "KAB. BEKASI", "ARIF NUGROHO", "P100322", [0, 1, 3, 4, 5], 1.5),
        ("DPF2611290031", "DPF", "ETHICAL · AMS", "29 Nov 2026", 4, "AMANDA, RSIA", "FG000842", "HOSPITAL", "KOTA BEKASI", "SARI INDAH", "P100396", [1, 6, 8], 1.2),
        ("DPF2611280012", "DPF", "ETHICAL · PPG", "28 Nov 2026", 5, "SUMBER WARAS, APT", "FI000212", "APOTEK", "KAB. BEKASI", "DEWI LESTARI", "L100174", [3, 9], 2.0),
        ("DPF2611270044", "DPF", "ETHICAL · AMS", "27 Nov 2026", 6, "HARAPAN MULIA, RS", "FG002131", "HOSPITAL", "KAB. KARAWANG", "SARI INDAH", "P100396", [0, 2, 5, 6], 1.0)]

def calc(r):
    items = []
    for i in r[11]:
        n, c, kat, hna, q, pi, d, cp = POOL[i]
        q = max(1, round(q * r[12]))
        gross = hna * q
        net = gross * (1 - (pi + d) / 100)
        items.append(dict(n=n, c=c, kat=kat, hna=hna, q=q, pi=pi, d=d, cp=cp, gross=gross, net=net))
    gross = sum(x['gross'] for x in items); net = sum(x['net'] for x in items)
    pis = sorted({x['pi'] for x in items})
    eth = sum(1 for x in items if x['kat'] == 'ETH'); otc = len(items) - eth
    prod = ' + '.join(p for p in (f'{eth} ETH' if eth else '', f'{otc} OTC' if otc else '') if p)
    rng = f'{pis[0]}%' if len(pis) == 1 else f'{pis[0]}-{pis[-1]}%'
    level = 'ASM' if pis[-1] <= 5 else 'SM' if pis[-1] <= 10 else 'NSM'
    return dict(items=items, gross=gross, net=net, disc=gross - net, prod=prod, rng=rng, maxpi=pis[-1], level=level,
                kat='Semua kategori' if eth and otc else ('Ethical' if eth else 'OTC'))

C = {r[0]: calc(r) for r in ROWS}
# Detail per case alur, bukan per baris: semua baris di contoh ini berstatus Menunggu SM, jadi satu halaman detail.
CASE_PAGE = {'Menunggu SM': 'detail-menunggu-sm.html'}
page_of = lambda rid: CASE_PAGE['Menunggu SM']

# ---------------------------------------------------------------- daftar
def list_page():
    total = sum(C[r[0]]['disc'] for r in ROWS)
    sel = ROWS[:2]; sel_disc = sum(C[r[0]]['disc'] for r in sel)
    rows = [{"cells": [(r[0], f"{r[2]} · {r[3]}", page_of(r[0])), (badge("Menunggu SM", "warning"), f"{r[4]} hari berjalan"),
                       (rp(C[r[0]]['disc']), f"Diskon PI {C[r[0]]['rng']}"), rp(C[r[0]]['gross']), (r[5], r[6]),
                       (C[r[0]]['prod'], C[r[0]]['kat']), (r[9], r[10])], "checked": i < 2} for i, r in enumerate(ROWS)]
    lvl = [("ASM", "Sampai 5%"), ("SM", "Di atas 5% s.d. 10%"), ("NSM", "Di atas 10% s.d. 20%"), ("ASD", "Di atas 20% s.d. 30%"), ("Sales Director", "Di atas 30%")]
    # Satu aksi sekunder (pindah ke samping judul di HP); Buat pengajuan di bar bawah di HP/tablet.
    # Selama ada baris terpilih, bar Buat pengajuan tidak tampil (bulk_bar mengambil alih).
    main = header("DPL/DPF", actions=[button("Syarat level approval", icon="list-check", open="modal-syarat")],
                  bottom=[button("Buat pengajuan", "primary", icon="plus", href="buat.html")], bottom_bar=False)
    main += stack(
        summary([("Menunggu SM", "7", "DPF 6 · DPL 1 · rata-rata 3,3 hari berjalan"),
                 ("Menunggu NSM", "2", "DPF 2 · DPL 0 · rata-rata 6 hari berjalan"),
                 ("Menunggu distributor", "4", "DPF 3 · DPL 1 · rata-rata 9,5 hari berjalan"),
                 ("Value diskon menunggu Anda", rpj(total), f"{rp(total)} dari 7 pengajuan")]),
        bulk_bar("2 dari 7 terpilih", [button("Tolak", "danger", icon="x", open="modal-tolak"), button("Setujui", "primary", icon="check", open="modal-setuju")]),
        table([("Pengajuan", "left", True), "Status", ("Value diskon", "right", True), ("Value sales PO", "right", True), "Outlet", ("Produk", "left", True), "Pengaju"],
              rows, select=True, row_action=lambda i: action_icon("history", f"Riwayat approval {ROWS[i][0]}"), footer=(7, 7, "pengajuan")))
    overlays = (
        drawer_filter([field("select", "Tipe diskon", "DPF dan DPL", required=False), field("autocomplete", "Pengaju", "Cari NIP atau nama", required=False),
                       field("select", "Project", "Semua project", required=False), field("autocomplete", "Outlet", "Cari kode atau nama outlet", required=False),
                       field("select", "Distributor", "Pilih distributor", required=False, disabled=True, description="Pilih outlet terlebih dulu."),
                       field("date", "Periode pengajuan", "1 Des s.d. 31 Des 2026", required=False, description="Wajib diisi untuk ekspor.")])
        + modal("modal-syarat", "Syarat level approval DPL, DPF, dan diskon custom", stack(
            text("Level approval ditentukan dari persentase diskon yang menjadi beban principal, dihitung terpisah untuk setiap produk."),
            card(simple_table(["Approval sampai", "Diskon beban principal"], lvl)),
            alert("Ketentuan", "Pengajuan berisi produk dengan diskon principal 8% dan 15% disetujui sampai NSM.")), button("Tutup", close=True))
        + modal("modal-setuju", "Setujui 2 pengajuan", f"{sel[0][0]} dan {sel[1][0]} dengan total value diskon {rp(sel_disc)} akan disetujui dan diteruskan sesuai level approval masing-masing.",
                button("Batal", close=True) + button("Setujui", "primary", close=True))
        + modal("modal-tolak", "Tolak 2 pengajuan", stack(text("Alasan ini dikirim ke pengaju kedua pengajuan."),
                field("textarea", "Alasan penolakan", "contoh: Diskon melebihi histori outlet")),
                button("Batal", close=True) + button("Tolak", "danger", icon="x", close=True)))
    return ("DPL/DPF", "Discounts", main, overlays)

# ---------------------------------------------------------------- detail
def detail_page(r):
    rid, tipe, seg, tgl, hari, outlet, kode, sektor, kota, nama, nip = r[:11]
    c = C[rid]
    dist = seg.split(' · ')[1]
    prev = [x for x in ROWS if x[5] == outlet and x[0] != rid]
    main = header(rid, back="DPL/DPF", back_href="index.html", badge_html=badge("Menunggu SM", "warning"),
                  meta=f"{seg} · Diajukan {nama} ({nip}), {tgl}, 17.11 · {hari} hari berjalan",
                  actions=[button("Ekspor", icon="file-export"), button("Ubah"), button("Batalkan", open="modal-batal")],
                  bottom=[button("Tolak", "danger", icon="x", open="modal-tolak"), button("Setujui", "primary", icon="check", open="modal-setuju")],
                  bottom_below="sm")
    left = (card(data_list([("Tipe diskon", f"{tipe} ({c['kat'].lower()})"), ("Outlet", (outlet, f"{kode} · {sektor} · {kota}")),
                            ("Distributor", dist), ("Pengaju", (nama, f"{nip} · Field Force"))]), title="Informasi umum")
            + card(data_list([("Tanggal PO", tgl), ("Nomor PO", None), ("Catatan pengaju", "PO tidak terbuka, mohon dibantu dipercepat.", True)], columns=2), title="Purchase order")
            + card(data_list([("Menunggu SM", ("RINA PUTRI (L100137)", f"Sejak {tgl}, 17.11")), ("Diajukan", (f"{nama} ({nip})", f"{tgl}, 17.11"))]), title="Riwayat approval")
            + (card(data_list([(p[0], (link(p[0], page_of(p[0])) + sub(f"{p[3]} · value diskon {rp(C[p[0]]['disc'])} · PI {C[p[0]]['rng']}"), None)) for p in prev]), title="Pengajuan lain di outlet ini") if prev else ''))
    right = (card(simple_table(["Periode", ("Cost ratio", "right"), ("Nilai sales", "right"), ("Biaya murni", "right")],
                               [("Sep 2026", None, "Rp0", "Rp0"), ("Okt 2026", None, rp(c['gross'] * 0.4), "Rp0"), ("Nov 2026", "7,51%", rp(c['gross'] * 0.27), rp(c['gross'] * 0.02)),
                                ("Rata-rata 3 bulan", "7,51%", rp(c['gross'] * 0.22), rp(c['gross'] * 0.007)), ("Des 2026 (bulan ini)", None, "Rp0", "Rp0")]), title="Performa sales outlet")
             + card(data_list([("Value sales PO", (rp(c['gross']), "Sebelum diskon")), ("Nilai diskon", (rp(c['disc']), f"Setelah diskon {rp(c['net'])}")),
                               ("Range diskon PI", c['rng']), ("Total produk", (f"{len(c['items'])} produk", c['prod'])),
                               ("Level approval", f"Sampai {c['level']}, karena diskon principal tertinggi {c['maxpi']}%.", True),
                               ("Pengajuan distributor", ("Belum tersedia", "Muncul setelah pengajuan disetujui"), True)], columns=2), title="Ringkasan diskon"))
    prod = card(simple_table(["Produk", ("Qty", "right"), ("HNA", "right"), ("Value sales", "right"), ("Diskon PI", "right"),
                              ("Diskon distributor", "right"), ("Total diskon", "right"), ("Campaign PI", "right")],
                             [((x['n'], x['c']), str(x['q']), (rp(x['hna'] * (1 - (x['pi'] + x['d']) / 100)), "HNA " + rp(x['hna'])), rp(x['net']),
                               (f"{x['pi']}%", f"Hist. 0% · +{x['pi']}%"), (f"{x['d']}%", f"Hist. 0% · +{x['d']}%"), f"{x['pi'] + x['d']}%", f"{x['cp']}%")
                              for x in c['items']]), title=f"Produk ({len(c['items'])})")
    main += stack(grid((5, left), (7, right)), prod)
    overlays = (
        modal("modal-setuju", "Setujui pengajuan", f"{rid} untuk {outlet} dengan nilai diskon {rp(c['disc'])} akan disetujui. Diskon principal tertinggi {c['maxpi']}%, jadi pengajuan langsung diteruskan ke distributor.",
              button("Batal", close=True) + button("Setujui", "primary", close=True))
        + modal("modal-tolak", "Tolak pengajuan", stack(text("Alasan penolakan dikirim ke pengaju."), field("textarea", "Alasan penolakan", "contoh: Diskon melebihi histori outlet")),
                button("Batal", close=True) + button("Tolak", "danger", icon="x", close=True))
        + modal("modal-batal", "Batalkan pengajuan", "Pengajuan yang dibatalkan tidak bisa diproses lagi. Pengaju perlu membuat pengajuan baru.",
                button("Kembali", close=True) + button("Batalkan pengajuan", "danger", close=True)))
    return (rid, "Discounts", main, overlays)

# ---------------------------------------------------------------- form
def form_page():
    main = header("Buat pengajuan DPL/DPF", back="DPL/DPF", back_href="index.html",
                  bottom=[button("Batal", href="index.html"), button("Ajukan", "primary", open="modal-ajukan")])
    produk = accordion([("Produk 1", "Belum diisi", stack(
        field("autocomplete", "Produk", "Cari kode atau nama produk", disabled=True),
        fields_row(field("select", "Diskon PI", "Pilih persentase", disabled=True), field("text", "Qty", "0", disabled=True)),
        fields_row(field("select", "Diskon distributor", "Pilih persentase", disabled=True),
                   field("text", "Diskon DPL aktif", "Terisi otomatis", required=False, disabled=True))))])
    left = (form_card("Outlet dan kategori", field("autocomplete", "Outlet", "Cari kode atau nama outlet"), field("select", "Kategori produk", "Semua kategori"))
            + form_card("Produk (1)", produk,
                        group(button("Tambah produk", "light", icon="plus", disabled=True), button("Impor dari Excel", icon="file-export", disabled=True)),
                        sub("Pilih outlet dulu."),
                        alert("Level approval dihitung per produk", "Diskon PI tertinggi menentukan approver: sampai 5% ASM, 10% SM, 20% NSM, 30% ASD, di atasnya Sales Director.")))
    right = form_card("Detail PO", field("date", "Tanggal PO", "DD/MM/YYYY"), field("text", "Nomor PO", "contoh: PO/PM/2612/018", required=False),
                      field("select", "Distributor", "Pilih distributor"), field("number", "Value sales PO", "0", description="Terisi otomatis dari daftar produk"),
                      field("textarea", "Catatan", "contoh: PO tidak terbuka, mohon dipercepat", required=False),
                      segmented("Tipe diskon", ["DPF", "DPL"]), dropzone("Dokumen PO"))
    main += grid((6, left), (6, right))
    overlays = modal("modal-ajukan", "Ajukan pengajuan DPL/DPF", "Pengajuan dikirim ke approver sesuai diskon PI tertinggi. Data tidak bisa diubah selama menunggu approval.",
                     button("Batal", close=True) + button("Ajukan", "primary", close=True))
    return ("Buat pengajuan DPL/DPF", "Discounts", main, overlays)

if __name__ == '__main__':
    pages = {'index.html': list_page(), 'buat.html': form_page()}
    pages[CASE_PAGE['Menunggu SM']] = detail_page(ROWS[0])  # contoh data case: baris pertama
    bundle('./out-dpl', pages, flow=[('DPL/DPF', 'Daftar pengajuan', 'index.html'),
                                     ('DPL/DPF', 'Detail · menunggu SM (approver)', 'detail-menunggu-sm.html'),
                                     ('DPL/DPF', 'Buat pengajuan', 'buat.html')])
