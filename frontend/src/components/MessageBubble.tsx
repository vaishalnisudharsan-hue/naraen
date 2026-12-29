import { useState } from "react";
import {
  Bot,
  Check,
  Copy,
  Database,
  Download,
  FileText,
  Printer,
  Sparkles,
  User,
  Volume2,
  VolumeX,
} from "lucide-react";
import { api } from "../api";
import { ChatMessage } from "../types";
import { InlineChart } from "./InlineChart";

function renderInline(text: string) {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return (
        <strong key={idx} className="font-semibold text-slate-900">
          {renderInline(part.slice(2, -2))}
        </strong>
      );
    }
    if (part.startsWith("`") && part.endsWith("`")) {
      return (
        <code key={idx} className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[12px] text-jal-900">
          {part.slice(1, -1)}
        </code>
      );
    }
    if (part.startsWith("*") && part.endsWith("*")) {
      return (
        <em key={idx} className="italic text-slate-700">
          {part.slice(1, -1)}
        </em>
      );
    }
    return <span key={idx}>{part}</span>;
  });
}

function SimpleMarkdown({ content }: { content: string }) {
  const lines = content.split("\n");
  return (
    <div className="space-y-1.5 text-[13.5px] leading-relaxed text-slate-700">
      {lines.map((line, i) => {
        const trimmed = line.trim();
        if (!trimmed) return <div key={i} className="h-1" />;
        if (trimmed.startsWith("### ")) {
          return (
            <h3 key={i} className="pt-1 font-display text-[15px] font-bold text-jal-950">
              {renderInline(trimmed.slice(4))}
            </h3>
          );
        }
        if (trimmed.startsWith("## ")) {
          return (
            <h2 key={i} className="pt-1 font-display text-base font-bold text-jal-950">
              {renderInline(trimmed.slice(3))}
            </h2>
          );
        }
        if (trimmed.startsWith("> ")) {
          return (
            <div
              key={i}
              className="mt-2 rounded-lg border-l-4 border-amber-400 bg-amber-50/70 px-3 py-2 text-xs text-amber-900"
            >
              {renderInline(trimmed.slice(2))}
            </div>
          );
        }
        if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
          return (
            <div key={i} className="flex gap-2 pl-1">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-jal-700" />
              <div className="flex-1">{renderInline(trimmed.slice(2))}</div>
            </div>
          );
        }
        if (/^\d+\.\s/.test(trimmed)) {
          const match = trimmed.match(/^(\d+\.)\s+(.*)$/);
          if (match) {
            return (
              <div key={i} className="flex gap-2 pl-1">
                <span className="w-5 shrink-0 font-semibold text-jal-800">{match[1]}</span>
                <div className="flex-1">{renderInline(match[2])}</div>
              </div>
            );
          }
        }
        return <p key={i}>{renderInline(trimmed)}</p>;
      })}
    </div>
  );
}

interface MessageBubbleProps {
  message: ChatMessage;
  onFollowUp: (text: string) => void;
  compact?: boolean;
}

