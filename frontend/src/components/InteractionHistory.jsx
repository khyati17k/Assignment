import { Clock, Pencil } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";
import { setSelectedInteractionId } from "../features/interactions/interactionsSlice.js";

export default function InteractionHistory() {
  const dispatch = useDispatch();
  const { hcps, interactions, selectedInteractionId } = useSelector((state) => state.interactions);
  const hcpName = (id) => hcps.find((hcp) => hcp.id === id)?.name || `HCP #${id}`;

  return (
    <section className="panel history-panel">
      <div className="section-title"><Clock size={18} /> Recent interactions</div>
      <div className="history-list">
        {interactions.map((item) => (
          <button key={item.id} className={selectedInteractionId === item.id ? "history-card selected" : "history-card"} onClick={() => dispatch(setSelectedInteractionId(item.id))}>
            <span><strong>{hcpName(item.hcp_id)}</strong><Pencil size={14} /></span>
            <small>{item.channel} | {item.sentiment} | {item.outcome}</small>
            <p>{item.ai_summary || item.raw_notes || "No summary captured."}</p>
          </button>
        ))}
        {!interactions.length && <p className="muted">No interactions logged yet.</p>}
      </div>
    </section>
  );
}
