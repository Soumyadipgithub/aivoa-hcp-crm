import { useEffect, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import type { AppDispatch, RootState } from "../store";
import { pushMessage, setBusy, setDraft, setSavedId, setSuggestions } from "../store";
import { postChat } from "../api";

export default function ChatPanel() {
  const dispatch = useDispatch<AppDispatch>();
  const sessionId = useSelector((s: RootState) => s.sessionId);
  const messages = useSelector((s: RootState) => s.messages);
  const busy = useSelector((s: RootState) => s.busy);
  const savedId = useSelector((s: RootState) => s.savedId);
  const [text, setText] = useState("");
  const taRef = useRef<HTMLTextAreaElement>(null);
  const bodyRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = taRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 140) + "px";
  }, [text]);

  useEffect(() => {
    bodyRef.current?.scrollTo({ top: bodyRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, busy]);

  async function send(message: string) {
    if (!message.trim() || busy) return;
    dispatch(pushMessage({ role: "user", text: message }));
    setText("");
    dispatch(setBusy(true));
    try {
      const res = await postChat(sessionId, message);
      dispatch(setDraft(res.draft));
      dispatch(setSuggestions(res.suggestions));
      dispatch(setSavedId(res.saved_id));
      dispatch(pushMessage({ role: "assistant", text: res.reply }));
    } catch (e) {
      dispatch(pushMessage({ role: "assistant", text: `Error: ${(e as Error).message}` }));
    } finally {
      dispatch(setBusy(false));
    }
  }

  return (
    <div className="chat">
      <div className="chat-head">
        <span className="chat-icon">🤖</span>
        <div>
          <div className="chat-title">AI Assistant</div>
          <div className="chat-sub">Log interaction details here via chat</div>
        </div>
      </div>

      <div className="chat-body" ref={bodyRef}>
        {messages.length === 0 && (
          <div className="bubble assistant intro">
            Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy,
            positive sentiment, shared brochure") or ask for help.
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>{m.text}</div>
        ))}
        {busy && <div className="bubble assistant typing">…thinking</div>}
        {savedId !== null && (
          <div className="saved-banner">✅ Saved interaction #{savedId}</div>
        )}
      </div>

      <div className="chat-composer">
        <textarea
          ref={taRef}
          rows={1}
          placeholder="Describe interaction…   (Enter to send · Shift+Enter for newline)"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              send(text);
            }
          }}
          disabled={busy}
        />
        <button
          className="primary log-btn"
          disabled={busy}
          onClick={() => send(text.trim() ? text : "Save the interaction.")}
        >
          ⚡<span>Log</span>
        </button>
      </div>
    </div>
  );
}
