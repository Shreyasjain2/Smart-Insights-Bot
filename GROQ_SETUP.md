# Groq API Setup Guide

## Quick Setup

1. **Get your API key**:
   - Visit https://console.groq.com/
   - Sign up (free account)
   - Go to API Keys section
   - Create a new key
   - Copy the key (starts with `gsk_`)

2. **Add to `.env` file**:
   ```bash
   LLM_API_KEY=gsk_your_actual_key_here
   LLM_MODEL=mixtral-8x7b-32768
   LLM_BASE_URL=https://api.groq.com/openai/v1
   ```

3. **Configure rate limits** (optional):
   ```bash
   LLM_RATE_LIMIT_PER_MINUTE=30
   LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=100000
   LLM_COOLDOWN_SECONDS=60
   ```

## Available Models

Groq offers several fast models:

- **mixtral-8x7b-32768** (Recommended)
  - Fast and capable
  - 32K context window
  - Best for most use cases

- **llama3-70b-8192**
  - Very capable
  - 8K context window
  - Slower but more accurate

- **llama3-8b-8192**
  - Fastest
  - 8K context window
  - Good for simple tasks

- **llama2-70b-4096**
  - Older model
  - 4K context window

## Rate Limits

### Free Tier Limits
- **30 requests per minute**
- **14,400 requests per day**
- Various token limits per model

### Built-in Rate Limiting

The system automatically handles rate limits:

1. **Per-Minute Limit**: 
   - Tracks requests in a sliding 60-second window
   - Automatically waits if limit is reached
   - Default: 30 requests/minute

2. **Token Cooldown**:
   - Tracks total tokens generated
   - After reaching limit, waits for cooldown period
   - Default: 100,000 tokens → 60 second wait
   - Counter resets after cooldown

3. **API Error Handling**:
   - If Groq returns 429 (rate limit), automatically waits 60 seconds
   - Retries the request once

## Example Configuration

```bash
# Required
LLM_API_KEY=gsk_your_groq_api_key_here
LLM_MODEL=mixtral-8x7b-32768
LLM_BASE_URL=https://api.groq.com/openai/v1

# Rate Limiting (adjust based on your tier)
LLM_RATE_LIMIT_PER_MINUTE=30
LLM_TOKEN_LIMIT_BEFORE_COOLDOWN=100000
LLM_COOLDOWN_SECONDS=60
```

## Testing Your Setup

Test the connection:

```python
from backend.llm.client import LLMClient

client = LLMClient()
response = client.generate("Say hello!")
print(response)
```

Expected output: A greeting from the LLM (not a mock response).

## Monitoring Usage

Check your usage at:
- https://console.groq.com/
- View API usage, rate limits, and quotas
- Monitor token consumption

## Troubleshooting

### "Mock response" error
- Check `.env` file exists and `LLM_API_KEY` is set
- Verify key starts with `gsk_`
- Test key at https://console.groq.com/

### Rate limit errors
- System automatically handles these
- Check console for wait messages
- Adjust `LLM_RATE_LIMIT_PER_MINUTE` if needed

### Slow responses
- Groq is fast, but check your network
- Try a different model (llama3-8b-8192 is fastest)
- Check Groq status page

### Token limit issues
- System automatically waits after token limit
- Adjust `LLM_TOKEN_LIMIT_BEFORE_COOLDOWN` if needed
- Check your daily quota at console.groq.com
