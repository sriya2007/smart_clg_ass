import { create } from 'zustand';

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  agent_type?: string;
  sources?: any[];
  timestamp: Date;
}

interface ChatState {
  conversations: any[];
  currentConversation: any | null;
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  
  // Actions
  addMessage: (message: Message) => void;
  clearMessages: () => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setCurrentConversation: (conversation: any) => void;
  setConversations: (conversations: any[]) => void;
}

export const useChatStore = create<ChatState>((set) => ({
  conversations: [],
  currentConversation: null,
  messages: [],
  isLoading: false,
  error: null,
  
  addMessage: (message) =>
    set((state) => ({
      messages: [...state.messages, message],
    })),
  
  clearMessages: () =>
    set({
      messages: [],
    }),
  
  setLoading: (loading) =>
    set({
      isLoading: loading,
    }),
  
  setError: (error) =>
    set({
      error,
    }),
  
  setCurrentConversation: (conversation) =>
    set({
      currentConversation: conversation,
    }),
  
  setConversations: (conversations) =>
    set({
      conversations,
    }),
}));
