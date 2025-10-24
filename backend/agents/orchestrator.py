"""
Agent Orchestrator
Coordinates multiple MCP servers and routes queries intelligently
"""

import asyncio
from typing import Dict, List, Any, Optional
from loguru import logger
import uuid
import time

from agents.router import QueryRouter
from mcp_servers.transcription_server.server import TranscriptionMCPServer
from mcp_servers.vision_server.server import VisionMCPServer
from mcp_servers.generation_server.server import GenerationMCPServer
from utils.video_context import video_context_manager


class AgentOrchestrator:
    """
    Main orchestrator that coordinates all MCP servers
    Implements multi-agent workflow and human-in-the-loop
    """
    
    def __init__(self):
        self.router = QueryRouter()
        
        # Initialize MCP servers
        self.transcription_server = TranscriptionMCPServer()
        self.vision_server = VisionMCPServer()
        self.generation_server = GenerationMCPServer()
        
        # Context storage for multi-turn conversations
        self.conversation_context: Dict[str, Dict] = {}
        
        logger.info("AgentOrchestrator initialized with all MCP servers")
    
    async def process_query(
        self,
        query: str,
        video_id: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Main entry point for processing user queries
        
        Args:
            query: User's natural language query
            video_id: ID of the video to analyze
            context: Additional context from previous interactions
            
        Returns:
            Response dictionary with content and metadata
        """
        try:
            logger.info(f"Processing query: {query[:100]}...")
            
            # Check if video context exists
            if video_id:
                video_context = video_context_manager.get_context(video_id)
                if not video_context:
                    return {
                        "message_id": str(uuid.uuid4()),
                        "content": "⚠️ Video is still being processed. Please wait a moment and try again.",
                        "type": "TEXT",
                        "timestamp": int(time.time())
                    }
                
                # Check if video has been processed
                if not video_context.get('processed'):
                    return {
                        "message_id": str(uuid.uuid4()),
                        "content": "⏳ Your video is currently being processed. This may take a few moments. Please try your query again shortly.",
                        "type": "TEXT",
                        "timestamp": int(time.time())
                    }
            
            # Step 1: Route query to determine intent
            routing_result = await self.router.route_query(query, context)
            
            logger.info(f"Routing result: {routing_result['intents']}, confidence: {routing_result['confidence']}")
            
            # Step 2: Enrich context with video information if available
            enriched_context = context or {}
            if video_id:
                video_context = video_context_manager.get_context(video_id)
                if video_context:
                    enriched_context['video_id'] = video_id
                    enriched_context['video_path'] = video_context.get('video_path')
                    enriched_context['frame_count'] = video_context.get('frame_count', 0)
                    enriched_context['has_transcription'] = 'transcription' in video_context
                    enriched_context['has_visual_analysis'] = 'visual_analysis' in video_context
                    enriched_context['has_ocr'] = 'ocr_results' in video_context
                    logger.info(f"Enriched context with video data: {enriched_context}")
            
            # Step 3: Skip clarification if we have video context - just proceed with analysis
            if video_id and routing_result.get('needs_clarification'):
                # Override clarification request - we have enough context from the video
                logger.info("Skipping clarification - using video context instead")
                routing_result['needs_clarification'] = False
                
                # If no clear intent, default to visual analysis
                if not routing_result['intents'] or routing_result['intents'] == ['general']:
                    routing_result['intents'] = ['vision']
            
            # Step 4: Check if clarification is truly needed
            if routing_result['needs_clarification']:
                return self._create_clarification_response(routing_result)
            
            # Step 5: Execute based on intents
            response = await self._execute_intents(
                intents=routing_result['intents'],
                query=query,
                video_id=video_id,
                context=enriched_context
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error in orchestrator: {e}")
            return {
                "message_id": str(uuid.uuid4()),
                "content": f"I encountered an error processing your request: {str(e)}",
                "type": "ERROR",
                "timestamp": int(time.time())
            }
    
    async def _execute_intents(
        self,
        intents: List[str],
        query: str,
        video_id: Optional[str],
        context: Dict
    ) -> Dict[str, Any]:
        """Execute the identified intents by calling appropriate MCP servers"""
        
        results = {}
        response_parts = []
        attachments = []
        
        # Get video context if available
        video_context = None
        if video_id:
            video_context = video_context_manager.get_context(video_id)
        
        # Execute each intent
        if "transcription" in intents:
            logger.info("Executing transcription intent")
            
            # Check if transcription already exists in context
            if video_context and video_context.get('transcription'):
                transcription_result = video_context['transcription']
                logger.info("Using cached transcription")
            else:
                # Generate new transcription
                transcription_result = await self.transcription_server.transcribe(video_id)
                results["transcription"] = transcription_result
                
                # Store in context for future queries
                if video_id and transcription_result:
                    video_context_manager.store_transcription(video_id, transcription_result)
            
            response_parts.append(self._format_transcription(transcription_result))
        
        if "vision" in intents or "object_detection" in intents:
            logger.info("Executing vision analysis intent")
            
            # Check if visual analysis already exists
            if video_context and video_context.get('visual_analysis'):
                vision_result = video_context['visual_analysis']
                logger.info("Using cached visual analysis")
            else:
                # Generate new visual analysis using Ollama
                vision_result = await self.vision_server.analyze_video(video_id, query)
                results["vision"] = vision_result
                
                # Store in context
                if video_id and vision_result:
                    video_context_manager.store_visual_analysis(video_id, vision_result)
            
            response_parts.append(self._format_vision_analysis(vision_result))
        
        if "ocr" in intents or "graph_detection" in intents:
            logger.info("Executing OCR/graph detection intent")
            
            # Check if OCR results already exist
            if video_context and video_context.get('ocr_results'):
                ocr_result = video_context['ocr_results']
                logger.info("Using cached OCR results")
            else:
                # Generate new OCR analysis
                ocr_result = await self.vision_server.extract_text_and_graphs(video_id)
                results["ocr"] = ocr_result
                
                # Store in context
                if video_id and ocr_result:
                    video_context_manager.store_ocr_results(video_id, ocr_result)
            
            response_parts.append(self._format_ocr_results(ocr_result))
        
        if "document_generation" in intents:
            logger.info("Executing document generation intent")
            # Determine document type from query
            doc_type = self._determine_doc_type(query)
            doc_result = await self.generation_server.generate_document(
                video_id=video_id,
                doc_type=doc_type,
                content=results,
                query=query
            )
            results["document"] = doc_result
            response_parts.append(self._format_document_response(doc_result))
            
            if doc_result.get("file_path"):
                attachments.append({
                    "type": doc_type,
                    "url": doc_result["file_path"],
                    "title": doc_result.get("title", f"Generated {doc_type.upper()}")
                })
        
        if "summarization" in intents:
            logger.info("Executing summarization intent")
            summary_result = await self.generation_server.summarize(
                content=results,
                query=query
            )
            results["summary"] = summary_result
            response_parts.append(summary_result["summary"])
        
        # Combine all response parts
        final_response = "\n\n".join(response_parts)
        
        return {
            "message_id": str(uuid.uuid4()),
            "content": final_response,
            "type": self._determine_response_type(intents),
            "attachments": attachments,
            "timestamp": int(time.time()),
            "metadata": results
        }
    
    async def generate_document(
        self,
        video_id: str,
        doc_type: str,
        session_id: str,
        include_sections: List[str],
        options: Dict
    ) -> Dict[str, Any]:
        """Generate a document (PDF or PowerPoint)"""
        try:
            logger.info(f"Generating {doc_type} document")
            
            # Gather all necessary data
            content = {}
            
            if "transcription" in include_sections:
                content["transcription"] = await self.transcription_server.transcribe(video_id)
            
            if "vision_analysis" in include_sections:
                content["vision"] = await self.vision_server.analyze_video(video_id, "")
            
            if "ocr" in include_sections:
                content["ocr"] = await self.vision_server.extract_text_and_graphs(video_id)
            
            # Generate document
            result = await self.generation_server.generate_document(
                video_id=video_id,
                doc_type=doc_type,
                content=content,
                query="",
                options=options
            )
            
            return {
                "success": True,
                "file_path": result.get("file_path"),
                "download_url": result.get("file_path"),
                "message": f"{doc_type.upper()} generated successfully"
            }
            
        except Exception as e:
            logger.error(f"Error generating document: {e}")
            return {
                "success": False,
                "message": str(e)
            }
    
    def _create_clarification_response(self, routing_result: Dict) -> Dict[str, Any]:
        """Create a response requesting clarification from the user"""
        return {
            "message_id": str(uuid.uuid4()),
            "content": "I need some clarification to better help you.",
            "type": "CLARIFICATION_NEEDED",
            "clarification": {
                "question": routing_result["clarification_question"],
                "options": routing_result.get("clarification_options", []),
                "context": routing_result.get("context", "")
            },
            "timestamp": int(time.time())
        }
    
    def _determine_doc_type(self, query: str) -> str:
        """Determine document type from query"""
        query_lower = query.lower()
        if "powerpoint" in query_lower or "ppt" in query_lower or "presentation" in query_lower:
            return "pptx"
        return "pdf"
    
    def _determine_response_type(self, intents: List[str]) -> str:
        """Determine the primary response type"""
        if "document_generation" in intents:
            return "DOCUMENT_GENERATED"
        if "transcription" in intents:
            return "TRANSCRIPTION"
        if "vision" in intents or "object_detection" in intents:
            return "VISUAL_ANALYSIS"
        return "TEXT"
    
    def _format_transcription(self, result: Dict) -> str:
        """Format transcription results for display"""
        if not result.get("success"):
            return "⚠️ Transcription failed: " + result.get("error", "Unknown error")
        
        transcription = result.get("transcription", "")
        return f"📝 **Transcription:**\n\n{transcription}"
    
    def _format_vision_analysis(self, result: Dict) -> str:
        """Format vision analysis results"""
        if not result.get("success"):
            return "⚠️ Vision analysis failed: " + result.get("error", "Unknown error")
        
        analysis = result.get("analysis", [])
        summary = result.get("summary", "")
        
        response = "👁️ **Visual Analysis:**\n\n"
        
        if summary:
            response += f"{summary}\n\n"
        
        if analysis and len(analysis) > 0:
            response += "**Detailed Frame Analysis:**\n\n"
            for i, frame_info in enumerate(analysis[:3], 1):  # Show first 3 detailed
                timestamp = frame_info.get('timestamp', 0)
                description = frame_info.get('description', '')
                response += f"**Frame at {timestamp:.1f}s:**\n{description}\n\n"
            
            if len(analysis) > 3:
                response += f"_(Plus {len(analysis) - 3} more frames analyzed)_\n"
        
        return response
    
    def _format_ocr_results(self, result: Dict) -> str:
        """Format OCR results"""
        if not result.get("success"):
            return "⚠️ Text extraction failed: " + result.get("error", "Unknown error")
        
        text_items = result.get("text_detected", [])
        
        response = "📊 **Text Extraction:**\n\n"
        
        if text_items:
            response += f"**Found {len(text_items)} text segments:**\n\n"
            for i, item in enumerate(text_items[:5], 1):  # Show first 5
                timestamp = item.get('timestamp', 0)
                text = item.get('text', '')
                response += f"**At {timestamp:.1f}s:**\n{text}\n\n"
            
            if len(text_items) > 5:
                response += f"_(Plus {len(text_items) - 5} more text segments)_\n"
        else:
            response += "No text detected in the video frames.\n"
        
        return response
    
    def _format_document_response(self, result: Dict) -> str:
        """Format document generation response"""
        if not result.get("success"):
            return "⚠️ Document generation failed: " + result.get("error", "Unknown error")
        
        doc_type = result.get("doc_type", "document").upper()
        file_path = result.get("file_path", "")
        
        return f"✅ **{doc_type} Generated Successfully!**\n\nFile saved to: {file_path}"
