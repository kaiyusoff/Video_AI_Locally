"""
Audio Extractor Utility
Extracts audio from video files
"""

import asyncio
from pathlib import Path
from loguru import logger
import subprocess


class AudioExtractor:
    """Extracts audio from video files using FFmpeg"""
    
    def __init__(self):
        self.temp_dir = Path("temp")
        self.temp_dir.mkdir(exist_ok=True)
        logger.info("AudioExtractor initialized")
    
    async def extract_audio(
        self,
        video_path: Path,
        output_format: str = "wav"
    ) -> Path:
        """
        Extract audio from video file
        
        Args:
            video_path: Path to video file
            output_format: Audio format (default: wav)
            
        Returns:
            Path to extracted audio file
        """
        audio_path = self.temp_dir / f"{video_path.stem}.{output_format}"
        
        loop = asyncio.get_event_loop()
        
        def _extract():
            # Use FFmpeg to extract audio
            command = [
                "ffmpeg",
                "-i", str(video_path),
                "-vn",  # No video
                "-acodec", "pcm_s16le",  # Audio codec
                "-ar", "16000",  # Sample rate 16kHz (good for speech)
                "-ac", "1",  # Mono
                "-y",  # Overwrite output
                str(audio_path)
            ]
            
            try:
                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    check=True
                )
                logger.info(f"Audio extracted to: {audio_path}")
            except subprocess.CalledProcessError as e:
                logger.error(f"FFmpeg error: {e.stderr}")
                raise
            except FileNotFoundError:
                logger.error("FFmpeg not found. Please install FFmpeg.")
                raise
            
            return audio_path
        
        audio_path = await loop.run_in_executor(None, _extract)
        return audio_path
