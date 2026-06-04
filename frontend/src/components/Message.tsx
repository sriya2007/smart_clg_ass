import React from 'react';
import { MessageCircle, Clock } from 'lucide-react';

interface MessageProps {
  type: 'user' | 'assistant';
  content: string;
  agentType?: string;
  sources?: any[];
  timestamp?: Date;
}

export const Message: React.FC<MessageProps> = ({
  type,
  content,
  agentType,
  sources,
  timestamp,
}) => {
  const isUser = type === 'user';
  
  return (
    <div
      className={`flex gap-3 mb-4 animate-fade-in ${
        isUser ? 'flex-row-reverse' : 'flex-row'
      }`}
    >
      <div
        className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
          isUser ? 'bg-blue-500' : 'bg-purple-500'
        }`}
      >
        <MessageCircle className="w-5 h-5 text-white" />
      </div>
      
      <div className={`flex-1 ${isUser ? 'text-right' : 'text-left'}`}>
        <div
          className={`inline-block px-4 py-2 rounded-lg ${
            isUser
              ? 'bg-blue-500 text-white rounded-br-none'
              : 'bg-gray-100 text-gray-900 rounded-bl-none'
          }`}
        >
          <p className="whitespace-pre-wrap">{content}</p>
        </div>
        
        {agentType && (
          <div className={`mt-1 text-xs text-gray-500 ${isUser ? 'mr-0' : 'ml-0'}`}>
            <span className="inline-block bg-gray-100 px-2 py-1 rounded">
              Agent: {agentType}
            </span>
          </div>
        )}
        
        {sources && sources.length > 0 && (
          <div className="mt-2 text-xs text-gray-600">
            <p className="font-semibold mb-1">Sources:</p>
            <ul className="list-disc list-inside">
              {sources.map((source: any, idx: number) => (
                <li key={idx}>
                  {typeof source === 'string' ? source : source.source}
                  {source.relevance && ` (${source.relevance})`}
                </li>
              ))}
            </ul>
          </div>
        )}
        
        {timestamp && (
          <div className="mt-1 text-xs text-gray-400 flex items-center gap-1">
            <Clock className="w-3 h-3" />
            {timestamp.toLocaleTimeString([], {
              hour: '2-digit',
              minute: '2-digit',
            })}
          </div>
        )}
      </div>
    </div>
  );
};
