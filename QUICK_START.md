# Quick Start Guide - Video AI Analyzer

## Current Status

✅ **Backend:** Ready  
✅ **Frontend:** Ready (Tauri)  
✅ **Ollama:** Installed and Running  
⚠️ **Vision Models:** Need to install for video analysis

---

## Step 1: Install Required Ollama Models

Open **Command Prompt** (not PowerShell) and run:

```cmd
ollama pull llava
```

Wait for llava to download (this may take a few minutes), then:

```cmd
ollama pull llama3.2-vision
```

**Optional** (for better text responses):
```cmd
ollama pull gemma2
```

### Verify Installation

```cmd
ollama list
```

You should see:
- `llava`
- `llama3.2-vision`
- `gemma3:1b` (already installed)
- `gemma2` (if you installed it)

---

## Step 2: Start the Backend

**Option A: Using the startup script (Recommended)**

```powershell
cd C:\Video_AI_Locally
.\start.ps1
# Then select option [1] for Backend only
```

**Option B: Direct command**

```powershell
cd C:\Video_AI_Locally\backend
.\start_backend.ps1
```

**Option C: Manual command**

```powershell
cd C:\Video_AI_Locally\backend
C:/Video_AI_Locally/.venv/Scripts/python.exe main.py
```

You should see:
```
============================================================
Starting Video AI Analyzer Backend
============================================================
Initializing Model Manager...
Available Ollama models: llava, llama3.2-vision
Starting gRPC server on port 50051...
Backend is ready and listening for requests
```

**Keep this terminal open!**

---

## Step 3: Start the Frontend

Open a **new PowerShell window** for the frontend:

**Option A: Using the startup script (Recommended)**

```powershell
cd C:\Video_AI_Locally\frontend
.\start_frontend.ps1
```

**Option B: Using the master script**

```powershell
cd C:\Video_AI_Locally
.\start.ps1
# Then select option [2] for Frontend only (make sure backend is running!)
# Or select option [3] to start both automatically
```

**Note:** The frontend requires:
- Node.js (automatically found at `C:\Program Files\nodejs`)
- Rust/Cargo (automatically found at `%USERPROFILE%\.cargo\bin`)

The Tauri desktop application should launch automatically.

---

## Step 4: Test the Connection

### Option A: Use the Test Script

In the backend terminal (or a new one):

```powershell
cd C:\Video_AI_Locally\backend
C:/Video_AI_Locally/.venv/Scripts/python.exe test_ollama.py
```

### Option B: Test in the Application

1. Upload a video file
2. Ask a question like:
   - "What is shown in this video?"
   - "Transcribe the audio"
   - "What objects can you see?"

---

## Architecture Overview

```
Frontend (Tauri/React)
    ↕ gRPC (port 50051)
Backend (Python)
    ↕ API Calls (port 11434)
Ollama (Local AI Models)
```

### Data Flow:
1. **User** uploads video → Frontend
2. **Frontend** sends to Backend via gRPC
3. **Backend** processes video:
   - Extracts frames
   - Calls Ollama vision models (llava/llama3.2-vision)
   - Analyzes content
4. **Ollama** returns AI analysis
5. **Backend** sends results to Frontend
6. **Frontend** displays to user

---

## Troubleshooting

### Backend won't start
```powershell
# Check if port 50051 is in use
netstat -ano | findstr :50051

# If something is using it, kill that process or change the port
```

### Frontend can't connect to backend
- Make sure backend is running first
- Check that you see "gRPC server is running" in backend logs

### Ollama errors
```cmd
# Check if Ollama is running
ollama list

# If not, start it
ollama serve
```

### Models not found
```cmd
# Pull the models again
ollama pull llava
ollama pull llama3.2-vision
```

---

## File Locations

- **Backend logs:** `C:\Video_AI_Locally\backend\logs\`
- **Uploaded videos:** `C:\Video_AI_Locally\backend\uploads\`
- **Generated docs:** `C:\Video_AI_Locally\backend\outputs\`
- **Chat history:** `C:\Video_AI_Locally\backend\chat_history\`

---

## Next Steps

Once everything is running:

1. **Upload a test video** (MP4, AVI, MOV supported)
2. **Try these queries:**
   - "Summarize this video"
   - "What text appears in the video?"
   - "Detect all objects in the video"
   - "Create a PDF report of this video"

3. **Generate documents:**
   - Request PDF summaries
   - Generate PowerPoint presentations

---

## Stopping the Services

1. **Frontend:** Close the Tauri window or press `Ctrl+C` in the frontend terminal
2. **Backend:** Press `Ctrl+C` in the backend terminal
3. **Ollama:** Runs in background, can be left running

---

## Performance Tips

- **First query** may be slow as models load into memory
- **Vision models** require good CPU/GPU (llava ~4GB RAM, llama3.2-vision ~7GB RAM)
- **Large videos** process slower - consider shorter clips for testing
- **Ollama** caches loaded models - subsequent queries are faster

---

## Need Help?

1. Check backend logs in `logs/backend_*.log`
2. Run `python test_ollama.py` to verify Ollama connection
3. Make sure all required models are installed with `ollama list`
