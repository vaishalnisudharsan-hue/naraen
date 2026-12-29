import { useEffect, useMemo, useState } from "react";
import { ArrowUpDown, Download, MessageSquareText, Search } from "lucide-react";
import { api, categoryStyle } from "../api";
import { BlockAssessment, NationalSummary, StateAssessment } from "../types";

// Stylized Tile-Grid coordinates for 20 major Indian states/UTs (col, row)
const STATE_TILE_POS: Record<string, [number, number]> = {
  HP: [2, 0],
  PB: [1, 1],
  HR: [2, 1],
  DL: [2, 2],
  RJ: [0, 2],
  UP: [3, 2],
  BR: [4, 2],
  AS: [6, 2],
  GJ: [0, 3],
  MP: [2, 3],
  JH: [4, 3],
  WB: [5, 3],
  MH: [1, 4],
  CG: [3, 4],
  OR: [4, 4],
  TS: [2, 5],
  KA: [1, 6],
  AP: [3, 6],
  KL: [1, 7],
  TN: [2, 7],
};

const YEARS = [2020, 2022, 2023, 2024, 2025];

interface ExplorerViewProps {
  onAskAboutState: (prompt: string) => void;
  refreshTick: number;
}

export function ExplorerView({ onAskAboutState, refreshTick }: ExplorerViewProps) {
  const [year, setYear] = useState(2025);
  const [overview, setOverview] = useState<NationalSummary | null>(null);
  const [states, setStates] = useState<StateAssessment[]>([]);
  const [categoryFilter, setCategoryFilter] = useState("");
  const [search, setSearch] = useState("");
  const [sortKey, setSortKey] = useState<"soe_pct" | "recharge_bcm" | "extraction_bcm" | "over_exploited_units">("soe_pct");
  const [sortAsc, setSortAsc] = useState(false);
  const [selectedState, setSelectedState] = useState<StateAssessment | null>(null);
  const [stateUnits, setStateUnits] = useState<BlockAssessment[]>([]);

  useEffect(() => {
    api.overview(year).then((r) => setOverview(r.current)).catch(console.error);
    api.states(year).then((r) => {
      setStates(r.states);
      if (r.states.length > 0 && !selectedState) {
        setSelectedState(r.states[0]);
      }
    }).catch(console.error);
  }, [year, refreshTick]);

  useEffect(() => {
    if (!selectedState) return;
    api.units({ state: selectedState.state_name }).then((r) => setStateUnits(r.units)).catch(console.error);
  }, [selectedState, refreshTick]);

  const filtered = useMemo(() => {
    return states
      .filter((s) => (!categoryFilter ? true : s.category === categoryFilter))
      .filter((s) =>
        !search.trim()
          ? true
          : s.state_name.toLowerCase().includes(search.toLowerCase()) ||
            s.region.toLowerCase().includes(search.toLowerCase()) ||
            s.aquifer_type.toLowerCase().includes(search.toLowerCase())
      )
      .sort((a, b) => (sortAsc ? a[sortKey] - b[sortKey] : b[sortKey] - a[sortKey]));
  }, [states, categoryFilter, search, sortKey, sortAsc]);

  const toggleSort = (key: typeof sortKey) => {
    if (sortKey === key) setSortAsc(!sortAsc);
    else {
      setSortKey(key);
      setSortAsc(false);
    }
  };

  return (
    <div className="mx-auto max-w-[1440px] space-y-5 px-4 py-5 sm:px-6">
      {/* Top Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-xl font-bold text-slate-900">India Groundwater Explorer</h2>
          <p className="text-xs text-slate-500">
            Interactive state stress grid, CGWB water budgets &amp; sub-district sample inspection
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center rounded-xl border border-slate-200 bg-white p-1 shadow-sm">
            {YEARS.map((y) => (
              <button
                key={y}
                onClick={() => setYear(y)}
                className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                  year === y ? "bg-jal-900 text-white" : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                {y}
              </button>
            ))}
          </div>
          <a
            href={api.exportCsvUrl({ dataset: "states", year })}
            className="flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-jal-900 shadow-sm hover:bg-jal-50"
          >
            <Download className="h-3.5 w-3.5" /> Export {year} CSV
          </a>
        </div>
      </div>

      {/* National KPI Cards */}
      {overview && (
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
          {[
            { label: "Total Recharge", value: `${overview.total_recharge_bcm} BCM`, sub: `Year ${overview.year}` },
            { label: "Extractable Resource", value: `${overview.extractable_bcm} BCM`, sub: "Net of natural discharge" },
            { label: "Total Extraction", value: `${overview.extraction_bcm} BCM`, sub: "Irrigation ~87%" },
            { label: "National SoE", value: `${overview.soe_pct}%`, sub: overview.soe_pct <= 70 ? "Safe Threshold (<=70%)" : "Monitor Stress" },
            { label: "Over-Exploited Units", value: `${overview.over_exploited_units.toLocaleString()}`, sub: `of ${overview.total_units.toLocaleString()} assessed units`, accent: "text-red-600" },
          ].map((k) => (
            <div key={k.label} className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
              <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">{k.label}</div>
              <div className={`mt-1 font-display text-2xl font-bold ${k.accent || "text-jal-950"}`}>{k.value}</div>
              <div className="mt-0.5 text-[11px] text-slate-400">{k.sub}</div>
            </div>
          ))}
        </div>
      )}

      {/* Map + Selected State Panel */}
      <div className="grid gap-4 lg:grid-cols-12">
        {/* Stylized India State Grid Map */}
        <div className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-sm lg:col-span-7">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-bold text-slate-900">State Groundwater Stress Map ({year})</h3>
              <p className="text-[11px] text-slate-500">Click any state tile to inspect aquifer profile &amp; units</p>
            </div>
            <div className="flex flex-wrap items-center gap-2 text-[10px] font-semibold">
              {[
                { label: "Safe (≤70%)", color: "bg-emerald-500" },
                { label: "Semi-Critical", color: "bg-amber-500" },
                { label: "Critical", color: "bg-orange-500" },
                { label: "Over-Exploited (>100%)", color: "bg-red-600" },
              ].map((l) => (
                <span key={l.label} className="flex items-center gap-1 text-slate-600">
                  <span className={`h-2.5 w-2.5 rounded-sm ${l.color}`} />
                  {l.label}
                </span>
              ))}
            </div>
          </div>

          <div className="mx-auto max-w-[540px] py-2">
            <svg viewBox="0 0 560 440" className="h-auto w-full">
              {states.map((st) => {
                const pos = STATE_TILE_POS[st.state_code];
                if (!pos) return null;
                const [col, row] = pos;
                const x = col * 76 + 14;
                const y = row * 52 + 10;
                const color = categoryStyle(st.category).hex;
                const isSelected = selectedState?.state_code === st.state_code;
                return (
                  <g
                    key={st.state_code}
                    className="cursor-pointer transition-opacity hover:opacity-90"
                    onClick={() => setSelectedState(st)}
                  >
                    <rect
                      x={x}
                      y={y}
                      width={68}
                      height={45}
                      rx={9}
                      fill={color}
                      stroke={isSelected ? "#0F172A" : "#FFFFFF"}
                      strokeWidth={isSelected ? 3 : 1.5}
                    />
                    <text
                      x={x + 34}
                      y={y + 19}
                      textAnchor="middle"
                      fill="#FFFFFF"
                      fontSize="12"
                      fontWeight="700"
                    >
                      {st.state_code}
                    </text>
                    <text
                      x={x + 34}
                      y={y + 34}
                      textAnchor="middle"
                      fill="#F8FAFC"
                      fontSize="9.5"
                      fontWeight="600"
                    >
                      {st.soe_pct.toFixed(1)}%
                    </text>
                  </g>
                );
              })}
            </svg>
          </div>
        </div>

        {/* Selected State Detail Drawer */}
        <div className="flex flex-col rounded-2xl border border-slate-200/90 bg-white p-5 shadow-sm lg:col-span-5">
          {selectedState ? (
            <>
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span
                    className={`inline-block rounded-full border px-2.5 py-0.5 text-[10px] font-bold uppercase ${categoryStyle(selectedState.category).bg} ${categoryStyle(selectedState.category).text} ${categoryStyle(selectedState.category).border}`}
                  >
                    {selectedState.category}
                  </span>
                  <h3 className="mt-1.5 font-display text-xl font-bold text-slate-900">
                    {selectedState.state_name}
                  </h3>
                  <p className="text-xs text-slate-500">
                    {selectedState.region} India · {selectedState.aquifer_type}
                  </p>
                </div>
                <div className="text-right">
                  <div className="text-[10px] font-semibold uppercase text-slate-400">SoE ({selectedState.year})</div>
                  <div className="font-display text-2xl font-extrabold text-jal-950">
                    {selectedState.soe_pct}%
                  </div>
                </div>
              </div>

              <div className="mt-4 grid grid-cols-3 gap-2">
                <div className="rounded-xl bg-slate-50 p-2.5">
                  <div className="text-[10px] text-slate-500">Recharge</div>
                  <div className="text-sm font-bold text-slate-900">{selectedState.recharge_bcm} BCM</div>
                </div>
                <div className="rounded-xl bg-slate-50 p-2.5">
                  <div className="text-[10px] text-slate-500">Extractable</div>
                  <div className="text-sm font-bold text-slate-900">{selectedState.extractable_bcm} BCM</div>
                </div>
                <div className="rounded-xl bg-slate-50 p-2.5">
                  <div className="text-[10px] text-slate-500">Extraction</div>
                  <div className="text-sm font-bold text-slate-900">{selectedState.extraction_bcm} BCM</div>
                </div>
              </div>

              <div className="mt-3 rounded-xl border border-slate-100 bg-slate-50 p-3 text-xs">
                <div className="mb-1.5 font-semibold text-slate-700">
                  Units ({selectedState.total_units} total):
                </div>
                <div className="grid grid-cols-5 gap-1 text-center text-[10px]">
                  <div className="rounded bg-emerald-100 py-1 font-bold text-emerald-800">{selectedState.safe_units} Safe</div>
                  <div className="rounded bg-amber-100 py-1 font-bold text-amber-800">{selectedState.semi_critical_units} SC</div>
                  <div className="rounded bg-orange-100 py-1 font-bold text-orange-800">{selectedState.critical_units} Crit</div>
                  <div className="rounded bg-red-100 py-1 font-bold text-red-800">{selectedState.over_exploited_units} OE</div>
                  <div className="rounded bg-indigo-100 py-1 font-bold text-indigo-800">{selectedState.saline_units} Sal</div>
                </div>
              </div>

              {/* Sample blocks */}
              <div className="mt-3 flex-1">
                <div className="mb-1.5 text-[11px] font-semibold text-slate-600">
                  Seeded / Imported Sub-District Units ({stateUnits.length})
                </div>
                <div className="max-h-[155px] space-y-1.5 overflow-y-auto pr-1">
                  {stateUnits.length === 0 ? (
                    <p className="text-xs text-slate-400">No sub-district rows seeded yet for {selectedState.state_name}.</p>
                  ) : (
                    stateUnits.map((u) => (
                      <div key={u.id} className="flex items-center justify-between rounded-lg border border-slate-100 px-2.5 py-1.5 text-xs">
                        <div>
                          <span className="font-semibold text-slate-800">{u.unit_name}</span>
                          <span className="ml-1.5 text-[10px] text-slate-500">({u.district_name})</span>
                        </div>
                        <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${categoryStyle(u.category).bg} ${categoryStyle(u.category).text}`}>
                          {u.soe_pct}%
                        </span>
                      </div>
                    ))
                  )}
                </div>
              </div>

              <div className="mt-4 flex flex-wrap gap-2">
                <button
                  onClick={() => onAskAboutState(`Detailed groundwater status and trend for ${selectedState.state_name} in ${year}`)}
                  className="flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-jal-900 px-4 py-2 text-xs font-semibold text-white transition hover:bg-jal-800"
                >
                  <MessageSquareText className="h-3.5 w-3.5" /> Ask AI about {selectedState.state_name}
                </button>
                <a
                  href={api.exportCsvUrl({ dataset: "units", state: selectedState.state_name, year: 2025 })}
                  className="flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  <Download className="h-3.5 w-3.5" /> Units CSV
                </a>
              </div>
              <p className="mt-2 text-[10px] text-slate-400">Source: {selectedState.source_label}</p>
            </>
          ) : (
            <div className="flex flex-1 items-center justify-center text-sm text-slate-400">
              Select a state tile from the map.
            </div>
          )}
        </div>
      </div>

      {/* Filterable State Table */}
      <div className="rounded-2xl border border-slate-200/90 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 p-4">
          <div className="relative w-full max-w-xs">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filter states, region, or aquifer..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-1.5 pl-8 pr-3 text-xs focus:border-jal-600 focus:bg-white focus:outline-none"
            />
          </div>
          <div className="flex flex-wrap gap-1.5">
            {["", "Safe", "Semi-Critical", "Critical", "Over-Exploited"].map((cat) => (
              <button
                key={cat || "all"}
                onClick={() => setCategoryFilter(cat)}
                className={`rounded-full px-3 py-1 text-[11px] font-semibold transition ${
                  categoryFilter === cat
                    ? "bg-jal-900 text-white"
                    : "border border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                }`}
              >
                {cat || "All Categories"}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-2.5">State / UT</th>
                <th className="px-4 py-2.5">Region</th>
                <th className="px-4 py-2.5">Aquifer</th>
                <th className="cursor-pointer px-4 py-2.5" onClick={() => toggleSort("recharge_bcm")}>
                  <span className="inline-flex items-center gap-1">Recharge (BCM) <ArrowUpDown className="h-3 w-3" /></span>
                </th>
                <th className="cursor-pointer px-4 py-2.5" onClick={() => toggleSort("extraction_bcm")}>
                  <span className="inline-flex items-center gap-1">Extraction (BCM) <ArrowUpDown className="h-3 w-3" /></span>
                </th>
                <th className="cursor-pointer px-4 py-2.5" onClick={() => toggleSort("soe_pct")}>
                  <span className="inline-flex items-center gap-1">SoE (%) <ArrowUpDown className="h-3 w-3" /></span>
                </th>
                <th className="px-4 py-2.5">Category</th>
                <th className="cursor-pointer px-4 py-2.5" onClick={() => toggleSort("over_exploited_units")}>
                  <span className="inline-flex items-center gap-1">OE Units <ArrowUpDown className="h-3 w-3" /></span>
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filtered.map((s) => (
                <tr
                  key={s.id}
                  onClick={() => setSelectedState(s)}
                  className="cursor-pointer hover:bg-jal-50/40"
                >
                  <td className="whitespace-nowrap px-4 py-2.5 font-semibold text-slate-900">{s.state_name}</td>
                  <td className="whitespace-nowrap px-4 py-2.5 text-slate-600">{s.region}</td>
                  <td className="whitespace-nowrap px-4 py-2.5 text-slate-500">{s.aquifer_type}</td>
                  <td className="whitespace-nowrap px-4 py-2.5">{s.recharge_bcm}</td>
                  <td className="whitespace-nowrap px-4 py-2.5">{s.extraction_bcm}</td>
                  <td className="whitespace-nowrap px-4 py-2.5 font-bold text-jal-950">{s.soe_pct}%</td>
                  <td className="whitespace-nowrap px-4 py-2.5">
                    <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold ${categoryStyle(s.category).bg} ${categoryStyle(s.category).text} ${categoryStyle(s.category).border}`}>
                      {s.category}
                    </span>
                  </td>
                  <td className="whitespace-nowrap px-4 py-2.5 font-semibold text-red-700">{s.over_exploited_units}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
