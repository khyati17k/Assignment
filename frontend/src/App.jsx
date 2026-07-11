import { useEffect } from "react";
import { useDispatch } from "react-redux";
import AiAssistant from "./components/AiAssistant.jsx";
import InteractionForm from "./components/InteractionForm.jsx";
import { loadHcps } from "./features/interactions/interactionsSlice.js";

export default function App() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(loadHcps());
  }, [dispatch]);

  return (
    <main className="app-shell">
      <div className="split-layout">
        <InteractionForm />
        <AiAssistant />
      </div>
    </main>
  );
}
