# API Keys Configuration Guide

## Required API Keys

### 1. Groq API Key (Required for LLM features)

**Where to get it:**
1. Visit https://console.groq.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (starts with `gsk_...`)

**Add to .env:**
```bash
LLM_API_KEY=gsk_your_actual_api_key_here
```

**Free Tier Limits:**
- 30 requests per minute
- 14,400 requests per day
- Various token limits depending on model

**Note:** The system includes built-in rate limiting to respect these limits.

---

## Optional API Keys

### 2. Google Cloud Text-to-Speech API Key (Required for TTS)

The system uses **Google Cloud Text-to-Speech** for high-quality voice synthesis.

**Where to get it:**
1. Visit https://console.cloud.google.com/
2. Create a project or select existing one
3. Enable "Cloud Text-to-Speech API"
4. Go to "APIs & Services" > "Credentials"
5. Create an API key
6. (Optional) Restrict the key to Text-to-Speech API

**Add to .env:**
```bash
TTS_API_KEY=your_google_cloud_api_key_here
TTS_VOICE_NAME=en-US-Neural2-F
TTS_LANGUAGE_CODE=en-US
```

**Free Tier:**
- 0-4 million characters per month free
- Then $4.00 per 1 million characters

**Note:** If TTS API key is not set, the system will generate silent audio files as fallback.

---

## Rate Limiting Configuration

The system includes automatic rate limiting to prevent API quota exhaustion:

### Per-Minute Rate Limit
```bash
LLM_RATE_LIMIT_PER_MINUTE=30
```
- Maximum requests per minute
- Default: 30 (matches Groq free tier)
- System automatically waits if limit is reached

### Token-Based Cooldown
```bash
LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=100000
LLM_COOLDOWN_SECONDS=60
```
- After generating this many tokens, system waits for cooldown period
- Default: 100,000 tokens → 60 second wait
- Helps prevent hitting daily token limits

---

## Example .env File

```bash
# Required: Groq API Key
LLM_API_KEY=gsk_your_groq_api_key_here
LLM_MODEL=mixtral-8x7b-32768
LLM_BASE_URL=https://api.groq.com/openai/v1

# Rate Limiting
LLM_RATE_LIMIT_PER_MINUTE=30
LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=100000
LLM_COOLDOWN_SECONDS=60

# File Limits
MAX_FILE_SIZE_MB=100

# Sandbox
SANDBOX_TIMEOUT_SECONDS=30

# TTS (no API key needed)
TTS_MODEL=tts_models/en/ljspeech/tacotron2-DDC

# Video
VIDEO_FPS=24
VIDEO_RESOLUTION=1920x1080
```

---

## Testing Your API Key

After setting up your `.env` file, test the connection:

```python
from backend.llm.client import LLMClient

client = LLMClient()
response = client.generate("Hello, world!")
print(response)
```

If you see a mock response, check:
1. `.env` file exists in project root
2. `LLM_API_KEY` is set correctly
3. No extra spaces or quotes around the key
4. API key is valid (test at https://console.groq.com/)

---

## Rate Limit Behavior

The system automatically handles rate limits:

1. **Per-Minute Limit**: If 30 requests are made in a minute, the system waits until the window resets
2. **Token Cooldown**: After generating 100,000 tokens, the system waits 60 seconds before continuing
3. **API Rate Limit Errors**: If Groq returns a 429 error, the system automatically waits and retries

You'll see console messages like:
```
Rate limit reached. Waiting 15.23 seconds...
Token limit reached. Starting 60s cooldown...
```

---

## Security Notes

- **Never commit `.env` file to git** (already in `.gitignore`)
- Keep your API keys secret
- Rotate keys if exposed
- Monitor usage at https://console.groq.com/
