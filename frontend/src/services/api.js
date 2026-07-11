import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000/api",
});

export const fetchHcps = async () => (await api.get("/hcps")).data;

export const sendAgentMessage = async ({ message, form_state, history }) => {
  try {
    const response = await api.post("/agent/chat", {
      message,
      form_state,
      history: history || [],
    });
    return response.data;
  } catch (error) {
    const detail = error.response?.data?.detail;
    throw new Error(detail || error.message || "Unable to reach the AI assistant.");
  }
};
