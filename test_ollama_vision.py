"""
Quick test to verify Ollama vision analysis is working
"""
import ollama
import base64
from pathlib import Path
import time
import cv2

def test_ollama_vision():
    print("Testing Ollama vision analysis...")
    
    # Use specific video file
    video_path = Path(r"C:\Users\Admin\Downloads\video6303327628908567470.mp4")
    
    if not video_path.exists():
        print(f"ERROR: Video file not found: {video_path}")
        return
    
    print(f"Processing video: {video_path}")
    
    # Extract one frame from the video
    cap = cv2.VideoCapture(str(video_path))
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("ERROR: Could not read frame from video")
        return
    
    # Save frame temporarily
    temp_frame = Path("temp/test_frame.jpg")
    temp_frame.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(temp_frame), frame)
    print(f"Extracted frame saved to: {temp_frame}")
    
    test_frame = temp_frame
    
    # Read and encode image
    with open(test_frame, 'rb') as f:
        img_data = base64.b64encode(f.read()).decode('utf-8')
    
    print(f"Image size: {len(img_data)} bytes (base64)")
    
    # Test with llava
    print("\n--- Testing with llava model ---")
    start = time.time()
    
    try:
        response = ollama.generate(
            model="llava",
            prompt="Describe what you see in this image in one sentence.",
            images=[img_data]
        )
        
        elapsed = time.time() - start
        
        print(f"✅ SUCCESS! (took {elapsed:.1f} seconds)")
        print(f"Response: {response.get('response', 'No response')}")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    test_ollama_vision()
