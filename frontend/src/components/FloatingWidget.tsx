import { useState } from "react";
import { Globe2, Layers, MessageSquareText, Minimize2, Shield } from "lucide-react";
import { ChatMessage, UserRole } from "../types";
import { ChatPanel } from "./ChatPanel";

interface FloatingWidgetProps {
  messages: ChatMessage[];
  loading: boolean;
  userRole: UserRole;
  onSend: (text: string) => void;
  onClear: () => void;
}

export function FloatingWidget({ messages, loading, userRole, onSend, onClear }: FloatingWidgetProps) {
  const [open, setOpen] = useState(true);

  return (
    <div className="mx-auto max-w-[1440px] px-4 py-5 sm:px-6">
      <div className="mb-3">
        <h2 className="font-display text-xl font-bold text-slate-900">Embeddable INGRES Portal Widget Preview</h2>
        <p className="text-xs text-slate-500">
          Demonstrates how the virtual assistant deploys as a non-intrusive floating widget inside the web-GIS portal.
        </p>
      </div>

      {/* Simulated INGRES Web-GIS Portal Frame */}
      <div className="relative h-[640px] overflow-hidden rounded-2xl border border-slate-300 bg-gradient-to-br from-[#0F2C3D] via-[#134E5E] to-[#1D6F82] shadow-lg">
        {/* Simulated Portal Topbar */}
        <div className="flex items-center justify-between border-b border-white/15 bg-black/25 px-5 py-3 text-white">
          <div className="flex items-center gap-2.5">
            <Globe2 className="h-5 w-5 text-cyan-300" />
            <div>
              <div className="text-sm font-bold tracking-tight">INGRES — Web-GIS Groundwater Assessment Portal</div>
              <div className="text-[10px] text-cyan-100/80">Simulated Host Layout · Central Ground Water Board &amp; IIT Hyderabad</div>
            </div>
          </div>
          <div className="flex items-center gap-3 text-[11px] text-cyan-100/90">
            <span className="flex items-center gap-1"><Layers className="h-3.5 w-3.5" /> Assessment Year: 2025</span>
            <span className="hidden items-center gap-1 sm:flex"><Shield className="h-3.5 w-3.5" /> Role: {userRole}</span>
          </div>
        </div>

        {/* Simulated GIS Background Grid */}
        <div className="grid h-full grid-cols-12 gap-4 p-6 text-white/80">
          <div className="col-span-3 hidden space-y-3 lg:block">
            {["National Summary", "State Boundaries", "Assessment Units (6,762)", "Stage of Extraction Layer", "Aquifer Map (NAQUIM)"].map((item) => (
              <div key={item} className="rounded-xl border border-white/15 bg-white/10 px-3.5 py-2.5 text-xs font-medium backdrop-blur-sm">
                {item}
              </div>
            ))}
          </div>
          <div className="col-span-12 flex flex-col items-center justify-center rounded-2xl border border-white/15 bg-white/5 p-8 text-center lg:col-span-9">
            <div className="text-lg font-bold text-white">Interactive Web-GIS Viewport</div>
            <p className="mt-2 max-w-md text-xs text-cyan-100/80">
              Researchers and government officials can inspect spatial layers on the main canvas while querying the
              AI Assistant seamlessly in the corner drawer — without losing map context.
            </p>
          </div>
        </div>

        {/* Floating Widget Window */}
        {open ? (
          <div className="absolute bottom-5 right-5 flex h-[520px] w-[min(420px,calc(100%-2.5rem))] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-[#F4F7FA] shadow-2xl">
            <div className="flex items-center justify-between bg-jal-950 px-4 py-2.5 text-white">
              <div className="flex items-center gap-2">
                <MessageSquareText className="h-4 w-4 text-cyan-300" />
                <div>
                  <div className="text-xs font-bold">INGRES AI Assistant</div>
                  <div className="text-[10px] text-cyan-200/80">Connected · {userRole} view</div>
                </div>
              </div>
              <button
                onClick={() => setOpen(false)}
                className="rounded-lg p-1 text-cyan-100 hover:bg-white/15"
                title="Minimize widget"
              >
                <Minimize2 className="h-4 w-4" />
              </button>
            </div>
            <div className="flex-1 overflow-hidden">
              <ChatPanel messages={messages} loading={loading} userRole={userRole} onSend={onSend} onClear={onClear} compact />
            </div>
          </div>
        ) : (
          <button
            onClick={() => setOpen(true)}
            className="absolute bottom-5 right-5 flex items-center gap-2 rounded-full bg-jal-900 px-5 py-3 text-sm font-semibold text-white shadow-xl ring-4 ring-white/25 transition hover:bg-jal-800"
          >
            <MessageSquareText className="h-4 w-4 text-cyan-300" />
            Ask INGRES AI
          </button>
        )}
      </div>
    </div>
  );
}
