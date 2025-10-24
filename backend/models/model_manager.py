"""
Model Manager
Handles loading, caching, and management of AI models
Supports both local models (OpenVINO) and Ollama models
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
from loguru import logger
import threading
import ollama


class ModelManager:
    """
    Manages AI models with lazy loading and caching
    Supports OpenVINO optimized models
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """Singleton pattern for model manager"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.models: Dict[str, Any] = {}
            self.model_paths = Path("models")
            self.model_paths.mkdir(exist_ok=True)
            
            # Model configurations
            self.model_configs = {
                "whisper": {
                    "path": self.model_paths / "whisper_openvino",
                    "type": "speech-to-text",
                    "framework": "openvino"
                },
                "yolo": {
                    "path": self.model_paths / "yolov8n_openvino",
                    "type": "object-detection",
                    "framework": "openvino"
                },
                "clip": {
                    "path": self.model_paths / "clip_openvino",
                    "type": "image-understanding",
                    "framework": "openvino"
                },
                "ocr": {
                    "path": self.model_paths / "paddleocr",
                    "type": "text-extraction",
                    "framework": "paddle"
                },
                "llm": {
                    "path": self.model_paths / "phi3_openvino",
                    "type": "language-model",
                    "framework": "openvino"
                },
                # Ollama models for advanced video analysis
                "llava": {
                    "model_name": "llava",
                    "type": "vision-language",
                    "framework": "ollama"
                },
                "llama3.2-vision": {
                    "model_name": "llama3.2-vision",
                    "type": "vision-language", 
                    "framework": "ollama"
                },
                "gemma2": {
                    "model_name": "gemma2",
                    "type": "language-model",
                    "framework": "ollama"
                }
            }
            
            self.initialized = True
            logger.info("ModelManager initialized")
            self._check_models()
            self._check_ollama_models()
    
    def _check_models(self):
        """Check which models are available"""
        available = []
        missing = []
        
        for name, config in self.model_configs.items():
            if config["framework"] == "ollama":
                continue  # Skip Ollama models, checked separately
            
            if config["path"].exists():
                available.append(name)
            else:
                missing.append(name)
        
        if available:
            logger.info(f"Available local models: {', '.join(available)}")
        if missing:
            logger.warning(f"Missing local models (will download on first use): {', '.join(missing)}")
    
    def _check_ollama_models(self):
        """Check which Ollama models are available"""
        try:
            import ollama as ollama_client
            
            # Check if Ollama is running
            available_models_response = ollama_client.list()
            
            # Handle different response formats
            if isinstance(available_models_response, dict) and 'models' in available_models_response:
                available_models = available_models_response['models']
            elif hasattr(available_models_response, 'models'):
                available_models = available_models_response.models
            else:
                available_models = []
            
            # Extract model names
            model_names = []
            for model in available_models:
                if isinstance(model, dict):
                    model_names.append(model.get('name', ''))
                else:
                    model_names.append(getattr(model, 'model', ''))
            
            available_ollama = []
            missing_ollama = []
            
            for name, config in self.model_configs.items():
                if config["framework"] == "ollama":
                    if any(config["model_name"] in model_name for model_name in model_names):
                        available_ollama.append(name)
                    else:
                        missing_ollama.append(name)
            
            if available_ollama:
                logger.info(f"Available Ollama models: {', '.join(available_ollama)}")
            if missing_ollama:
                logger.warning(f"Missing Ollama models (recommend pulling): {', '.join(missing_ollama)}")
                logger.info("Run 'ollama pull llava' and 'ollama pull llama3.2-vision' for video analysis")
                
        except Exception as e:
            logger.warning(f"Could not connect to Ollama: {e}")
            logger.info("Make sure Ollama is installed and running: ollama serve")
    
    async def get_model(self, model_name: str) -> Any:
        """
        Get a model, loading it if necessary
        
        Args:
            model_name: Name of the model to load
            
        Returns:
            Loaded model object
        """
        # Check if model is already loaded
        if model_name in self.models:
            logger.debug(f"Using cached model: {model_name}")
            return self.models[model_name]
        
        # Load model
        logger.info(f"Loading model: {model_name}")
        model = await self._load_model(model_name)
        
        # Cache model
        self.models[model_name] = model
        logger.info(f"Model {model_name} loaded and cached")
        
        return model
    
    async def _load_model(self, model_name: str) -> Any:
        """Load a specific model"""
        
        if model_name not in self.model_configs:
            raise ValueError(f"Unknown model: {model_name}")
        
        config = self.model_configs[model_name]
        
        # Handle Ollama models differently
        if config["framework"] == "ollama":
            return await self._load_ollama_model(model_name, config)
        
        # Check if model exists, download if not
        if not config["path"].exists():
            logger.info(f"Model {model_name} not found, downloading...")
            await self._download_model(model_name, config)
        
        # Load model based on framework
        loop = asyncio.get_event_loop()
        
        def _load():
            if config["framework"] == "openvino":
                return self._load_openvino_model(model_name, config)
            elif config["framework"] == "paddle":
                return self._load_paddle_model(model_name, config)
            else:
                raise ValueError(f"Unsupported framework: {config['framework']}")
        
        model = await loop.run_in_executor(None, _load)
        return model
    
    def _load_openvino_model(self, model_name: str, config: Dict) -> Any:
        """Load OpenVINO optimized model"""
        # Placeholder - actual implementation will use OpenVINO API
        logger.info(f"Loading OpenVINO model: {model_name}")
        
        # Example structure:
        # from openvino.runtime import Core
        # core = Core()
        # model = core.read_model(config["path"] / "model.xml")
        # compiled_model = core.compile_model(model, "CPU")
        
        return {"name": model_name, "type": "openvino", "status": "loaded"}
    
    def _load_paddle_model(self, model_name: str, config: Dict) -> Any:
        """Load PaddleOCR model"""
        logger.info(f"Loading Paddle model: {model_name}")
        
        # Placeholder - actual implementation will use PaddleOCR
        # from paddleocr import PaddleOCR
        # model = PaddleOCR(use_angle_cls=True, lang='en')
        
        return {"name": model_name, "type": "paddle", "status": "loaded"}
    
    async def _load_ollama_model(self, model_name: str, config: Dict) -> Any:
        """Load Ollama model"""
        logger.info(f"Loading Ollama model: {model_name}")
        
        try:
            import ollama as ollama_client
            
            # Check if model is available
            available_models_response = ollama_client.list()
            
            # Handle different response formats
            if isinstance(available_models_response, dict) and 'models' in available_models_response:
                available_models = available_models_response['models']
            elif hasattr(available_models_response, 'models'):
                available_models = available_models_response.models
            else:
                available_models = []
            
            # Extract model names
            model_names = []
            for model in available_models:
                if isinstance(model, dict):
                    model_names.append(model.get('name', ''))
                else:
                    model_names.append(getattr(model, 'model', ''))
            
            if not any(config["model_name"] in model_name for model_name in model_names):
                logger.info(f"Pulling Ollama model: {config['model_name']}")
                # Pull the model if it's not available
                ollama_client.pull(config["model_name"])
            
            # Test the model with a simple prompt
            test_response = ollama_client.generate(
                model=config["model_name"],
                prompt="Hello, this is a test."
            )
            
            logger.info(f"Ollama model {model_name} loaded successfully")
            
            return {
                "name": model_name,
                "type": "ollama",
                "model_name": config["model_name"],
                "status": "loaded",
                "client": ollama_client
            }
            
        except Exception as e:
            logger.error(f"Failed to load Ollama model {model_name}: {e}")
            raise
    
    async def _download_model(self, model_name: str, config: Dict):
        """Download and convert model if not available"""
        logger.info(f"Downloading model: {model_name}")
        
        config["path"].mkdir(parents=True, exist_ok=True)
        
        # Placeholder - actual implementation will download and convert models
        # Example for Whisper:
        # from optimum.intel import OVModelForSpeechSeq2Seq
        # model = OVModelForSpeechSeq2Seq.from_pretrained(
        #     "openai/whisper-base",
        #     export=True,
        #     compile=False
        # )
        # model.save_pretrained(config["path"])
        
        logger.info(f"Model {model_name} download placeholder complete")
    
    def unload_model(self, model_name: str):
        """Unload a model from memory"""
        if model_name in self.models:
            del self.models[model_name]
            logger.info(f"Model {model_name} unloaded from memory")
    
    def clear_cache(self):
        """Clear all cached models"""
        self.models.clear()
        logger.info("All models cleared from cache")
    
    def get_loaded_models(self) -> list:
        """Get list of currently loaded models"""
        return list(self.models.keys())
    
    async def analyze_image_with_ollama(self, model_name: str, image_path: str, prompt: str) -> Dict[str, Any]:
        """
        Analyze an image using Ollama vision model
        
        Args:
            model_name: Name of the Ollama vision model (e.g., 'llava', 'llama3.2-vision')
            image_path: Path to the image file
            prompt: Text prompt for the analysis
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            import ollama as ollama_client
            from pathlib import Path
            
            model = await self.get_model(model_name)
            
            if model["type"] != "ollama":
                raise ValueError(f"Model {model_name} is not an Ollama model")
            
            # Ensure image path exists
            image_file = Path(image_path)
            if not image_file.exists():
                logger.error(f"Image file not found: {image_path}")
                return {
                    "success": False,
                    "error": f"Image file not found: {image_path}",
                    "response": ""
                }
            
            # Read image as base64
            import base64
            with open(image_path, 'rb') as img_file:
                img_data = base64.b64encode(img_file.read()).decode('utf-8')
            
            logger.info(f"Sending image to Ollama ({model['model_name']}): {prompt[:50]}...")
            
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            
            def _generate():
                return ollama_client.generate(
                    model=model["model_name"],
                    prompt=prompt,
                    images=[img_data]
                )
            
            response = await loop.run_in_executor(None, _generate)
            
            response_text = response.get('response', '') if isinstance(response, dict) else str(response)
            
            logger.info(f"Ollama response received ({len(response_text)} chars): {response_text[:100]}...")
            
            return {
                "success": True,
                "response": response_text,
                "model": model["model_name"]
            }
            
        except Exception as e:
            logger.error(f"Error analyzing image with Ollama: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": ""
            }
    
    async def chat_with_ollama(self, model_name: str, messages: list, context: str = "") -> str:
        """
        Chat with Ollama model
        
        Args:
            model_name: Name of the Ollama model
            messages: List of message dictionaries with 'role' and 'content'
            context: Additional context for the conversation
            
        Returns:
            Model's response as string
        """
        try:
            import ollama as ollama_client
            
            model = await self.get_model(model_name)
            
            if model["type"] != "ollama":
                raise ValueError(f"Model {model_name} is not an Ollama model")
            
            # Format messages for Ollama
            if context:
                messages = [{"role": "system", "content": context}] + messages
            
            response = ollama_client.chat(
                model=model["model_name"],
                messages=messages
            )
            
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"Error chatting with Ollama: {e}")
            raise
