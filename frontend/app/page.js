"use client";
import { useEffect, useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Home() {
  const [messages, setMessages] = useState([
    { role: "bot", text: "Salam! Main ShopEasy support hoon. Order ya policy ke bare me poochein.", agent: null },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [threadId] = useState(() => "user-" + Math.random().toString(36).slice(2, 10));
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function send() {
    const text = input.trim();
    if (!text || loading) return;
    setMessages((m) => [...m, { role: "user", text }]);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, thread_id: threadId }),
      });
      const data = await res.json();
      setMessages((m) => [...m, { role: "bot", text: data.reply, agent: data.agent }]);
    } catch (e) {
      setMessages((m) => [...m, { role: "bot", text: "Server se connect nahi ho paya.", agent: null }]);
    }
    setLoading(false);
  }

  return (
    <main style={{ maxWidth: 560, margin: "0 auto", height: "100vh", display: "flex", flexDirection: "column" }}>
      <header style={{ padding: 16, background: "#111827", color: "white" }}>
        <b>🛍️ ShopEasy Support</b>
        <div style={{ fontSize: 12, opacity: 0.7 }}>Try: "Order 1001 ka status?" • "Return policy kya hai?"</div>
      </header>

      <div style={{ flex: 1, overflowY: "auto", padding: 16, display: "flex", flexDirection: "column", gap: 10 }}>
        {messages.map((m, i) => (
          <div key={i} style={{ alignSelf: m.role === "user" ? "flex-end" : "flex-start", maxWidth: "80%" }}>
            <div
              style={{
                padding: "10px 14px",
                borderRadius: 14,
                background: m.role === "user" ? "#2563eb" : "white",
                color: m.role === "user" ? "white" : "#111827",
                whiteSpace: "pre-wrap",
              }}
            >
              {m.text}
            </div>
            {m.agent && (
              <div style={{ fontSize: 11, color: "#6b7280", marginTop: 3 }}>
                {m.agent === "order" ? "📦 Order Agent" : "📋 Policy Agent"}
              </div>
            )}
          </div>
        ))}
        {loading && <div style={{ color: "#6b7280", fontSize: 13 }}>Typing...</div>}
        <div ref={bottomRef} />
      </div>

      <div style={{ display: "flex", gap: 8, padding: 12, background: "white" }}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder="Apna sawal likhein..."
          style={{ flex: 1, padding: 10, borderRadius: 8, border: "1px solid #d1d5db", fontSize: 15 }}
        />
        <button
          onClick={send}
          disabled={loading}
          style={{ padding: "10px 18px", borderRadius: 8, border: 0, background: "#2563eb", color: "white", cursor: "pointer" }}
        >
          Send
        </button>
      </div>
    </main>
  );
}
