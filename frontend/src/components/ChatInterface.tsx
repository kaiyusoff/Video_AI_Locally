import React, { useState, useEffect, useRef } from 'react';
import { grpcClient } from '../services/grpcClient';
import { storageService } from '../services/storageService';
import MessageList from './MessageList';
import LoadingIndicator from './LoadingIndicator';
import './ChatInterface.css';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: number;
  attachments?: Attachment[];
  clarification?: ClarificationRequest;
}

interface Attachment {
  type: string;
  url: string;
  title: string;
}

interface ClarificationRequest {
  question: string;
  options: string[];
  context: string;
}

interface ChatInterfaceProps {
  sessionId: string;
  videoId: string;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ sessionId, videoId }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Load chat history
    loadHistory();
  }, [sessionId]);

  useEffect(() => {
    // Auto-scroll to bottom
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadHistory = async () => {
    try {
      const history = await storageService.loadMessages(sessionId);
      setMessages(history);
    } catch (error) {
      console.error('Failed to load history:', error);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: Date.now(),
    };

    // Add user message to UI
    setMessages(prev => [...prev, userMessage]);
    
    // Save to storage
    await storageService.saveMessage(sessionId, userMessage);

    // Clear input
    const messageText = input;
    setInput('');
    setIsLoading(true);

    try {
      // Send to backend via gRPC
      const response = await grpcClient.sendMessage({
        message: messageText,
        videoId,
        sessionId,
        context: {},
      });

      const assistantMessage: Message = {
        id: response.message_id || Date.now().toString(),
        role: 'assistant',
        content: response.response,
        timestamp: response.timestamp || Date.now(),
        attachments: response.attachments,
        clarification: response.clarification,
      };

      // Add assistant response to UI
      setMessages(prev => [...prev, assistantMessage]);
      
      // Save to storage
      await storageService.saveMessage(sessionId, assistantMessage);

    } catch (error) {
      console.error('Failed to send message:', error);
      
      const errorMessage: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: `Error: ${error instanceof Error ? error.message : 'Failed to send message'}`,
        timestamp: Date.now(),
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleClarificationOption = async (option: string) => {
    setInput(option);
    await sendMessage();
  };

  const suggestedQueries = [
    "Transcribe this video",
    "What objects are visible in the video?",
    "Extract any text or graphs shown",
    "Summarize the key points",
    "Create a PowerPoint presentation",
    "Generate a PDF summary report",
  ];

  return (
    <div className="chat-interface">
      {/* Always show template queries at the top */}
      <div className="quick-queries-bar">
        <span className="queries-label">Quick queries:</span>
        {suggestedQueries.map((query, index) => (
          <button
            key={index}
            className="quick-query-btn"
            onClick={() => {
              setInput(query);
            }}
            disabled={isLoading}
            title="Click to use this query"
          >
            {query}
          </button>
        ))}
      </div>

      <div className="chat-messages">
        {messages.length === 0 && !isLoading && (
          <div className="welcome-section">
            <h2>👋 Welcome! How can I help you analyze this video?</h2>
            <div className="suggested-queries">
              <p>Try asking:</p>
              {suggestedQueries.map((query, index) => (
                <button
                  key={index}
                  className="query-suggestion"
                  onClick={() => {
                    setInput(query);
                    setTimeout(() => sendMessage(), 100);
                  }}
                >
                  {query}
                </button>
              ))}
            </div>
          </div>
        )}
        
        <MessageList messages={messages} onClarificationSelect={handleClarificationOption} />
        
        {isLoading && <LoadingIndicator />}
        
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-container">
        <textarea
          className="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask me anything about the video... (Press Enter to send)"
          rows={3}
          disabled={isLoading}
        />
        <button
          className="send-button"
          onClick={sendMessage}
          disabled={!input.trim() || isLoading}
        >
          Send
        </button>
      </div>
    </div>
  );
};

export default ChatInterface;
