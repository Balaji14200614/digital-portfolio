import LogInteractionForm from "./components/LogInteractionForm";
import AIAssistantChat from "./components/AIAssistantChat";
import "./index.css";

export default function App() {
  return (
    <div className="app-shell">
      <div className="panel form-panel">
        <LogInteractionForm />
      </div>
      <div className="panel chat-panel">
        <AIAssistantChat />
      </div>
    </div>
  );
}
