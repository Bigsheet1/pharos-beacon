import { useState } from "react";
import { Button, Input, Stack, TextInput } from "@mantine/core";
import { IconCheck, IconFileExport, IconTrash, IconUserPlus, IconBuildingStore, IconFileInvoice } from "@tabler/icons-react";
import { PageHeader, iconProps } from "@utilities/mantine-themes";
import { FileDropzone } from "@/components/FileDropzone";
import { DateRangePicker } from "@/components/DateRangePicker";
import { ConfirmDialog } from "@/components/ConfirmDialog";
import { SheetModal } from "@/components/SheetModal";
import { BulkActionBar } from "@/components/BulkActionBar";
import { GlobalSearch, GlobalSearchTrigger } from "@/components/GlobalSearch";
import { AutosaveStatus } from "@/components/AutosaveStatus";
import { PageToolbar } from "@/components/PageToolbar";
import { IconFileImport, IconPrinter, IconDownload } from "@tabler/icons-react";

const pdf = (name, kb) => new File([new Uint8Array(kb * 1024)], name, { type: "application/pdf" });

function Dropzones() {
  const a = pdf("bukti-pembelian-1.pdf", 820), b = pdf("bukti-pembelian-2.pdf", 1450), c = pdf("faktur-pajak.pdf", 310);
  const status = (f) => (f === a ? { state: "done" } : f === b ? { state: "uploading", progress: 50 } : { state: "error", message: "Gagal mengunggah" });
  return (
    <Stack gap="xl" maw={560}>
      <div data-sc="file-dropzone kosong">
        <Input.Wrapper label="Foto penyerahan" required>
          <FileDropzone label="Foto penyerahan" description="PNG, JPG, GIF atau PDF, maksimal 3 MB" formatsLabel="PNG, JPG, GIF atau PDF" value={null} onChange={() => {}} touch={false} />
        </Input.Wrapper>
      </div>
      <div data-sc="file-dropzone compact">
        <Input.Wrapper label="Lampiran" description="Opsional">
          <FileDropzone compact label="Lampiran" description="PNG, JPG, GIF atau PDF, maksimal 3 MB" value={null} onChange={() => {}} touch={false} />
        </Input.Wrapper>
      </div>
      <div data-sc="file-dropzone satu file terpilih">
        <Input.Wrapper label="Bukti pembelian" required>
          <FileDropzone label="Bukti pembelian" description="PDF, maksimal 3 MB" value={pdf("bukti-pembelian.pdf", 1240)} onChange={() => {}} touch={false} />
        </Input.Wrapper>
      </div>
      <div data-sc="file-dropzone error">
        <Input.Wrapper label="Bukti pembelian" required error="laporan.docx: format tidak didukung, gunakan PNG, JPG, GIF atau PDF">
          <FileDropzone error label="Bukti pembelian" description="PNG, JPG, GIF atau PDF, maksimal 3 MB" value={null} onChange={() => {}} touch={false} />
        </Input.Wrapper>
      </div>
      <div data-sc="file-dropzone multiple + status upload">
        <Input.Wrapper label="Dokumen pendukung">
          <FileDropzone multiple maxFiles={5} label="Dokumen pendukung" description="PDF, maksimal 3 MB per file, sampai 5 file" value={[a, b, c]} onChange={() => {}} getStatus={status} onRetry={() => {}} touch={false} />
        </Input.Wrapper>
      </div>
    </Stack>
  );
}

