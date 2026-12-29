import { useEffect, useState } from "react";
import { api } from "./api";
import { ChatPanel } from "./components/ChatPanel";
import { ExplorerView } from "./components/ExplorerView";
import { FloatingWidget } from "./components/FloatingWidget";
import { GeminiSettingsModal } from "./components/GeminiSettingsModal";
import { Header } from "./components/Header";
import { ImportModal } from "./components/ImportModal";
import { KnowledgeView } from "./components/KnowledgeView";
import { ActiveTab, ChatMessage, HealthInfo, UserRole } from "./types";

const SESSION_ID = "ingres-session-main";

export default function App() {
  const [activeTab, setActiveTab] = useState<ActiveTab>("chat");
  const [userRole, setUserRole] = useState<UserRole>("researcher");
  const [health, setHealth] = useState<HealthInfo | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [importOpen, setImportOpen] = useState(false);
  const [geminiOpen, setGeminiOpen] = useState(false);
  const [refreshTick, setRefreshTick] = useState(0);

  const loadHealth = () => {
    api.health().then(setHealth).catch(() => setHealth(null));
  };

  useEffect(() => {
    loadHealth();
  }, [refreshTick]);

  const handleSend = async (text: string) => {
    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: "user",
      content: text,
      user_role: userRole,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);
    try {
      const res = await api.chat(text, SESSION_ID, userRole);
      const botMsg: ChatMessage = {
        id: `a-${Date.now()}`,
        role: "assistant",
        content: res.answer,
        user_role: userRole,
        engine_mode: res.engine_mode,
        model_name: res.model_name,
        intent: res.intent,
        provenance: res.provenance,
        charts: res.charts,
        table: res.table,
        citations: res.citations,
        follow_ups: res.follow_ups,
        metrics: res.metrics,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: "assistant",
          content: `**Connection Error:** Could not reach the INGRES backend API (\`${err instanceof Error ? err.message : "Unknown error"}\`). Ensure FastAPI is running on port 8000.`,
          user_role: userRole,
          engine_mode: "local",
          timestamp: new Date().toISOString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = async () => {
    setMessages([]);
    try {
      await api.clearHistory(SESSION_ID);
    } catch {
      // ignore offline clear error
    }
  };

  const handleAskAboutState = (prompt: string) => {
    setActiveTab("chat");
    handleSend(prompt);
  };

  return (
    <div className="min-h-screen bg-[#F4F7FA]">
      <Header
        activeTab={activeTab}
        onTabChange={setActiveTab}
        userRole={userRole}
        onRoleChange={setUserRole}
        health={health}
        onOpenImport={() => setImportOpen(true)}
        onOpenGemini={() => setGeminiOpen(true)}
      />

      <main>
        {activeTab === "chat" && (
          <ChatPanel
            messages={messages}
            loading={loading}
            userRole={userRole}
            onSend={handleSend}
            onClear={handleClear}
          />
        )}
        {activeTab === "explorer" && (
          <ExplorerView onAskAboutState={handleAskAboutState} refreshTick={refreshTick} />
        )}
        {activeTab === "knowledge" && <KnowledgeView />}
        {activeTab === "widget" && (
          <FloatingWidget
            messages={messages}
            loading={loading}
            userRole={userRole}
            onSend={handleSend}
            onClear={handleClear}
          />
        )}
      </main>

      <ImportModal
        open={importOpen}
        onClose={() => setImportOpen(false)}
        onImported={() => setRefreshTick((t) => t + 1)}
      />
      <GeminiSettingsModal
        open={geminiOpen}
        onClose={() => setGeminiOpen(false)}
        health={health}
        onUpdated={() => {
          loadHealth();
          setRefreshTick((t) => t + 1);
        }}
      />
    </div>
  );
}
