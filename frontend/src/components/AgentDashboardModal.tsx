import { useCallback, useEffect, useState } from "react";
import { Loader2, Pencil, Plus, Trash2, X } from "lucide-react";
import {
  createAgentListing,
  deleteAgentListing,
  fetchAgentListings,
  updateAgentListing,
} from "../lib/api";
import { formatRupiahShort } from "../lib/auth";
import type {
  AvailabilityStatus,
  PricePeriodType,
  PropertyListingItem,
  PropertyType,
  TransactionType,
} from "../types/terassolo";

interface Props {
  open: boolean;
  onClose: () => void;
  onChanged?: () => void;
}

export function AgentDashboardModal({ open, onClose, onChanged }: Props) {
  const [items, setItems] = useState<PropertyListingItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);

  const [title, setTitle] = useState("");
  const [propertyType, setPropertyType] = useState<PropertyType>("rumah");
  const [transactionType, setTransactionType] = useState<TransactionType>("jual");
  const [priceIdr, setPriceIdr] = useState("650000000");
  const [pricePeriod, setPricePeriod] = useState<PricePeriodType>("total");
  const [landArea, setLandArea] = useState("120");
  const [buildingArea, setBuildingArea] = useState("70");
  const [kabupaten, setKabupaten] = useState("Kota Surakarta");
  const [lat, setLat] = useState("-7.5580");
  const [lon, setLon] = useState("110.8240");
  const [addressHint, setAddressHint] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchAgentListings();
      setItems(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memuat listing agen.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (open) void load();
  }, [open, load]);

  if (!open) return null;

  const resetForm = () => {
    setEditingId(null);
    setTitle("");
    setPropertyType("rumah");
    setTransactionType("jual");
    setPriceIdr("650000000");
    setPricePeriod("total");
    setLandArea("120");
    setBuildingArea("70");
    setKabupaten("Kota Surakarta");
    setLat("-7.5580");
    setLon("110.8240");
    setAddressHint("");
  };

  const startEdit = (item: PropertyListingItem) => {
    setEditingId(item.id);
    setTitle(item.title);
    setPropertyType(item.property_type);
    setTransactionType(item.transaction_type);
    setPriceIdr(String(item.price_idr));
    setPricePeriod(item.price_period);
    setLandArea(String(item.land_area_m2));
    setBuildingArea(String(item.building_area_m2));
    setKabupaten(item.kabupaten_kota);
    setLat(String(item.lat));
    setLon(String(item.lon));
    setAddressHint(item.address_hint || "");
    setShowForm(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      if (editingId) {
        await updateAgentListing(editingId, {
          title,
          property_type: propertyType,
          transaction_type: transactionType,
          price_idr: Number(priceIdr),
          price_period: pricePeriod,
          land_area_m2: Number(landArea),
          building_area_m2: Number(buildingArea),
          kabupaten_kota: kabupaten,
          lat: Number(lat),
          lon: Number(lon),
          address_hint: addressHint,
        });
      } else {
        await createAgentListing({
          title,
          property_type: propertyType,
          transaction_type: transactionType,
          price_idr: Number(priceIdr),
          price_period: pricePeriod,
          land_area_m2: Number(landArea),
          building_area_m2: Number(buildingArea),
          kabupaten_kota: kabupaten,
          lat: Number(lat),
          lon: Number(lon),
          address_hint: addressHint,
          description: "Listing properti terkelola melalui portal agen TerasSolo.",
        });
      }
      resetForm();
      setShowForm(false);
      await load();
      onChanged?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menyimpan listing.");
    } finally {
      setSaving(false);
    }
  };

  const handleStatusChange = async (id: string, nextStatus: AvailabilityStatus) => {
    try {
      await updateAgentListing(id, { availability_status: nextStatus });
      await load();
      onChanged?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal mengubah status.");
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await deleteAgentListing(id);
      await load();
      onChanged?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menghapus listing.");
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4"
      role="dialog"
      aria-modal="true"
    >
      <div className="flex max-h-[88vh] w-full max-w-4xl flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3.5 dark:border-slate-800">
          <div>
            <h2 className="font-display text-lg font-medium text-slate-900 dark:text-white">
              Dasbor Agen Properti ({items.length} listing)
            </h2>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              Kelola katalog properti Anda, pantau klik kontak WhatsApp, dan perbarui status ketersediaan.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => {
                if (showForm) {
                  resetForm();
                  setShowForm(false);
                } else {
                  resetForm();
                  setShowForm(true);
                }
              }}
              className="flex min-h-[36px] items-center gap-1.5 rounded-xl bg-teal-600 px-3 text-xs font-bold text-white hover:bg-teal-500"
            >
              <Plus className="h-3.5 w-3.5" aria-hidden="true" />
              <span>{showForm ? "Tutup Form" : "Tambah Listing"}</span>
            </button>
            <button
              type="button"
              onClick={onClose}
              aria-label="Tutup dasbor agen"
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-500 hover:bg-slate-100 dark:border-slate-700"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-5">
          {error && (
            <div className="mb-3 rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
              {error}
            </div>
          )}

          {showForm && (
            <form
              onSubmit={handleSave}
              className="mb-4 grid gap-3 rounded-2xl border border-teal-200 bg-teal-50/40 p-4 sm:grid-cols-3 dark:border-teal-500/30 dark:bg-slate-950"
            >
              <input
                type="text"
                required
                minLength={5}
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Judul listing (min. 5 karakter)"
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs sm:col-span-2 dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              />
              <select
                value={kabupaten}
                onChange={(e) => setKabupaten(e.target.value)}
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              >
                <option value="Kota Surakarta">Kota Surakarta</option>
                <option value="Kab. Sukoharjo">Kab. Sukoharjo</option>
                <option value="Kab. Karanganyar">Kab. Karanganyar</option>
                <option value="Kab. Boyolali">Kab. Boyolali</option>
              </select>
              <select
                value={propertyType}
                onChange={(e) => setPropertyType(e.target.value as PropertyType)}
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              >
                <option value="rumah">Rumah</option>
                <option value="kontrakan">Kontrakan</option>
                <option value="tanah">Tanah</option>
                <option value="kos">Kos</option>
              </select>
              <select
                value={transactionType}
                onChange={(e) => {
                  const tx = e.target.value as TransactionType;
                  setTransactionType(tx);
                  setPricePeriod(tx === "jual" ? "total" : "tahun");
                }}
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              >
                <option value="jual">Dijual</option>
                <option value="sewa">Disewakan</option>
              </select>
              <input
                type="number"
                required
                min={100000}
                value={priceIdr}
                onChange={(e) => setPriceIdr(e.target.value)}
                placeholder="Harga (IDR)"
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              />
              <input
                type="number"
                required
                min={10}
                value={landArea}
                onChange={(e) => setLandArea(e.target.value)}
                placeholder="Luas Tanah (m²)"
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              />
              <input
                type="number"
                min={0}
                value={buildingArea}
                onChange={(e) => setBuildingArea(e.target.value)}
                placeholder="Luas Bangunan (m²)"
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              />
              <input
                type="text"
                value={addressHint}
                onChange={(e) => setAddressHint(e.target.value)}
                placeholder="Patokan alamat"
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              />
              <input
                type="text"
                required
                value={lat}
                onChange={(e) => setLat(e.target.value)}
                placeholder="Latitude"
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs font-mono dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              />
              <input
                type="text"
                required
                value={lon}
                onChange={(e) => setLon(e.target.value)}
                placeholder="Longitude"
                className="min-h-[38px] rounded-xl border border-slate-200 bg-white px-3 text-xs font-mono dark:border-slate-700 dark:bg-slate-900 dark:text-white"
              />
              <button
                type="submit"
                disabled={saving}
                className="flex min-h-[38px] items-center justify-center gap-1.5 rounded-xl bg-teal-600 text-xs font-bold text-white hover:bg-teal-500 disabled:opacity-50"
              >
                {saving && <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />}
                <span>{editingId ? "Perbarui (Moderasi Ulang)" : "Simpan (Status Pending)"}</span>
              </button>
            </form>
          )}

          {loading ? (
            <div className="flex justify-center py-12">
              <Loader2 className="h-6 w-6 animate-spin text-teal-600" aria-hidden="true" />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-[11px] font-bold text-slate-500 dark:border-slate-800">
                    <th className="py-2 pr-3">Unit</th>
                    <th className="py-2 pr-3">Harga</th>
                    <th className="py-2 pr-3">Moderasi</th>
                    <th className="py-2 pr-3">Klik WA</th>
                    <th className="py-2 pr-3">Status</th>
                    <th className="py-2 text-right">Aksi</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {items.map((item) => (
                    <tr key={item.id}>
                      <td className="py-2.5 pr-3">
                        <div className="font-bold text-slate-900 dark:text-white">{item.title}</div>
                        <div className="text-[10px] text-slate-500">
                          {item.property_type} · {item.transaction_type} · LT {item.land_area_m2} m² · {item.kabupaten_kota}
                        </div>
                      </td>
                      <td className="py-2.5 pr-3 font-mono font-bold text-teal-700 dark:text-teal-300">
                        {formatRupiahShort(item.price_idr, item.price_period)}
                      </td>
                      <td className="py-2.5 pr-3">
                        <span
                          className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                            item.moderation_status === "approved"
                              ? "bg-emerald-50 text-emerald-700"
                              : item.moderation_status === "pending"
                              ? "bg-amber-50 text-amber-800"
                              : "bg-rose-50 text-rose-700"
                          }`}
                        >
                          {item.moderation_status}
                        </span>
                      </td>
                      <td className="py-2.5 pr-3 font-mono font-bold">{item.lead_clicks_count}</td>
                      <td className="py-2.5 pr-3">
                        <select
                          value={item.availability_status}
                          onChange={(e) => void handleStatusChange(item.id, e.target.value as AvailabilityStatus)}
                          className="rounded-lg border border-slate-200 bg-stone-50 px-2 py-1 text-[11px] font-semibold dark:border-slate-700 dark:bg-slate-950"
                        >
                          <option value="tersedia">tersedia</option>
                          <option value="terjual">terjual</option>
                          <option value="tersewa">tersewa</option>
                        </select>
                      </td>
                      <td className="py-2.5 text-right">
                        <div className="inline-flex items-center gap-1">
                          <button
                            type="button"
                            onClick={() => startEdit(item)}
                            aria-label={`Sunting ${item.title}`}
                            className="rounded-lg p-1.5 text-slate-400 hover:bg-teal-50 hover:text-teal-700"
                          >
                            <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
                          </button>
                          <button
                            type="button"
                            onClick={() => void handleDelete(item.id)}
                            aria-label={`Hapus ${item.title}`}
                            className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                          >
                            <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
