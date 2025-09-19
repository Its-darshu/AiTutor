import React, { useState, useRef, useEffect } from 'react';
import { useWebSocket } from '../../hooks/useWebSocket';

const VoicePlayer = ({ text }) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const audioContextRef = useRef(null);
  const audioBufferRef = useRef([]);
  const currentSourceRef = useRef(null);
  
  const { sendMessage, isConnected } = useWebSocket('/ws/tts', {
    onMessage: (data) => {
      if (data instanceof ArrayBuffer) {
        // Received audio chunk
        audioBufferRef.current.push(data);
        playNextChunk();
      }
    },
    onError: (error) => {
      console.error('WebSocket TTS error:', error);
      setIsLoading(false);
      setIsPlaying(false);
    }
  });

  useEffect(() => {
    // Initialize Web Audio API
    if (!audioContextRef.current) {
      audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
    }
  }, []);

  const playNextChunk = async () => {
    if (audioBufferRef.current.length > 0 && audioContextRef.current) {
      const chunk = audioBufferRef.current.shift();
      
      try {
        const audioBuffer = await audioContextRef.current.decodeAudioData(chunk);
        const source = audioContextRef.current.createBufferSource();
        source.buffer = audioBuffer;
        source.connect(audioContextRef.current.destination);
        
        currentSourceRef.current = source;
        
        source.onended = () => {
          if (audioBufferRef.current.length > 0) {
            playNextChunk();
          } else {
            setIsPlaying(false);
            setIsLoading(false);
          }
        };
        
        source.start();
        setIsPlaying(true);
        setIsLoading(false);
      } catch (error) {
        console.error('Error playing audio chunk:', error);
        setIsPlaying(false);
        setIsLoading(false);
      }
    }
  };

  const handlePlay = async () => {
    if (isPlaying) {
      // Stop current playback
      if (currentSourceRef.current) {
        currentSourceRef.current.stop();
        currentSourceRef.current = null;
      }
      audioBufferRef.current = [];
      setIsPlaying(false);
      setIsLoading(false);
      return;
    }

    if (!isConnected) {
      alert('Voice service not connected. Please try again.');
      return;
    }

    setIsLoading(true);
    audioBufferRef.current = [];

    // Resume audio context if suspended
    if (audioContextRef.current.state === 'suspended') {
      await audioContextRef.current.resume();
    }

    // Send text to TTS service via WebSocket
    sendMessage({
      type: 'tts_request',
      text: text,
      voice_settings: {
        speed: 1.0,
        pitch: 1.0,
        volume: 1.0
      }
    });
  };

  if (!text) return null;

  return (
    <div className="bg-green-50 p-4 rounded-lg">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <button
            onClick={handlePlay}
            disabled={isLoading}
            className={`flex items-center justify-center w-10 h-10 rounded-full transition-colors ${
              isPlaying 
                ? 'bg-red-500 hover:bg-red-600 text-white' 
                : 'bg-green-500 hover:bg-green-600 text-white'
            } disabled:opacity-50 disabled:cursor-not-allowed`}
          >
            {isLoading ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
            ) : isPlaying ? (
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M6 4a1 1 0 011 1v10a1 1 0 11-2 0V5a1 1 0 011-1zM14 4a1 1 0 011 1v10a1 1 0 11-2 0V5a1 1 0 011-1z" clipRule="evenodd" />
              </svg>
            ) : (
              <svg className="w-4 h-4 ml-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
              </svg>
            )}
          </button>
          
          <div>
            <p className="font-medium text-green-800">
              {isLoading ? 'Generating speech...' : isPlaying ? 'Playing...' : 'Listen to explanation'}
            </p>
            <p className="text-sm text-green-600">
              Click to {isPlaying ? 'stop' : 'play'} audio
            </p>
          </div>
        </div>

        {/* Connection Status */}
        <div className="flex items-center space-x-2">
          <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-400' : 'bg-red-400'}`}></div>
          <span className="text-xs text-gray-600">
            {isConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>

      {/* Text Preview */}
      <div className="mt-3 p-3 bg-white rounded border border-green-200">
        <p className="text-sm text-gray-700 italic">
          "{text.substring(0, 100)}{text.length > 100 ? '...' : ''}"
        </p>
      </div>
    </div>
  );
};

export default VoicePlayer;