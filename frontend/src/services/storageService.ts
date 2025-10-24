/**
 * Storage Service
 * Handles persistent chat history using IndexedDB
 */

import Dexie, { Table } from 'dexie';
import { v4 as uuidv4 } from 'uuid';

interface ChatMessage {
  id?: number;
  messageId: string;
  sessionId: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: number;
  attachments?: any[];
}

interface Session {
  id: string;
  createdAt: number;
  lastActivity: number;
}

class ChatDatabase extends Dexie {
  messages!: Table<ChatMessage, number>;
  sessions!: Table<Session, string>;

  constructor() {
    super('VideoAIAnalyzer');
    
    this.version(1).stores({
      messages: '++id, messageId, sessionId, timestamp',
      sessions: 'id, createdAt, lastActivity'
    });
  }
}

class StorageService {
  private db: ChatDatabase;

  constructor() {
    this.db = new ChatDatabase();
  }

  async createOrLoadSession(): Promise<string> {
    // Try to get the last active session
    const sessions = await this.db.sessions.orderBy('lastActivity').reverse().limit(1).toArray();
    
    if (sessions.length > 0) {
      const session = sessions[0];
      // Update last activity
      await this.db.sessions.update(session.id, {
        lastActivity: Date.now()
      });
      return session.id;
    }

    // Create new session
    const sessionId = uuidv4();
    await this.db.sessions.add({
      id: sessionId,
      createdAt: Date.now(),
      lastActivity: Date.now()
    });

    return sessionId;
  }

  async saveMessage(sessionId: string, message: any): Promise<void> {
    await this.db.messages.add({
      messageId: message.id,
      sessionId,
      role: message.role,
      content: message.content,
      timestamp: message.timestamp,
      attachments: message.attachments || []
    });

    // Update session activity
    await this.db.sessions.update(sessionId, {
      lastActivity: Date.now()
    });
  }

  async loadMessages(sessionId: string, limit: number = 100): Promise<any[]> {
    const messages = await this.db.messages
      .where('sessionId')
      .equals(sessionId)
      .sortBy('timestamp');

    return messages.map(msg => ({
      id: msg.messageId,
      role: msg.role,
      content: msg.content,
      timestamp: msg.timestamp,
      attachments: msg.attachments
    }));
  }

  async clearSession(sessionId: string): Promise<void> {
    await this.db.messages.where('sessionId').equals(sessionId).delete();
    await this.db.sessions.delete(sessionId);
  }

  async getAllSessions(): Promise<Session[]> {
    return await this.db.sessions.orderBy('lastActivity').reverse().toArray();
  }
}

export const storageService = new StorageService();
