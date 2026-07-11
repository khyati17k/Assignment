import { Calendar, Clock, Frown, Meh, Mic, Plus, Search, Smile } from "lucide-react";
import { useSelector } from "react-redux";

const SENTIMENTS = [
  { value: "Positive", Icon: Smile, label: "Positive" },
  { value: "Neutral", Icon: Meh, label: "Neutral" },
  { value: "Negative", Icon: Frown, label: "Negative" },
];

function ReadOnlyField({ label, value, placeholder, wide = false, multiline = false, icon: Icon }) {
  const display = Array.isArray(value) ? value.join(", ") : value || "";
  const fieldClass = wide ? "field wide" : "field";

  if (multiline) {
    return (
      <label className={fieldClass}>
        <span>{label}</span>
        <textarea readOnly value={display} placeholder={placeholder} tabIndex={-1} />
      </label>
    );
  }

  return (
    <label className={`${fieldClass}${Icon ? " with-icon" : ""}`}>
      <span>{label}</span>
      <input readOnly value={display} placeholder={placeholder} tabIndex={-1} />
      {Icon && <Icon className="field-icon" size={16} />}
    </label>
  );
}

function ReadOnlySelect({ label, value }) {
  return (
    <label className="field select-field">
      <span>{label}</span>
      <select value={value || "Meeting"} disabled tabIndex={-1}>
        <option>Meeting</option>
        <option>Phone</option>
        <option>Video</option>
        <option>Email</option>
        <option>Conference</option>
      </select>
    </label>
  );
}

export default function InteractionForm() {
  const { form, followUpSuggestions } = useSelector((state) => state.interactions);
  const materials = (form.materials_shared || []).join(", ");
  const samples = (form.samples_distributed || []).length
    ? form.samples_distributed.join(", ")
    : "No samples added.";
  const suggestions = followUpSuggestions.length
    ? followUpSuggestions
    : form.ai_suggested_follow_ups || [];

  return (
    <section className="interaction-form-panel">
      <h2>Log HCP Interaction</h2>

      <div className="form-section">
        <h3>Interaction Details</h3>
        <div className="form-row two-col equal">
          <ReadOnlyField label="HCP Name" value={form.hcp_name} placeholder="Search or select HCP..." />
          <ReadOnlySelect label="Interaction Type" value={form.interaction_type} />
        </div>
        <div className="form-row two-col equal">
          <ReadOnlyField label="Date" value={form.date} placeholder="MM/DD/YYYY" icon={Calendar} />
          <ReadOnlyField label="Time" value={form.time} placeholder="HH:MM AM/PM" icon={Clock} />
        </div>
        <ReadOnlyField label="Attendees" value={form.attendees} placeholder="Enter names or search..." wide />
      </div>

      <div className="form-section">
        <ReadOnlyField
          label="Topics Discussed"
          value={form.topics_discussed}
          placeholder="Enter key discussion points..."
          wide
          multiline
        />
        <button type="button" className="voice-link" disabled tabIndex={-1}>
          <Mic size={15} /> Summarize from Voice Note (Requires Consent)
        </button>
      </div>

      <div className="form-section divided">
        <h3>Materials Shared / Samples Distributed</h3>
        <div className="materials-row">
          <ReadOnlyField label="Materials Shared" value={materials} placeholder="" wide />
          <button type="button" className="ghost-btn" disabled tabIndex={-1}>
            <Search size={14} /> Search/Add
          </button>
        </div>
        <div className="materials-row">
          <ReadOnlyField label="Samples Distributed" value={samples} wide />
          <button type="button" className="ghost-btn" disabled tabIndex={-1}>
            <Plus size={14} /> Add Sample
          </button>
        </div>
      </div>

      <div className="form-section divided">
        <h3>Observed/Inferred HCP Sentiment</h3>
        <div className="sentiment-group" role="radiogroup" aria-label="HCP Sentiment">
          {SENTIMENTS.map(({ value, Icon, label }) => (
            <label key={value} className={`sentiment-option${form.sentiment === value ? " selected" : ""}`}>
              <input type="radio" readOnly checked={form.sentiment === value} tabIndex={-1} />
              <Icon size={17} />
              <span>{label}</span>
            </label>
          ))}
        </div>
      </div>

      <div className="form-section">
        <ReadOnlyField
          label="Outcomes"
          value={form.outcomes}
          placeholder="Key outcomes or agreements..."
          wide
          multiline
        />
      </div>

      <div className="form-section">
        <ReadOnlyField
          label="Follow-up Actions"
          value={form.follow_up_actions}
          placeholder="Enter next steps or tasks..."
          wide
          multiline
        />
        {suggestions.length > 0 && (
          <div className="suggested-follow-ups">
            <span>AI Suggested Follow-ups:</span>
            <ul>
              {suggestions.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </section>
  );
}
