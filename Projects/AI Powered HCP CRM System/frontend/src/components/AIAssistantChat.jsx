import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { pushUserMessage, sendChatMessage } from "../store/chatSlice";

export default function AIAssistantChat() {
  const dispatch = useDispatch();
  const { messages, status, activeInteractionId } = useSelector((s) => s.chat);
  const [draft, setDraft] = useState("");

  const handleSend = () => {
    if (!draft.trim()) return;
    dispatch(pushUserMessage(draft));
    dispatch(
      sendChatMessage({ repId: 1, message: draft, interactionId: activeInteractionId })
    );
    setDraft("");
  };

  return (
    <div className="ai-assistant">
      <h3>🤖 AI Assistant</h3>
      <p className="subtitle">Log interaction via chat</p>

      <div className="chat-window">
        {messages.length === 0 && (
          <p className="placeholder">
            Log interaction details here (e.g., "Met Dr. Smith, discussed Product X
            efficacy, positive sentiment, shared brochure") or ask for help.
          </p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
        {status === "loading" && <div className="bubble assistant">Thinking...</div>}
      </div>

      <div className="chat-input-row">
        <input
          type="text"
          placeholder="Describe interaction..."
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
        />
        <button onClick={handleSend}>Log</button>
      </div>
    </div>
  );
}
