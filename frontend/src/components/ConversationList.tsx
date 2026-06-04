import React, { useEffect, useState } from 'react';
import { MessageCircle, Plus, Trash2 } from 'lucide-react';
import { chatAPI } from '../services/api';

interface ConversationListProps {
  onSelect: (conversationId: number) => void;
  onNewChat: () => void;
  selectedId?: number;
}

export const ConversationList: React.FC<ConversationListProps> = ({
  onSelect,
  onNewChat,
  selectedId,
}) => {
  const [conversations, setConversations] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    loadConversations();
  }, []);
  
  const loadConversations = async () => {
    try {
      const response = await chatAPI.getConversations(0, 20);
      setConversations(response.data.conversations || []);
    } catch (error) {
      console.error('Error loading conversations:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const handleDelete = async (conversationId: number, e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      await chatAPI.deleteConversation(conversationId);
      setConversations(conversations.filter((c) => c.id !== conversationId));
    } catch (error) {
      console.error('Error deleting conversation:', error);
    }
  };
  
  return (
    <div className="w-64 bg-gray-900 text-white flex flex-col h-full">
      <button
        onClick={onNewChat}
        className="m-4 px-4 py-2 bg-green-600 rounded-lg hover:bg-green-700 flex items-center justify-center gap-2"
      >
        <Plus className="w-5 h-5" />
        New Chat
      </button>
      
      <div className="flex-1 overflow-y-auto">
        {loading ? (
          <div className="p-4 text-gray-400">Loading conversations...</div>
        ) : conversations.length === 0 ? (
          <div className="p-4 text-gray-400">No conversations yet</div>
        ) : (
          conversations.map((conversation) => (
            <div
              key={conversation.id}
              onClick={() => onSelect(conversation.id)}
              className={`mx-2 my-1 p-3 rounded-lg cursor-pointer flex items-start justify-between gap-2 ${
                selectedId === conversation.id
                  ? 'bg-gray-700'
                  : 'bg-gray-800 hover:bg-gray-700'
              }`}
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <MessageCircle className="w-4 h-4 flex-shrink-0" />
                  <p className="text-sm truncate">
                    {conversation.title || 'Untitled Conversation'}
                  </p>
                </div>
                <p className="text-xs text-gray-400 mt-1">
                  {conversation.message_count} messages
                </p>
              </div>
              <button
                onClick={(e) => handleDelete(conversation.id, e)}
                className="text-red-400 hover:text-red-300 flex-shrink-0"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
