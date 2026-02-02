# Google Cloud Text-to-Speech Setup Guide

## Quick Setup

### 1. Get Google Cloud API Key

1. **Visit Google Cloud Console**:
   - Go to https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create or Select Project**:
   - Click on project dropdown at top
   - Create new project or select existing one

3. **Enable Text-to-Speech API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Cloud Text-to-Speech API"
   - Click "Enable"

4. **Create API Key**:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy the API key

5. **Optional - Restrict API Key** (Recommended):
   - Click on the created API key
   - Under "API restrictions", select "Restrict key"
   - Choose "Cloud Text-to-Speech API"
   - Save

### 2. Configure .env File

Add to your `.env` file:

```bash
TTS_API_KEY=your_google_cloud_api_key_here
TTS_VOICE_NAME=en-US-Neural2-F
TTS_LANGUAGE_CODE=en-US
TTS_AUDIO_ENCODING=LINEAR16
```

### 3. Install Dependencies

```bash
pip install google-cloud-texttospeech
```

Or install all requirements:

```bash
pip install -r requirements.txt
```

## Voice Options

### Neural2 Voices (Recommended - High Quality)

**Female Voices:**
- `en-US-Neural2-F` - Standard female voice
- `en-US-Neural2-C` - Female voice with different tone
- `en-US-Neural2-D` - Female voice with different tone
- `en-US-Neural2-E` - Female voice with different tone
- `en-US-Neural2-G` - Female voice with different tone
- `en-US-Neural2-H` - Female voice with different tone
- `en-US-Neural2-I` - Female voice with different tone
- `en-US-Neural2-J` - Female voice with different tone

**Male Voices:**
- `en-US-Neural2-A` - Standard male voice
- `en-US-Neural2-B` - Male voice with different tone

### Standard Voices (Lower Quality, Free Tier)

- `en-US-Standard-A` - Male voice
- `en-US-Standard-B` - Female voice
- `en-US-Standard-C` - Female voice
- `en-US-Standard-D` - Male voice
- `en-US-Standard-E` - Female voice
- `en-US-Standard-F` - Female voice
- `en-US-Standard-G` - Female voice
- `en-US-Standard-H` - Male voice
- `en-US-Standard-I` - Male voice
- `en-US-Standard-J` - Male voice

### WaveNet Voices (High Quality, Paid)

- `en-US-Wavenet-A` through `en-US-Wavenet-J`
- Similar naming convention as Standard voices

## Language Codes

Common language codes:
- `en-US` - English (United States)
- `en-GB` - English (United Kingdom)
- `es-ES` - Spanish (Spain)
- `es-US` - Spanish (United States)
- `fr-FR` - French (France)
- `de-DE` - German (Germany)
- `ja-JP` - Japanese (Japan)
- `zh-CN` - Chinese (Simplified)

See full list: https://cloud.google.com/text-to-speech/docs/voices

## Audio Encoding Options

- `LINEAR16` - Uncompressed 16-bit PCM (default, best quality)
- `MP3` - MP3 audio (smaller file size)
- `OGG_OPUS` - Ogg Opus format
- `MULAW` - μ-law encoding
- `ALAW` - A-law encoding

## Pricing

### Free Tier
- **0-4 million characters per month**: FREE
- After that: $4.00 per 1 million characters

### Example Costs
- 1,000 characters ≈ $0.004
- 10,000 characters ≈ $0.04
- 100,000 characters ≈ $0.40

**Note**: A typical explanation (40 words ≈ 200 characters) costs less than $0.001

## Testing Your Setup

Test the TTS configuration:

```python
from backend.tts.generator import TTSGenerator
from pathlib import Path

generator = TTSGenerator()
success = generator.generate_audio(
    "Hello, this is a test of Google Text-to-Speech.",
    Path("test_audio.wav")
)

if success:
    print("✅ TTS working correctly!")
else:
    print("❌ TTS failed. Check API key and configuration.")
```

## Troubleshooting

### "API key not configured" warning
- Ensure `TTS_API_KEY` is set in `.env` file
- Restart the application after adding the key

### "Authentication failed" error
- Verify API key is correct
- Check that Text-to-Speech API is enabled in Google Cloud Console
- Ensure API key has proper permissions

### "Quota exceeded" error
- Check your usage at https://console.cloud.google.com/
- Free tier: 4 million characters/month
- Consider upgrading if needed

### Audio files are silent
- Check if API key is valid
- Verify voice name exists for selected language
- Check console for error messages

### Import errors
```bash
pip install google-cloud-texttospeech
```

If client library fails, the system automatically falls back to REST API.

## Alternative: Service Account (Advanced)

For production, consider using service account credentials:

1. Create service account in Google Cloud Console
2. Download JSON key file
3. Set environment variable:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="path/to/key.json"
   ```
4. Remove `TTS_API_KEY` from .env (client library will use service account)

## See Also

- Google Cloud TTS Documentation: https://cloud.google.com/text-to-speech/docs
- Voice Gallery: https://cloud.google.com/text-to-speech/docs/voices
- Pricing: https://cloud.google.com/text-to-speech/pricing
