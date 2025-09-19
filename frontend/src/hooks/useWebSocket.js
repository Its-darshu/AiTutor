import { useState, useEffect, useRef, useCallback } from 'react';

export const useWebSocket = (url, options = {}) => {
  const [socket, setSocket] = useState(null);
  const [lastMessage, setLastMessage] = useState(null);
  const [readyState, setReadyState] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  
  const reconnectTimeoutRef = useRef();
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = options.maxReconnectAttempts || 5;
  const reconnectInterval = options.reconnectInterval || 3000;

  const connect = useCallback(() => {
    try {
      const token = localStorage.getItem('token');
      const wsUrl = `${process.env.REACT_APP_WS_URL || 'ws://localhost:5000'}${url}?token=${token}`;
      
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        console.log(`WebSocket connected to ${url}`);
        setReadyState(WebSocket.OPEN);
        setIsConnected(true);
        reconnectAttempts.current = 0;
        
        if (options.onOpen) {
          options.onOpen();
        }
      };

      ws.onmessage = (event) => {
        let data;
        
        // Handle different message types
        if (event.data instanceof Blob) {
          // Binary data (audio chunks)
          event.data.arrayBuffer().then(buffer => {
            setLastMessage(buffer);
            if (options.onMessage) {
              options.onMessage(buffer);
            }
          });
          return;
        }
        
        try {
          data = JSON.parse(event.data);
        } catch {
          data = event.data;
        }
        
        setLastMessage(data);
        
        if (options.onMessage) {
          options.onMessage(data);
        }
      };

      ws.onclose = (event) => {
        console.log(`WebSocket closed: ${event.code} ${event.reason}`);
        setReadyState(WebSocket.CLOSED);
        setIsConnected(false);
        
        if (options.onClose) {
          options.onClose(event);
        }

        // Attempt reconnection if not a manual close
        if (event.code !== 1000 && reconnectAttempts.current < maxReconnectAttempts) {
          reconnectAttempts.current++;
          console.log(`Attempting to reconnect... (${reconnectAttempts.current}/${maxReconnectAttempts})`);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, reconnectInterval);
        }
      };

      ws.onerror = (error) => {
        console.error(`WebSocket error on ${url}:`, error);
        setReadyState(WebSocket.CLOSED);
        setIsConnected(false);
        
        if (options.onError) {
          options.onError(error);
        }
      };

      setSocket(ws);
      setReadyState(WebSocket.CONNECTING);
      
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error);
      if (options.onError) {
        options.onError(error);
      }
    }
  }, [url, options]);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      
      if (socket) {
        socket.close(1000, 'Component unmounting');
      }
    };
  }, [connect]);

  const sendMessage = useCallback((message) => {
    if (socket && socket.readyState === WebSocket.OPEN) {
      if (typeof message === 'object') {
        socket.send(JSON.stringify(message));
      } else {
        socket.send(message);
      }
    } else {
      console.warn('WebSocket is not connected. Message not sent:', message);
    }
  }, [socket]);

  const closeConnection = useCallback(() => {
    if (socket) {
      socket.close(1000, 'Manual close');
    }
  }, [socket]);

  return {
    socket,
    lastMessage,
    readyState,
    isConnected,
    sendMessage,
    closeConnection,
    reconnect: connect
  };
};