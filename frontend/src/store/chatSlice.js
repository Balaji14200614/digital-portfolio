import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import api from "../api/api";

export const sendChatMessage = createAsyncThunk(
  "chat/send",
  async ({ repId, message, interactionId }) => {
    const { data } = await api.post("/chat", {
      rep_id: repId,
      message,
      interaction_id: interactionId ?? null,
    });
    return data;
  }
);

const chatSlice = createSlice({
  name: "chat",
  initialState: {
    messages: [], // { role: 'user' | 'assistant', content: string }
    status: "idle",
    activeInteractionId: null,
  },
  reducers: {
    pushUserMessage(state, action) {
      state.messages.push({ role: "user", content: action.payload });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.status = "loading";
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.messages.push({ role: "assistant", content: action.payload.reply });
        if (action.payload.interaction_id) {
          state.activeInteractionId = action.payload.interaction_id;
        }
      })
      .addCase(sendChatMessage.rejected, (state) => {
        state.status = "failed";
        state.messages.push({
          role: "assistant",
          content: "Sorry, something went wrong reaching the AI assistant.",
        });
      });
  },
});

export const { pushUserMessage } = chatSlice.actions;
export default chatSlice.reducer;
