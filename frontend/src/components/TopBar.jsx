import { Bot, ClipboardList, MessageSquareText } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";
import { setMode } from "../features/interactions/interactionsSlice.js";

export default function TopBar() {
  const dispatch = useDispatch();
  const mode = useSelector((state) => state.interactions.mode);

  return (
    <header className="topbar">
      <div>
        <p className="eyebrow">AI-first CRM</p>
        <h1>HCP Interaction Log</h1>
      </div>
      <div className="mode-switch" role="tablist" aria-label="Logging mode">
        <button className={mode === "form" ? "active" : ""} onClick={() => dispatch(setMode("form"))}>
          <ClipboardList size={18} /> Structured
        </button>
        <button className={mode === "chat" ? "active" : ""} onClick={() => dispatch(setMode("chat"))}>
          <MessageSquareText size={18} /> Chat
        </button>
      </div>
      <div className="agent-pill"><Bot size={18} /> LangGraph + Groq</div>
    </header>
  );
}
