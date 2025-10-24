"""
gRPC Server Implementation
Handles all client requests and routes to appropriate agents
"""

import grpc
from concurrent import futures
import asyncio
from pathlib import Path
from loguru import logger
import uuid
import time

# Import generated proto files
from grpc_server.generated import video_service_pb2
from grpc_server.generated import video_service_pb2_grpc

from agents.orchestrator import AgentOrchestrator
from utils.video_processor import VideoProcessor
from utils.chat_history import ChatHistoryManager


class VideoAnalyzerServicer(video_service_pb2_grpc.VideoAnalyzerServicer):
    """Implements the VideoAnalyzer gRPC service"""
    
    def __init__(self):
        self.orchestrator = AgentOrchestrator()
        self.video_processor = VideoProcessor()
        self.chat_manager = ChatHistoryManager()
        self.active_tasks = {}
        logger.info("VideoAnalyzerServicer initialized")
    
    async def UploadVideo(self, request_iterator, context):
        """Handle video upload in chunks"""
        try:
            video_id = str(uuid.uuid4())
            chunks = []
            filename = None
            total_size = 0
            
            logger.info(f"Starting video upload, ID: {video_id}")
            
            async for chunk in request_iterator:
                chunks.append(chunk.content)
                if chunk.filename:
                    filename = chunk.filename
                total_size += len(chunk.content)
                
                # Update progress
                self._update_task_status(
                    video_id,
                    "uploading",
                    int((chunk.chunk_number / (total_size / len(chunk.content))) * 30)
                )
            
            # Save video file
            upload_path = Path("uploads") / f"{video_id}_{filename}"
            with open(upload_path, "wb") as f:
                for chunk in chunks:
                    f.write(chunk)
            
            logger.info(f"Video saved: {upload_path} ({total_size} bytes)")
            
            # Extract metadata
            metadata = await self.video_processor.extract_metadata(upload_path)
            
            # Return proper protobuf response
            return video_service_pb2.UploadResponse(
                success=True,
                video_id=video_id,
                message="Video uploaded successfully",
                metadata=video_service_pb2.VideoMetadata(
                    filename=metadata.get("filename", filename),
                    duration_seconds=metadata.get("duration", 0),
                    width=metadata.get("width", 0),
                    height=metadata.get("height", 0),
                    fps=metadata.get("fps", 0.0),
                    format=metadata.get("format", "")
                )
            )
            
        except Exception as e:
            logger.error(f"Error uploading video: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return video_service_pb2.UploadResponse(
                success=False, 
                message=str(e)
            )
    
    async def SendMessage(self, request, context):
        """Process user chat messages"""
        try:
            logger.info(f"Received message: {request.message[:100]}...")
            
            # Generate message ID
            message_id = str(uuid.uuid4())
            
            # Save user message to history
            await self.chat_manager.save_message(
                session_id=request.session_id,
                role="user",
                content=request.message,
                message_id=message_id
            )
            
            # Process through orchestrator
            response = await self.orchestrator.process_query(
                query=request.message,
                video_id=request.video_id,
                context=dict(request.context) if request.context else {}
            )
            
            # Save assistant response
            await self.chat_manager.save_message(
                session_id=request.session_id,
                role="assistant",
                content=response["content"],
                message_id=response["message_id"],
                attachments=response.get("attachments", [])
            )
            
            # Convert attachments to protobuf format
            pb_attachments = []
            for attachment in response.get("attachments", []):
                pb_attachments.append(video_service_pb2.Attachment(
                    type=attachment.get("type", ""),
                    url=attachment.get("url", ""),
                    title=attachment.get("title", "")
                ))
            
            # Map response type
            response_type_map = {
                "TEXT": video_service_pb2.TEXT,
                "TRANSCRIPTION": video_service_pb2.TRANSCRIPTION,
                "VISUAL_ANALYSIS": video_service_pb2.VISUAL_ANALYSIS,
                "DOCUMENT_GENERATED": video_service_pb2.DOCUMENT_GENERATED,
                "CLARIFICATION_NEEDED": video_service_pb2.CLARIFICATION_NEEDED,
                "ERROR": video_service_pb2.ERROR
            }
            
            pb_response_type = response_type_map.get(response.get("type", "TEXT"), video_service_pb2.TEXT)
            
            return video_service_pb2.ChatResponse(
                response=response["content"],
                message_id=response["message_id"],
                type=pb_response_type,
                attachments=pb_attachments,
                timestamp=response.get("timestamp", int(time.time()))
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return video_service_pb2.ChatResponse(
                response=f"Error: {str(e)}",
                message_id=str(uuid.uuid4()),
                type=video_service_pb2.ERROR,
                timestamp=int(time.time())
            )
    
    async def GetChatHistory(self, request, context):
        """Retrieve chat history"""
        try:
            messages = await self.chat_manager.get_history(
                session_id=request.session_id,
                limit=request.limit or 50,
                before_timestamp=request.before_timestamp
            )
            
            return {
                "messages": messages,
                "has_more": len(messages) == request.limit
            }
            
        except Exception as e:
            logger.error(f"Error retrieving history: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return {"messages": [], "has_more": False}
    
    async def GenerateDocument(self, request, context):
        """Generate PDF or PowerPoint document"""
        try:
            logger.info(f"Generating {request.doc_type} document for video {request.video_id}")
            
            # Get document generation agent
            doc_response = await self.orchestrator.generate_document(
                video_id=request.video_id,
                doc_type=request.doc_type,
                session_id=request.session_id,
                include_sections=list(request.include_sections),
                options=dict(request.options) if request.options else {}
            )
            
            return doc_response
            
        except Exception as e:
            logger.error(f"Error generating document: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return {
                "success": False,
                "message": str(e)
            }
    
    async def StreamStatus(self, request, context):
        """Stream processing status updates"""
        try:
            task_id = request.task_id
            
            while task_id in self.active_tasks:
                status = self.active_tasks[task_id]
                
                yield {
                    "task_id": task_id,
                    "status": status["status"],
                    "progress": status["progress"],
                    "current_step": status["step"],
                    "message": status.get("message", "")
                }
                
                if status["status"] in ["completed", "failed"]:
                    break
                
                await asyncio.sleep(0.5)
                
        except Exception as e:
            logger.error(f"Error streaming status: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
    
    def _update_task_status(self, task_id, status, progress, step="", message=""):
        """Update task status for streaming"""
        self.active_tasks[task_id] = {
            "status": status,
            "progress": progress,
            "step": step,
            "message": message,
            "updated_at": time.time()
        }


async def serve():
    """Start the gRPC server"""
    server = grpc.aio.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Add servicer
    video_service_pb2_grpc.add_VideoAnalyzerServicer_to_server(
        VideoAnalyzerServicer(), server
    )
    
    server.add_insecure_port('[::]:50051')
    
    logger.info("gRPC server starting on port 50051...")
    await server.start()
    
    logger.info("gRPC server is running")
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
