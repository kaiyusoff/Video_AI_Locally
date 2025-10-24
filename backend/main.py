"""
Video AI Analyzer - Backend Entry Point
Starts the gRPC server and initializes all MCP servers
"""

import asyncio
import signal
import sys
from pathlib import Path
from loguru import logger

# Configure logging
logger.remove()
logger.add(sys.stderr, level="INFO", format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>")
logger.add("logs/backend_{time}.log", rotation="500 MB", retention="10 days", level="DEBUG")

from grpc_server.server import serve
from http_server import start_http_server
from models.model_manager import ModelManager


async def shutdown(signal, loop):
    """Graceful shutdown handler"""
    logger.info(f"Received exit signal {signal.name}...")
    
    # Cancel all running tasks
    tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
    
    logger.info(f"Cancelling {len(tasks)} outstanding tasks")
    for task in tasks:
        task.cancel()
    
    await asyncio.gather(*tasks, return_exceptions=True)
    loop.stop()


async def main():
    """Main entry point"""
    logger.info("=" * 60)
    logger.info("Starting Video AI Analyzer Backend")
    logger.info("=" * 60)
    
    # Create necessary directories
    Path("logs").mkdir(exist_ok=True)
    Path("models").mkdir(exist_ok=True)
    Path("uploads").mkdir(exist_ok=True)
    Path("outputs").mkdir(exist_ok=True)
    
    # Initialize model manager (downloads models if needed)
    logger.info("Initializing Model Manager...")
    model_manager = ModelManager()
    
    # Start HTTP server in a separate thread for browser clients
    logger.info("Starting HTTP API server on port 8000...")
    from threading import Thread
    http_thread = Thread(target=start_http_server, kwargs={"port": 8000}, daemon=True)
    http_thread.start()
    
    # Start gRPC server
    logger.info("Starting gRPC server on port 50051...")
    server_task = asyncio.create_task(serve())
    
    logger.info("Backend is ready and listening for requests")
    logger.info("  - gRPC Server: localhost:50051")
    logger.info("  - HTTP API: http://localhost:8000")
    logger.info("  - API Docs: http://localhost:8000/docs")
    logger.info("Press Ctrl+C to stop")
    
    # Wait for server
    await server_task


if __name__ == "__main__":
    # For Windows, signal handlers need to be set up differently
    import platform
    
    if platform.system() != "Windows":
        # Setup signal handlers for graceful shutdown (Unix only)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        signals = (signal.SIGTERM, signal.SIGINT)
        for s in signals:
            loop.add_signal_handler(
                s, lambda s=s: asyncio.create_task(shutdown(s, loop))
            )
        
        try:
            loop.run_until_complete(main())
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        finally:
            loop.close()
            logger.info("Backend shutdown complete")
    else:
        # Windows doesn't support add_signal_handler, use asyncio.run instead
        try:
            asyncio.run(main())
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        finally:
            logger.info("Backend shutdown complete")
