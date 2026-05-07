import { useSelector } from "react-redux";
import type { RootState } from "../store";

const RO = { readOnly: true } as const;

export default function InteractionForm() {
  const draft = useSelector((s: RootState) => s.draft);
  const suggestions = useSelector((s: RootState) => s.suggestions);

  return (
    <div className="form">
      <div className="row">
        <div className="field">
          <label>HCP Name</label>
          <input {...RO} placeholder="Search or select HCP..." value={draft.hcp_name ?? ""} />
        </div>
        <div className="field">
          <label>Interaction Type</label>
          <select disabled value={draft.interaction_type ?? ""}>
            <option value="" disabled hidden>Select interaction type…</option>
            <option>Meeting</option>
            <option>Call</option>
            <option>Email</option>
            <option>Event</option>
          </select>
        </div>
      </div>

      <div className="row">
        <div className="field">
          <label>Date</label>
          <input type="date" {...RO} value={draft.date ?? ""} />
        </div>
        <div className="field">
          <label>Time</label>
          <input type="time" {...RO} value={draft.time ?? ""} />
        </div>
      </div>

      <div className="field">
        <label>Attendees</label>
        <input {...RO} placeholder="Enter names or search..." value={draft.attendees.join(", ")} />
      </div>

      <div className="field">
        <label>Topics Discussed</label>
        <textarea {...RO} placeholder="Enter key discussion points..." value={draft.topics ?? ""} rows={3} />
      </div>

      <a className="link-btn" href="#" onClick={(e) => e.preventDefault()}>
        🎙 Summarize from Voice Note (Requires Consent)
      </a>

      <div className="section-title">Materials Shared / Samples Distributed</div>

      <div className="subcard">
        <div className="subcard-head">
          <span className="subcard-title">Materials Shared</span>
          <button className="ghost-btn small" disabled>🔍 Search/Add</button>
        </div>
        {draft.materials.length === 0 ? (
          <div className="muted">No materials added.</div>
        ) : (
          <div className="plain-items">{draft.materials.map((m) => m.endsWith(".") ? m : `${m}.`).join(" ")}</div>
        )}
      </div>

      <div className="subcard">
        <div className="subcard-head">
          <span className="subcard-title">Samples Distributed</span>
          <button className="ghost-btn small" disabled>＋ Add Sample</button>
        </div>
        {draft.samples.length === 0 ? (
          <div className="muted">No samples added.</div>
        ) : (
          <div className="plain-items">{draft.samples.map((s) => s.endsWith(".") ? s : `${s}.`).join(" ")}</div>
        )}
      </div>

      <div className="field">
        <label>Observed/Inferred HCP Sentiment</label>
        <div className="sentiment">
          {(["positive", "neutral", "negative"] as const).map((v) => (
            <label key={v} className={`pill ${draft.sentiment === v ? "active" : ""}`}>
              <input type="radio" name="sentiment" checked={draft.sentiment === v} readOnly />
              <span className="pill-emoji">{v === "positive" ? "🙂" : v === "neutral" ? "😐" : "🙁"}</span>
              {v[0].toUpperCase() + v.slice(1)}
            </label>
          ))}
        </div>
      </div>

      <div className="field">
        <label>Outcomes</label>
        <textarea {...RO} placeholder="Key outcomes or agreements..." value={draft.outcomes ?? ""} rows={2} />
      </div>

      <div className="field">
        <label>Follow-up Actions</label>
        <textarea {...RO} placeholder="Enter next steps or tasks..." value={draft.follow_ups.join("\n")} rows={2} />
      </div>

      <div className="ai-suggestions">
        <div className="ai-suggestions-title">AI Suggested Follow-ups:</div>
        <ul>
          {(suggestions.length > 0
            ? suggestions
            : [
                "Schedule follow-up meeting in 2 weeks",
                "Send OncoBoost Phase III PDF",
                "Add Dr. Sharma to advisory board invite list",
              ]
          ).map((s, i) => (
            <li key={i}>+ {s}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
