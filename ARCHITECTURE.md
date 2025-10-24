# Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    DESKTOP APPLICATION                       │
│  ┌────────────────────────────────────────────────────┐     │
│  │          Frontend (React + Tauri)                  │     │
│  │  - Chat UI Interface                               │     │
│  │  - File Upload Component                           │     │
│  │  - Local Storage (Chat History)                    │     │
│  └──────────────────┬─────────────────────────────────┘     │
│                     │ gRPC                                   │
│  ┌──────────────────▼─────────────────────────────────┐     │
│  │          Backend (Python)                          │     │
│  │  ┌──────────────────────────────────────────────┐  │     │
│  │  │     Agentic Orchestrator                     │  │     │
│  │  │  - Query Router                              │  │     │
│  │  │  - Agent Coordination                        │  │     │
│  │  └────┬──────────────┬──────────────┬───────────┘  │     │
│  │       │              │              │              │     │
│  │  ┌────▼────┐   ┌─────▼─────┐  ┌────▼─────┐       │     │
│  │  │Transcript│   │  Vision   │  │Generation│       │     │
│  │  │   MCP   │   │    MCP    │  │   MCP    │       │     │
│  │  │  Server │   │  Server   │  │  Server  │       │     │
│  │  └────┬────┘   └─────┬─────┘  └────┬─────┘       │     │
│  │       │              │              │              │     │
│  │  ┌────▼──────────────▼──────────────▼─────┐       │     │
│  │  │     Local AI Models (OpenVINO)         │       │     │
│  │  │  - Whisper (Speech-to-text)            │       │     │
│  │  │  - CLIP/YOLO (Object Detection)        │       │     │
│  │  │  - OCR (Text Extraction)               │       │     │
│  │  │  - LLM (Content Generation)            │       │     │
│  │  └────────────────────────────────────────┘       │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend Layer
- **Technology**: React + TypeScript + Tauri
- **Responsibilities**:
  - User interface for chat interaction
  - Video file selection and upload
  - Display of results (transcriptions, analysis, documents)
  - Persistent chat history storage (IndexedDB)
  - gRPC client for backend communication

### Backend Layer
- **Technology**: Python + gRPC
- **Responsibilities**:
  - Request routing and orchestration
  - Multi-agent coordination
  - Model management and inference
  - File processing and storage

### MCP Servers
Each MCP server follows the Model Context Protocol specification and operates independently:

1. **Transcription Server**
   - Audio extraction from video
   - Speech-to-text using Whisper (OpenVINO)
   - Timestamp generation

2. **Vision Server**
   - Frame extraction
   - Object detection (YOLO)
   - Scene understanding (CLIP)
   - OCR for text/graph extraction

3. **Generation Server**
   - PDF report generation (ReportLab)
   - PowerPoint creation (python-pptx)
   - Content summarization

### AI Models
All models run locally with OpenVINO optimization:
- **Whisper-base**: Audio transcription
- **YOLOv8n**: Object detection
- **CLIP-ViT-B/32**: Image understanding
- **PaddleOCR**: Text extraction
- **Phi-3-mini**: Content generation (INT8 quantized)

## Data Flow

### Video Upload Flow
```
User selects video → Frontend validates → 
Upload via gRPC → Backend stores → 
Extract metadata → Return confirmation
```

### Query Processing Flow
```
User sends query → Frontend → gRPC → 
Orchestrator analyzes intent → 
Route to appropriate MCP server(s) → 
Execute AI inference → 
Aggregate results → 
Return to frontend → Display to user
```

### Document Generation Flow
```
User requests document → Orchestrator gathers context → 
Generation MCP collects data from other agents → 
LLM structures content → 
Create PDF/PPT → 
Save locally → Return file path
```

## Design Decisions

### Why MCP?
- **Modularity**: Each capability is an independent server
- **Scalability**: Easy to add new agents
- **Testability**: Servers can be tested in isolation
- **Protocol Standard**: Follows industry protocol

### Why gRPC?
- **Performance**: Binary protocol, faster than REST
- **Streaming**: Supports bidirectional streaming for large files
- **Type Safety**: Proto definitions ensure consistency
- **Cross-platform**: Works across languages

### Why OpenVINO?
- **Performance**: Optimized for Intel hardware
- **Compatibility**: Supports CPU, GPU, and NPU
- **Quantization**: Reduces model size and inference time
- **Broad Support**: Works with most model architectures

### Why Tauri?
- **Lightweight**: Smaller than Electron
- **Performance**: Native system integration
- **Security**: Sandboxed environment
- **Cross-platform**: Build for Windows, Mac, Linux

## Security Considerations

1. **No External Network**: All processing is local
2. **File Validation**: Strict video file format checking
3. **Sandboxing**: Tauri provides secure file system access
4. **Input Sanitization**: Prevent injection attacks in queries

## Performance Targets

- **Video Processing**: < 2 minutes for 1-minute video
- **Transcription**: ~2-3x real-time (Whisper-base)
- **Object Detection**: ~5-10 FPS
- **Document Generation**: < 30 seconds
- **UI Responsiveness**: < 100ms for user interactions

## Scalability

### Current Scope
- Single video processing
- Sequential agent execution
- CPU/GPU inference

### Future Enhancements
- Batch video processing
- Parallel agent execution
- Distributed inference
- Cloud sync (optional)
