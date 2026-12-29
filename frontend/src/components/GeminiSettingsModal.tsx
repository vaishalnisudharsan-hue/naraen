import { useState } from "react";
import { KeyRound, ShieldCheck, Sparkles, X } from "lucide-react";
import { api } from "../api";
import { HealthInfo } from "../types";

interface GeminiSettingsModalProps {
  open: boolean;
  onClose: () => void;
  health: HealthInfo | null;
  onUpdated: () => void;
}

export function GeminiSettingsModal({ open, onClose, health, onUpdated }: GeminiSettingsModalProps) {
  const [apiKey, setApiKey] = useState("");
  const [model, setModel] = useState(health?.gemini_model || "gemini-2.5-flash");
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  if (!open) return null;

  const saveKey = async () => {
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      const res = await api.configureGemini(apiKey, model);
      setFeedback(
        res.gemini_configured
          ? `Gemini mode enabled (${res.gemini_model}). All numbers remain grounded via SQL/RAG tools.`
          : "Reverted to Local Analytical Mode (BM25 RAG + deterministic NL-to-SQL)."
      );
      setApiKey("");
      onUpdated();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to update Gemini settings");
    } finally {
      setSaving(false);
    }
  };

  const clearKey = async () => {
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      await api.configureGemini("", model);
      setFeedback("API key cleared. Using Local Analytical Mode.");
      setApiKey("");
      onUpdated();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to clear key");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm">
      <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-jal-50 text-jal-700">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">AI Engine Configuration</h2>
              <p className="text-xs text-slate-500">
                Current mode:{" "}
                <strong className={health?.gemini_configured ? "text-emerald-700" : "text-jal-900"}>
                  {health?.gemini_configured ? "Google Gemini (Function Calling)" : "Local Analytical Mode"}
                </strong>
              </p>
            </div>
          </div>
          <button onClick={onClose} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-5 space-y-4">
          <div>
            <label className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-slate-700">
              <KeyRound className="h-3.5 w-3.5" /> Google Gemini API Key (Optional)
            </label>
            <input
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder="Paste AIza... key for Gemini synthesis"
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-jal-600 focus:outline-none focus:ring-2 focus:ring-jal-100"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-700">Gemini Model</label>
            <input
              type="text"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder="gemini-2.5-flash"
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-jal-600 focus:outline-none focus:ring-2 focus:ring-jal-100"
            />
          </div>

          <div className="flex items-start gap-2 rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
            <p>
              Runtime keys stay in backend memory only and are never saved to browser storage. To persist across
              restarts, place <code className="rounded bg-slate-200 px-1">GEMINI_API_KEY=...</code> in{" "}
              <code className="rounded bg-slate-200 px-1">backend/.env</code>. If Gemini is unavailable, queries
              automatically fall back to the verified Local Analytical Engine.
            </p>
          </div>

          {feedback && (
            <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs font-medium text-emerald-800">
              {feedback}
            </div>
          )}
          {error && (
            <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-xs font-medium text-red-700">
              {error}
            </div>
          )}
        </div>

        <div className="mt-6 flex items-center justify-between gap-2">
          <button
            onClick={clearKey}
            disabled={saving}
            className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
          >
            Use Local Mode
          </button>
          <div className="flex items-center gap-2">
            <button
              onClick={onClose}
              className="rounded-xl px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100"
            >
              Close
            </button>
            <button
              onClick={saveKey}
              disabled={saving || !apiKey.trim()}
              className="rounded-xl bg-jal-900 px-4 py-2 text-xs font-semibold text-white transition hover:bg-jal-800 disabled:opacity-50"
            >
              {saving ? "Applying..." : "Activate Gemini"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
