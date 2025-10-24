import React, { useState, useEffect } from 'react';
import ChatInterface from './components/ChatInterface';
import VideoUploader from './components/VideoUploader';
import { grpcClient } from './services/grpcClient';
import { storageService } from './services/storageService';
import './App.css';

interface Session {
  id: string;
  createdAt: Date;
  videoId?: string;
}

function App() {
  const [currentSession, setCurrentSession] = useState<Session | null>(null);
  const [videoId, setVideoId] = useState<string | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    // Initialize session
    initializeSession();
    
    // Check backend connection
    checkConnection();
  }, []);

  const initializeSession = async () => {
    const sessionId = await storageService.createOrLoadSession();
    setCurrentSession({
      id: sessionId,
      createdAt: new Date(),
    });
  };

  const checkConnection = async () => {
    try {
      // Attempt to connect to gRPC server
      const connected = await grpcClient.checkConnection();
      setIsConnected(connected);
    } catch (error) {
      console.error('Connection failed:', error);
      setIsConnected(false);
    }
  };

  const handleVideoUpload = async (uploadedVideoId: string) => {
    setVideoId(uploadedVideoId);
    if (currentSession) {
      setCurrentSession({ ...currentSession, videoId: uploadedVideoId });
    }
  };

  const handleBackToHome = () => {
    setVideoId(null);
    // Optionally create a new session
    initializeSession();
  };

  return (
    <div className="app">
      <div className="app-header">
        <h1>🎬 Khairi's Video AI Analyzer</h1>
        <div className="status-indicator">
          <span className={`status-dot ${isConnected ? 'connected' : 'disconnected'}`}></span>
          <span className="status-text">
            {isConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>

      <div className="app-container">
        {!videoId ? (
          <div className="upload-section">
            <VideoUploader onUploadSuccess={handleVideoUpload} />
          </div>
        ) : (
          <div className="chat-section">
            <div className="chat-header">
              <button className="back-button" onClick={handleBackToHome}>
                ← Back to Home
              </button>
              <div className="video-info">
                <span className="video-label">📹 Video ID: {videoId.slice(0, 8)}...</span>
              </div>
            </div>
            <ChatInterface 
              sessionId={currentSession?.id || ''} 
              videoId={videoId}
            />
          </div>
        )}
      </div>

      <div className="app-footer">
        <p>Local AI Video Analysis • 100% Offline • Session: {currentSession?.id.slice(0, 8)}</p>
      </div>
    </div>
  );
}

export default App;
