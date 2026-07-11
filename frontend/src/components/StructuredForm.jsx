import { Save, Sparkles } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";
import { saveInteraction, updateFormField } from "../features/interactions/interactionsSlice.js";

const listFields = ["products_discussed", "discussion_topics", "samples_dropped"];

function asList(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

export default function StructuredForm() {
  const dispatch = useDispatch();
  const { form, loading } = useSelector((state) => state.interactions);

  const update = (field, value) => dispatch(updateFormField({ field, value }));
  const submit = (event) => {
    event.preventDefault();
    dispatch(saveInteraction({ ...form, hcp_id: Number(form.hcp_id) }));
  };

  return (
    <form className="panel form-grid" onSubmit={submit}>
      <div className="section-title"><Sparkles size={18} /> Structured interaction capture</div>
      <label>Channel
        <select value={form.channel} onChange={(event) => update("channel", event.target.value)}>
          <option>In-person</option><option>Phone</option><option>Video</option><option>Email</option><option>Conference</option>
        </select>
      </label>
      <label>Outcome
        <select value={form.outcome} onChange={(event) => update("outcome", event.target.value)}>
          <option>Logged</option><option>Follow-up required</option><option>Sample request</option><option>Objection raised</option><option>Medical info request</option>
        </select>
      </label>
      <label>Sentiment
        <select value={form.sentiment} onChange={(event) => update("sentiment", event.target.value)}>
          <option>Positive</option><option>Neutral</option><option>Concerned</option><option>Negative</option>
        </select>
      </label>
      {listFields.map((field) => (
        <label key={field}>{field.replaceAll("_", " ")}
          <input value={form[field].join(", ")} onChange={(event) => update(field, asList(event.target.value))} placeholder="Comma-separated values" />
        </label>
      ))}
      <label>Next step
        <input value={form.next_step} onChange={(event) => update("next_step", event.target.value)} placeholder="e.g. Share approved trial reprint" />
      </label>
      <label>Follow-up date
        <input type="date" value={form.follow_up_date} onChange={(event) => update("follow_up_date", event.target.value)} />
      </label>
      <label className="wide">Raw notes
        <textarea value={form.raw_notes} onChange={(event) => update("raw_notes", event.target.value)} placeholder="Capture clinical discussion, objections, commitments, samples, and next steps." />
      </label>
      <label className="wide">AI summary
        <textarea value={form.ai_summary} onChange={(event) => update("ai_summary", event.target.value)} placeholder="Optional summary or paste AI-generated summary." />
      </label>
      <button className="primary-action" disabled={loading || !form.hcp_id} type="submit"><Save size={18} /> Save interaction</button>
    </form>
  );
}
