"""
HTTP REST API Wrapper for Browser Clients
Works alongside gRPC server to allow browser/Tauri communication
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import uvicorn
from pathlib import Path
import uuid
from loguru import logger

from agents.orchestrator import AgentOrchestrator
from utils.video_processor import VideoProcessor
from utils.chat_history import ChatHistoryManager
from utils.video_context import video_context_manager


# Pydantic models for request/response
class ChatRequest(BaseModel):
    message: str
    video_id: str
    session_id: str
    context: Optional[Dict[str, str]] = {}


class ChatResponse(BaseModel):
    response: str
    message_id: str
    type: str
    attachments: List[Dict] = []
    timestamp: int


class UploadResponse(BaseModel):
    success: bool
    video_id: str
    message: str
    metadata: Optional[Dict] = None


# Create FastAPI app
app = FastAPI(title="Video AI Analyzer HTTP API")

# Add CORS middleware to allow browser requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "tauri://localhost", "http://tauri.localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
orchestrator = AgentOrchestrator()
video_processor = VideoProcessor()
chat_manager = ChatHistoryManager()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "online", "service": "Video AI Analyzer HTTP API"}


@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "http_api": "running",
            "orchestrator": "ready",
            "ollama": "connected"  # TODO: Actually check Ollama
        }
    }


@app.post("/api/upload", response_model=UploadResponse)
async def upload_video(file: UploadFile = File(...)):
    """Upload a video file and automatically start processing"""
    try:
        video_id = str(uuid.uuid4())
        
        # Save uploaded file
        upload_path = Path("uploads") / f"{video_id}_{file.filename}"
        
        with open(upload_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        logger.info(f"Video uploaded: {upload_path} ({len(content)} bytes)")
        
        # Extract metadata
        metadata = await video_processor.extract_metadata(upload_path)
        
        # Start automatic background processing
        # This will extract frames and prepare for AI analysis
        import asyncio
        asyncio.create_task(_process_video_background(video_id, upload_path))
        
        return UploadResponse(
            success=True,
            video_id=video_id,
            message="Video uploaded successfully and processing started",
            metadata=metadata
        )
        
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _process_video_background(video_id: str, video_path: Path):
    """
    Background task to process video automatically
    This extracts frames and prepares data for AI queries
    """
    try:
        logger.info(f"Starting background processing for video {video_id}")
        
        # Extract frames at 1 FPS for analysis
        frames = await video_processor.extract_frames(video_path, fps=1.0)
        
        # Store video context
        video_context_manager.store_context(video_id, {
            'video_path': str(video_path),
            'frame_count': len(frames),
            'processed': True,
            'frames_extracted': True
        })
        
        logger.info(f"Extracted {len(frames)} frames for video {video_id}")
        logger.info(f"Video {video_id} ready for AI analysis")
        
    except Exception as e:
        logger.error(f"Background processing error for {video_id}: {e}")


@app.post("/api/chat", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """Send a chat message and get AI response"""
    try:
        logger.info(f"Received chat message: {request.message[:100]}...")
        
        # Save user message
        message_id = str(uuid.uuid4())
        await chat_manager.save_message(
            session_id=request.session_id,
            role="user",
            content=request.message,
            message_id=message_id
        )
        
        # Process through orchestrator
        response = await orchestrator.process_query(
            query=request.message,
            video_id=request.video_id,
            context=request.context
        )
        
        # Save assistant response
        await chat_manager.save_message(
            session_id=request.session_id,
            role="assistant",
            content=response["content"],
            message_id=response["message_id"],
            attachments=response.get("attachments", [])
        )
        
        return ChatResponse(
            response=response["content"],
            message_id=response["message_id"],
            type=response.get("type", "TEXT"),
            attachments=response.get("attachments", []),
            timestamp=response.get("timestamp", 0)
        )
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history/{session_id}")
async def get_chat_history(session_id: str, limit: int = 50):
    """Get chat history for a session"""
    try:
        messages = await chat_manager.get_history(
            session_id=session_id,
            limit=limit
        )
        
        return {
            "messages": messages,
            "has_more": len(messages) == limit
        }
        
    except Exception as e:
        logger.error(f"History error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate-document")
async def generate_document(
    video_id: str,
    doc_type: str,
    session_id: str,
    include_sections: List[str] = [],
    options: Dict[str, str] = {}
):
    """Generate a PDF or PowerPoint document"""
    try:
        result = await orchestrator.generate_document(
            video_id=video_id,
            doc_type=doc_type,
            session_id=session_id,
            include_sections=include_sections,
            options=options
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Document generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def start_http_server(port: int = 8000):
    """Start the HTTP API server"""
    logger.info(f"Starting HTTP API server on port {port}...")
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")


if __name__ == "__main__":
    start_http_server()
