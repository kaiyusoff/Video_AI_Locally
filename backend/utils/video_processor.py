"""
Video Processor Utility
Handles video frame extraction and metadata
"""

import asyncio
from pathlib import Path
from typing import List, Dict, Any
from loguru import logger
import cv2


class VideoProcessor:
    """Processes video files for analysis"""
    
    def __init__(self):
        logger.info("VideoProcessor initialized")
    
    async def extract_metadata(self, video_path: Path) -> Dict[str, Any]:
        """
        Extract metadata from video file
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video metadata
        """
        loop = asyncio.get_event_loop()
        
        def _extract():
            cap = cv2.VideoCapture(str(video_path))
            
            metadata = {
                "filename": video_path.name,
                "duration_seconds": int(cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)),
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "fps": float(cap.get(cv2.CAP_PROP_FPS)),
                "format": video_path.suffix
            }
            
            cap.release()
            return metadata
        
        metadata = await loop.run_in_executor(None, _extract)
        logger.info(f"Extracted metadata: {metadata}")
        return metadata
    
    async def extract_frames(
        self,
        video_path: Path,
        fps: float = 1.0,
        save_frames: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Extract frames from video at specified frame rate
        
        Args:
            video_path: Path to video file
            fps: Frames per second to extract
            save_frames: Whether to save frames to disk (needed for Ollama analysis)
            
        Returns:
            List of frame dictionaries with image data, timestamps, and file paths
        """
        loop = asyncio.get_event_loop()
        
        def _extract():
            cap = cv2.VideoCapture(str(video_path))
            video_fps = cap.get(cv2.CAP_PROP_FPS)
            frame_interval = int(video_fps / fps)
            
            # Create temp directory for frames
            temp_dir = Path("temp/frames")
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            video_id = video_path.stem.split('_')[0]  # Extract video ID
            frame_dir = temp_dir / video_id
            frame_dir.mkdir(exist_ok=True)
            
            frames = []
            frame_count = 0
            saved_count = 0
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_count % frame_interval == 0:
                    timestamp = frame_count / video_fps
                    
                    frame_data = {
                        "frame_number": frame_count,
                        "timestamp": timestamp,
                        "shape": frame.shape
                    }
                    
                    # Save frame to disk if needed
                    if save_frames:
                        frame_path = frame_dir / f"frame_{saved_count:04d}.jpg"
                        cv2.imwrite(str(frame_path), frame)
                        frame_data["path"] = str(frame_path)
                    else:
                        frame_data["image"] = frame
                    
                    frames.append(frame_data)
                    saved_count += 1
                
                frame_count += 1
            
            cap.release()
            logger.info(f"Extracted {len(frames)} frames from video")
            if save_frames:
                logger.info(f"Frames saved to {frame_dir}")
            return frames
        
        frames = await loop.run_in_executor(None, _extract)
        return frames
