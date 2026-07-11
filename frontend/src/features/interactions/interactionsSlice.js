import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { fetchHcps, sendAgentMessage } from "../../services/api.js";

export const loadHcps = createAsyncThunk("interactions/loadHcps", fetchHcps);
export const chatWithAgent = createAsyncThunk(
  "interactions/chatWithAgent",
  async ({ message, form_state }, { getState, rejectWithValue }) => {
    const { chatMessages } = getState().interactions;
    const history = chatMessages
      .slice(0, -1)
      .map(({ role, content }) => ({ role, content }));
    try {
      return await sendAgentMessage({ message, form_state, history });
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

const emptyForm = {
  hcp_name: "",
  interaction_type: "Meeting",
  date: "",
  time: "",
  attendees: "",
  topics_discussed: "",
  materials_shared: [],
  samples_distributed: [],
  sentiment: "Neutral",
  outcomes: "",
  follow_up_actions: "",
  ai_suggested_follow_ups: [],
};

const slice = createSlice({
  name: "interactions",
  initialState: {
    hcps: [],
    form: emptyForm,
    chatMessages: [
      {
        role: "assistant",
        content:
          "Log interaction details here (e.g., 'Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure') or ask for help.",
        success: false,
      },
    ],
    loading: false,
    error: null,
    lastAction: "",
    followUpSuggestion: "",
    followUpSuggestions: [],
  },
  reducers: {
    addUserChatMessage(state, action) {
      state.chatMessages.push({ role: "user", content: action.payload, success: false });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loadHcps.fulfilled, (state, action) => {
        state.hcps = action.payload;
      })
      .addCase(chatWithAgent.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(chatWithAgent.fulfilled, (state, action) => {
        state.loading = false;
        state.form = action.payload.form_state;
        state.lastAction = action.payload.last_action;
        state.followUpSuggestion = action.payload.follow_up_suggestion;
        state.followUpSuggestions = action.payload.form_state?.ai_suggested_follow_ups || [];

        const successfulToolActions = [
          "log_interaction",
          "edit_interaction",
          "add_material",
          "add_sample",
          "suggest_follow_up",
        ];
        const isLogOrEdit = successfulToolActions.includes(action.payload.last_action);
        let reply = action.payload.reply;
        if (action.payload.last_action === "log_interaction") {
          reply =
            "Interaction logged successfully! The details (HCP Name, Date, Sentiment, and Materials) have been automatically populated based on your summary. Would you like me to suggest a specific follow-up action, such as scheduling a meeting?";
        } else if (action.payload.last_action === "edit_interaction") {
          reply = `Updated successfully! ${action.payload.reply}`;
        }
        if (action.payload.follow_up_suggestion && action.payload.last_action === "suggest_follow_up") {
          reply = `Follow-up suggestion: ${action.payload.follow_up_suggestion}`;
        }

        state.chatMessages.push({
          role: "assistant",
          content: reply,
          success: isLogOrEdit,
        });
      })
      .addCase(chatWithAgent.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || action.error.message;
        state.chatMessages.push({
          role: "assistant",
          content: action.payload || action.error.message || "Something went wrong. Please try again.",
          success: false,
        });
      });
  },
});

export const { addUserChatMessage } = slice.actions;
export default slice.reducer;
