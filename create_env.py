"""
Script to create .env file from template
"""
from pathlib import Path

env_template = """# ============================================
# LLM Configuration (Groq API)
# ============================================
# Get your API key from: https://console.groq.com/
LLM_API_KEY=your_groq_api_key_here
LLM_MODEL=mixtral-8x7b-32768
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_PROVIDER=groq

# ============================================
# Rate Limiting Configuration
# ============================================
# Maximum requests per minute
LLM_RATE_LIMIT_PER_MINUTE=30

# Total tokens to generate before cooldown
LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=100000

# Seconds to wait after token limit is reached
LLM_COOLDOWN_SECONDS=60

# ============================================
# File Upload Limits
# ============================================
MAX_FILE_SIZE_MB=100
MAX_ROWS=1000000

# ============================================
# Sandbox Configuration
# ============================================
SANDBOX_TIMEOUT_SECONDS=30
SANDBOX_MEMORY_LIMIT_MB=512

# ============================================
# TTS Configuration (Google Cloud Text-to-Speech)
# ============================================
# Get API key from: https://console.cloud.google.com/apis/credentials
TTS_API_KEY=your_google_cloud_api_key_here
TTS_VOICE_NAME=en-US-Neural2-F
TTS_LANGUAGE_CODE=en-US
TTS_AUDIO_ENCODING=LINEAR16

# ============================================
# Video Configuration
# ============================================
VIDEO_FPS=24
VIDEO_RESOLUTION=1920x1080

# ============================================
# Directory Paths (usually don't need to change)
# ============================================
UPLOADS_DIR=uploads
CHARTS_DIR=charts
TTS_DIR=tts
VIDEO_DIR=video
PROFILING_DIR=profiling
SANDBOX_CODE_DIR=sandbox_code
"""

def create_env_file():
    """Create .env file from template"""
    env_path = Path(".env")
    
    if env_path.exists():
        response = input(".env file already exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Cancelled.")
            return
    
    env_path.write_text(env_template)
    print(f"✅ Created .env file at {env_path.absolute()}")
    print("\n⚠️  IMPORTANT: Edit .env and add your Groq API key!")
    print("   Get your key from: https://console.groq.com/")
    print("   Set LLM_API_KEY=gsk_your_actual_key_here")

if __name__ == "__main__":
    create_env_file()
