import React, { useState } from 'react';
import { open } from '@tauri-apps/api/dialog';
import { grpcClient } from '../services/grpcClient';
import './VideoUploader.css';

interface VideoUploaderProps {
  onUploadSuccess: (videoId: string) => void;
}

const VideoUploader: React.FC<VideoUploaderProps> = ({ onUploadSuccess }) => {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<string | null>(null);

  const selectFile = async () => {
    try {
      const selected = await open({
        multiple: false,
        filters: [{
          name: 'Video',
          extensions: ['mp4', 'avi', 'mov', 'mkv']
        }]
      });

      if (selected && typeof selected === 'string') {
        setSelectedFile(selected);
        setError(null);
      }
    } catch (err) {
      console.error('File selection error:', err);
      setError('Failed to select file');
    }
  };

  const uploadVideo = async () => {
    if (!selectedFile) return;

    setUploading(true);
    setProgress(0);
    setError(null);

    try {
      // Upload video via gRPC
      const result = await grpcClient.uploadVideo(selectedFile, (progress) => {
        setProgress(progress);
      });

      if (result.success) {
        onUploadSuccess(result.video_id);
      } else {
        setError(result.message || 'Upload failed');
      }
    } catch (err) {
      console.error('Upload error:', err);
      setError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="video-uploader">
      <div className="uploader-card">
        <div className="uploader-icon">🎥</div>
        <h2>Upload Video for Analysis</h2>
        <p className="uploader-description">
          Select a video file (MP4, AVI, MOV, MKV) up to 1 minute for AI analysis
        </p>

        {!selectedFile ? (
          <button className="select-file-button" onClick={selectFile}>
            Select Video File
          </button>
        ) : (
          <div className="file-selected">
            <div className="file-info">
              <span className="file-icon">📁</span>
              <span className="file-name">{selectedFile.split('\\').pop()}</span>
            </div>
            
            {!uploading ? (
              <div className="upload-actions">
                <button className="change-file-button" onClick={selectFile}>
                  Change File
                </button>
                <button className="upload-button" onClick={uploadVideo}>
                  Upload & Analyze
                </button>
              </div>
            ) : (
              <div className="upload-progress">
                <div className="progress-bar">
                  <div 
                    className="progress-fill" 
                    style={{ width: `${progress}%` }}
                  ></div>
                </div>
                <p className="progress-text">{progress}% uploaded</p>
              </div>
            )}
          </div>
        )}

        {error && (
          <div className="error-message">
            ⚠️ {error}
          </div>
        )}

        <div className="uploader-features">
          <div className="feature">
            <span className="feature-icon">🎯</span>
            <span>Object Detection</span>
          </div>
          <div className="feature">
            <span className="feature-icon">💬</span>
            <span>Transcription</span>
          </div>
          <div className="feature">
            <span className="feature-icon">📊</span>
            <span>Graph Analysis</span>
          </div>
          <div className="feature">
            <span className="feature-icon">📄</span>
            <span>PDF/PPT Export</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default VideoUploader;
