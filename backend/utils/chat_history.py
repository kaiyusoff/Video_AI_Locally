"""
Chat History Manager
Handles persistent storage of chat messages
"""

import asyncio
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from loguru import logger
import time


class ChatHistoryManager:
    """Manages chat history with persistent storage"""
    
    def __init__(self):
        self.storage_dir = Path("chat_history")
        self.storage_dir.mkdir(exist_ok=True)
        logger.info("ChatHistoryManager initialized")
    
    async def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        message_id: str,
        attachments: Optional[List[Dict]] = None
    ):
        """
        Save a chat message to history
        
        Args:
            session_id: Session identifier
            role: "user" or "assistant"
            content: Message content
            message_id: Unique message ID
            attachments: Optional list of attachments
        """
        session_file = self.storage_dir / f"{session_id}.json"
        
        message = {
            "message_id": message_id,
            "role": role,
            "content": content,
            "timestamp": int(time.time()),
            "attachments": attachments or []
        }
        
        loop = asyncio.get_event_loop()
        
        def _save():
            # Load existing history
            if session_file.exists():
                with open(session_file, "r", encoding="utf-8") as f:
                    history = json.load(f)
            else:
                history = {"session_id": session_id, "messages": []}
            
            # Append new message
            history["messages"].append(message)
            
            # Save updated history
            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
            
            logger.debug(f"Message saved to session {session_id}")
        
        await loop.run_in_executor(None, _save)
    
    async def get_history(
        self,
        session_id: str,
        limit: int = 50,
        before_timestamp: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve chat history
        
        Args:
            session_id: Session identifier
            limit: Maximum number of messages to return
            before_timestamp: Only return messages before this timestamp
            
        Returns:
            List of messages
        """
        session_file = self.storage_dir / f"{session_id}.json"
        
        loop = asyncio.get_event_loop()
        
        def _load():
            if not session_file.exists():
                return []
            
            with open(session_file, "r", encoding="utf-8") as f:
                history = json.load(f)
            
            messages = history.get("messages", [])
            
            # Filter by timestamp if specified
            if before_timestamp:
                messages = [m for m in messages if m["timestamp"] < before_timestamp]
            
            # Return last N messages
            return messages[-limit:] if len(messages) > limit else messages
        
        messages = await loop.run_in_executor(None, _load)
        logger.debug(f"Retrieved {len(messages)} messages from session {session_id}")
        return messages
    
    async def clear_session(self, session_id: str):
        """Clear all messages from a session"""
        session_file = self.storage_dir / f"{session_id}.json"
        
        loop = asyncio.get_event_loop()
        
        def _clear():
            if session_file.exists():
                session_file.unlink()
                logger.info(f"Session {session_id} cleared")
        
        await loop.run_in_executor(None, _clear)
