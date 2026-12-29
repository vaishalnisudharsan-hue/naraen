import { useEffect, useState } from "react";
import { BookOpen, Calculator, Search } from "lucide-react";
import { api, categoryStyle } from "../api";
import { KBDocument } from "../types";

export function KnowledgeView() {
  const [docs, setDocs] = useState<KBDocument[]>([]);
  const [query, setQuery] = useState("");
  const [extractable, setExtractable] = useState("10000");
  const [extraction, setExtraction] = useState("8500");
  const [saline, setSaline] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      api.knowledge(query).then((r) => setDocs(r.documents)).catch(console.error);
    }, 180);
    return () => clearTimeout(timer);
  }, [query]);

  const exNum = parseFloat(extractable) || 0;
  const extNum = parseFloat(extraction) || 0;
  const soe = exNum > 0 ? (extNum / exNum) * 100 : 0;
  const category = saline
    ? "Saline"
    : soe > 100
      ? "Over-Exploited"
      : soe > 90
        ? "Critical"
        : soe > 70
          ? "Semi-Critical"
          : "Safe";
  const style = categoryStyle(category);

  return (
    <div className="mx-auto max-w-[1440px] space-y-5 px-4 py-5 sm:px-6">
      <div>
        <h2 className="font-display text-xl font-bold text-slate-900">Methodology, Policy &amp; Knowledge Base</h2>
        <p className="text-xs text-slate-500">
          GEC-2015 estimation criteria, CGWB/CGWA regulatory references, and interactive SoE classification calculator
        </p>
      </div>

      {/* Interactive SoE Calculator */}
      <div className="grid gap-4 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-5">
          <div className="mb-3 flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-jal-50 text-jal-700">
              <Calculator className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-900">Interactive SoE Calculator</h3>
              <p className="text-[11px] text-slate-500">CGWB / GEC-2015 formula: (Extraction ÷ Extractable) × 100</p>
            </div>
          </div>

          <div className="space-y-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600">
                Annual Extractable Ground Water Resource (HAM / BCM)
              </label>
              <input
                type="number"
                value={extractable}
                onChange={(e) => setExtractable(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-jal-600 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600">
                Annual Ground Water Extraction (HAM / BCM)
              </label>
              <input
                type="number"
                value={extraction}
                onChange={(e) => setExtraction(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-jal-600 focus:outline-none"
              />
            </div>
            <label className="flex items-center gap-2 text-xs text-slate-700">
              <input
                type="checkbox"
                checked={saline}
                onChange={(e) => setSaline(e.target.checked)}
                className="h-4 w-4 rounded border-slate-300 text-jal-900"
              />
              Phreatic aquifer is brackish / saline
            </label>

            <div className={`mt-3 rounded-xl border p-4 ${style.bg} ${style.border}`}>
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-600">
                    Stage of Extraction
                  </div>
                  <div className="font-display text-3xl font-extrabold text-slate-900">
                    {soe.toFixed(2)}%
                  </div>
                </div>
                <span className={`rounded-full border bg-white px-3 py-1 text-xs font-bold ${style.text} ${style.border}`}>
                  {category}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Category Threshold Reference */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-7">
          <h3 className="mb-3 text-sm font-bold text-slate-900">CGWB Assessment Unit Categorization Rules</h3>
          <div className="grid gap-2.5 sm:grid-cols-2">
            {[
              { cat: "Safe", range: "SoE ≤ 70%", desc: "Extraction well within replenishable limit; sustainable regulated development permitted." },
              { cat: "Semi-Critical", range: "70% < SoE ≤ 90%", desc: "Moderate stress; promote micro-irrigation, conjunctive use, and water conservation." },
              { cat: "Critical", range: "90% < SoE ≤ 100%", desc: "High stress; strict monitoring, pre-monsoon artificial recharge, and demand budgeting." },
              { cat: "Over-Exploited", range: "SoE > 100%", desc: "Extraction exceeds annual recharge; stringent CGWA NOC restrictions & restoration plans." },
            ].map((item) => {
              const s = categoryStyle(item.cat);
              return (
                <div key={item.cat} className={`rounded-xl border p-3.5 ${s.bg} ${s.border}`}>
                  <div className="flex items-center justify-between">
                    <span className={`text-xs font-bold ${s.text}`}>{item.cat}</span>
                    <span className="rounded-md bg-white/80 px-2 py-0.5 font-mono text-[11px] font-semibold text-slate-700">
                      {item.range}
                    </span>
                  </div>
                  <p className="mt-1.5 text-xs text-slate-700">{item.desc}</p>
                </div>
              );
            })}
            <div className="rounded-xl border border-indigo-200 bg-indigo-50 p-3.5 sm:col-span-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-indigo-700">Saline</span>
                <span className="rounded-md bg-white/80 px-2 py-0.5 font-mono text-[11px] font-semibold text-slate-700">
                  Water Quality Flag
                </span>
              </div>
              <p className="mt-1.5 text-xs text-slate-700">
                Brackish/saline groundwater across phreatic aquifers limiting potable or fresh extraction regardless of SoE ratio.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Searchable BM25 Corpus */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <BookOpen className="h-4 w-4 text-jal-700" />
            <h3 className="text-sm font-bold text-slate-900">Technical Knowledge Corpus (BM25 RAG Index)</h3>
          </div>
          <div className="relative w-full max-w-sm">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search GEC-2015, Atal Bhujal, CGWA NOC, NAQUIM..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-1.5 pl-8 pr-3 text-xs focus:border-jal-600 focus:bg-white focus:outline-none"
            />
          </div>
        </div>

        <div className="grid gap-3 md:grid-cols-2">
          {docs.map((doc) => (
            <div key={doc.id} className="rounded-xl border border-slate-200/80 bg-slate-50/50 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="rounded-full bg-jal-50 px-2 py-0.5 text-[10px] font-bold uppercase text-jal-800 border border-jal-100">
                  {doc.category}
                </span>
                <span className="text-[10px] font-medium text-slate-400">
                  {doc.year} {doc.score ? `· BM25 score ${doc.score}` : ""}
                </span>
              </div>
              <h4 className="mt-2 text-sm font-bold text-slate-900">{doc.title}</h4>
              <p className="mt-1.5 text-xs leading-relaxed text-slate-600">{doc.content}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
