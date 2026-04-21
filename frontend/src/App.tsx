import { useState, useCallback } from "react";
import { v4 as uuidv4 } from "uuid";
import type { Message, TableBlock, ChartBlock, InsightBlock } from "./types";
import { sendMessage } from "./api";
import ChatPanel from "./components/ChatPanel";
import TablePanel from "./components/TablePanel";
import ChartPanel from "./components/ChartPanel";
import InsightsPanel from "./components/InsightsPanel";

function getOrCreateSessionId(): string {
  const key = "hrizard_session_id";
  let id = localStorage.getItem(key);
  if (!id) {
    id = uuidv4();
    localStorage.setItem(key, id);
  }
  return id;
}

const SESSION_ID = getOrCreateSessionId();

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);

  // Latest assistant message content for panels
  const lastAssistant = [...messages].reverse().find((m) => m.role === "assistant");
  const tableBlock =
    (lastAssistant?.blocks.find((b) => b.type === "table") as TableBlock) ?? null;
  const chartBlock =
    (lastAssistant?.blocks.find((b) => b.type === "chart") as ChartBlock) ?? null;
  const insightBlocks = (lastAssistant?.blocks.filter((b) => b.type === "insight") as InsightBlock[]) ?? [];

  const handleSend = useCallback(async (text: string) => {
    setError(null);
    const userMsg: Message = {
      role: "user",
      blocks: [{ type: "text", text }],
      suggestions: [],
      timestamp: Date.now(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setSuggestions([]);
    setLoading(true);

    try {
      const response = await sendMessage(text, SESSION_ID);
      const assistantMsg: Message = {
        role: "assistant",
        blocks: response.blocks,
        suggestions: response.suggestions,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
      setSuggestions(response.suggestions);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Something went wrong";
      setError(msg);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          blocks: [{ type: "text", text: `Error: ${msg}` }],
          suggestions: [],
          timestamp: Date.now(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  }, []);

  return (
    <div className="h-screen flex flex-col overflow-hidden bg-gray-100">
      {error && (
        <div className="shrink-0 bg-red-50 border-b border-red-200 px-4 py-2 text-xs text-red-700">
          {error}
        </div>
      )}
      <div className="flex-1 grid overflow-hidden" style={{ gridTemplateColumns: "35% 65%", gridTemplateRows: "1fr 1fr" }}>
        {/* Chat — full left column */}
        <div className="row-span-2 overflow-hidden">
          <ChatPanel
            messages={messages}
            loading={loading}
            suggestions={suggestions}
            onSend={handleSend}
          />
        </div>

        {/* Table — top right */}
        <div className="overflow-hidden bg-white border-b border-l border-gray-200">
          <TablePanel block={tableBlock} />
        </div>

        {/* Chart + Insights — bottom right, split 60/40 */}
        <div className="flex overflow-hidden border-l border-gray-200">
          <div className="flex-[3] overflow-hidden bg-white border-r border-gray-200">
            <ChartPanel block={chartBlock} />
          </div>
          <div className="flex-[2] overflow-hidden bg-white">
            <InsightsPanel blocks={insightBlocks} />
          </div>
        </div>
      </div>
    </div>
  );
}
