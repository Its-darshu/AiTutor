import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../../hooks/useAuth';
import { useWebSocket } from '../../hooks/useWebSocket';
import VoicePlayer from './VoicePlayer';
import ImageViewer from './ImageViewer';

const ChatInterface = () => {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [currentSession, setCurrentSession] = useState(null);
  const messagesEndRef = useRef(null);

  const { sendMessage: sendWSMessage, lastMessage } = useWebSocket('/ws/chat', {
    onMessage: (data) => {
      if (data.type === 'ai_response') {
        setMessages(prev => [...prev, {
          id: Date.now(),
          role: 'assistant',
          content: data.content,
          timestamp: new Date(),
          metadata: data.metadata
        }]);
        setIsTyping(false);
      }
    }
  });

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Initialize chat session
    initializeSession();
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const initializeSession = async () => {
    try {
      const response = await fetch('/api/tutor/start-session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({ topic: 'General Learning' })
      });

      if (response.ok) {
        const session = await response.json();
        setCurrentSession(session);
        
        // Add welcome message
        setMessages([{
          id: Date.now(),
          role: 'assistant',
          content: `Hi ${user.name}! I'm your AI tutor. I can help you learn any topic through conversation. What would you like to explore today?`,
          timestamp: new Date(),
          metadata: {}
        }]);
      }
    } catch (error) {
      console.error('Failed to initialize session:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || isTyping) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputMessage.trim(),
      timestamp: new Date(),
      metadata: {}
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    try {
      const response = await fetch('/api/tutor/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
          session_id: currentSession?.session_id,
          message: userMessage.content
        })
      });

      if (response.ok) {
        const aiResponse = await response.json();
        
        setMessages(prev => [...prev, {
          id: Date.now() + 1,
          role: 'assistant',
          content: aiResponse.text,
          timestamp: new Date(),
          metadata: aiResponse
        }]);
      } else {
        throw new Error('Failed to get AI response');
      }
    } catch (error) {
      console.error('Error sending message:', error);
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date(),
        metadata: {}
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  return (
    <div className="chat-interface">
      {/* Header */}
      <div className="chat-header">
        <h2 className="chat-title">AI Tutor Chat</h2>
        <div className="chat-status">
          <span className="chat-status-indicator"></span>
          <span>Online</span>
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {messages.map((message) => (
          <div key={message.id}>
            <div className={`chat-message ${message.role}`}>
              {/* Message Content */}
              <div className="message-content">
                {message.content}
              </div>
              
              {/* Timestamp */}
              <div className="message-timestamp">
                {formatTimestamp(message.timestamp)}
              </div>
            </div>

            {/* AI Response Metadata - Desktop Layout */}
            {message.role === 'assistant' && message.metadata && (
              <div className="message-metadata">
                {/* Image */}
                {message.metadata.image_url && user.images_enabled && (
                  <ImageViewer 
                    imageUrl={message.metadata.image_url}
                    altText="AI generated explanation"
                  />
                )}

                {/* Voice */}
                {message.metadata.audio_text && user.voice_enabled && (
                  <VoicePlayer text={message.metadata.audio_text} />
                )}
              </div>
            )}
          </div>
        ))}

        {/* Typing Indicator */}
        {isTyping && (
          <div className="chat-message assistant">
            <div className="loading-spinner"></div>
            <span style={{ marginLeft: '8px' }}>AI is thinking...</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input-container">
        <div className="chat-input-wrapper">
          <textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask me anything about your learning topic..."
            className="chat-input"
            rows={2}
            disabled={isTyping}
          />
          <div className="chat-input-actions">
            <button
              onClick={sendMessage}
              disabled={!inputMessage.trim() || isTyping}
              className="chat-action-btn"
              title="Send message"
            >
              <span>📤</span>
            </button>
          </div>
        </div>
        
        <div className="chat-input-status">
          <span>Press Enter to send, Shift+Enter for new line</span>
          <div className="chat-features">
            {user.voice_enabled && <span>🎙️ Voice</span>}
            {user.images_enabled && <span>🖼️ Images</span>}
            {user.memory_enabled && <span>🧠 Memory</span>}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;