"""
Transcription MCP Server
Handles speech-to-text conversion using Whisper
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
from loguru import logger
import time

from models.model_manager import ModelManager
from utils.audio_extractor import AudioExtractor


class TranscriptionMCPServer:
    """
    MCP Server for audio transcription
    Uses OpenVINO-optimized Whisper model
    """
    
    def __init__(self):
        self.model_manager = ModelManager()
        self.audio_extractor = AudioExtractor()
        self.model_name = "whisper"
        logger.info("TranscriptionMCPServer initialized")
    
    async def transcribe(self, video_id: str, language: str = "en") -> Dict[str, Any]:
        """
        Transcribe audio from video
        
        Args:
            video_id: ID of the uploaded video
            language: Language code (default: English)
            
        Returns:
            Dictionary with transcription and timestamps
        """
        try:
            logger.info(f"Starting transcription for video: {video_id}")
            start_time = time.time()
            
            # Get video path
            video_path = self._get_video_path(video_id)
            if not video_path.exists():
                raise FileNotFoundError(f"Video not found: {video_id}")
            
            # Extract audio
            logger.info("Extracting audio from video...")
            audio_path = await self.audio_extractor.extract_audio(video_path)
            
            # Load Whisper model
            logger.info("Loading Whisper model...")
            model = await self.model_manager.get_model(self.model_name)
            
            # Perform transcription
            logger.info("Transcribing audio...")
            result = await self._transcribe_audio(model, audio_path, language)
            
            processing_time = time.time() - start_time
            logger.info(f"Transcription completed in {processing_time:.2f}s")
            
            return {
                "success": True,
                "transcription": result["text"],
                "segments": result.get("segments", []),
                "language": result.get("language", language),
                "processing_time": processing_time,
                "word_count": len(result["text"].split())
            }
            
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return {
                "success": False,
                "error": str(e),
                "transcription": ""
            }
    
    async def _transcribe_audio(
        self,
        model: Any,
        audio_path: Path,
        language: str
    ) -> Dict[str, Any]:
        """Perform actual transcription using Whisper model"""
        
        # Run transcription in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        
        def _transcribe():
            # This will be replaced with actual OpenVINO Whisper inference
            # For now, placeholder structure
            return {
                "text": "Placeholder transcription. Actual Whisper model will be integrated.",
                "segments": [
                    {
                        "start": 0.0,
                        "end": 5.0,
                        "text": "Placeholder segment 1"
                    },
                    {
                        "start": 5.0,
                        "end": 10.0,
                        "text": "Placeholder segment 2"
                    }
                ],
                "language": language
            }
        
        result = await loop.run_in_executor(None, _transcribe)
        return result
    
    def _get_video_path(self, video_id: str) -> Path:
        """Get the path to the uploaded video"""
        upload_dir = Path("uploads")
        # Find file with video_id prefix
        for file in upload_dir.glob(f"{video_id}_*"):
            return file
        raise FileNotFoundError(f"Video not found: {video_id}")
    
    async def get_capabilities(self) -> Dict[str, Any]:
        """Return server capabilities (MCP protocol)"""
        return {
            "name": "transcription_server",
            "version": "1.0.0",
            "capabilities": {
                "transcribe": {
                    "description": "Transcribe audio from video to text",
                    "parameters": ["video_id", "language"],
                    "returns": ["transcription", "segments", "timestamps"]
                }
            },
            "models": {
                "whisper": {
                    "type": "speech-to-text",
                    "framework": "OpenVINO",
                    "languages": ["en", "es", "fr", "de", "zh", "ja"]
                }
            }
        }
