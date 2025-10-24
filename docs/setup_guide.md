# Setup Guide - Video AI Analyzer

## Prerequisites

### Required Software
- **Python 3.10 or higher** - [Download](https://www.python.org/downloads/)
- **Node.js 18 or higher** - [Download](https://nodejs.org/)
- **Rust** (for Tauri) - [Install](https://www.rust-lang.org/tools/install)
- **FFmpeg** - [Download](https://ffmpeg.org/download.html)
- **Git** - [Download](https://git-scm.com/downloads)

### System Requirements
- **OS**: Windows 10/11, macOS, or Linux
- **RAM**: 8GB minimum (16GB recommended)
- **Storage**: 10GB free space (for models and data)
- **CPU**: Intel Core i5 or equivalent (Intel CPU recommended for optimal OpenVINO performance)

---

## Installation Steps

### 1. Clone or Extract the Project

```powershell
cd "c:\Users\mohdyus2\OneDrive - Intel Corporation\Desktop\Video_AI_Locally"
```

### 2. Backend Setup

#### Step 2.1: Create Python Virtual Environment

```powershell
cd backend
python -m venv venv
```

#### Step 2.2: Activate Virtual Environment

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# If you get an execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Step 2.3: Install Python Dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- OpenVINO toolkit
- gRPC libraries
- AI/ML libraries (PyTorch, Transformers, etc.)
- Video processing tools (OpenCV, MoviePy)
- OCR libraries (EasyOCR, PaddleOCR)
- Document generation (ReportLab, python-pptx)

**Note**: Installation may take 15-30 minutes depending on your internet speed.

#### Step 2.4: Install FFmpeg

##### Windows:
1. Download FFmpeg from https://ffmpeg.org/download.html
2. Extract to `C:\ffmpeg`
3. Add to PATH:
   ```powershell
   $env:Path += ";C:\ffmpeg\bin"
   # Make it permanent:
   [System.Environment]::SetEnvironmentVariable("Path", $env:Path, [System.EnvironmentVariableTarget]::User)
   ```

##### macOS:
```bash
brew install ffmpeg
```

##### Linux:
```bash
sudo apt-get install ffmpeg
```

#### Step 2.5: Generate gRPC Code

```powershell
cd backend
python -m grpc_tools.protoc -I./grpc_server/protos --python_out=./grpc_server/generated --pyi_out=./grpc_server/generated --grpc_python_out=./grpc_server/generated ./grpc_server/protos/video_service.proto
```

#### Step 2.6: Download AI Models (First Run)

The models will be downloaded automatically on first use. To pre-download them:

```powershell
python -c "from models.model_manager import ModelManager; import asyncio; asyncio.run(ModelManager().get_model('whisper'))"
```

---

### 3. Frontend Setup

#### Step 3.1: Navigate to Frontend Directory

```powershell
cd ..\frontend
```

#### Step 3.2: Install Node Dependencies

```powershell
npm install
```

This will install:
- React and TypeScript
- Tauri framework
- gRPC client libraries
- UI dependencies

#### Step 3.3: Install Rust (for Tauri)

If you haven't installed Rust yet:

```powershell
# Download and run rustup-init.exe from https://rustup.rs/
# Or use:
winget install --id=Rustlang.Rustup -e
```

After installation, restart your terminal and verify:

```powershell
rustc --version
cargo --version
```

#### Step 3.4: Install Tauri CLI

```powershell
npm install --save-dev @tauri-apps/cli
```

---

## Running the Application

### Option 1: Development Mode (Recommended for Testing)

#### Terminal 1 - Start Backend

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python main.py
```

You should see:
```
Starting Video AI Analyzer Backend
gRPC server starting on port 50051...
Backend is ready and listening for requests
```

#### Terminal 2 - Start Frontend

```powershell
cd frontend
npm run tauri:dev
```

The Tauri desktop application will launch automatically.

### Option 2: Production Build

#### Build Backend Executable

```powershell
cd backend
pip install pyinstaller
pyinstaller --onefile --add-data "models;models" --hidden-import=grpc --hidden-import=openvino main.py
```

The executable will be in `backend/dist/main.exe`

#### Build Frontend Desktop App

```powershell
cd frontend
npm run tauri:build
```

The installer will be in `frontend/src-tauri/target/release/bundle/`

---

## Verification & Testing

### 1. Verify Backend is Running

Open a new terminal:

```powershell
# Check if gRPC server is listening
netstat -an | findstr "50051"
```

You should see:
```
TCP    0.0.0.0:50051          0.0.0.0:0              LISTENING
```

### 2. Test with Sample Video

1. Launch the application
2. Click "Select Video File"
3. Choose a short MP4 file (< 1 minute recommended)
4. Wait for upload to complete
5. Try these queries:
   - "Transcribe this video"
   - "What objects are in the video?"
   - "Create a PDF summary"

### 3. Check Logs

Backend logs are stored in:
```
backend/logs/backend_YYYY-MM-DD.log
```

---

## Troubleshooting

### Backend Issues

#### "Import Error: No module named 'loguru'"
```powershell
pip install loguru
```

#### "FFmpeg not found"
```powershell
# Verify FFmpeg installation
ffmpeg -version

# If not found, reinstall and add to PATH
```

#### "OpenVINO Runtime Error"
```powershell
# Reinstall OpenVINO
pip uninstall openvino openvino-dev
pip install openvino==2024.0.0 openvino-dev==2024.0.0
```

#### "Port 50051 already in use"
```powershell
# Find and kill the process
netstat -ano | findstr "50051"
taskkill /PID <PID> /F
```

### Frontend Issues

#### "npm install" fails
```powershell
# Clear npm cache
npm cache clean --force
# Delete node_modules and package-lock.json
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
# Reinstall
npm install
```

#### "Rust compiler not found"
```powershell
# Install Rust
winget install --id=Rustlang.Rustup -e
# Restart terminal
rustc --version
```

#### "Tauri build fails"
```powershell
# Update Rust
rustup update
# Clean build
cd src-tauri
cargo clean
cd ..
npm run tauri:build
```

### Model Download Issues

#### "Model download fails"
```powershell
# Check internet connection
# Try manual download of specific model
python
>>> from optimum.intel import OVModelForSpeechSeq2Seq
>>> model = OVModelForSpeechSeq2Seq.from_pretrained("openai/whisper-base", export=True)
>>> model.save_pretrained("models/whisper_openvino")
```

---

## Configuration

### Backend Configuration

Edit `backend/.env` (create if doesn't exist):

```env
# Server settings
GRPC_PORT=50051
LOG_LEVEL=INFO

# Model settings
WHISPER_MODEL=whisper-base
YOLO_MODEL=yolov8n
LLM_MODEL=phi-3-mini

# Performance
MAX_WORKERS=10
ENABLE_GPU=false
```

### Frontend Configuration

Edit `frontend/.env` (create if doesn't exist):

```env
VITE_GRPC_SERVER=localhost:50051
VITE_MAX_VIDEO_SIZE=104857600
VITE_SUPPORTED_FORMATS=mp4,avi,mov,mkv
```

---

## Performance Optimization

### For Intel CPUs (Optimal OpenVINO Performance)

```python
# In backend/models/openvino_utils.py
from openvino.runtime import Core

core = Core()
# Use CPU with specific threads
compiled_model = core.compile_model(model, "CPU", config={"CPU_THREADS_NUM": "8"})
```

### For GPU Acceleration (If Available)

```python
# Check available devices
devices = core.available_devices
print(f"Available devices: {devices}")

# Compile for GPU
compiled_model = core.compile_model(model, "GPU")
```

### Memory Optimization

```python
# Limit concurrent model loading
MAX_CACHED_MODELS = 2

# Unload models when not in use
model_manager.unload_model("whisper")
```

---

## Next Steps

1. **Test Basic Functionality**: Upload a sample video and test transcription
2. **Explore Features**: Try all query types (object detection, OCR, document generation)
3. **Review Logs**: Check `backend/logs/` for any errors or warnings
4. **Customize Models**: Replace with larger/smaller models based on your hardware
5. **Extend Functionality**: Add new MCP servers or capabilities

---

## Getting Help

- **Check Logs**: `backend/logs/backend_*.log`
- **GitHub Issues**: (Add your repository URL)
- **Documentation**: See `docs/` folder for detailed guides

---

## Model Information

### Default Models (Downloaded on First Use)

| Model | Size | Purpose | Performance |
|-------|------|---------|-------------|
| Whisper-base | ~140MB | Transcription | 2-3x real-time |
| YOLOv8n | ~6MB | Object Detection | ~30 FPS |
| CLIP-ViT-B/32 | ~350MB | Scene Understanding | ~10 FPS |
| PaddleOCR | ~12MB | Text Extraction | ~5 FPS |
| Phi-3-mini (INT8) | ~2GB | Text Generation | ~10 tokens/sec |

**Total Storage**: ~3-4GB for all models

---

## Security Notes

- All processing is 100% local
- No data is sent to external servers
- Chat history is stored locally in IndexedDB
- Video files are stored in `backend/uploads/`
- Generated documents are in `backend/outputs/`

---

**Setup Complete! 🎉**

You're ready to start analyzing videos with AI!
