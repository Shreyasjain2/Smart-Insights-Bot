# Environment Variables Reference

## Required API Keys

### 1. Groq API Key (REQUIRED for LLM features)

**Variable**: `LLM_API_KEY`

**How to get it**:
1. Visit https://console.groq.com/
2. Sign up for a free account
3. Navigate to API Keys
4. Create a new API key
5. Copy the key (format: `gsk_...`)

**Example**:
```bash
LLM_API_KEY=gsk_1234567890abcdefghijklmnopqrstuvwxyz
```

**Free Tier Limits**:
- 30 requests per minute
- 14,400 requests per day
- Various token limits per model

---

## All Environment Variables

### LLM Configuration (Required)

```bash
# Groq API Key (REQUIRED)
LLM_API_KEY=gsk_your_groq_api_key_here

# Model selection (default: mixtral-8x7b-32768)
LLM_MODEL=mixtral-8x7b-32768

# API endpoint (default: Groq)
LLM_BASE_URL=https://api.groq.com/openai/v1

# Provider (informational, default: groq)
LLM_PROVIDER=groq
```

### Rate Limiting (Optional - defaults provided)

```bash
# Maximum requests per minute (default: 30)
LLM_RATE_LIMIT_PER_MINUTE=30

# Total tokens before cooldown (default: 100000)
LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=100000

# Cooldown duration in seconds (default: 60)
LLM_COOLDOWN_SECONDS=60
```

### File Upload Limits (Optional)

```bash
# Maximum file size in MB (default: 100)
MAX_FILE_SIZE_MB=100

# Maximum rows to process (default: 1000000)
MAX_ROWS=1000000
```

### Sandbox Configuration (Optional)

```bash
# Execution timeout in seconds (default: 30)
SANDBOX_TIMEOUT_SECONDS=30

# Memory limit in MB (default: 512)
SANDBOX_MEMORY_LIMIT_MB=512
```

### TTS Configuration (Google Cloud Text-to-Speech)

```bash
# Google Cloud TTS API Key (REQUIRED for TTS)
# Get from: https://console.cloud.google.com/apis/credentials
TTS_API_KEY=your_google_cloud_api_key_here

# Voice configuration
TTS_VOICE_NAME=en-US-Neural2-F
TTS_LANGUAGE_CODE=en-US
TTS_AUDIO_ENCODING=LINEAR16
```

### Video Configuration (Optional)

```bash
# Frames per second (default: 24)
VIDEO_FPS=24

# Resolution (default: 1920x1080)
VIDEO_RESOLUTION=1920x1080
```

### Directory Paths (Optional - usually don't change)

```bash
UPLOADS_DIR=uploads
CHARTS_DIR=charts
TTS_DIR=tts
VIDEO_DIR=video
PROFILING_DIR=profiling
SANDBOX_CODE_DIR=sandbox_code
```

---

## Minimal .env File

For basic setup, you only need:

```bash
LLM_API_KEY=gsk_your_groq_api_key_here
```

Everything else uses sensible defaults.

---

## Complete Example .env File

```bash
# ============================================
# REQUIRED: Groq API Key
# ============================================
LLM_API_KEY=gsk_your_groq_api_key_here
LLM_MODEL=mixtral-8x7b-32768
LLM_BASE_URL=https://api.groq.com/openai/v1

# ============================================
# Rate Limiting (recommended)
# ============================================
LLM_RATE_LIMIT_PER_MINUTE=30
LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=100000
LLM_COOLDOWN_SECONDS=60

# ============================================
# File Limits
# ============================================
MAX_FILE_SIZE_MB=100
MAX_ROWS=1000000

# ============================================
# Sandbox
# ============================================
SANDBOX_TIMEOUT_SECONDS=30
SANDBOX_MEMORY_LIMIT_MB=512

# ============================================
# TTS (no API key needed)
# ============================================
TTS_MODEL=tts_models/en/ljspeech/tacotron2-DDC

# ============================================
# Video
# ============================================
VIDEO_FPS=24
VIDEO_RESOLUTION=1920x1080
```

---

## Rate Limiting Behavior

The system automatically handles rate limits:

1. **Per-Minute Limit**: 
   - Tracks requests in sliding 60-second window
   - Default: 30 requests/minute (matches Groq free tier)
   - Automatically waits if limit reached

2. **Token Cooldown**:
   - Tracks cumulative tokens generated
   - After 100,000 tokens, waits 60 seconds
   - Counter resets after cooldown period
   - Helps prevent hitting daily limits

3. **API Error Handling**:
   - If Groq returns 429 (rate limit error)
   - Automatically waits 60 seconds
   - Retries request once

You'll see console messages like:
```
Rate limit reached. Waiting 15.23 seconds...
Generated 150 tokens (Total: 100150/100000)
Token limit reached (100150 tokens). Starting 60s cooldown...
```

---

## Security Notes

- ✅ `.env` file is in `.gitignore` (never commit it)
- ✅ Keep your API keys secret
- ✅ Rotate keys if exposed
- ✅ Monitor usage at https://console.groq.com/

---

## See Also

- `API_KEYS.md` - Detailed API key setup guide
- `GROQ_SETUP.md` - Groq-specific setup instructions
- `QUICKSTART.md` - Quick start guide
