import React, { useEffect, useState } from "react";
import { fetchListings, fetchMeta } from "./api";

const SOURCE_COLORS = {
  CityHomes: "bg-indigo-100 text-indigo-700",
  KvartiraPortal: "bg-teal-100 text-teal-700",
};

function money(n) {
  return "$" + Number(n).toLocaleString();
}

function Filters({ meta, filters, setFilters }) {
  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });
  return (
    <div className="bg-white rounded-2xl shadow-sm p-4 flex flex-wrap gap-3 items-end">
      <label className="flex flex-col text-xs font-semibold text-slate-500">
        District
        <select className="mt-1 border border-slate-300 rounded-lg px-3 py-2 text-sm text-slate-800"
          value={filters.district} onChange={set("district")}>
          <option value="">Any</option>
          {meta.districts?.map((d) => <option key={d} value={d}>{d}</option>)}
        </select>
      </label>
      <label className="flex flex-col text-xs font-semibold text-slate-500">
        Rooms
        <select className="mt-1 border border-slate-300 rounded-lg px-3 py-2 text-sm text-slate-800"
          value={filters.rooms} onChange={set("rooms")}>
          <option value="">Any</option>
          {meta.rooms?.map((r) => <option key={r} value={r}>{r}</option>)}
        </select>
      </label>
      <label className="flex flex-col text-xs font-semibold text-slate-500">
        Min price
        <input type="number" className="mt-1 border border-slate-300 rounded-lg px-3 py-2 text-sm w-32"
          value={filters.min_price} onChange={set("min_price")} placeholder={meta.min_price} />
      </label>
      <label className="flex flex-col text-xs font-semibold text-slate-500">
        Max price
        <input type="number" className="mt-1 border border-slate-300 rounded-lg px-3 py-2 text-sm w-32"
          value={filters.max_price} onChange={set("max_price")} placeholder={meta.max_price} />
      </label>
      <button className="ml-auto text-sm text-slate-500 hover:text-slate-800 underline"
        onClick={() => setFilters({ district: "", rooms: "", min_price: "", max_price: "" })}>
        Reset
      </button>
    </div>
  );
}

function Card({ listing, onClick }) {
  return (
    <button onClick={onClick}
      className="text-left bg-white rounded-2xl shadow-sm overflow-hidden hover:shadow-lg transition group">
      <div className="h-44 bg-slate-200 overflow-hidden">
        <img src={listing.photo} alt="" className="w-full h-full object-cover group-hover:scale-105 transition" />
      </div>
      <div className="p-4">
        <div className="flex items-baseline justify-between">
          <span className="text-xl font-bold text-slate-900">{money(listing.price)}</span>
          <span className="text-sm text-slate-500">{listing.rooms} rm · {listing.area} m²</span>
        </div>
        <p className="mt-1 text-sm text-slate-700 line-clamp-2">{listing.summary}</p>
        <div className="mt-3 flex items-center justify-between">
          <span className="text-xs font-medium text-slate-500">📍 {listing.district}</span>
          <div className="flex gap-1">
            {listing.sources.map((s) => (
              <span key={s} className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${SOURCE_COLORS[s] || "bg-slate-100 text-slate-600"}`}>{s}</span>
            ))}
          </div>
        </div>
      </div>
    </button>
  );
}

function Modal({ listing, onClose }) {
  if (!listing) return null;
  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50" onClick={onClose}>
      <div className="bg-white rounded-2xl max-w-2xl w-full overflow-hidden" onClick={(e) => e.stopPropagation()}>
        <div className="h-64 bg-slate-200"><img src={listing.photo} alt="" className="w-full h-full object-cover" /></div>
        <div className="p-6">
          <div className="flex items-start justify-between">
            <div>
              <div className="text-3xl font-bold text-slate-900">{money(listing.price)}</div>
              <div className="text-slate-500 mt-1">📍 {listing.address}, {listing.district}</div>
            </div>
            <button className="text-slate-400 hover:text-slate-700 text-2xl leading-none" onClick={onClose}>×</button>
          </div>
          <div className="flex gap-4 mt-4 text-sm text-slate-600">
            <span className="bg-slate-100 rounded-lg px-3 py-1">{listing.rooms} room{listing.rooms === 1 ? "" : "s"}</span>
            <span className="bg-slate-100 rounded-lg px-3 py-1">{listing.area} m²</span>
            {listing.sources.map((s) => (
              <span key={s} className={`rounded-lg px-3 py-1 ${SOURCE_COLORS[s] || "bg-slate-100"}`}>{s}</span>
            ))}
          </div>
          <p className="mt-4 text-slate-700 leading-relaxed">{listing.description}</p>
          {listing.sources.length > 1 && (
            <p className="mt-3 text-xs text-slate-400">Merged from {listing.sources.length} sources — deduplicated automatically.</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const [meta, setMeta] = useState({});
  const [filters, setFilters] = useState({ district: "", rooms: "", min_price: "", max_price: "" });
  const [listings, setListings] = useState([]);
  const [selected, setSelected] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => { fetchMeta().then(setMeta).catch(() => setError("Cannot reach the backend on :8000")); }, []);
  useEffect(() => { fetchListings(filters).then(setListings).catch(() => setError("Cannot reach the backend on :8000")); }, [filters]);

  return (
    <div className="min-h-screen">
      <header className="bg-gradient-to-r from-indigo-600 to-indigo-800 text-white py-8 px-6">
        <div className="max-w-6xl mx-auto">
          <h1 className="text-3xl font-bold">🏠 Tashkent Homes</h1>
          <p className="opacity-90 mt-1">Apartment listings aggregated and cleaned from multiple sources</p>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-6 py-6 space-y-6">
        <Filters meta={meta} filters={filters} setFilters={setFilters} />
        {error && <div className="text-red-600 text-sm">{error}</div>}
        <div className="text-sm text-slate-500">{listings.length} listing{listings.length === 1 ? "" : "s"}</div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {listings.map((l) => <Card key={l.id} listing={l} onClick={() => setSelected(l)} />)}
        </div>
      </main>
      <Modal listing={selected} onClose={() => setSelected(null)} />
    </div>
  );
}
