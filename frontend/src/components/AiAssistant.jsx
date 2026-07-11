import { Bot, CheckSquare, Send } from "lucide-react";
import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { addUserChatMessage, chatWithAgent } from "../features/interactions/interactionsSlice.js";

export default function AiAssistant() {
  const dispatch = useDispatch();
  const { chatMessages, loading, form } = useSelector((state) => state.interactions);
  const [message, setMessage] = useState("");

  const submit = (event) => {
    event.preventDefault();
    if (!message.trim() || loading) return;
    dispatch(addUserChatMessage(message));
    dispatch(chatWithAgent({ message, form_state: form }));
    setMessage("");
  };

  return (
    <aside className="ai-assistant-panel">
      <header className="ai-header">
        <div className="ai-title">
          <Bot size={20} className="ai-icon" />
          <span>AI Assistant</span>
        </div>
        <p className="ai-subtitle">Log Interaction details here via chat</p>
      </header>

      <div className="ai-messages">
        {chatMessages.map((item, index) => (
          <div
            key={`${item.role}-${index}`}
            className={`ai-message ${item.role}${item.success ? " success" : ""}`}
          >
            {item.success && <CheckSquare className="success-icon" size={16} />}
            <div>{item.content}</div>
          </div>
        ))}
        {loading && <div className="ai-message assistant">Processing your request...</div>}
      </div>

      <form className="ai-input-row" onSubmit={submit}>
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Describe interaction..."
          disabled={loading}
        />
        <button type="submit" aria-label="Send" disabled={loading || !message.trim()}>
          <Send size={18} />
        </button>
      </form>
    </aside>
  );
}
