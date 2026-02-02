# Setup Guide

## Prerequisites

- Python 3.10 or higher
- Docker and Docker Compose (for sandboxed execution)
- FFmpeg (for video processing)

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Edit `.env` and set:
- `LLM_API_KEY`: Your Groq API key (get from https://console.groq.com/)
- `LLM_MODEL`: Model name (default: `mixtral-8x7b-32768`)
- `LLM_BASE_URL`: API base URL (default: `https://api.groq.com/openai/v1`)
- `LLM_RATE_LIMIT_PER_MINUTE`: Requests per minute (default: 30)
- `LLM_TOKEN_LIMIT_BEFORE_COOLDOWN`: Tokens before cooldown (default: 100000)
- `LLM_COOLDOWN_SECONDS`: Cooldown duration (default: 60)

See `API_KEYS.md` for detailed API key setup instructions.

### 3. Build Docker Images

```bash
# Build main API image
docker build -t smart-insights-api:latest .

# Build sandbox image
docker build -f Dockerfile.sandbox -t smart-insights-sandbox:latest .
```

### 4. Create Required Directories

Directories are created automatically, but you can verify:

```bash
mkdir -p uploads charts tts video profiling sandbox_code
```

## Running the Application

### Option 1: Docker Compose (Recommended)

```bash
docker-compose up
```

The API will be available at `http://localhost:8000`

### Option 2: Local Development

```bash
uvicorn backend.main:app --reload
```

## API Usage

### 1. Upload a File

```bash
curl -X POST "http://localhost:8000/upload/" \
  -F "file=@your_data.csv"
```

Response:
```json
{
  "file_id": "uuid-here",
  "filename": "your_data.csv",
  "file_path": "uploads/uuid-here.csv",
  "file_size": 12345,
  "status": "uploaded"
}
```

### 2. Analyze Data

```bash
curl -X POST "http://localhost:8000/analyze/" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "uuid-here"}'
```

### 3. Generate Charts

```bash
curl -X POST "http://localhost:8000/generate_charts/" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "uuid-here"}'
```

### 4. Generate Video

```bash
curl -X POST "http://localhost:8000/generate_video/" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "uuid-here"}'
```

## Testing

### Test with Python Script

```bash
python test_api.py example_data.csv
```

### Test with Example Usage

```bash
python example_usage.py
```

## Project Structure

```
smart-insights/
├── backend/
│   ├── ingestion/      # File upload and data loading
│   ├── profiling/      # Data profiling and schema extraction
│   ├── llm/            # LLM integration (planning, code, explanations)
│   ├── sandbox/        # Sandboxed code execution
│   ├── charts/         # Chart generation and metadata
│   ├── tts/            # Text-to-speech generation
│   ├── video/          # Video compilation
│   ├── validation/     # Pipeline validation
│   ├── api/            # FastAPI endpoints
│   ├── config.py       # Configuration
│   ├── main.py         # FastAPI app
│   └── pipeline.py     # Pipeline orchestrator
├── uploads/            # Uploaded data files
├── charts/             # Generated chart images
├── tts/                # Generated audio files
├── video/              # Generated video files
├── profiling/          # Schema and plan JSON files
├── sandbox_code/       # Temporary code files for execution
├── requirements.txt    # Python dependencies
├── Dockerfile          # Main API Docker image
├── Dockerfile.sandbox  # Sandbox Docker image
└── docker-compose.yml  # Docker Compose configuration
```

## Troubleshooting

### LLM API Not Configured

If you see mock responses, ensure:
1. `.env` file exists with `LLM_API_KEY` set
2. Groq API key is valid (starts with `gsk_`)
3. Network connectivity to Groq API endpoint
4. Check `API_KEYS.md` for setup instructions

### Rate Limiting

The system automatically handles rate limits:
- **Per-minute limit**: Default 30 requests/minute (matches Groq free tier)
- **Token cooldown**: After 100,000 tokens, waits 60 seconds
- You'll see console messages when limits are hit

### Docker Issues

If sandbox execution fails:
1. Ensure Docker is running
2. Build sandbox image: `docker build -f Dockerfile.sandbox -t smart-insights-sandbox:latest .`
3. Check Docker logs: `docker logs <container_id>`

### TTS Not Working

TTS requires Coqui TTS models. If unavailable:
- System will use fallback silent audio
- Install TTS: `pip install TTS`
- Download models: `tts --list_models`

### Video Generation Fails

Ensure:
1. FFmpeg is installed
2. Chart images exist in `charts/` directory
3. Audio files exist in `tts/` directory
4. Sufficient disk space

## Development Notes

- The system uses fallback methods when external services (LLM, TTS) are unavailable
- Sandbox execution falls back to local execution if Docker is unavailable (less secure)
- All file paths are configurable via `backend/config.py`
