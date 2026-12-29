import { FormEvent, useEffect, useRef, useState } from "react";
import { Building2, FlaskConical, Loader2, Send, Trash2 } from "lucide-react";
import { ChatMessage, UserRole } from "../types";
import { MessageBubble } from "./MessageBubble";
import { VoiceButton } from "./VoiceButton";

const STARTER_PROMPTS: Record<UserRole, { label: string; query: string }[]> = {
  researcher: [
    { label: "National Water Budget 2025", query: "India groundwater overview 2025" },
    { label: "Compare NW States", query: "Compare Punjab, Haryana and Rajasthan" },
    { label: "2020–2025 Trend (Tamil Nadu)", query: "Trend of Tamil Nadu from 2020 to 2025" },
    { label: "GEC-2015 Methodology", query: "Explain GEC-2015 methodology and SoE formula" },
    { label: "Ludhiana Block Drill-Down", query: "Show over-exploited blocks in Ludhiana" },
  ],
  government: [
    { label: "Executive Summary 2025", query: "India groundwater overview 2025" },
    { label: "Top 5 Over-Exploited States", query: "Top 5 over-exploited states in 2025" },
    { label: "CGWA NOC Compliance", query: "Explain CGWA NOC guidelines for over-exploited units" },
    { label: "Atal Bhujal Policy Scope", query: "What is Atal Bhujal Yojana?" },
    { label: "Punjab Action Plan", query: "Conservation recommendations for Punjab" },
  ],
};

interface ChatPanelProps {
  messages: ChatMessage[];
  loading: boolean;
  userRole: UserRole;
  onSend: (text: string) => void;
  onClear: () => void;
  compact?: boolean;
}

export function ChatPanel({ messages, loading, userRole, onSend, onClear, compact = false }: ChatPanelProps) {
  const [input, setInput] = useState("");
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;
    onSend(trimmed);
    setInput("");
  };

  return (
    <div className={`flex flex-col ${compact ? "h-full" : "h-[calc(100vh-88px)] min-h-[580px]"}`}>
      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-3 py-4 sm:px-6">
        <div className={`mx-auto space-y-5 ${compact ? "max-w-full" : "max-w-5xl"}`}>
          {messages.length === 0 ? (
            <div className="py-6 text-center">
              <div className="mx-auto mb-3 inline-flex items-center gap-1.5 rounded-full border border-jal-100 bg-white px-3 py-1 text-xs font-semibold text-jal-900 shadow-sm">
                {userRole === "researcher" ? (
                  <>
                    <FlaskConical className="h-3.5 w-3.5 text-jal-700" /> Researcher Analytical Mode
                  </>
                ) : (
                  <>
                    <Building2 className="h-3.5 w-3.5 text-jal-700" /> Government Policy Mode
                  </>
                )}
              </div>
              <h2 className="font-display text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
                Query India&apos;s Dynamic Groundwater Data
              </h2>
              <p className="mx-auto mt-2 max-w-2xl text-sm text-slate-500">
                {userRole === "researcher"
                  ? "Analyze CGWB annual recharge, extractable budgets, GEC-2015 methodology, multi-year trends (2020–2025), and sub-district assessment units with inline charts and CSV export."
                  : "Get executive state briefings, over-exploited unit prioritization, CGWA NOC compliance summaries, and aquifer-specific policy recommendations grounded in CGWB reports."}
              </p>

              <div className="mx-auto mt-6 grid max-w-3xl grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
                {STARTER_PROMPTS[userRole].map((item) => (
                  <button
                    key={item.query}
                    onClick={() => onSend(item.query)}
                    className="group rounded-xl border border-slate-200 bg-white p-3.5 text-left shadow-sm transition hover:border-jal-600 hover:shadow-md"
                  >
                    <div className="text-xs font-bold text-slate-800 group-hover:text-jal-900">{item.label}</div>
                    <div className="mt-1 text-[11px] text-slate-500 line-clamp-2">{item.query}</div>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} onFollowUp={onSend} compact={compact} />
            ))
          )}

          {loading && (
            <div className="flex items-center gap-2.5 pl-1 text-xs font-medium text-slate-500">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-jal-900 text-white">
                <Loader2 className="h-4 w-4 animate-spin" />
              </div>
              <div className="rounded-xl border border-slate-200 bg-white px-4 py-2.5 shadow-sm">
                Querying INGRES database &amp; synthesizing groundwater analytics...
              </div>
            </div>
          )}
          <div ref={endRef} />
        </div>
      </div>

      {/* Input Bar */}
      <div className="no-print border-t border-slate-200/80 bg-white/95 px-3 py-3 backdrop-blur-md sm:px-6">
        <form onSubmit={handleSubmit} className={`mx-auto flex items-center gap-2 ${compact ? "max-w-full" : "max-w-5xl"}`}>
          {messages.length > 0 && (
            <button
              type="button"
              onClick={onClear}
              title="Clear conversation"
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-slate-200 bg-slate-50 text-slate-500 transition hover:border-red-300 hover:bg-red-50 hover:text-red-600"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          )}
          <VoiceButton onTranscript={(text) => setInput((prev) => (prev ? `${prev} ${text}` : text))} disabled={loading} />
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about recharge, SoE %, state comparisons, blocks/taluks, GEC-2015, or CGWA NOC..."
            className="h-10 flex-1 rounded-xl border border-slate-200 bg-slate-50 px-3.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-jal-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-jal-100"
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="flex h-10 shrink-0 items-center gap-1.5 rounded-xl bg-jal-900 px-4 text-xs font-semibold text-white shadow-sm transition hover:bg-jal-800 disabled:opacity-45"
          >
            <Send className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Send</span>
          </button>
        </form>
        {!compact && (
          <p className="mx-auto mt-1.5 max-w-5xl text-center text-[10px] text-slate-400">
            Data provenance badges distinguish official CGWB 2024–2025 reports from compiled estimates &amp; illustrative sub-district samples.
          </p>
        )}
      </div>
    </div>
  );
}
