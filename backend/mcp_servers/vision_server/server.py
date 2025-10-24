"""
Vision MCP Server
Handles object detection, scene understanding, and OCR
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional
from loguru import logger
import time

from models.model_manager import ModelManager
from utils.video_processor import VideoProcessor


class VisionMCPServer:
    """
    MCP Server for visual analysis
    Uses YOLO for object detection, CLIP for scene understanding, and OCR
    """
    
    def __init__(self):
        self.model_manager = ModelManager()
        self.video_processor = VideoProcessor()
        logger.info("VisionMCPServer initialized")
    
    async def analyze_video(
        self,
        video_id: str,
        query: str = ""
    ) -> Dict[str, Any]:
        """
        Perform comprehensive visual analysis on video using Ollama vision models
        
        Args:
            video_id: ID of the uploaded video
            query: Optional specific query for focused analysis
            
        Returns:
            Dictionary with AI-generated visual analysis
        """
        try:
            logger.info(f"Starting vision analysis for video: {video_id}")
            start_time = time.time()
            
            # Get video path
            video_path = self._get_video_path(video_id)
            
            # Extract frames
            logger.info("Extracting frames from video...")
            frames = await self.video_processor.extract_frames(
                video_path,
                fps=1  # 1 frame per second
            )
            
            if not frames:
                return {
                    "success": False,
                    "error": "No frames extracted from video",
                    "analysis": []
                }
            
            logger.info(f"Analyzing {len(frames)} frames with Ollama vision model...")
            
            # Analyze frames using Ollama - limit to 3 frames for faster response
            frame_analysis = []
            total_frames = len(frames)
            sample_rate = max(1, total_frames // 3)  # Analyze only 3 frames max
            
            logger.info(f"Will analyze {min(3, total_frames)} frames (sample rate: {sample_rate})")
            
            for i, frame_data in enumerate(frames):
                if i % sample_rate != 0 or len(frame_analysis) >= 3:
                    continue
                
                try:
                    logger.info(f"Analyzing frame {i+1}/{total_frames} (#{len(frame_analysis)+1}/3)...")
                    
                    # Use llava model for frame analysis
                    prompt = query if query else "Describe what you see in this image in one sentence."
                    
                    analysis_result = await self.model_manager.analyze_image_with_ollama(
                        model_name="llava",
                        image_path=frame_data.get('path'),
                        prompt=prompt
                    )
                    
                    if analysis_result.get('success') and analysis_result.get('response'):
                        response_text = analysis_result.get('response', '')
                        frame_analysis.append({
                            "frame_number": i,
                            "timestamp": frame_data.get('timestamp', 0.0),
                            "description": response_text,
                            "model": "llava"
                        })
                        logger.info(f"✓ Frame {i} analyzed: {response_text[:80]}...")
                    else:
                        logger.warning(f"✗ Frame {i} analysis returned no result")
                        
                except Exception as e:
                    logger.error(f"✗ Error analyzing frame {i}: {e}")
                    continue
            
            processing_time = time.time() - start_time
            logger.info(f"Vision analysis completed in {processing_time:.2f}s")
            
            # Generate overall summary
            summary = self._generate_summary(frame_analysis)
            
            return {
                "success": True,
                "analysis": frame_analysis,
                "summary": summary,
                "frame_count": len(frames),
                "frames_analyzed": len(frame_analysis),
                "processing_time": processing_time
            }
            
        except Exception as e:
            logger.error(f"Vision analysis error: {e}")
            return {
                "success": False,
                "error": str(e),
                "analysis": []
            }
    
    async def extract_text_and_graphs(self, video_id: str) -> Dict[str, Any]:
        """
        Extract text using Ollama vision models
        
        Args:
            video_id: ID of the uploaded video
            
        Returns:
            Dictionary with extracted text and descriptions
        """
        try:
            logger.info(f"Starting OCR extraction for video: {video_id}")
            start_time = time.time()
            
            # Get video path
            video_path = self._get_video_path(video_id)
            
            # Extract frames (higher sampling for text)
            frames = await self.video_processor.extract_frames(
                video_path,
                fps=2  # 2 frames per second for better text capture
            )
            
            if not frames:
                return {
                    "success": False,
                    "error": "No frames extracted from video",
                    "text_detected": []
                }
            
            logger.info(f"Extracting text from {len(frames)} frames...")
            
            # Extract text using Ollama - limit to 2 frames
            text_items = []
            total_frames = len(frames)
            sample_rate = max(1, total_frames // 2)  # Sample only 2 frames max
            
            logger.info(f"Will analyze {min(2, total_frames)} frames for text")
            
            for i, frame_data in enumerate(frames):
                if i % sample_rate != 0 or len(text_items) >= 2:
                    continue
                
                try:
                    logger.info(f"Extracting text from frame {i+1}/{total_frames}...")
                    
                    # Use llava for text extraction
                    prompt = "List all visible text from this image. If there is no text, say 'No text visible'."
                    
                    ocr_result = await self.model_manager.analyze_image_with_ollama(
                        model_name="llava",
                        image_path=frame_data.get('path'),
                        prompt=prompt
                    )
                    
                    if ocr_result.get('success') and ocr_result.get('response'):
                        response_text = ocr_result.get('response', '')
                        if response_text and len(response_text.strip()) > 0:
                            text_items.append({
                                "frame_number": i,
                                "timestamp": frame_data.get('timestamp', 0.0),
                                "text": response_text,
                                "model": "llava"
                            })
                            logger.info(f"✓ Text found in frame {i}")
                        else:
                            logger.info(f"- No text in frame {i}")
                        
                except Exception as e:
                    logger.error(f"Error extracting text from frame {i}: {e}")
                    continue
            
            processing_time = time.time() - start_time
            logger.info(f"OCR extraction completed in {processing_time:.2f}s")
            
            return {
                "success": True,
                "text_detected": text_items,
                "frame_count": len(frames),
                "frames_analyzed": len(text_items),
                "processing_time": processing_time
            }
            
        except Exception as e:
            logger.error(f"OCR extraction error: {e}")
            return {
                "success": False,
                "error": str(e),
                "text_detected": []
            }
    
    def _generate_summary(self, frame_analysis: List[Dict]) -> str:
        """Generate overall summary from frame analysis"""
        if not frame_analysis:
            return "No visual analysis available."
        
        # Extract key information
        descriptions = [f["description"] for f in frame_analysis if f.get("description")]
        
        if not descriptions:
            return "Video processed but no descriptions generated."
        
        # Create summary
        summary = f"Video contains {len(descriptions)} analyzed segments:\n\n"
        for i, desc in enumerate(descriptions[:5], 1):  # Show up to 5 descriptions
            summary += f"{i}. {desc[:200]}...\n" if len(desc) > 200 else f"{i}. {desc}\n"
        
        if len(descriptions) > 5:
            summary += f"\n...and {len(descriptions) - 5} more segments."
        
        return summary
    
    async def _detect_objects(self, model: Any, frames: List[Dict]) -> List[Dict]:
        """Detect objects in frames using YOLO"""
        
        loop = asyncio.get_event_loop()
        
        def _detect():
            # Placeholder - will be replaced with actual YOLO inference
            return [
                {"label": "person", "confidence": 0.95, "frame": 0, "timestamp": 0.0},
                {"label": "laptop", "confidence": 0.87, "frame": 5, "timestamp": 5.0},
                {"label": "coffee cup", "confidence": 0.72, "frame": 10, "timestamp": 10.0}
            ]
        
        result = await loop.run_in_executor(None, _detect)
        return result
    
    async def _describe_scenes(
        self,
        model: Any,
        frames: List[Dict],
        query: str
    ) -> List[Dict]:
        """Generate scene descriptions using CLIP"""
        
        loop = asyncio.get_event_loop()
        
        def _describe():
            # Placeholder - will be replaced with actual CLIP inference
            return [
                {
                    "timestamp": 0.0,
                    "description": "Person sitting at desk with laptop"
                },
                {
                    "timestamp": 30.0,
                    "description": "Close-up of screen showing presentation"
                }
            ]
        
        result = await loop.run_in_executor(None, _describe)
        return result
    
    async def _extract_text(self, model: Any, frames: List[Dict]) -> List[Dict]:
        """Extract text from frames using OCR"""
        
        loop = asyncio.get_event_loop()
        
        def _ocr():
            # Placeholder - will be replaced with actual OCR
            return [
                {
                    "text": "Q3 Revenue Report",
                    "confidence": 0.92,
                    "timestamp": 15.0,
                    "frame": 30
                },
                {
                    "text": "Growth: +25%",
                    "confidence": 0.88,
                    "timestamp": 25.0,
                    "frame": 50
                }
            ]
        
        result = await loop.run_in_executor(None, _ocr)
        return result
    
    async def _detect_graphs(self, frames: List[Dict]) -> List[Dict]:
        """Detect and classify graphs/charts"""
        
        loop = asyncio.get_event_loop()
        
        def _detect_graphs():
            # Placeholder - will use image classification to detect graphs
            return [
                {
                    "type": "line_chart",
                    "description": "Revenue growth over time",
                    "timestamp": 20.0,
                    "confidence": 0.85
                },
                {
                    "type": "bar_chart",
                    "description": "Quarterly comparison",
                    "timestamp": 45.0,
                    "confidence": 0.79
                }
            ]
        
        result = await loop.run_in_executor(None, _detect_graphs)
        return result
    
    def _get_video_path(self, video_id: str) -> Path:
        """Get the path to the uploaded video"""
        upload_dir = Path("uploads")
        for file in upload_dir.glob(f"{video_id}_*"):
            return file
        raise FileNotFoundError(f"Video not found: {video_id}")
    
    async def get_capabilities(self) -> Dict[str, Any]:
        """Return server capabilities (MCP protocol)"""
        return {
            "name": "vision_server",
            "version": "1.0.0",
            "capabilities": {
                "analyze_video": {
                    "description": "Detect objects and describe scenes",
                    "parameters": ["video_id", "query"],
                    "returns": ["objects", "scenes"]
                },
                "extract_text_and_graphs": {
                    "description": "Extract text and detect graphs/charts",
                    "parameters": ["video_id"],
                    "returns": ["text_detected", "graphs_found"]
                }
            },
            "models": {
                "yolo": "YOLOv8n (OpenVINO)",
                "clip": "CLIP-ViT-B/32 (OpenVINO)",
                "ocr": "PaddleOCR"
            }
        }
