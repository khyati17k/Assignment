import { SendHorizonal } from "lucide-react";
import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { addUserChatMessage, chatWithAgent } from "../features/interactions/interactionsSlice.js";

export default function ChatLogger() {
  const dispatch = useDispatch();
  const { chatMessages, draft, loading, recommendations, selectedHcpId, selectedInteractionId } = useSelector((state) => state.interactions);
  const [message, setMessage] = useState("");

  const submit = (event) => {
    event.preventDefault();
    if (!message.trim()) return;
    dispatch(addUserChatMessage(message));
    dispatch(chatWithAgent({ message, selected_hcp_id: Number(selectedHcpId), interaction_id: selectedInteractionId }));
    setMessage("");
  };

  return (
    <section className="chat-layout">
      <div className="panel chat-panel">
        <div className="section-title">Conversational interaction logging</div>
        <div className="messages">
          {chatMessages.map((item, index) => <div key={`${item.role}-${index}`} className={`message ${item.role}`}>{item.content}</div>)}
          {loading && <div className="message assistant">Thinking through extraction, compliance, and next best action...</div>}
        </div>
        <form className="chat-input" onSubmit={submit}>
          <input value={message} onChange={(event) => setMessage(event.target.value)} placeholder="e.g. Met Dr. Mehta, discussed CardioMax efficacy..." />
          <button aria-label="Send" type="submit"><SendHorizonal size={18} /></button>
        </form>
      </div>
      <aside className="panel ai-panel">
        <div className="section-title">AI draft</div>
        {draft ? <pre>{JSON.stringify(draft, null, 2)}</pre> : <p className="muted">The extracted CRM fields will appear after the agent processes a note.</p>}
        <div className="section-title small">Next best actions</div>
        {recommendations.length ? recommendations.map((item) => <p className="recommendation" key={item}>{item}</p>) : <p className="muted">No recommendations yet.</p>}
      </aside>
    </section>
  );
}
