"""
Configuration settings
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # LLM Configuration
    llm_api_key: Optional[str] = None  # Groq API key
    llm_model: str = "mixtral-8x7b-32768"  # Default Groq model
    llm_base_url: str = "https://api.groq.com/openai/v1"  # Groq API endpoint
    llm_provider: str = "groq"  # Options: groq, openai, anthropic
    
    # Rate Limiting Configuration
    llm_rate_limit_per_minute: int = 30  # Requests per minute
    llm_token_limit_before_cooldown: int = 100000  # Tokens before cooldown
    llm_cooldown_seconds: int = 60  # Seconds to wait after token limit
    
    # File Upload Limits
    max_file_size_mb: int = 100
    max_rows: int = 1000000
    
    # Sandbox Configuration
    sandbox_timeout_seconds: int = 30
    sandbox_memory_limit_mb: int = 512
    
    # TTS Configuration (Google TTS)
    tts_device: str = "cpu"
    tts_voice_name: str = "alloy"
    tts_audio_prompt_path: Optional[str] = None
    
    # Chatterbox specific parameters
    tts_base_url: str = "http://localhost:4123"
    tts_exaggeration: float = 0.7
    tts_cfg_weight: float = 0.4
    tts_temperature: float = 0.9
    
    # Video Configuration
    video_fps: int = 24
    video_resolution: str = "1920x1080"
    
    # Paths
    uploads_dir: str = "uploads"
    charts_dir: str = "charts"
    tts_dir: str = "tts"
    video_dir: str = "video"
    profiling_dir: str = "profiling"
    sandbox_code_dir: str = "sandbox_code"
    
    class Config:
        env_file = ".env"
        extra = "ignore"
        case_sensitive = False


settings = Settings()
