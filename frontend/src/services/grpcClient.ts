/**
 * gRPC Client Service
 * Handles communication with the backend via HTTP API
 */

class GrpcClient {
  private serverUrl: string;
  private connected: boolean;

  constructor() {
    // Use HTTP API for browser compatibility
    this.serverUrl = 'http://localhost:8000';
    this.connected = false;
  }

  async checkConnection(): Promise<boolean> {
    try {
      const response = await fetch(`${this.serverUrl}/health`);
      const data = await response.json();
      this.connected = data.status === 'healthy';
      console.log('Backend connection:', this.connected ? 'Connected' : 'Failed');
      return this.connected;
    } catch (error) {
      console.error('Connection check failed:', error);
      this.connected = false;
      return false;
    }
  }

  async uploadVideo(
    filePath: string,
    onProgress?: (progress: number) => void
  ): Promise<any> {
    try {
      console.log('Uploading video:', filePath);
      
      // Use Tauri's filesystem API to read the file
      const { readBinaryFile } = await import('@tauri-apps/api/fs');
      
      onProgress?.(10); // Starting read
      
      // Read the file as binary
      const fileData = await readBinaryFile(filePath);
      
      onProgress?.(30); // File read complete
      
      // Create FormData for upload
      const fileName = filePath.split('\\').pop() || filePath.split('/').pop() || 'video.mp4';
      const blob = new Blob([fileData], { type: 'video/mp4' });
      const formData = new FormData();
      formData.append('file', blob, fileName);
      
      onProgress?.(40); // Starting upload
      
      // Upload to backend
      const response = await fetch(`${this.serverUrl}/api/upload`, {
        method: 'POST',
        body: formData
      });
      
      onProgress?.(80); // Upload complete
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      
      onProgress?.(100); // Processing complete
      
      console.log('Upload successful:', data);
      
      return {
        success: data.success,
        video_id: data.video_id,
        message: data.message,
        metadata: data.metadata
      };
      
    } catch (error) {
      console.error('Upload error:', error);
      throw error;
    }
  }

  async sendMessage(request: {
    message: string;
    videoId: string;
    sessionId: string;
    context: Record<string, string>;
  }): Promise<any> {
    try {
      console.log('Sending message to backend:', request.message);
      
      const response = await fetch(`${this.serverUrl}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: request.message,
          video_id: request.videoId,
          session_id: request.sessionId,
          context: request.context
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return {
        response: data.response,
        message_id: data.message_id,
        type: data.type,
        attachments: data.attachments || [],
        timestamp: data.timestamp
      };
    } catch (error) {
      console.error('Send message error:', error);
      // Return error message
      return {
        response: `Error communicating with backend: ${error}. Make sure the backend is running on port 8000.`,
        message_id: `error_${Date.now()}`,
        type: 'ERROR',
        attachments: [],
        timestamp: Date.now()
      };
    }
  }

  async getChatHistory(request: {
    sessionId: string;
    limit?: number;
    beforeTimestamp?: number;
  }): Promise<any> {
    try {
      const response = await fetch(
        `${this.serverUrl}/api/history/${request.sessionId}?limit=${request.limit || 50}`
      );
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Get history error:', error);
      return {
        messages: [],
        has_more: false
      };
    }
  }

  async generateDocument(request: {
    videoId: string;
    docType: string;
    sessionId: string;
    includeSections: string[];
    options: Record<string, string>;
  }): Promise<any> {
    try {
      const response = await fetch(`${this.serverUrl}/api/generate-document`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          video_id: request.videoId,
          doc_type: request.docType,
          session_id: request.sessionId,
          include_sections: request.includeSections,
          options: request.options
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Generate document error:', error);
      throw error;
    }
  }
}

export const grpcClient = new GrpcClient();