const SC = {
  dropzone: () => <Dropzones />,
  "date-range-picker": () => {
    const [v, setV] = useState({ start: "2026-11-11", end: "2026-12-10", preset: "last30" });
    return <div data-sc="date-range-picker"><DateRangePicker value={v} onChange={setV} maxDate="2026-12-11" /></div>;
  },
  "confirm-dialog": () => (
    <ConfirmDialog opened onClose={() => {}} onConfirm={() => {}} title="Hapus 3 klaim?" description="Klaim yang dihapus tidak bisa dikembalikan." confirmLabel="Hapus 3 klaim" confirmColor="critical" />
  ),
  "sheet-modal": () => (
    <SheetModal opened onClose={() => {}} title="Undang anggota">
      <Stack gap="md">
        <TextInput label="Email" placeholder="nama@pharos.co.id" required />
        <TextInput label="Pesan" placeholder="Opsional" />
        <Button.Group><Button variant="default">Batal</Button><Button>Kirim undangan</Button></Button.Group>
      </Stack>
    </SheetModal>
  ),
  "bulk-action-bar": () => (
    <div data-sc="bulk-action-bar">
      <BulkActionBar selectedCount={2} totalCount={12} onClear={() => {}} onSelectAll={() => {}}
        actions={[
          { key: "export", label: "Ekspor", variant: "default", icon: <IconFileExport {...iconProps(16)} />, onClick: () => {}, mobileOverflow: true },
          { key: "reject", label: "Tolak", variant: "light", color: "critical", onClick: () => {} },
          { key: "approve", label: "Setujui", variant: "filled", icon: <IconCheck {...iconProps(16)} />, onClick: () => {} },
        ]} />
    </div>
  ),
  "global-search": () => (
    <>
      <div data-sc="global-search trigger"><GlobalSearchTrigger placeholder="Cari nomor klaim, outlet, atau produk" /></div>
      <GlobalSearch placeholder="Cari nomor klaim, outlet, atau produk"
        onSearch={() => [
          { key: "claims", label: "Klaim", total: 8, seeAllHref: "#", results: [
            { id: "CLM-1042", label: "CLM-1042", description: "Apotek Sehat Sentosa · Rp1.250.000", icon: <IconFileInvoice {...iconProps(16)} />, href: "#" },
            { id: "CLM-1040", label: "CLM-1040", description: "Apotek Makmur Jaya · Rp2.300.000", icon: <IconFileInvoice {...iconProps(16)} />, href: "#" } ] },
          { key: "outlets", label: "Outlet", results: [
            { id: "OUT-00231", label: "APOTEK MAKMUR JAYA", description: "OUT-00231 · Surabaya Timur", icon: <IconBuildingStore {...iconProps(16)} />, href: "#" } ] },
        ]}
        recentSearches={["CLM-1042", "apotek sehat", "paracetamol"]}
        recentlyViewed={[
          { id: "OUT-00231", label: "APOTEK MAKMUR JAYA", description: "Outlet · OUT-00231", icon: <IconBuildingStore {...iconProps(16)} />, href: "#" },
          { id: "CLM-1038", label: "CLM-1038", description: "Klaim · Apotek Century Kemang", icon: <IconFileInvoice {...iconProps(16)} />, href: "#" },
        ]} />
    </>
  ),
  "autosave-status": () => {
    const at = new Date(2026, 11, 15, 14, 30);
    return (
      <Stack gap="md">
        <div data-sc="autosave saving"><AutosaveStatus status="saving" savedAt={null} onRetry={() => {}} /></div>
        <div data-sc="autosave saved"><AutosaveStatus status="saved" savedAt={at} onRetry={() => {}} /></div>
        <div data-sc="autosave error"><AutosaveStatus status="error" savedAt={at} onRetry={() => {}} /></div>
      </Stack>
    );
  },
  "page-toolbar": () => (
    <div data-sc="page-toolbar">
      <PageToolbar actions={[
        { key: "import", label: "Impor klaim", icon: <IconFileImport {...iconProps(16)} />, onClick: () => {} },
        { key: "template", label: "Unduh template impor", icon: <IconDownload {...iconProps(16)} />, onClick: () => {} },
        { key: "print", label: "Cetak daftar", icon: <IconPrinter {...iconProps(16)} />, onClick: () => {}, disabled: true, disabledReason: "Pilih periode dulu" },
        { key: "delete", label: "Hapus semua draft", icon: <IconTrash {...iconProps(16)} />, onClick: () => {}, color: "critical" },
      ]} />
    </div>
  ),
};

export function Showcase({ c }) {
  const C = SC[c];
  return (
    <Stack gap="lg">
      <PageHeader title="Komponen" description={c} />
      <C />
    </Stack>
  );
}
