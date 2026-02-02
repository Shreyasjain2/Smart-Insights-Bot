# TTS Update Summary

## Changes Made

The Text-to-Speech system has been updated from **Coqui TTS** to **Google Cloud Text-to-Speech**.

### What Changed

1. **TTS Engine**: 
   - ❌ Removed: Coqui TTS (offline, no API key)
   - ✅ Added: Google Cloud Text-to-Speech (cloud-based, requires API key)

2. **Configuration**:
   - New required setting: `TTS_API_KEY`
   - New optional settings: `TTS_VOICE_NAME`, `TTS_LANGUAGE_CODE`, `TTS_AUDIO_ENCODING`

3. **Dependencies**:
   - Removed: `TTS==0.22.0` (Coqui TTS)
   - Added: `google-cloud-texttospeech==2.16.3`

4. **Implementation**:
   - Uses Google Cloud Text-to-Speech REST API
   - Falls back to silent audio if API key not configured
   - Supports multiple voice options and languages

### Required Setup

1. **Get Google Cloud API Key**:
   - Visit https://console.cloud.google.com/
   - Enable "Cloud Text-to-Speech API"
   - Create an API key
   - See `GOOGLE_TTS_SETUP.md` for detailed instructions

2. **Add to .env**:
   ```bash
   TTS_API_KEY=your_google_cloud_api_key_here
   TTS_VOICE_NAME=en-US-Neural2-F
   TTS_LANGUAGE_CODE=en-US
   ```

3. **Install Dependencies**:
   ```bash
   pip install google-cloud-texttospeech
   ```

### Benefits

- ✅ **Higher Quality**: Neural2 voices provide natural-sounding speech
- ✅ **Multiple Languages**: Support for many languages
- ✅ **Multiple Voices**: Choose from various voice options
- ✅ **Reliable**: Cloud-based service with high uptime
- ✅ **Free Tier**: 4 million characters/month free

### Pricing

- **Free**: 0-4 million characters per month
- **Paid**: $4.00 per 1 million characters after free tier
- **Typical cost**: ~$0.001 per explanation (40 words)

### Fallback Behavior

If TTS API key is not configured:
- System generates silent WAV files
- Pipeline continues normally
- Video generation works (just without audio)

### Documentation

- `GOOGLE_TTS_SETUP.md` - Complete setup guide
- `API_KEYS.md` - Updated with TTS API key info
- `ENV_VARIABLES.md` - Updated configuration reference

### Migration Notes

If you were using Coqui TTS before:
1. Remove old TTS model files (if any)
2. Add Google Cloud API key to `.env`
3. Install new dependency: `pip install google-cloud-texttospeech`
4. Restart the application

No code changes needed - the API remains the same!
