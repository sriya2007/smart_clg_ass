import React, { useState } from 'react';
import { Send, Loader } from 'lucide-react';
import { chatAPI } from '../services/api';
import { useChatStore } from '../store/chatStore';

interface ChatInputProps {
  onSend: (message: string) => void;
  isLoading?: boolean;
  conversationId?: number;
}

export const ChatInput: React.FC<ChatInputProps> = ({
  onSend,
  isLoading = false,
  conversationId,
}) => {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!input.trim()) return;
    
    setLoading(true);
    
    try {
      const response = await chatAPI.processQuery({
        query: input,
        conversation_id: conversationId,
      });
      
      onSend(input);
      setInput('');
    } catch (error) {
      console.error('Error sending message:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit} className="flex gap-2 p-4 border-t border-gray-200">
      <input
        type="text"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="Ask about courses, events, clubs, hostel..."
        disabled={isLoading || loading}
        className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-blue-500 disabled:bg-gray-100"
      />
      <button
        type="submit"
        disabled={isLoading || loading || !input.trim()}
        className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-400 flex items-center gap-2"
      >
        {loading ? <Loader className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
      </button>
    </form>
  );
};
