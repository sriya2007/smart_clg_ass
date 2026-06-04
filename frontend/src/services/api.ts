import axios, { AxiosInstance } from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if it exists
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export interface QueryRequest {
  query: string;
  conversation_id?: number;
  user_context?: Record<string, any>;
}

export interface QueryResponse {
  success: boolean;
  conversation_id: number;
  message_id: number;
  response: string;
  primary_agent: string;
  secondary_agents: string[];
  sources: any[];
  execution_time_ms: number;
  confidence: number;
}

export interface Conversation {
  id: number;
  title: string;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: number;
  user_query: string;
  agent_response: string;
  agent_type: string;
  sources: any[];
  created_at: string;
}

export interface ConversationDetail {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
  messages: Message[];
}

export const chatAPI = {
  // Query operations
  processQuery: (data: QueryRequest) => apiClient.post<QueryResponse>('/api/v1/chat/query', data),
  
  // Conversation operations
  getConversations: (skip?: number, limit?: number) =>
    apiClient.get(`/api/v1/chat/conversations`, {
      params: { skip, limit },
    }),
  
  getConversation: (conversationId: number) =>
    apiClient.get<{ success: boolean; conversation: ConversationDetail }>(
      `/api/v1/chat/conversations/${conversationId}`
    ),
  
  updateConversationTitle: (conversationId: number, title: string) =>
    apiClient.post(`/api/v1/chat/conversations/${conversationId}/title`, { title }),
  
  deleteConversation: (conversationId: number) =>
    apiClient.delete(`/api/v1/chat/conversations/${conversationId}`),
};

export const documentAPI = {
  // Document operations
  uploadDocument: (file: File, docType: string, category?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('doc_type', docType);
    if (category) {
      formData.append('category', category);
    }
    return apiClient.post('/api/v1/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  
  listDocuments: (docType?: string, skip?: number, limit?: number) =>
    apiClient.get('/api/v1/documents/list', {
      params: { doc_type: docType, skip, limit },
    }),
  
  deleteDocument: (documentId: number) =>
    apiClient.delete(`/api/v1/documents/documents/${documentId}`),
};

export const systemAPI = {
  // System endpoints
  healthCheck: () => apiClient.get('/health'),
  
  getAgentStatus: () => apiClient.get('/api/v1/agents/status'),
  
  getAnalytics: () => apiClient.get('/api/v1/analytics'),
  
  getConfig: () => apiClient.get('/api/v1/config'),
};

export default apiClient;