export function MessageBubble({ message, onFollowUp, compact = false }: MessageBubbleProps) {
  const [copied, setCopied] = useState(false);
  const [speaking, setSpeaking] = useState(false);

  if (message.role === "user") {
    return (
      <div className="flex justify-end gap-2.5">
        <div className="max-w-[82%] rounded-2xl rounded-tr-sm bg-gradient-to-br from-jal-900 to-jal-700 px-4 py-2.5 text-sm text-white shadow-sm">
          {message.content}
        </div>
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-slate-200 text-slate-600">
          <User className="h-4 w-4" />
        </div>
      </div>
    );
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleSpeak = () => {
    if (!("speechSynthesis" in window)) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    const cleanText = message.content.replace(/[#*`>]/g, "");
    const utter = new SpeechSynthesisUtterance(cleanText);
    utter.lang = "en-IN";
    utter.rate = 1.02;
    utter.onend = () => setSpeaking(false);
    utter.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utter);
  };

  return (
    <div className="flex items-start gap-2.5">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-jal-900 to-jal-600 text-white shadow-sm">
        <Bot className="h-4 w-4" />
      </div>

      <div className="min-w-0 flex-1 space-y-3">
        {/* Card */}
        <div className="rounded-2xl rounded-tl-sm border border-slate-200/90 bg-white p-4 shadow-sm">
          {/* Top badge strip */}
          <div className="mb-2.5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2">
            <div className="flex flex-wrap items-center gap-1.5">
              <span
                className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                  message.engine_mode === "gemini"
                    ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                    : "bg-jal-50 text-jal-800 border border-jal-100"
                }`}
              >
                {message.engine_mode === "gemini" ? (
                  <>
                    <Sparkles className="h-2.5 w-2.5" /> Gemini ({message.model_name || "flash"})
                  </>
                ) : (
                  <>
                    <Database className="h-2.5 w-2.5" /> Local RAG Engine
                  </>
                )}
              </span>
              {message.intent && (
                <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-medium text-slate-600">
                  {message.intent.replace("_", " ")}
                </span>
              )}
            </div>

            <div className="no-print flex items-center gap-1">
              <button
                onClick={handleSpeak}
                className="rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
                title={speaking ? "Stop reading" : "Read aloud"}
              >
                {speaking ? <VolumeX className="h-3.5 w-3.5 text-red-500" /> : <Volume2 className="h-3.5 w-3.5" />}
              </button>
              <button
                onClick={handleCopy}
                className="rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
                title="Copy response"
              >
                {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
              </button>
              {!compact && (
                <button
                  onClick={() => window.print()}
                  className="rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
                  title="Print / Export PDF"
                >
                  <Printer className="h-3.5 w-3.5" />
                </button>
              )}
            </div>
          </div>

          {/* Metrics strip */}
          {message.metrics && Object.keys(message.metrics).length > 0 && (
            <div className={`mb-3 grid gap-2 ${compact ? "grid-cols-2" : "grid-cols-2 sm:grid-cols-4"}`}>
              {Object.entries(message.metrics).map(([k, v]) => (
                <div key={k} className="min-w-0 rounded-xl border border-slate-100 bg-slate-50 px-3 py-2">
                  <div className="truncate text-[10px] font-semibold uppercase tracking-wide text-slate-500">{k}</div>
                  <div className="mt-0.5 text-sm font-bold text-jal-950">{String(v)}</div>
                </div>
              ))}
            </div>
          )}

          {/* Markdown Answer */}
          <SimpleMarkdown content={message.content} />

          {/* Citations & Provenance */}
          {(message.citations?.length || 0) > 0 && (
            <div className="mt-3 flex flex-wrap items-center gap-1.5 border-t border-slate-100 pt-2.5">
              <span className="flex items-center gap-1 text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                <FileText className="h-3 w-3" /> Sources:
              </span>
              {message.citations!.map((c, idx) => (
                <span
                  key={idx}
                  className={`rounded-full border px-2 py-0.5 text-[10px] font-medium ${
                    c.source_type.includes("illustrative")
                      ? "border-amber-200 bg-amber-50 text-amber-800"
                      : c.source_type.includes("official")
                        ? "border-emerald-200 bg-emerald-50 text-emerald-800"
                        : "border-slate-200 bg-slate-50 text-slate-600"
                  }`}
                  title={c.excerpt || c.title}
                >
                  {c.title}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Inline Charts */}
        {!compact && message.charts && message.charts.length > 0 && (
          <div className={`grid gap-3 ${message.charts.length > 1 ? "xl:grid-cols-2" : "grid-cols-1"}`}>
            {message.charts.map((chart) => (
              <InlineChart key={chart.id} spec={chart} />
            ))}
          </div>
        )}

        {/* Inline Table */}
        {!compact && message.table && (
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="flex items-center justify-between border-b border-slate-100 px-4 py-2.5">
              <h4 className="text-xs font-bold text-slate-900">{message.table.title}</h4>
              {message.table.export_params && (
                <a
                  href={api.exportCsvUrl(message.table.export_params)}
                  className="no-print flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-[11px] font-semibold text-jal-800 hover:bg-jal-50"
                >
                  <Download className="h-3 w-3" /> Export CSV
                </a>
              )}
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                  <tr>
                    {message.table.columns.map((col, idx) => (
                      <th key={idx} className="whitespace-nowrap px-3.5 py-2">
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700">
                  {message.table.rows.map((row, rIdx) => (
                    <tr key={rIdx} className="hover:bg-slate-50/70">
                      {row.map((cell, cIdx) => (
                        <td key={cIdx} className="whitespace-nowrap px-3.5 py-2">
                          {cell ?? "—"}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Follow-up chips */}
        {message.follow_ups && message.follow_ups.length > 0 && (
          <div className="no-print flex flex-wrap gap-1.5">
            {message.follow_ups.map((q) => (
              <button
                key={q}
                onClick={() => onFollowUp(q)}
                className="rounded-full border border-jal-100 bg-white px-3 py-1 text-[11px] font-medium text-jal-900 shadow-sm transition hover:border-jal-600 hover:bg-jal-50"
              >
                {q}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
