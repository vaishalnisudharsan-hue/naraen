import { useRef, useState } from "react";
import { CheckCircle2, Download, FileSpreadsheet, UploadCloud, X } from "lucide-react";
import { api } from "../api";

interface ImportModalProps {
  open: boolean;
  onClose: () => void;
  onImported: () => void;
}

export function ImportModal({ open, onClose, onImported }: ImportModalProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<{ filename: string; imported: number; errors: string[] } | null>(null);
  const [error, setError] = useState<string | null>(null);

  if (!open) return null;

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    setResult(null);
    try {
      const res = await api.importCsv(file);
      setResult(res);
      onImported();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm">
      <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-jal-50 text-jal-700">
              <FileSpreadsheet className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">Import Official INGRES CSV</h2>
              <p className="text-xs text-slate-500">Upsert block/taluk/mandal records directly into SQLite</p>
            </div>
          </div>
          <button onClick={onClose} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-5 space-y-4">
          <div
            onClick={() => inputRef.current?.click()}
            className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-200 bg-slate-50 p-8 text-center transition hover:border-jal-600 hover:bg-jal-50/40"
          >
            <UploadCloud className="mb-2 h-8 w-8 text-jal-700" />
            <p className="text-sm font-semibold text-slate-800">
              {file ? file.name : "Click to select a .csv file"}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              SoE (%) and CGWB category are computed automatically from extractable &amp; extraction HAM values.
            </p>
            <input
              ref={inputRef}
              type="file"
              accept=".csv"
              className="hidden"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
            />
          </div>

          <div className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-xs">
            <span className="text-slate-600">Need the required CSV column headers?</span>
            <a
              href={api.templateUrl()}
              className="flex items-center gap-1 font-semibold text-jal-800 hover:underline"
            >
              <Download className="h-3.5 w-3.5" /> Download Template
            </a>
          </div>

          {result && (
            <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
              <div className="flex items-center gap-1.5 font-semibold">
                <CheckCircle2 className="h-4 w-4" />
                Imported {result.imported} record(s) from {result.filename}
              </div>
              {result.errors.length > 0 && (
                <ul className="mt-2 list-disc pl-4 text-amber-800">
                  {result.errors.map((err, i) => (
                    <li key={i}>{err}</li>
                  ))}
                </ul>
              )}
            </div>
          )}

          {error && (
            <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-xs font-medium text-red-700">
              {error}
            </div>
          )}
        </div>

        <div className="mt-6 flex justify-end gap-2">
          <button onClick={onClose} className="rounded-xl px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100">
            Close
          </button>
          <button
            onClick={handleUpload}
            disabled={!file || uploading}
            className="rounded-xl bg-jal-900 px-4 py-2 text-xs font-semibold text-white transition hover:bg-jal-800 disabled:opacity-50"
          >
            {uploading ? "Importing..." : "Upload & Import"}
          </button>
        </div>
      </div>
    </div>
  );
}
