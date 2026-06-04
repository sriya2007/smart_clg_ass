import React, { useEffect, useState } from 'react';
import { useChatStore } from '../store/chatStore';
import { chatAPI, QueryResponse } from '../services/api';
import { ConversationList } from '../components/ConversationList';
import { Message } from '../components/Message';
import { ChatInput } from '../components/ChatInput';
import { Loader } from 'lucide-react';

export const ChatPage: React.FC = () => {
  const {
    messages,
    addMessage,
    clearMessages,
    isLoading,
    setLoading,
    currentConversation,
    setCurrentConversation,
  } = useChatStore();
  
  const [conversationId, setConversationId] = useState<number | undefined>();
  const [messagesEnd, setMessagesEnd] = useState<HTMLDivElement | null>(null);
  
  // Auto-scroll to bottom
  useEffect(() => {
    messagesEnd?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, messagesEnd]);
  
  const handleNewChat = () => {
    clearMessages();
    setConversationId(undefined);
    setCurrentConversation(null);
  };
  
  const handleSelectConversation = async (convId: number) => {
    try {
      setLoading(true);
      const response = await chatAPI.getConversation(convId);
      setConversationId(convId);
      setCurrentConversation(response.data.conversation);
      
      // Convert API messages to local format
      const localMessages = response.data.conversation.messages.flatMap((msg) => [
        {
          id: `${msg.id}-user`,
          type: 'user' as const,
          content: msg.user_query,
          timestamp: new Date(msg.created_at),
        },
        {
          id: `${msg.id}-agent`,
          type: 'assistant' as const,
          content: msg.agent_response,
          agent_type: msg.agent_type,
          sources: msg.sources,
          timestamp: new Date(msg.created_at),
        },
      ]);
      
      clearMessages();
      localMessages.forEach(addMessage);
    } catch (error) {
      console.error('Error loading conversation:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const handleSendMessage = async (query: string) => {
    // Add user message
    addMessage({
      id: `${Date.now()}-user`,
      type: 'user',
      content: query,
      timestamp: new Date(),
    });
    
    setLoading(true);
    
    try {
      const response = await chatAPI.processQuery({
        query,
        conversation_id: conversationId,
      });
      
      const data = response.data as QueryResponse;
      
      // Update conversation ID if new
      if (!conversationId) {
        setConversationId(data.conversation_id);
      }
      
      // Add assistant message
      addMessage({
        id: `${Date.now()}-assistant`,
        type: 'assistant',
        content: data.response,
        agent_type: data.primary_agent,
        sources: data.sources,
        timestamp: new Date(),
      });
    } catch (error) {
      console.error('Error sending message:', error);
      addMessage({
        id: `${Date.now()}-error`,
        type: 'assistant',
        content: 'Sorry, there was an error processing your query. Please try again.',
        timestamp: new Date(),
      });
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="flex h-screen bg-gray-100">
      <ConversationList
        onSelect={handleSelectConversation}
        onNewChat={handleNewChat}
        selectedId={conversationId}
      />
      
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 px-6 py-4">
          <h1 className="text-2xl font-bold text-gray-900">Smart Campus Assistant</h1>
          <p className="text-sm text-gray-600">
            Ask about courses, events, clubs, hostel, fees, and more!
          </p>
        </div>
        
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-gray-500">
              <div className="text-5xl mb-4">💬</div>
              <p className="text-lg font-semibold">No messages yet</p>
              <p>Start a conversation by asking a question!</p>
            </div>
          ) : (
            messages.map((msg) => (
              <Message
                key={msg.id}
                type={msg.type}
                content={msg.content}
                agentType={msg.agent_type}
                sources={msg.sources}
                timestamp={msg.timestamp}
              />
            ))
          )}
          {isLoading && (
            <div className="flex gap-3 mb-4">
              <div className="w-8 h-8 rounded-full flex items-center justify-center bg-purple-500">
                <Loader className="w-5 h-5 text-white animate-spin" />
              </div>
              <div className="bg-gray-100 px-4 py-2 rounded-lg">
                <p className="text-gray-600">Assistant is thinking...</p>
              </div>
            </div>
          )}
          <div ref={setMessagesEnd} />
        </div>
        
        {/* Input */}
        <ChatInput
          onSend={handleSendMessage}
          isLoading={isLoading}
          conversationId={conversationId}
        />
      </div>
    </div>
  );
};
