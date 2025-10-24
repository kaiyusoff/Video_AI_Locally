import React from 'react';
import ReactMarkdown from 'react-markdown';
import { formatDistanceToNow } from 'date-fns';
import './MessageList.css';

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

interface MessageListProps {
  messages: Message[];
  onClarificationSelect?: (option: string) => void;
}

const MessageList: React.FC<MessageListProps> = ({ messages, onClarificationSelect }) => {
  return (
    <div className="message-list">
      {messages.map((message) => (
        <div key={message.id} className={`message ${message.role}`}>
          <div className="message-avatar">
            {message.role === 'user' ? '👤' : '🤖'}
          </div>
          
          <div className="message-content-wrapper">
            <div className="message-header">
              <span className="message-role">
                {message.role === 'user' ? 'You' : 'AI Assistant'}
              </span>
              <span className="message-time">
                {formatDistanceToNow(message.timestamp, { addSuffix: true })}
              </span>
            </div>
            
            <div className="message-content">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>

            {/* Clarification options */}
            {message.clarification && onClarificationSelect && (
              <div className="clarification-section">
                <p className="clarification-question">{message.clarification.question}</p>
                <div className="clarification-options">
                  {message.clarification.options.map((option, index) => (
                    <button
                      key={index}
                      className="clarification-option"
                      onClick={() => onClarificationSelect(option)}
                    >
                      {option}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Attachments */}
            {message.attachments && message.attachments.length > 0 && (
              <div className="attachments">
                {message.attachments.map((attachment, index) => (
                  <a
                    key={index}
                    href={attachment.url}
                    className="attachment"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    <span className="attachment-icon">
                      {attachment.type === 'pdf' ? '📄' : '📊'}
                    </span>
                    <span className="attachment-title">{attachment.title}</span>
                  </a>
                ))}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export default MessageList;
