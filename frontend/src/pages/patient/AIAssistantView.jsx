import React, { useState } from 'react';
import { MessageSquare, Send, Bot, User, AlertTriangle, Sparkles, Loader2 } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function AIAssistantView() {
  const { user } = useAuth();
  const [messages, setMessages] = useState([
    {
      sender: 'bot',
      text: `Hello ${user?.full_name || 'there'}! I am your clinical health literacy assistant. I can help explain medical terms, normal laboratory reference ranges, preventive lifestyle guidelines, and treatment concepts. What would you like to explore today?`,
      time: 'Just now'
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async (textToSend) => {
    const query = textToSend || input;
    if (!query.trim()) return;

    const userMsg = { sender: 'user', text: query, time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await api.post('/ai/chat', { message: query });
      const botMsg = {
        sender: 'bot',
        text: res.data.reply,
        isEmergency: res.data.is_emergency,
        disclaimer: res.data.disclaimer,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      console.error("Chat error:", err);
      setMessages((prev) => [
        ...prev,
        {
          sender: 'bot',
          text: "I encountered a communication issue. Please try your question again.",
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const suggestionChips = [
    "What does an HbA1c of 8.1% indicate?",
    "How does elevated blood pressure affect renal function?",
    "What are early clinical symptoms of pneumonia?",
    "Why should NSAIDs be avoided with kidney disease?",
  ];

  return (
    <div className="max-w-4xl mx-auto space-y-4 flex flex-col h-[calc(100vh-8rem)]">
      <div className="flex items-center justify-between pb-3 border-b border-slate-200">
        <div>
          <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-blue-600" />
            Patient Health Information Assistant
          </h1>
          <p className="text-xs text-slate-500">
            Clinical literacy and inquiry support with automated red-flag safety triage
          </p>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Chat Messages Window */}
      <div className="bg-white flex-1 rounded-xl border border-slate-200 p-4 sm:p-6 overflow-y-auto space-y-4 shadow-xs">
        {messages.map((m, idx) => (
          <div
            key={idx}
            className={`flex gap-3 text-xs leading-relaxed ${
              m.sender === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            {m.sender === 'bot' && (
              <div className="w-8 h-8 rounded-lg bg-blue-50 border border-blue-200 flex items-center justify-center text-blue-700 shrink-0 mt-0.5 shadow-2xs">
                <Bot className="w-4 h-4" />
              </div>
            )}

            <div className={`max-w-xl p-4 rounded-xl space-y-2 font-medium ${
              m.sender === 'user'
                ? 'bg-blue-600 text-white rounded-br-none shadow-xs'
                : m.isEmergency
                ? 'bg-red-50 border border-red-200 text-red-950 rounded-bl-none'
                : 'bg-slate-50 border border-slate-200 text-slate-800 rounded-bl-none'
            }`}>
              {m.isEmergency && (
                <div className="flex items-center gap-1.5 text-red-700 font-bold uppercase tracking-wider text-[10px]">
                  <AlertTriangle className="w-3.5 h-3.5 text-red-600" />
                  Emergency Red Flag Alert
                </div>
              )}
              <p className="whitespace-pre-line leading-relaxed">{m.text}</p>
              {m.disclaimer && (
                <p className="text-[10px] text-slate-500 border-t border-slate-200 pt-1.5 italic font-normal">
                  {m.disclaimer}
                </p>
              )}
              <div className="text-[10px] opacity-60 text-right font-mono">{m.time}</div>
            </div>

            {m.sender === 'user' && (
              <div className="w-8 h-8 rounded-lg bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-700 shrink-0 mt-0.5">
                <User className="w-4 h-4" />
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="flex items-center gap-2 text-xs text-blue-600 p-2 font-medium">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Consulting clinical literature...</span>
          </div>
        )}
      </div>

      {/* Suggested Prompt Chips */}
      <div className="flex flex-wrap gap-1.5">
        {suggestionChips.map((chip, i) => (
          <button
            key={i}
            onClick={() => handleSend(chip)}
            className="text-[11px] px-3 py-1 rounded-full bg-white border border-slate-200 text-slate-700 hover:border-blue-400 hover:text-blue-700 transition shadow-2xs font-medium"
          >
            {chip}
          </button>
        ))}
      </div>

      {/* Chat Input Bar */}
      <form
        onSubmit={(e) => { e.preventDefault(); handleSend(); }}
        className="flex gap-2"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a health inquiry (e.g. explain lab test, dietary recommendations, symptoms)..."
          className="flex-1 text-xs px-4 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-sans"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-5 py-2.5 rounded-lg bg-blue-600 text-white font-bold text-xs hover:bg-blue-700 transition flex items-center gap-1.5 shadow-xs disabled:opacity-50"
        >
          <Send className="w-4 h-4" />
          Send
        </button>
      </form>
    </div>
  );
}
