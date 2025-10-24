"""
Video Context Manager
Stores processed video data for quick retrieval during chat queries
"""

from typing import Dict, Any, Optional, List
from pathlib import Path
import json
from loguru import logger


class VideoContextManager:
    """Manages video processing results and context"""
    
    def __init__(self):
        self.contexts: Dict[str, Dict[str, Any]] = {}
        self.cache_dir = Path("temp/video_contexts")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        logger.info("VideoContextManager initialized")
    
    def store_context(self, video_id: str, context_data: Dict[str, Any]):
        """Store video analysis context"""
        self.contexts[video_id] = context_data
        
        # Also save to disk
        cache_file = self.cache_dir / f"{video_id}.json"
        with open(cache_file, 'w') as f:
            # Convert frames to serializable format
            serializable_data = {
                k: v for k, v in context_data.items() 
                if k != 'frames'  # Don't serialize raw frame data
            }
            json.dump(serializable_data, f)
        
        logger.info(f"Stored context for video {video_id}")
    
    def get_context(self, video_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve video analysis context"""
        # Try memory first
        if video_id in self.contexts:
            return self.contexts[video_id]
        
        # Try disk cache
        cache_file = self.cache_dir / f"{video_id}.json"
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                context = json.load(f)
                self.contexts[video_id] = context
                return context
        
        return None
    
    def has_context(self, video_id: str) -> bool:
        """Check if context exists for video"""
        return video_id in self.contexts or \
               (self.cache_dir / f"{video_id}.json").exists()
    
    def store_transcription(self, video_id: str, transcription: str):
        """Store transcription result"""
        context = self.get_context(video_id) or {}
        context['transcription'] = transcription
        self.store_context(video_id, context)
    
    def store_visual_analysis(self, video_id: str, visual_data: Dict):
        """Store visual analysis results"""
        context = self.get_context(video_id) or {}
        context['visual_analysis'] = visual_data
        self.store_context(video_id, context)
    
    def store_ocr_results(self, video_id: str, ocr_data: List[Dict]):
        """Store OCR results"""
        context = self.get_context(video_id) or {}
        context['ocr_results'] = ocr_data
        self.store_context(video_id, context)
    
    def get_video_path(self, video_id: str) -> Optional[Path]:
        """Get the file path for a video"""
        uploads_dir = Path("uploads")
        for video_file in uploads_dir.glob(f"{video_id}_*"):
            return video_file
        return None


# Global instance
video_context_manager = VideoContextManager()
