# Manual Setup Guide

If the automated setup script has issues (network timeouts, permissions, etc.), follow these manual steps:

## Prerequisites Check

```powershell
# Check Python (should be 3.10+)
python --version

# Check Node.js (should be 14+)
node --version

# Check npm
npm --version
```

## Backend Setup

### Step 1: Create Virtual Environment

```powershell
cd backend
python -m venv venv
```

### Step 2: Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error, run this first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### Step 4: Install Dependencies (with timeout handling)

**Option A: Install with longer timeout**
```powershell
pip install --default-timeout=100 -r requirements.txt
```

**Option B: Install critical packages first**
```powershell
# Install in batches to handle network issues better
pip install --default-timeout=100 grpcio grpcio-tools protobuf
pip install --default-timeout=100 loguru aiofiles python-multipart
pip install --default-timeout=100 numpy opencv-python pillow
pip install --default-timeout=100 openvino openvino-dev
pip install --default-timeout=100 ffmpeg-python pydub
pip install --default-timeout=100 reportlab python-pptx
pip install --default-timeout=100 transformers torch
pip install --default-timeout=100 paddlepaddle paddleocr
```

**Option C: Install with proxy (if on corporate network)**
```powershell
# Ask your IT for the proxy address
pip install --proxy=http://proxy.company.com:port -r requirements.txt
```

### Step 5: Create Required Directories

```powershell
New-Item -ItemType Directory -Force -Path logs, models, uploads, outputs, temp, chat_history, grpc_server\generated
```

### Step 6: Generate gRPC Code

```powershell
python -m grpc_tools.protoc -I.\grpc_server\protos --python_out=.\grpc_server\generated --pyi_out=.\grpc_server\generated --grpc_python_out=.\grpc_server\generated .\grpc_server\protos\video_service.proto
```

### Step 7: Test Backend

```powershell
python main.py
```

You should see:
```
2024-XX-XX XX:XX:XX.XXX | INFO     | Starting Video AI Analyzer Backend...
2024-XX-XX XX:XX:XX.XXX | INFO     | gRPC server listening on port 50051
```

Press `Ctrl+C` to stop.

## Frontend Setup

### Step 1: Navigate to Frontend

```powershell
cd ..\frontend
```

### Step 2: Install Node Dependencies

**Option A: Standard install**
```powershell
npm install
```

**Option B: With longer timeout**
```powershell
npm install --timeout=120000
```

**Option C: With proxy**
```powershell
npm config set proxy http://proxy.company.com:port
npm config set https-proxy http://proxy.company.com:port
npm install
```

### Step 3: Verify Installation

```powershell
npm list --depth=0
```

## Running the Application

### Terminal 1 - Backend

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python main.py
```

Keep this running.

### Terminal 2 - Frontend

```powershell
cd frontend
npm run dev
```

Or for full Tauri desktop app (requires Rust):
```powershell
npm run tauri:dev
```

## Troubleshooting

### Network Timeout Issues

1. **Use a proxy**: Configure pip and npm to use your corporate proxy
2. **Increase timeouts**: Add `--default-timeout=100` to pip commands
3. **Use cache**: If some packages installed, they're cached and won't re-download
4. **Install offline**: Download wheels manually from https://pypi.org and install with `pip install package.whl`

### Python Import Errors

```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Check what's installed
pip list

# Reinstall missing package
pip install package-name
```

### gRPC Generation Fails

```powershell
# Install grpcio-tools separately
pip install grpcio-tools

# Try generation again
python -m grpc_tools.protoc -I.\grpc_server\protos --python_out=.\grpc_server\generated --grpc_python_out=.\grpc_server\generated .\grpc_server\protos\video_service.proto
```

### Frontend Won't Start

```powershell
# Clear npm cache
npm cache clean --force

# Remove node_modules and reinstall
Remove-Item -Recurse -Force node_modules
npm install
```

### Tauri Build Errors

Tauri requires Rust. Install from: https://www.rust-lang.org/tools/install

For now, you can skip Tauri and run just the React frontend:
```powershell
npm run dev
```

Then access at http://localhost:5173

## What's Working vs. Placeholder

Currently implemented as placeholders (will be replaced with actual models):
- Whisper transcription
- YOLO object detection
- CLIP scene understanding
- OCR text extraction
- Phi-3 text generation

The infrastructure is complete:
- ✅ gRPC server
- ✅ MCP server architecture
- ✅ Multi-agent orchestration
- ✅ Video/audio processing utilities
- ✅ React frontend with chat interface
- ✅ Session management
- ✅ Document generation (PDF/PPTX)

## Next Steps After Setup

1. **Test the pipeline**: Upload a video and ask questions
2. **Integrate real models**: Replace placeholders in `backend/models/model_manager.py`
3. **Add error handling**: Improve user feedback for failures
4. **Optimize performance**: Add caching, batch processing
5. **Deploy**: Package for distribution

## Getting Help

Check these docs:
- `README.md` - Project overview
- `ARCHITECTURE.md` - System design
- `docs/setup_guide.md` - Detailed setup
- `docs/examples.md` - Usage examples
- `PROJECT_STATUS.md` - Implementation status

Happy coding! 🎬✨
