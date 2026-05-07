import { configureStore, createSlice, PayloadAction } from "@reduxjs/toolkit";

export interface Draft {
  hcp_name: string | null;
  interaction_type: string | null;
  date: string | null;
  time: string | null;
  attendees: string[];
  topics: string | null;
  materials: string[];
  samples: string[];
  sentiment: "positive" | "neutral" | "negative" | null;
  outcomes: string | null;
  follow_ups: string[];
}

const emptyDraft: Draft = {
  hcp_name: null,
  interaction_type: null,
  date: null,
  time: null,
  attendees: [],
  topics: null,
  materials: [],
  samples: [],
  sentiment: null,
  outcomes: null,
  follow_ups: [],
};

export interface ChatMessage {
  role: "user" | "assistant";
  text: string;
}

interface AppState {
  sessionId: string;
  draft: Draft;
  suggestions: string[];
  savedId: number | null;
  messages: ChatMessage[];
  busy: boolean;
}

const initial: AppState = {
  sessionId: crypto.randomUUID(),
  draft: emptyDraft,
  suggestions: [],
  savedId: null,
  messages: [],
  busy: false,
};

const slice = createSlice({
  name: "app",
  initialState: initial,
  reducers: {
    setDraft(state, action: PayloadAction<Draft>) {
      state.draft = action.payload;
    },
    setSuggestions(state, action: PayloadAction<string[]>) {
      state.suggestions = action.payload;
    },
    setSavedId(state, action: PayloadAction<number | null>) {
      state.savedId = action.payload;
    },
    pushMessage(state, action: PayloadAction<ChatMessage>) {
      state.messages.push(action.payload);
    },
    setBusy(state, action: PayloadAction<boolean>) {
      state.busy = action.payload;
    },
  },
});

export const { setDraft, setSuggestions, setSavedId, pushMessage, setBusy } = slice.actions;

export const store = configureStore({ reducer: slice.reducer });
export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
