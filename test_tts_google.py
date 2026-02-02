import os
import sys
from pathlib import Path

# Add the project root to sys.path so it can find 'backend'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from backend.tts.generator import TTSGenerator
    print("✅ Successfully imported TTSGenerator")
except ImportError as e:
    print(f"❌ Import Error: {e}")
    sys.exit(1)

def run_test():
    # 1. Initialize the Generator
    # This will load the model (which might take a minute the first time)
    print("--- Initializing Model ---")
    generator = TTSGenerator()
    
    if not generator.model:
        print("❌ Model failed to load. Check your 'chatterbox' installation.")
        return

    # 2. Define test parameters
    test_text = "Hello! This is a test of the Chatterbox local text to speech system. It seems to be working perfectly."
    output_dir = Path("test_outputs")
    output_path = output_dir / "chatterbox_test.wav"
    
    # 3. Generate Audio
    print(f"--- Generating Audio ---")
    print(f"Input Text: '{test_text}'")
    
    success = generator.generate_audio(test_text, output_path)
    
    if success:
        print(f"✅ Success! Audio saved to: {output_path.absolute()}")
    else:
        print("❌ Generation failed. Check console logs for errors.")

if __name__ == "__main__":
    run_test()