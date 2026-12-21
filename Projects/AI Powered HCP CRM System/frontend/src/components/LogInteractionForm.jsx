import { useDispatch, useSelector } from "react-redux";
import { updateField, submitInteraction, resetForm } from "../store/interactionSlice";

export default function LogInteractionForm() {
  const dispatch = useDispatch();
  const { form, status } = useSelector((s) => s.interaction);

  const handleChange = (field) => (e) => {
    dispatch(updateField({ field, value: e.target.value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    dispatch(
      submitInteraction({
        hcp_id: form.hcp_id,
        rep_id: 1, // demo: logged-in rep
        interaction_type: form.interaction_type,
        interaction_datetime: form.interaction_datetime,
        attendees: form.attendees,
        topics_discussed: form.topics_discussed,
        sentiment: form.sentiment,
        outcomes: form.outcomes,
        follow_up_actions: form.follow_up_actions,
        material_ids: form.material_ids,
        sample_ids: form.sample_ids,
      })
    );
  };

  return (
    <form className="log-form" onSubmit={handleSubmit}>
      <h2>Log HCP Interaction</h2>

      <label>
        HCP Name
        <input
          type="text"
          placeholder="Search or select HCP..."
          value={form.hcp_name}
          onChange={handleChange("hcp_name")}
        />
      </label>

      <label>
        Interaction Type
        <select value={form.interaction_type} onChange={handleChange("interaction_type")}>
          <option>Meeting</option>
          <option>Call</option>
          <option>Email</option>
          <option>Conference</option>
          <option>Virtual</option>
        </select>
      </label>

      <label>
        Attendees
        <input
          type="text"
          placeholder="Enter names or search..."
          value={form.attendees}
          onChange={handleChange("attendees")}
        />
      </label>

      <label>
        Topics Discussed
        <textarea
          placeholder="Enter key discussion points..."
          value={form.topics_discussed}
          onChange={handleChange("topics_discussed")}
        />
      </label>

      <fieldset>
        <legend>Observed / Inferred HCP Sentiment</legend>
        {["Positive", "Neutral", "Negative"].map((s) => (
          <label key={s} className="radio">
            <input
              type="radio"
              name="sentiment"
              value={s}
              checked={form.sentiment === s}
              onChange={handleChange("sentiment")}
            />
            {s}
          </label>
        ))}
      </fieldset>

      <label>
        Outcomes
        <textarea
          placeholder="Key outcomes or agreements..."
          value={form.outcomes}
          onChange={handleChange("outcomes")}
        />
      </label>

      <label>
        Follow-up Actions
        <textarea
          placeholder="Enter next steps or tasks..."
          value={form.follow_up_actions}
          onChange={handleChange("follow_up_actions")}
        />
      </label>

      <button type="submit" disabled={status === "loading"}>
        {status === "loading" ? "Saving..." : "Log Interaction"}
      </button>

      <button type="button" className="secondary" onClick={() => dispatch(resetForm())}>
        Clear
      </button>
    </form>
  );
}
