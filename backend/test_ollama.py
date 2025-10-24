"""
Quick test script to check Ollama connection and models
"""

import ollama

try:
    print("Testing Ollama connection...")
    
    # List models
    models_response = ollama.list()
    print(f"Response type: {type(models_response)}")
    print(f"Response: {models_response}")
    
    # Handle different response formats
    if isinstance(models_response, dict) and 'models' in models_response:
        models = models_response['models']
    elif hasattr(models_response, 'models'):
        models = models_response.models
    else:
        models = []
    
    print(f"✓ Connected to Ollama!")
    print(f"✓ Found {len(models)} installed models\n")
    
    if models:
        print("Installed models:")
        for model in models:
            if isinstance(model, dict):
                model_name = model.get('name', 'unknown')
            else:
                # Handle Ollama response object
                model_name = getattr(model, 'model', str(model))
            print(f"  - {model_name}")
    else:
        print("No models installed yet.")
    
    print("\n" + "="*60)
    print("RECOMMENDED MODELS FOR VIDEO ANALYSIS:")
    print("="*60)
    
    required_models = ['llava', 'llama3.2-vision', 'gemma2']
    
    for req_model in required_models:
        if isinstance(models[0], dict):
            found = any(req_model in m.get('name', '') for m in models)
        else:
            # Handle Ollama response object
            found = any(req_model in getattr(m, 'model', '') for m in models)
        
        status = "✓ INSTALLED" if found else "✗ NOT INSTALLED"
        print(f"{status:20} - {req_model}")
        
        if not found:
            print(f"                     Install with: ollama pull {req_model}")
    
    print("\n" + "="*60)
    print("SETUP INSTRUCTIONS:")
    print("="*60)
    print("\n1. Install vision models (required for video analysis):")
    print("   ollama pull llava")
    print("   ollama pull llama3.2-vision")
    print("\n2. Optional: Install text model for better responses:")
    print("   ollama pull gemma2")
    print("\n3. Start the backend:")
    print("   python main.py")
    print("\n4. Start the frontend (in another terminal):")
    print("   cd ../frontend")
    print("   npm run tauri:dev")
    
except Exception as e:
    print(f"✗ Error connecting to Ollama: {e}")
    print("\nMake sure Ollama is running:")
    print("  - On Windows: Ollama should auto-start after installation")
    print("  - Or manually start: ollama serve")
    print("\nIf not installed, download from: https://ollama.ai/download")
