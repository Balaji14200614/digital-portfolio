import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import api from "../api/api";

export const submitInteraction = createAsyncThunk(
  "interaction/submit",
  async (payload) => {
    const { data } = await api.post("/interactions", payload);
    return data;
  }
);

const initialFormState = {
  hcp_id: null,
  hcp_name: "",
  interaction_type: "Meeting",
  interaction_datetime: new Date().toISOString(),
  attendees: "",
  topics_discussed: "",
  sentiment: "Neutral",
  outcomes: "",
  follow_up_actions: "",
  material_ids: [],
  sample_ids: [],
};

const interactionSlice = createSlice({
  name: "interaction",
  initialState: {
    form: initialFormState,
    status: "idle", // idle | loading | succeeded | failed
    error: null,
    lastSaved: null,
  },
  reducers: {
    updateField(state, action) {
      const { field, value } = action.payload;
      state.form[field] = value;
    },
    resetForm(state) {
      state.form = initialFormState;
    },
    // Allows the AI Assistant chat to hydrate/patch the form as it extracts fields
    hydrateFromAgent(state, action) {
      state.form = { ...state.form, ...action.payload };
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitInteraction.pending, (state) => {
        state.status = "loading";
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.lastSaved = action.payload;
        state.form = initialFormState;
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.error.message;
      });
  },
});

export const { updateField, resetForm, hydrateFromAgent } = interactionSlice.actions;
export default interactionSlice.reducer;
