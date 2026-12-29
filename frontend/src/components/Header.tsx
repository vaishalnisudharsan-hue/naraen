import {
  BookOpen,
  Building2,
  Droplets,
  FlaskConical,
  LayoutGrid,
  Map,
  MessageSquareText,
  Sparkles,
  Upload,
} from "lucide-react";
import { ActiveTab, HealthInfo, UserRole } from "../types";

interface HeaderProps {
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
  userRole: UserRole;
  onRoleChange: (role: UserRole) => void;
  health: HealthInfo | null;
  onOpenImport: () => void;
  onOpenGemini: () => void;
}

const TABS: { id: ActiveTab; label: string; icon: typeof MessageSquareText }[] = [
  { id: "chat", label: "AI Assistant", icon: MessageSquareText },
  { id: "explorer", label: "India Explorer", icon: Map },
  { id: "knowledge", label: "Methodology & KB", icon: BookOpen },
  { id: "widget", label: "Portal Widget", icon: LayoutGrid },
];

export function Header({
  activeTab,
  onTabChange,
  userRole,
  onRoleChange,
  health,
  onOpenImport,
  onOpenGemini,
}: HeaderProps) {
  const isGemini = health?.engine_mode === "gemini";

  return (
    <header className="no-print sticky top-0 z-30 border-b border-slate-200/80 bg-white/95 backdrop-blur-md">
      <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
        {/* Brand */}
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-jal-900 to-jal-600 text-white shadow-sm">
            <Droplets className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="font-display text-base font-bold tracking-tight text-slate-900 sm:text-lg">
                INGRES <span className="text-jal-700">AI Assistant</span>
              </h1>
              <span className="hidden rounded-full bg-jal-50 px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-jal-900 border border-jal-100 sm:inline-block">
                SIH25066
              </span>
            </div>
            <p className="text-[11px] font-medium text-slate-500">
              CGWB · Ministry of Jal Shakti · Research &amp; Governance Portal
            </p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="order-3 flex w-full items-center gap-1 overflow-x-auto rounded-xl bg-slate-100 p-1 lg:order-2 lg:w-auto">
          {TABS.map(({ id, label, icon: Icon }) => {
            const active = activeTab === id;
            return (
              <button
                key={id}
                onClick={() => onTabChange(id)}
                className={`flex items-center gap-1.5 whitespace-nowrap rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
                  active
                    ? "bg-white text-jal-900 shadow-sm"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {label}
              </button>
            );
          })}
        </nav>

        {/* Controls */}
        <div className="order-2 flex items-center gap-2 lg:order-3">
          {/* Role Switcher */}
          <div
            className="flex items-center rounded-lg border border-slate-200 bg-slate-50 p-0.5"
            title="Switch technical perspective between Researcher and Government Official"
          >
            <button
              onClick={() => onRoleChange("researcher")}
              className={`flex items-center gap-1 rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                userRole === "researcher"
                  ? "bg-jal-900 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <FlaskConical className="h-3 w-3" />
              <span className="hidden sm:inline">Researcher</span>
            </button>
            <button
              onClick={() => onRoleChange("government")}
              className={`flex items-center gap-1 rounded-md px-2.5 py-1 text-xs font-semibold transition ${
                userRole === "government"
                  ? "bg-jal-900 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Building2 className="h-3 w-3" />
              <span className="hidden sm:inline">Gov Official</span>
            </button>
          </div>

          {/* Engine Mode Button */}
          <button
            onClick={onOpenGemini}
            className={`flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition ${
              isGemini
                ? "border-emerald-200 bg-emerald-50 text-emerald-800 hover:bg-emerald-100"
                : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
            }`}
            title="Configure optional Google Gemini API key"
          >
            <Sparkles className={`h-3.5 w-3.5 ${isGemini ? "text-emerald-600" : "text-jal-700"}`} />
            <span className="hidden xl:inline">{isGemini ? "Gemini Active" : "Local Engine"}</span>
          </button>

          {/* Import CSV */}
          <button
            onClick={onOpenImport}
            className="flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 transition hover:border-jal-600 hover:text-jal-900"
            title="Import official INGRES CSV dataset"
          >
            <Upload className="h-3.5 w-3.5" />
            <span className="hidden md:inline">Import CSV</span>
          </button>
        </div>
      </div>
    </header>
  );
}
